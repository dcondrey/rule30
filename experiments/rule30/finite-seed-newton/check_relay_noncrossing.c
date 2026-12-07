#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum { WIDTH = 18, SIZE = 1 << WIDTH, REGIONS = 7, STATES = REGIONS * SIZE };
static const uint32_t mask = SIZE - 1;
static const uint32_t caps[] = {522,674,1546,1698,2570,4618,4770,6666,8866,9738,9890,10762,12962,13986,14858};
static const uint32_t starts[] = {74890,131046,140426,196582,205962,262118};
static unsigned char table[1024];
static unsigned char member[STATES];
static unsigned char double_creation[SIZE];
static uint32_t states[STATES];

static void make_table(void) {
    for (unsigned window = 0; window < 1024; ++window) {
        unsigned output = 0;
        for (unsigned cell = 0; cell < 8; ++cell) {
            unsigned gate = 4 * ((window >> cell) & 1)
                          + 2 * ((window >> (cell + 1)) & 1)
                          + ((window >> (cell + 2)) & 1);
            output |= ((30 >> gate) & 1) << cell;
        }
        table[window] = (unsigned char)output;
    }
}

static uint64_t numbered_step(uint64_t row, unsigned wall) {
    uint64_t padded = (row << 1) | wall, output = 0;
    unsigned offset = 0;
    do {
        output |= (uint64_t)table[padded & 1023] << offset;
        padded >>= 8;
        offset += 8;
    } while (padded);
    return output;
}

static uint32_t checked_step(uint64_t core, int *delta) {
    uint64_t row = (core << 7) | 2;
    row = numbered_step(row, 0);
    row = numbered_step(row, 0);
    row = numbered_step(row, 1);
    row = numbered_step(row, 1);
    int count = 0;
    while ((row & 127) == 2) {
        row >>= 7;
        ++count;
    }
    *delta = count - 1;
    return (uint32_t)row & mask;
}

static int caught(uint32_t prefix) {
    for (size_t index = 0; index < sizeof(caps) / sizeof(*caps); ++index) {
        if ((prefix & 16383) == caps[index]) return 1;
    }
    return 0;
}

static unsigned classify(int debt) {
    if (debt >= -1 && debt <= 1) return (unsigned)(debt + 1);
    unsigned parity = (unsigned)abs(debt) % 2;
    return (debt < -1 ? 3 : 5) + parity;
}

static unsigned region_images(unsigned source, int delta, unsigned *out) {
    unsigned used[REGIONS] = {0};
    if (source < 3) {
        used[classify((int)source - 1 + delta)] = 1;
    } else {
        int boundary = source == 3 ? -2 : source == 4 ? -3 : source == 5 ? 2 : 3;
        for (int sample = 0; sample < 3; ++sample) {
            int debt = boundary + (source < 5 ? -2 : 2) * sample;
            used[classify(debt + delta)] = 1;
        }
    }
    unsigned count = 0;
    for (unsigned index = 0; index < REGIONS; ++index) {
        if (used[index]) out[count++] = index;
    }
    return count;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    make_table();
    FILE *input = fopen(argv[1], "rb");
    if (!input) return 3;
    size_t count = 0;
    unsigned char bytes[4];
    size_t got;
    while ((got = fread(bytes, 1, sizeof(bytes), input)) != 0) {
        if (got != 4 || count == STATES) { fclose(input); return 4; }
        uint32_t state = (uint32_t)bytes[0] | ((uint32_t)bytes[1] << 8)
                       | ((uint32_t)bytes[2] << 16) | ((uint32_t)bytes[3] << 24);
        if (state >= STATES || member[state] || (state & 127) == 2) { fclose(input); return 5; }
        member[state] = 1;
        states[count++] = state;
    }
    int read_ok = !ferror(input);
    int close_ok = fclose(input) == 0;
    if (!read_ok || !close_ok) return 6;
    unsigned double_prefixes = 0;
    for (uint32_t prefix = 0; prefix < SIZE; ++prefix) {
        if ((prefix & 127) == 2) continue;
        int delta;
        (void)checked_step(prefix, &delta);
        if (delta != 2) continue;
        double_creation[prefix] = 1;
        ++double_prefixes;
        unsigned found = 0;
        for (size_t index = 0; index < sizeof(starts) / sizeof(*starts); ++index) {
            if (prefix == starts[index]) found = 1;
        }
        if (!found || !member[prefix | SIZE]) return 7;
    }
    if (double_prefixes != 6) return 8;
    uint64_t cones = 0, zero_debt_targets = 0;
    for (size_t index = 0; index < count; ++index) {
        uint32_t state = states[index], prefix = state & mask, source = state >> WIDTH;
        if (caught(prefix)) continue;
        int delta;
        (void)checked_step(prefix, &delta);
        if (delta < -1 || delta > 2 || (delta == 2 && (source == 0 || source == 2))) return 9;
        unsigned destinations[REGIONS];
        unsigned number = region_images(source, delta, destinations);
        int extra = 7 * delta + 4;
        if (extra < 0) extra = 0;
        for (uint32_t tail = 0; tail < (UINT32_C(1) << extra); ++tail) {
            int actual;
            uint32_t next = checked_step(prefix | ((uint64_t)tail << WIDTH), &actual);
            if (actual != delta || (next & 127) == 2) return 10;
            for (unsigned dest = 0; dest < number; ++dest) {
                if (!member[next | (destinations[dest] << WIDTH)]) return 11;
                if (destinations[dest] == 1) {
                    ++zero_debt_targets;
                    if (double_creation[next]) return 12;
                }
            }
            ++cones;
        }
    }
    printf("{\"status\":\"passed\",\"states\":%zu,\"checked_prefix_cones\":%llu,"
           "\"numbered_gate_table_entries\":1024,\"double_creation_prefixes\":%u,"
           "\"checked_zero_debt_targets\":%llu,\"same_level_double_creation_targets\":0}\n",
           count, (unsigned long long)cones, double_prefixes,
           (unsigned long long)zero_debt_targets);
    return 0;
}
