#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    uint32_t value, group, rank;
} State;

static const uint32_t caps[] = {522,674,1546,1698,2570,4618,4770,6666,8866,9738,9890,10762,12962,13986,14858};
static uint64_t normalized_cones, physical_cones;

static void fail(const char *message) {
    fprintf(stderr, "%s\n", message);
    exit(1);
}

static uint32_t read32(void) {
    uint32_t result = 0;
    for (unsigned i = 0; i < 4; i++) {
        int c = getchar();
        if (c == EOF) fail("incomplete entry certificate");
        result |= (uint32_t)(unsigned)c << (8 * i);
    }
    return result;
}

static uint64_t numbered_block(uint64_t row) {
    for (unsigned t = 0; t < 4; t++) {
        unsigned width = 0;
        for (uint64_t bits = row; bits; bits >>= 1) width++;
        if (width >= 63) fail("complete row exceeds its allocation");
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

static int captured(uint32_t core) {
    for (size_t i = 0; i < sizeof(caps) / sizeof(*caps); i++)
        if ((core & 16383) == caps[i]) return 1;
    return 0;
}

static int valid(uint32_t key) {
    unsigned debt = key >> 14;
    uint32_t core = key & 16383;
    return debt <= 1 && (core & 127) != 2 && !captured(core) && (debt || (core & 3) == 2);
}

static State *read_states(size_t expected, unsigned groups, unsigned limit,
                          uint32_t **index_out, size_t *sizes) {
    if (read32() != expected) fail("wrong entry domain size");
    State *states = calloc(expected, sizeof(*states));
    uint32_t *index = calloc(limit, sizeof(*index));
    if (!states || !index) fail("entry allocation failed");
    uint32_t group_rank[6] = {0};
    for (size_t i = 0; i < expected; i++) {
        State *s = &states[i];
        s->value = read32(); s->group = read32(); s->rank = read32();
        if (s->value >= limit || (i && s->value <= states[i - 1].value) ||
            s->group > groups || !s->rank || s->rank > expected)
            fail("invalid entry state");
        if (s->group) {
            if (group_rank[s->group] && group_rank[s->group] != s->rank)
                fail("bag has inconsistent rank");
            group_rank[s->group] = s->rank;
            sizes[s->group]++;
        }
        index[s->value] = (uint32_t)i + 1;
    }
    *index_out = index;
    return states;
}

static void edge(const State *source, const State *target) {
    if (source->group && source->group == target->group) return;
    if (source->rank <= target->rank) fail("entry quotient does not descend");
}

int main(void) {
    size_t sizes[6] = {0};
    uint32_t *index;
    State *normal = read_states(20194, 5, 32768, &index, sizes);
    const size_t expected[] = {0,2,2,6,7,440};
    for (unsigned g = 1; g <= 5; g++) if (sizes[g] != expected[g]) fail("wrong normalized bag size");
    for (uint32_t key = 0; key < 32768; key++) {
        if (valid(key) != (index[key] != 0)) fail("normalized domain coverage failed");
        if (!index[key]) continue;
        State *source = &normal[index[key] - 1];
        unsigned debt = key >> 14;
        uint32_t prefix = key & 16383;
        if (source->group && source->group < 5 && debt) fail("nonzero-debt quiet bag");
        unsigned extra;
        if ((prefix & 3) != 2) extra = 0;
        else if ((numbered_block(prefix) & 127) != 2) extra = 4;
        else if (!debt) extra = 11;
        else continue;
        for (uint32_t tail = 0; tail < (1u << extra); tail++) {
            uint64_t core = prefix | ((uint64_t)tail << 14);
            uint64_t row = debt ? 2 | (core << 7) : core;
            row = numbered_block(row);
            unsigned next_debt = 0;
            while ((row & 127) == 2) { row >>= 7; next_debt++; }
            normalized_cones++;
            if (next_debt > 1) continue;
            uint32_t next = ((uint32_t)row & 16383) | (next_debt << 14);
            if (index[next]) edge(source, &normal[index[next] - 1]);
        }
    }
    size_t physical_sizes[6] = {0};
    uint32_t *physical_index;
    State *physical = read_states(1583, 1, 1u << 21, &physical_index, physical_sizes);
    if (physical_sizes[1] != 209) fail("wrong physical recurrent bag");
    size_t complete_count = 0;
    for (size_t i = 0; i < 20194; i++)
        if (normal[i].group == 5) complete_count += normal[i].value >> 14 ? 1 : 128;
    if (complete_count != 1583) fail("wrong complete physical domain");
    for (size_t i = 0; i < 1583; i++) {
        State *source = &physical[i];
        uint32_t p = source->value;
        unsigned debt = 0;
        if ((p & 127) == 2) { debt = 1; p >>= 7; }
        uint32_t key = (p & 16383) | (debt << 14);
        if ((p & 127) == 2 || !index[key] || normal[index[key] - 1].group != 5)
            fail("physical domain is not the complete mixed lift");
        for (uint32_t tail = 0; tail < 16; tail++) {
            uint64_t row = source->value | ((uint64_t)tail << 21);
            uint32_t next = (uint32_t)numbered_block(row) & ((1u << 21) - 1);
            physical_cones++;
            if (physical_index[next]) edge(source, &physical[physical_index[next] - 1]);
        }
    }
    if (read32() != 209) fail("wrong shared-tail root size");
    uint32_t previous = 0;
    for (size_t i = 0; i < 209; i++) {
        uint32_t p = read32();
        if (p >= (1u << 21) || (i && p <= previous) || !physical_index[p] ||
            physical[physical_index[p] - 1].group != 1) fail("shared-tail root mismatch");
        previous = p;
    }
    if (getchar() != EOF) fail("trailing entry certificate data");
    printf("{\"status\":\"passed\",\"normalized_vertices\":20194,\"physical_vertices\":1583,"
           "\"normalized_cones\":%llu,\"physical_cones\":%llu,\"shared_tail_root\":209}\n",
           (unsigned long long)normalized_cones, (unsigned long long)physical_cones);
    free(normal); free(index); free(physical); free(physical_index);
    return 0;
}
