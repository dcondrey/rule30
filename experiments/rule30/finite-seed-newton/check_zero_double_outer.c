#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define LIMIT (1u << 18)

static uint32_t caps[15], outer[LIMIT];
static unsigned char special[LIMIT];

static void fail(const char *message) {
    fprintf(stderr, "%s\n", message);
    exit(1);
}

static uint32_t read32(void) {
    uint32_t value = 0;
    for (unsigned i = 0; i < 4; i++) {
        int byte = getchar();
        if (byte == EOF) fail("incomplete outer certificate");
        value |= (uint32_t)(unsigned)byte << (8 * i);
    }
    return value;
}

static int captured(uint32_t core) {
    for (unsigned i = 0; i < 15; i++)
        if ((core & 16383u) == caps[i]) return 1;
    return 0;
}

static int domain(uint32_t core) {
    return (core & 3u) == 2 && (core & 127u) != 2 && !captured(core);
}

static uint64_t numbered_block(uint64_t row) {
    for (unsigned phase = 0; phase < 4; phase++) {
        unsigned width = 0;
        for (uint64_t bits = row; bits; bits >>= 1) width++;
        if (width >= 63) fail("complete row exceeds its allocation");
        uint64_t next = 0;
        for (unsigned i = 0; i <= width; i++) {
            unsigned left = i ? (unsigned)((row >> (i - 1)) & 1u) : (phase >= 2);
            unsigned center = (unsigned)((row >> i) & 1u);
            unsigned right = (unsigned)((row >> (i + 1)) & 1u);
            next |= (uint64_t)((30u >> (4 * left + 2 * center + right)) & 1u) << i;
        }
        row = next;
    }
    return row;
}

static unsigned step(uint64_t core, uint32_t *head) {
    uint64_t row = numbered_block(2u | (core << 7));
    unsigned layers = 0;
    while ((row & 127u) == 2) { row >>= 7; layers++; }
    if (!layers || layers > 3) fail("invalid nonnegative increment");
    *head = (uint32_t)row & (LIMIT - 1);
    return layers - 1;
}

static void check_edge(uint32_t p, uint32_t q, unsigned change) {
    if (outer[q] > outer[p]) fail("outer rank increases");
    if (special[p] != special[q] && outer[q] >= outer[p])
        fail("outer boundary does not descend");
    if (change == 2 && !(special[p] && special[q]) && outer[q] >= outer[p])
        fail("outer double edge does not descend");
}

int main(void) {
    for (unsigned i = 0; i < 15; i++) {
        caps[i] = read32();
        if (caps[i] >= 16384u) fail("invalid cap head");
        for (unsigned j = 0; j < i; j++)
            if (caps[j] == caps[i]) fail("duplicate cap head");
    }
    uint32_t component[8];
    for (unsigned i = 0; i < 8; i++) {
        component[i] = read32();
        if (component[i] >= LIMIT || !domain(component[i]) || special[component[i]])
            fail("invalid positive component");
        special[component[i]] = 1;
    }
    unsigned vertices = 0, maximum = 0;
    for (uint32_t p = 0; p < LIMIT; p++) {
        outer[p] = read32();
        if ((outer[p] != 0) != domain(p) || outer[p] > 63248u)
            fail("outer domain coverage failed");
        if (outer[p]) vertices++;
        if (outer[p] > maximum) maximum = outer[p];
    }
    if (vertices != 63248 || getchar() != EOF) fail("invalid outer payload");
    for (unsigned i = 1; i < 8; i++)
        if (outer[component[i]] != outer[component[0]])
            fail("positive component rank differs");
    uint64_t zero_cones = 0, double_cones = 0;
    unsigned zero_sources = 0, unit_sources = 0, double_sources = 0;
    for (uint32_t p = 0; p < LIMIT; p++) {
        if (!outer[p]) continue;
        uint32_t unused;
        unsigned change = step(p, &unused);
        if (special[p] && change == 1) fail("unit source in positive component");
        if (change == 1) { unit_sources++; continue; }
        unsigned extra = change == 2 ? 18 : 4;
        if (change == 2) double_sources++;
        else zero_sources++;
        for (uint32_t tail = 0; tail < (1u << extra); tail++) {
            uint32_t q;
            uint64_t core = p | ((uint64_t)tail << 18);
            if (step(core, &q) != change) fail("increment depends on unobserved cells");
            check_edge(p, q, change);
            if (change == 2) double_cones++;
            else zero_cones++;
        }
    }
    if (double_sources != 6) fail("wrong double selector count");
    printf("{\"status\":\"passed\",\"vertices\":%u,\"maximum_outer_rank\":%u,"
           "\"zero_sources\":%u,\"unit_sources\":%u,\"double_sources\":%u,"
           "\"zero_cones\":%llu,\"double_cones\":%llu}\n",
           vertices, maximum, zero_sources, unit_sources, double_sources,
           (unsigned long long)zero_cones, (unsigned long long)double_cones);
    return 0;
}
