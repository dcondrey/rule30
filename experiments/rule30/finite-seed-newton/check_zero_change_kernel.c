#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    size_t count;
    uint32_t *values;
    uint32_t (*edges)[16];
    unsigned char *degree;
} Graph;

typedef struct {
    const Graph *graph;
    uint32_t *index, *low, *stack, *component;
    unsigned char *active;
    uint32_t next, top;
    const uint32_t *const *expected;
    const size_t *sizes;
    size_t expected_count;
    unsigned found;
} Search;

static const uint32_t c0[] = {57570, 195786};
static const uint32_t c1[] = {32778, 39074, 163850};
static const uint32_t c2[] = {15178, 131810, 151370, 224994};
static const uint32_t c3[] = {7842, 73378, 130570, 137122, 186274, 193034,
                              196106, 258570, 261642};
static const uint32_t lifted[] = {1474570, 1874082, 2398370, 3178506, 3571722};
static const uint32_t *const components[] = {c0, c1, c2, c3};
static const size_t sizes[] = {2, 3, 4, 9};
static uint32_t caps[15];

static void fail(const char *message) {
    fprintf(stderr, "%s\n", message);
    exit(1);
}

static void *allocate(size_t count, size_t size) {
    if (size && count > SIZE_MAX / size) fail("allocation overflow");
    void *result = calloc(count, size);
    if (!result) fail("allocation failed");
    return result;
}

static int compare(const void *a, const void *b) {
    uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b;
    return (x > y) - (x < y);
}

static int captured(uint32_t value) {
    for (size_t i = 0; i < 15; i++)
        if ((value & 16383u) == caps[i]) return 1;
    return 0;
}

static uint64_t numbered_word(uint64_t row, const unsigned *drive, unsigned length) {
    for (unsigned phase = 0; phase < length; phase++) {
        unsigned width = 0;
        for (uint64_t bits = row; bits; bits >>= 1) width++;
        uint64_t next = 0;
        for (unsigned i = 0; i <= width; i++) {
            unsigned left = i ? (unsigned)((row >> (i - 1)) & 1u) : drive[phase];
            unsigned center = (unsigned)((row >> i) & 1u);
            unsigned right = (unsigned)((row >> (i + 1)) & 1u);
            unsigned bit = (30u >> (4 * left + 2 * center + right)) & 1u;
            next |= (uint64_t)bit << i;
        }
        row = next;
    }
    return row;
}

static uint64_t numbered_block(uint64_t row) {
    static const unsigned drive[] = {0, 0, 1, 1};
    return numbered_word(row, drive, 4);
}

static uint32_t lookup(const Graph *graph, uint32_t value) {
    size_t low = 0, high = graph->count;
    while (low < high) {
        size_t mid = low + (high - low) / 2;
        if (graph->values[mid] < value) low = mid + 1;
        else high = mid;
    }
    return low < graph->count && graph->values[low] == value ? (uint32_t)low : UINT32_MAX;
}

static Graph make_graph(const uint32_t *parent, size_t parent_count) {
    Graph graph = {0};
    unsigned width = parent ? 22 : 18;
    graph.values = allocate(parent ? 16 * parent_count : 65536, sizeof(*graph.values));
    if (parent) {
        for (uint32_t tail = 0; tail < 16; tail++)
            for (size_t i = 0; i < parent_count; i++)
                graph.values[graph.count++] = parent[i] | (tail << 18);
        qsort(graph.values, graph.count, sizeof(*graph.values), compare);
    } else {
        for (uint32_t p = 2; p < (1u << 18); p += 4)
            if ((p & 127u) != 2 && !captured(p)) graph.values[graph.count++] = p;
    }
    graph.edges = allocate(graph.count, sizeof(*graph.edges));
    graph.degree = allocate(graph.count, sizeof(*graph.degree));
    uint32_t mask = (1u << width) - 1;
    for (size_t i = 0; i < graph.count; i++) {
        for (uint32_t tail = 0; tail < 16; tail++) {
            uint32_t source = graph.values[i] | (tail << width);
            uint32_t target = (uint32_t)numbered_block(source) & mask;
            uint32_t id = lookup(&graph, target);
            if (id != UINT32_MAX) graph.edges[i][graph.degree[i]++] = id;
        }
    }
    return graph;
}

static void visit(Search *search, uint32_t p) {
    search->index[p] = search->low[p] = search->next++;
    search->stack[search->top++] = p;
    search->active[p] = 1;
    for (unsigned i = 0; i < search->graph->degree[p]; i++) {
        uint32_t q = search->graph->edges[p][i];
        if (search->index[q] == UINT32_MAX) {
            visit(search, q);
            if (search->low[q] < search->low[p]) search->low[p] = search->low[q];
        } else if (search->active[q] && search->index[q] < search->low[p]) {
            search->low[p] = search->index[q];
        }
    }
    if (search->index[p] != search->low[p]) return;
    size_t count = 0;
    uint32_t q;
    do {
        if (!search->top) fail("empty component stack");
        q = search->stack[--search->top];
        search->active[q] = 0;
        search->component[count++] = search->graph->values[q];
    } while (q != p);
    int recurrent = count > 1;
    for (unsigned i = 0; i < search->graph->degree[p]; i++)
        if (search->graph->edges[p][i] == p) recurrent = 1;
    if (!recurrent) return;
    qsort(search->component, count, sizeof(*search->component), compare);
    for (size_t i = 0; i < search->expected_count; i++) {
        if (count == search->sizes[i] &&
            memcmp(search->component, search->expected[i], count * sizeof(uint32_t)) == 0) {
            if (search->found & (1u << i)) fail("duplicate recurrent component");
            search->found |= 1u << i;
            return;
        }
    }
    fail("unexpected recurrent component");
}

static void check(Graph *graph, const uint32_t *const *expected,
                  const size_t *expected_sizes, size_t count) {
    Search search = {0};
    search.graph = graph;
    search.expected = expected;
    search.sizes = expected_sizes;
    search.expected_count = count;
    search.index = allocate(graph->count, sizeof(*search.index));
    search.low = allocate(graph->count, sizeof(*search.low));
    search.stack = allocate(graph->count, sizeof(*search.stack));
    search.component = allocate(graph->count, sizeof(*search.component));
    search.active = allocate(graph->count, sizeof(*search.active));
    for (size_t i = 0; i < graph->count; i++) search.index[i] = UINT32_MAX;
    for (uint32_t i = 0; i < graph->count; i++)
        if (search.index[i] == UINT32_MAX) visit(&search, i);
    if (search.found != (1u << count) - 1) fail("missing recurrent component");
    free(search.index); free(search.low); free(search.stack);
    free(search.component); free(search.active);
    free(graph->values); free(graph->edges); free(graph->degree);
}

static void check_tail(void) {
    static const uint32_t residues[] = {720, 1552, 1744};
    static const unsigned drive[] = {0, 0, 0, 0, 0, 1, 1, 1};
    Graph nodes = {0};
    nodes.count = 768;
    nodes.values = allocate(nodes.count, sizeof(*nodes.values));
    for (uint32_t high = 0; high < 256; high++)
        for (size_t i = 0; i < 3; i++) nodes.values[3 * high + i] = residues[i] | (high << 11);
    uint32_t (*edges)[256] = allocate(nodes.count, sizeof(*edges));
    uint16_t *degree = allocate(nodes.count, sizeof(*degree));
    uint32_t *incoming = allocate(nodes.count, sizeof(*incoming));
    uint32_t *queue = allocate(nodes.count, sizeof(*queue));
    for (uint32_t p = 0; p < nodes.count; p++) {
        for (uint32_t exterior = 0; exterior < 256; exterior++) {
            uint64_t source = nodes.values[p] | ((uint64_t)exterior << 19);
            uint32_t target = (uint32_t)numbered_word(source, drive, 8) & ((1u << 19) - 1);
            uint32_t q = lookup(&nodes, target);
            if (q != UINT32_MAX) {
                edges[p][degree[p]++] = q;
                incoming[q]++;
            }
        }
    }
    size_t read = 0, write = 0;
    for (uint32_t p = 0; p < nodes.count; p++)
        if (!incoming[p]) queue[write++] = p;
    while (read < write) {
        uint32_t p = queue[read++];
        for (uint16_t i = 0; i < degree[p]; i++) {
            uint32_t q = edges[p][i];
            if (!incoming[q]) fail("tail indegree underflow");
            if (!--incoming[q]) queue[write++] = q;
        }
    }
    if (read != nodes.count) fail("guarded-tail cycle remains");
    free(nodes.values); free(edges); free(degree); free(incoming); free(queue);
}

int main(void) {
    unsigned char raw[60];
    if (fread(raw, 1, sizeof(raw), stdin) != sizeof(raw) || fgetc(stdin) != EOF)
        fail("expected fifteen cap states");
    for (size_t i = 0; i < 15; i++) {
        const unsigned char *p = raw + 4 * i;
        caps[i] = (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
                  ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
        if (caps[i] >= 16384 || (i && caps[i] <= caps[i - 1]))
            fail("cap states must be distinct sorted fourteen-bit words");
    }
    Graph base = make_graph(NULL, 0);
    if (base.count != 63248) fail("unexpected base vertex count");
    check(&base, components, sizes, 4);
    size_t lifted_vertices = 0;
    for (size_t i = 0; i < 4; i++) {
        Graph refinement = make_graph(components[i], sizes[i]);
        lifted_vertices += refinement.count;
        const uint32_t *const expected[] = {lifted};
        const size_t expected_sizes[] = {5};
        check(&refinement, expected, expected_sizes, i == 1 ? 1 : 0);
    }
    if (lifted_vertices != 288) fail("unexpected refinement vertex count");
    check_tail();
    puts("{\"status\":\"passed\",\"base_vertices\":63248,\"base_components\":4,"
         "\"lift_vertices\":288,\"lift_components\":1,\"tail_vertices\":768,"
         "\"tail_components\":0}");
    return 0;
}
