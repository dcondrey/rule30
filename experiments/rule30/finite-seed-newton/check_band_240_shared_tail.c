#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct Node {
    unsigned width;
    size_t size, children;
    uint64_t *parent, bound;
    struct Node **child;
} Node;

static size_t records, vertices;
static unsigned maximum_width;
static uint64_t cones;

static void fail(const char *message) {
    fprintf(stderr, "%s\n", message);
    exit(1);
}

static void *allocate(size_t count, size_t size) {
    if (size && count > SIZE_MAX / size) fail("allocation overflow");
    void *p = calloc(count ? count : 1, size);
    if (!p) fail("allocation failed");
    return p;
}

static uint64_t read_integer(unsigned bytes) {
    uint64_t value = 0;
    for (unsigned i = 0; i < bytes; i++) {
        int c = getchar();
        if (c == EOF) fail("incomplete certificate");
        value |= (uint64_t)(unsigned)c << (8 * i);
    }
    return value;
}

static Node *read_node(unsigned expected) {
    if (++records > 128) fail("too many graph records");
    Node *node = allocate(1, sizeof(*node));
    uint64_t width = read_integer(4), count = read_integer(4);
    if (width != expected || width < 21 || width > 45 || !count || count > 65536)
        fail("invalid graph domain");
    node->width = (unsigned)width;
    node->size = (size_t)count;
    node->parent = allocate(node->size, sizeof(*node->parent));
    for (size_t i = 0; i < node->size; i++) {
        node->parent[i] = read_integer(8);
        if (node->parent[i] >= (UINT64_C(1) << width) ||
            (i && node->parent[i] <= node->parent[i - 1])) fail("invalid parent words");
    }
    uint64_t children = read_integer(4);
    if (children > 64 || (width == 45 && children)) fail("invalid refinement count");
    node->children = (size_t)children;
    node->child = allocate(node->children, sizeof(*node->child));
    for (size_t i = 0; i < node->children; i++) node->child[i] = read_node((unsigned)width + 4);
    return node;
}

static uint64_t numbered_block(uint64_t row) {
    for (unsigned t = 0; t < 4; t++) {
        unsigned width = 0;
        for (uint64_t bits = row; bits; bits >>= 1) width++;
        if (width >= 63) fail("row exceeds the complete finite allocation");
        uint64_t next = 0;
        for (unsigned i = 0; i <= width; i++) {
            unsigned left = i ? (unsigned)((row >> (i - 1)) & 1) : (t >= 2);
            unsigned center = (unsigned)((row >> i) & 1);
            unsigned right = (unsigned)((row >> (i + 1)) & 1);
            next |= (uint64_t)((30u >> (4 * left + 2 * center + right)) & 1) << i;
        }
        row = next;
    }
    return row;
}

static uint32_t lookup(const uint64_t *values, size_t count, uint64_t value) {
    size_t low = 0, high = count;
    while (low < high) {
        size_t mid = low + (high - low) / 2;
        if (values[mid] < value) low = mid + 1;
        else high = mid;
    }
    return low < count && values[low] == value ? (uint32_t)low : UINT32_MAX;
}

static void check(Node *node) {
    size_t count = 16 * node->size;
    if (vertices + count > 1000000) fail("graph allocation limit");
    vertices += count;
    unsigned width = node->width + 4;
    if (width > maximum_width) maximum_width = width;
    uint64_t mask = (UINT64_C(1) << width) - 1;
    uint64_t *values = allocate(count, sizeof(*values));
    uint32_t *group = allocate(count, sizeof(*group));
    uint32_t (*edges)[16] = allocate(count, sizeof(*edges));
    unsigned char *degree = allocate(count, sizeof(*degree));
    for (unsigned tail = 0; tail < 16; tail++)
        for (size_t i = 0; i < node->size; i++)
            values[tail * node->size + i] = node->parent[i] | ((uint64_t)tail << node->width);
    for (size_t i = 0; i < count; i++) group[i] = UINT32_MAX;
    uint64_t bound = count;
    for (size_t c = 0; c < node->children; c++) {
        Node *child = node->child[c];
        for (size_t j = 0; j < child->size; j++) {
            uint32_t p = lookup(values, count, child->parent[j]);
            if (p == UINT32_MAX || group[p] != UINT32_MAX) fail("invalid cyclic bag");
            group[p] = (uint32_t)c;
        }
        check(child);
        if (bound < child->size || UINT64_MAX - bound < child->bound) fail("rank overflow");
        bound = bound - child->size + child->bound;
    }
    uint32_t groups = (uint32_t)node->children;
    for (size_t i = 0; i < count; i++) if (group[i] == UINT32_MAX) group[i] = groups++;
    uint32_t *incoming = allocate(groups, sizeof(*incoming));
    uint32_t *first = allocate(groups, sizeof(*first));
    uint32_t *next = allocate(count, sizeof(*next));
    uint32_t *queue = allocate(groups, sizeof(*queue));
    for (uint32_t g = 0; g < groups; g++) first[g] = UINT32_MAX;
    for (uint32_t i = 0; i < count; i++) {
        next[i] = first[group[i]];
        first[group[i]] = i;
        for (unsigned tail = 0; tail < 16; tail++) {
            uint64_t source = values[i] | ((uint64_t)tail << width);
            uint32_t q = lookup(values, count, numbered_block(source) & mask);
            ++cones;
            if (q == UINT32_MAX) continue;
            edges[i][degree[i]++] = q;
            if (group[i] != group[q]) incoming[group[q]]++;
            else if (group[i] >= node->children) fail("uncovered singleton cycle");
        }
    }
    size_t read = 0, write = 0;
    for (uint32_t g = 0; g < groups; g++) if (!incoming[g]) queue[write++] = g;
    while (read < write) {
        uint32_t g = queue[read++];
        for (uint32_t p = first[g]; p != UINT32_MAX; p = next[p]) {
            for (unsigned i = 0; i < degree[p]; i++) {
                uint32_t h = group[edges[p][i]];
                if (h == g) continue;
                if (!incoming[h]) fail("quotient indegree underflow");
                if (!--incoming[h]) queue[write++] = h;
            }
        }
    }
    if (read != groups) fail("unexcluded quotient cycle");
    node->bound = bound;
    free(values); free(group); free(edges); free(degree); free(incoming);
    free(first); free(next); free(queue);
}

static void release(Node *node) {
    for (size_t i = 0; i < node->children; i++) release(node->child[i]);
    free(node->parent); free(node->child); free(node);
}

int main(int argc, char **argv) {
    unsigned initial_width = 25;
    if (argc == 2 && argv[1][0] == '2' && argv[1][1] == '1' && !argv[1][2]) initial_width = 21;
    else if (argc != 1) fail("unknown graph root");
    Node *root = read_node(initial_width);
    if ((initial_width == 21 ? root->size != 209 : (root->size != 240 && root->size != 243)) || getchar() != EOF)
        fail("invalid root or trailing certificate data");
    check(root);
    printf("{\"status\":\"passed\",\"graphs\":%zu,\"checked_vertices\":%zu,"
           "\"checked_cones\":%llu,\"maximum_observation_width\":%u,\"row_bound\":%llu}\n",
           records, vertices, (unsigned long long)cones, maximum_width,
           (unsigned long long)root->bound);
    release(root);
    return 0;
}
