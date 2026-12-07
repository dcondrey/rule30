#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum { WIDTH = 18, SIZE = 1 << WIDTH, BOUND = 1, EXACT = 2 * BOUND + 1,
       REGIONS = EXACT + 4, STATES = REGIONS * SIZE };
static const uint32_t mask = SIZE - 1;
static const uint32_t caps[] = {522,674,1546,1698,2570,4618,4770,6666,8866,9738,9890,10762,12962,13986,14858};
static const uint32_t starts[] = {74890,131046,140426,196582,205962,262118};
static int32_t parent[STATES];
static uint32_t queue[STATES];

static uint32_t step(uint64_t core, int *delta) {
    uint64_t row = 2 | (core << 7);
    for (int time = 0; time < 4; ++time) {
        row = ((row << 1) | (time >= 2)) ^ (row | (row >> 1));
    }
    int relays = 0;
    while ((row & 127) == 2) {
        row >>= 7;
        ++relays;
    }
    *delta = relays - 1;
    return (uint32_t)row & mask;
}

static int captured(uint32_t prefix) {
    for (size_t index = 0; index < sizeof(caps) / sizeof(*caps); ++index) {
        if ((prefix & 16383) == caps[index]) return 1;
    }
    return 0;
}

static uint32_t region(int debt) {
    if (debt < -BOUND) return EXACT + ((uint32_t)debt & 1);
    if (debt > BOUND) return EXACT + 2 + ((uint32_t)debt & 1);
    return (uint32_t)(debt + BOUND);
}

static int destinations(uint32_t source, int delta, uint32_t *out) {
    if (source < EXACT) {
        out[0] = region((int)source - BOUND + delta);
        return 1;
    }
    int parity = (int)(source - EXACT) & 1;
    int boundary = source < EXACT + 2 ? -BOUND - 1 : BOUND + 1;
    if (((uint32_t)boundary & 1) != (uint32_t)parity) {
        boundary += source < EXACT + 2 ? -1 : 1;
    }
    out[0] = region(boundary + delta);
    out[1] = (source < EXACT + 2 ? EXACT : EXACT + 2) + ((parity + delta) & 1);
    return out[0] == out[1] ? 1 : 2;
}

int main(int argc, char **argv) {
    if (argc != 2) return 6;
    for (size_t index = 0; index < STATES; ++index) parent[index] = -2;
    size_t count = 0;
    for (size_t index = 0; index < sizeof(starts) / sizeof(*starts); ++index) {
        uint32_t state = starts[index] | (BOUND << WIDTH);
        queue[count++] = state;
        parent[state] = -1;
    }
    uint64_t edges = 0;
    for (size_t cursor = 0; cursor < count; ++cursor) {
        uint32_t state = queue[cursor], prefix = state & mask, debt_region = state >> WIDTH;
        if (captured(prefix)) continue;
        int delta;
        (void)step(prefix, &delta);
        if (delta < -1 || delta > 2) return 2;
        if (delta == 2 && (debt_region == BOUND - 1 || debt_region == BOUND + 1)) {
            printf("abstract_crossing visited=%zu edges=%llu\n", count, (unsigned long long)edges);
            int32_t current = (int32_t)state;
            while (current >= 0) {
                int change;
                (void)step((uint32_t)current & mask, &change);
                printf("%u %u %d\n", (uint32_t)current & mask, (uint32_t)current >> WIDTH, change);
                current = parent[current];
            }
            return 0;
        }
        int extra = 7 * delta + 4;
        if (extra < 0) extra = 0;
        uint32_t next_regions[2];
        int number_regions = destinations(debt_region, delta, next_regions);
        for (uint32_t tail = 0; tail < (UINT32_C(1) << extra); ++tail) {
            int actual;
            uint32_t next = step(prefix | ((uint64_t)tail << WIDTH), &actual);
            if (actual != delta || (next & 127) == 2) return 3;
            ++edges;
            for (int index = 0; index < number_regions; ++index) {
                uint32_t target = next | (next_regions[index] << WIDTH);
                if (next_regions[index] == BOUND) {
                    for (size_t start = 0; start < sizeof(starts) / sizeof(*starts); ++start) {
                        if (next == starts[start]) {
                            fputs("a length-two restoration interval repeats in the abstraction\n", stderr);
                            return 13;
                        }
                    }
                }
                if (parent[target] == -2) {
                    parent[target] = (int32_t)state;
                    queue[count++] = target;
                }
            }
        }
    }
    printf("closed_abstract_no_crossing states=%zu edges=%llu\n", count, (unsigned long long)edges);
    FILE *certificate = fopen(argv[1], "wb");
    if (!certificate) return 4;
    int written = 1;
    for (size_t index = 0; index < count; ++index) {
        uint32_t value = queue[index];
        unsigned char bytes[4] = {(unsigned char)value, (unsigned char)(value >> 8),
                                  (unsigned char)(value >> 16), (unsigned char)(value >> 24)};
        if (fwrite(bytes, 1, sizeof(bytes), certificate) != sizeof(bytes)) {
            written = 0;
            break;
        }
    }
    int closed = fclose(certificate) == 0;
    if (!written || !closed) return 5;
    return 0;
}
