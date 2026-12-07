#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#if !defined(__SIZEOF_INT128__)
#error "This finite cone checker requires a 128-bit unsigned integer type"
#endif

static const uint32_t prefixes[] = {
    1559690, 7605506, 2380034, 6817026, 9031938,
    4097282, 29946114, 7841026, 26374402, 12838146
};
static unsigned char gates[1024];
static uint64_t counts[10] = {1};

static uint32_t final_prefix(uint64_t seed, unsigned blocks) {
    static const unsigned wall[] = {0, 0, 1, 1};
    __uint128_t row = seed;
    unsigned bound = 25 + 4 * blocks;
    for (unsigned time = 0; time < 4 * blocks; time++) {
        __uint128_t padded = (row << 1) | wall[time % 4];
        __uint128_t next = 0;
        for (unsigned position = 0; position <= bound; position += 8)
            next |= (__uint128_t)gates[(unsigned)(padded >> position) & 1023u] << position;
        row = next;
        bound++;
    }
    return (uint32_t)row & ((1u << 25) - 1);
}

static void visit(uint64_t prefix, unsigned depth) {
    unsigned step = depth + 1;
    for (uint64_t tail = 0; tail < 16; tail++) {
        uint64_t seed = prefix | (tail << (25 + 4 * depth));
        if (final_prefix(seed, step) != prefixes[step]) continue;
        counts[step]++;
        if (step == 9) {
            fputs("the stated incompatible cone has a realization\n", stderr);
            exit(1);
        }
        visit(seed, step);
    }
}

int main(void) {
    for (unsigned word = 0; word < 1024; word++) {
        unsigned output = 0;
        for (unsigned i = 0; i < 8; i++) {
            unsigned left = (word >> i) & 1u;
            unsigned center = (word >> (i + 1)) & 1u;
            unsigned right = (word >> (i + 2)) & 1u;
            output |= ((30u >> (4 * left + 2 * center + right)) & 1u) << i;
        }
        gates[word] = (unsigned char)output;
    }
    visit(prefixes[0], 0);
    printf("{\"status\":\"passed\",\"input_cone\":61,\"failed_transition\":9,\"counts\":[");
    for (unsigned i = 0; i < 10; i++) printf("%s%llu", i ? "," : "", (unsigned long long)counts[i]);
    puts("]}");
    return 0;
}
