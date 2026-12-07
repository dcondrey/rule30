#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum { MAX_POSITION = 16384, MAX_BLOCKS = 10000, MAX_RECORDS = 1000000, MAX_ONES = 3 };
static const uint32_t caps[] = {522,674,1546,1698,2570,4618,4770,6666,8866,9738,9890,10762,12962,13986,14858};
static unsigned char gates[3][3][3];

static int read_u32(FILE *input, uint32_t *value) {
    unsigned char bytes[4];
    if (fread(bytes, 1, 4, input) != 4) return 0;
    *value = (uint32_t)bytes[0] | ((uint32_t)bytes[1] << 8)
           | ((uint32_t)bytes[2] << 16) | ((uint32_t)bytes[3] << 24);
    return 1;
}

static int64_t signed_value(uint32_t value) {
    return value <= INT32_MAX ? (int64_t)value : (int64_t)value - INT64_C(4294967296);
}

static int caught(unsigned prefix) {
    for (size_t index = 0; index < sizeof(caps) / sizeof(*caps); ++index) {
        if (prefix == caps[index]) return 1;
    }
    return 0;
}

static void make_gates(void) {
    for (unsigned a = 0; a < 3; ++a) {
        for (unsigned b = 0; b < 3; ++b) {
            for (unsigned c = 0; c < 3; ++c) {
                unsigned mask = 0;
                for (unsigned l = 0; l < 2; ++l) {
                    for (unsigned m = 0; m < 2; ++m) {
                        for (unsigned r = 0; r < 2; ++r) {
                            if ((a == 2 || a == l) && (b == 2 || b == m) && (c == 2 || c == r)) {
                                mask |= 1U << ((30 >> (4 * l + 2 * m + r)) & 1);
                            }
                        }
                    }
                }
                gates[a][b][c] = (unsigned char)(mask == 1 ? 0 : mask == 2 ? 1 : 2);
            }
        }
    }
}

static int sufficient(const uint32_t *sites, unsigned ones, uint32_t blocks, int64_t debt,
                      uint32_t radius, uint64_t *cells) {
    size_t shield = (size_t)blocks + 1;
    size_t width = 7 * shield + radius;
    unsigned char *row = calloc(width, 1), *next = calloc(width, 1);
    if (!row || !next) { free(row); free(next); return -1; }
    for (size_t layer = 0; layer < shield; ++layer) row[7 * layer + 1] = 1;
    for (unsigned index = 0; index < ones; ++index) {
        if (sites[index] <= radius) row[7 * shield + sites[index] - 1] = 1;
    }
    for (uint32_t time = 0; time < 4 * blocks; ++time) {
        if (!width) { free(row); free(next); return -1; }
        for (size_t index = 0; index < width; ++index) {
            unsigned left = index ? row[index - 1] : time % 4 >= 2;
            unsigned right = index + 1 < width ? row[index + 1] : 2;
            next[index] = gates[left][row[index]][right];
            if (index + 1 < width && next[index] == 2) { free(row); free(next); return -1; }
        }
        *cells += width;
        if (next[width - 1] == 2) --width;
        unsigned char *swap = row;
        row = next;
        next = swap;
    }
    size_t offset = 7 * (size_t)((int64_t)shield + debt);
    int result = width >= offset;
    for (size_t index = 0; result && index < offset; ++index) {
        if (row[index] != (index % 7 == 1)) result = 0;
    }
    if (result) {
        size_t fixed = width - offset < 14 ? width - offset : 14;
        if (fixed < 11) result = 0;
        else {
            unsigned prefix = 0;
            for (size_t index = 0; index < fixed; ++index) prefix |= (unsigned)row[offset + index] << index;
            for (unsigned tail = 0; tail < (1U << (14 - fixed)); ++tail) {
                if (!caught(prefix | (tail << fixed))) result = 0;
            }
        }
    }
    free(row);
    free(next);
    return result;
}

static int check_record(FILE *input, uint64_t *cells) {
    uint32_t ones, sites[MAX_ONES], blocks, debt_word, minimum_word, cap, radius;
    if (!read_u32(input, &ones) || ones > MAX_ONES) return 1;
    for (unsigned index = 0; index < ones; ++index) {
        if (!read_u32(input, &sites[index]) || sites[index] < 1 || sites[index] > MAX_POSITION
                || (index && sites[index] <= sites[index - 1])) return 2;
    }
    if (!read_u32(input, &blocks) || blocks > MAX_BLOCKS || !read_u32(input, &debt_word)
            || !read_u32(input, &minimum_word) || !read_u32(input, &cap)
            || !read_u32(input, &radius) || radius > MAX_POSITION) return 3;
    int64_t debt = signed_value(debt_word), minimum = signed_value(minimum_word);
    int64_t cone = 14 + 7 * debt + 4 * (int64_t)blocks;
    if (debt < -(int64_t)blocks || debt > MAX_POSITION / 7 + 2 * (int64_t)blocks
            || minimum < -(int64_t)blocks || minimum > debt || !caught(cap)
            || cone < 1 || cone > MAX_POSITION || radius > (uint64_t)cone) return 4;
    if (sufficient(sites, ones, blocks, debt, radius, cells) != 1) return 5;
    if (radius && sufficient(sites, ones, blocks, debt, radius - 1, cells) != 0) return 6;
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    FILE *input = fopen(argv[1], "rb");
    if (!input) return 3;
    uint32_t count;
    if (!read_u32(input, &count) || !count || count > MAX_RECORDS) { fclose(input); return 4; }
    make_gates();
    uint64_t cells = 0;
    for (uint32_t index = 0; index < count; ++index) {
        int result = check_record(input, &cells);
        if (result) {
            fprintf(stderr, "cone %u rejected: %d\n", index, result);
            fclose(input);
            return 5;
        }
    }
    int end = fgetc(input);
    int read_ok = !ferror(input) && end == EOF;
    int close_ok = fclose(input) == 0;
    if (!read_ok || !close_ok) return 6;
    printf("{\"status\":\"passed\",\"finite_histories\":%u,\"set_rule_cells\":%llu,"
           "\"minimal_prefix_checks\":%u}\n", count, (unsigned long long)cells, count);
    return 0;
}
