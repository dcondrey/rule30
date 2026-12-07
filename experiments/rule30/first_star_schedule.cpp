// First-star schedule of a two-block family from one streaming pass over the prefix column's (body1) orbit.
// For every layer d <= depth: the period P_d, the ratio P_d/P_(d-1), and the type of the entry set
// {layer-d pair after k*P_(d-1) blocks : k < ratio}: point, z_pair, guard_line or fibre.
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <set>
#include <string>
#include <vector>

using u128 = unsigned __int128;

static u128 column_step(u128 q, unsigned depth, unsigned symbol) {
    unsigned previous = unsigned(q & 1), a = symbol >> 1, b = symbol & 1;
    u128 target = a;
    for (unsigned j = 0; j < depth; ++j) {
        unsigned pair = unsigned((q >> (2*j+1)) & 3);
        unsigned v = (pair & 1) ^ (previous | b);
        unsigned u = (pair >> 1) ^ (v | a);
        target |= u128(2*u+v) << (2*j+1);
        previous = pair >> 1;
        a = u;
        b = v;
    }
    return target;
}

static u128 low_mask(unsigned d) { return (u128(1) << (2*d+1)) - 1; }

static unsigned layer_pair(u128 q, unsigned d) { return unsigned((q >> (2*d-1)) & 3); }

static const char* supply_type(const std::set<unsigned>& pairs) {
    if (pairs.size() == 1) return "point";
    if (pairs.size() == 4) return "fibre";
    if (pairs.size() != 2) { std::cerr << "orbit of size " << pairs.size() << "\n"; std::exit(2); }
    unsigned x = *pairs.begin(), y = *pairs.rbegin();
    return (x ^ y) == 2 ? "z_pair" : "guard_line";
}

int main(int argc, char** argv) {
    if (argc < 4) { std::cerr << "usage: first_star_schedule DEPTH PREFIX BODY1\n"; return 1; }
    unsigned depth = unsigned(std::atoi(argv[1]));
    std::string prefix = argv[2], body = argv[3];
    if (depth < 1 || depth > 63) { std::cerr << "depth must be 1..63\n"; return 1; }
    unsigned beta = unsigned(prefix.front()-'0') & 1;
    u128 start = 1;
    for (unsigned j = 0; j < depth; ++j) start |= u128(2+beta) << (2*j+1);
    for (size_t i = 1; i < prefix.size(); ++i) start = column_step(start, depth, unsigned(prefix[i]-'0'));

    std::vector<uint64_t> period(depth+1, 0);
    period[0] = 1;
    std::vector<std::set<unsigned>> pairs(depth+2);
    unsigned next = 1;
    pairs[1].insert(layer_pair(start, 1));
    u128 q = start;
    uint64_t s = 0;
    while (next <= depth) {
        for (char c : body) q = column_step(q, depth, unsigned(c-'0'));
        ++s;
        if (s == 0) { std::cerr << "step counter overflow\n"; return 3; }
        while (next <= depth && s % period[next-1] == 0) {
            pairs[next].insert(layer_pair(q, next));
            if ((q & low_mask(next)) != (start & low_mask(next))) break;
            period[next] = s;
            std::cout << next << " " << s << " " << s/period[next-1] << " " << supply_type(pairs[next]) << std::endl;
            if (pairs[next].size() != s/period[next-1]) { std::cerr << "ratio != orbit size at " << next << "\n"; return 4; }
            ++next;
            if (next <= depth) pairs[next].insert(layer_pair(start, next));
        }
    }
    return 0;
}
