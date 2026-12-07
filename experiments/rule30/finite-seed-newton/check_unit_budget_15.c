#include <assert.h>
#include <stdio.h>
#include <string.h>

enum { INPUT = 15, HORIZON = 53, CELLS = INPUT + 4 * HORIZON };
static unsigned caps[15];

static unsigned word(const unsigned char *row, unsigned start, unsigned width) {
    unsigned result = 0;
    for (unsigned j = 0; j < width; ++j)
        if (start + j < CELLS) result |= (unsigned)row[start + j] << j;
    return result;
}

int main(void) {
    assert(fread(caps, sizeof(caps[0]), 15, stdin) == 15);
    unsigned long endpoints = 0, candidates = 0, captures = 0, negatives = 0, survivors = 0;
    unsigned maximum_units = 0, maximum_seed = 0;
    for (unsigned seed = 2; seed < (1U << INPUT); seed += 4) {
        if ((seed & 127U) == 2) continue;
        ++candidates;
        unsigned char row[CELLS] = {0}, next[CELLS];
        for (unsigned j = 0; j < INPUT; ++j) row[j] = (seed >> j) & 1U;
        unsigned units = 0, previous = 0;
        for (unsigned n = 0; n <= HORIZON; ++n) {
            unsigned debt = 0;
            while (word(row, 7 * debt, 7) == 2) ++debt;
            unsigned head = word(row, 7 * debt, 14), captured = 0;
            for (unsigned j = 0; j < sizeof(caps) / sizeof(caps[0]); ++j)
                captured |= head == caps[j];
            if (captured) { ++captures; break; }
            if (n && debt == previous + 1) ++units;
            ++endpoints;
            unsigned width = 0;
            for (unsigned v = seed; v; v >>= 1) ++width;
            if (4 * units > width) {
                printf("{\"counterexample\":%u,\"endpoint\":%u,\"units\":%u}\n", seed, n, units);
                return 0;
            }
            if (units > maximum_units) { maximum_units = units; maximum_seed = seed; }
            if (n == HORIZON) { ++survivors; break; }
            if (word(row, 0, 2) != 2) { ++negatives; break; }
            previous = debt;
            const unsigned drive[] = {0, 0, 1, 1};
            for (unsigned phase = 0; phase < 4; ++phase) {
                for (unsigned j = 0; j < CELLS; ++j) {
                    unsigned left = j ? row[j - 1] : drive[phase];
                    unsigned right = j + 1 < CELLS ? row[j + 1] : 0;
                    next[j] = (30U >> (4 * left + 2 * row[j] + right)) & 1U;
                }
                memcpy(row, next, sizeof(row));
            }
        }
    }
    assert(candidates == captures + negatives + survivors);
    printf("{\"counterexample\":null,\"candidates\":%lu,\"admissible_endpoints\":%lu,"
           "\"captures\":%lu,\"negative_exits\":%lu,\"horizon_exits\":%lu,"
           "\"maximum_units\":%u,\"least_maximum_seed\":%u}\n",
           candidates, endpoints, captures, negatives, survivors, maximum_units, maximum_seed);
}
