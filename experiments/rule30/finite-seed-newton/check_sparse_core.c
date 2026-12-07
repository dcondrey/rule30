#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum { MAX_POSITION = 16384, MAX_BLOCKS = 10000, MAX_RECORDS = 1000000, MAX_ONES = 3 };
static const uint32_t caps[] = {522,674,1546,1698,2570,4618,4770,6666,8866,9738,9890,10762,12962,13986,14858};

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

static unsigned head(const unsigned char *row, size_t offset, unsigned width) {
    unsigned result = 0;
    for (unsigned bit = 0; bit < width; ++bit) result |= (unsigned)row[offset + bit] << bit;
    return result;
}

static int caught(unsigned prefix) {
    for (size_t index = 0; index < sizeof(caps) / sizeof(*caps); ++index) {
        if (prefix == caps[index]) return 1;
    }
    return 0;
}

static int check_record(FILE *input, uint64_t *cells, uint64_t *inverses) {
    uint32_t ones, sites[MAX_ONES], blocks, debt_word, minimum_word, cap;
    if (!read_u32(input, &ones) || ones > MAX_ONES) return 1;
    for (unsigned index = 0; index < ones; ++index) {
        if (!read_u32(input, &sites[index]) || sites[index] < 1 || sites[index] > MAX_POSITION
                || (index && sites[index] <= sites[index - 1])) return 2;
    }
    if (!read_u32(input, &blocks) || blocks > MAX_BLOCKS
            || !read_u32(input, &debt_word) || !read_u32(input, &minimum_word)
            || !read_u32(input, &cap)) return 3;
    int64_t claimed_debt = signed_value(debt_word), claimed_minimum = signed_value(minimum_word);
    if (claimed_minimum < -(int64_t)blocks || claimed_minimum > MAX_POSITION / 7
            || claimed_debt < -(int64_t)blocks
            || claimed_debt > MAX_POSITION / 7 + 2 * (int64_t)blocks || !caught(cap)) return 4;
    size_t shield = (size_t)(1 - (claimed_minimum < 0 ? claimed_minimum : 0));
    size_t raw_width = ones ? sites[ones - 1] : 0;
    size_t width = raw_width ? raw_width + 7 * shield : 7 * shield - 5;
    size_t capacity = width + 4 * (size_t)blocks + 16;
    unsigned char *row = calloc(capacity, 1), *next = calloc(capacity, 1);
    if (!row || !next) { free(row); free(next); return 5; }
    for (size_t layer = 0; layer < shield; ++layer) row[7 * layer + 1] = 1;
    for (unsigned index = 0; index < ones; ++index) row[7 * shield + sites[index] - 1] = 1;
    int result = 0;
    int64_t minimum = INT64_MAX, previous_debt = 0;
    for (uint32_t time = 0; time <= 4 * blocks; ++time) {
        if (time % 4 == 0) {
            size_t offset = 0, layers = 0;
            while (offset + 14 <= capacity && head(row, offset, 7) == 2) {
                ++layers;
                offset += 7;
            }
            if (offset + 14 > capacity || !layers || row[0]) { result = 6; break; }
            int64_t debt = (int64_t)layers - (int64_t)shield;
            if (debt < minimum) minimum = debt;
            if (time && (debt - previous_debt < -1 || debt - previous_debt > 2)) {
                result = 7; break;
            }
            previous_debt = debt;
            unsigned prefix = head(row, offset, 14);
            if (time < 4 * blocks) {
                if (caught(prefix)) { result = 8; break; }
            } else if (prefix != cap || debt != claimed_debt || minimum != claimed_minimum
                       || 14 + 7 * debt + time < 1) {
                result = 9; break;
            }
        }
        if (time == 4 * blocks) break;
        unsigned wall = time % 4 >= 2;
        for (size_t index = 0; index <= width; ++index) {
            unsigned left = index ? row[index - 1] : wall;
            unsigned gate = 4 * left + 2 * row[index] + row[index + 1];
            next[index] = (unsigned char)((30 >> gate) & 1);
        }
        *cells += width + 1;
        unsigned center = 0, right = 0;
        for (size_t position = width + 1; position > 0; --position) {
            unsigned left = next[position - 1] ^ (center | right);
            if (left != (position == 1 ? wall : row[position - 2])) { result = 10; break; }
            right = center;
            center = left;
        }
        if (result) break;
        ++*inverses;
        unsigned char *swap = row;
        row = next;
        next = swap;
        ++width;
        if (!row[width - 1]) { result = 11; break; }
    }
    free(row);
    free(next);
    return result;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    FILE *input = fopen(argv[1], "rb");
    if (!input) return 3;
    uint32_t count;
    if (!read_u32(input, &count) || !count || count > MAX_RECORDS) { fclose(input); return 4; }
    uint64_t cells = 0, inverses = 0;
    for (uint32_t index = 0; index < count; ++index) {
        int result = check_record(input, &cells, &inverses);
        if (result) {
            fprintf(stderr, "witness %u rejected: %d\n", index, result);
            fclose(input);
            return 5;
        }
    }
    int end = fgetc(input);
    int read_ok = !ferror(input) && end == EOF;
    int close_ok = fclose(input) == 0;
    if (!read_ok || !close_ok) return 6;
    printf("{\"status\":\"passed\",\"finite_histories\":%u,\"numbered_rule_cells\":%llu,"
           "\"zero_suffix_inverse_steps\":%llu}\n", count,
           (unsigned long long)cells, (unsigned long long)inverses);
    return 0;
}
