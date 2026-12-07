#include <assert.h>
#include <stdio.h>
#include <string.h>

enum { CELLS = 59, TARGET = 130954 };

static unsigned word(const unsigned char *row, unsigned start, unsigned width) {
    unsigned result = 0;
    for (unsigned j = 0; j < width; ++j) result |= (unsigned)row[start + j] << j;
    return result;
}

int main(void) {
    unsigned caps[15], checked = 0;
    assert(fread(caps, sizeof(caps[0]), 15, stdin) == 15);
    for (unsigned seed = 2; seed <= TARGET; seed += 4) {
        if ((seed & 127U) == 2) continue;
        ++checked;
        unsigned char row[CELLS] = {0}, next[CELLS];
        for (unsigned j = 0; j < 17; ++j) row[j] = (seed >> j) & 1U;
        for (unsigned n = 0; n <= 3; ++n) {
            unsigned debt = 0;
            while (word(row, 7 * debt, 7) == 2) ++debt;
            if (debt != n) break;
            unsigned head = word(row, 7 * debt, 14), captured = 0;
            for (unsigned j = 0; j < 15; ++j) captured |= head == caps[j];
            if (captured) break;
            if (n == 3) {
                assert(seed == TARGET);
                printf("{\"least_seed\":%u,\"eligible_seeds_through_minimum\":%u}\n", seed, checked);
                return 0;
            }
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
    return 1;
}
