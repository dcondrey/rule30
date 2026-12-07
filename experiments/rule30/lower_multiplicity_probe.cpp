// Targeted max-high witnesses in the COMPLETE original chronological BDD.
// The existing counter supplies every guard; weights refer to original bits.
#define main guarded_counter_main
#include "guarded_history_bdd.cpp"
#undef main

struct Optimum { int score = -10000; Count assignment = 0; };

static Optimum most_erased(const BDD& b, Id root, int r) {
    // Variables are b_last,a_last,...,b_1,a_1,b_0. The original a_0=1
    // is fixed. The terminal high a_last does not erase any original low.
    auto weight = [](Id var) { return var >= 3 && (var & 1); };
    auto free_block = [&](Id first, Id last) {
        Optimum value{0, 0};
        for (Id j = first; j < last; ++j) if (weight(j)) {
            ++value.score;
            value.assignment |= Count(1) << (b.variables-1-j);
        }
        return value;
    };
    std::unordered_map<Id, Optimum> memo;
    auto visit = [&](auto&& self, Id f) -> Optimum {
        if (f < 2) return f ? Optimum{0, 0} : Optimum{};
        auto found = memo.find(f);
        if (found != memo.end()) return found->second;
        Node node = b.nodes[f];
        Optimum best;
        for (int value = 0; value < 2; ++value) {
            Id child = value ? node.high : node.low;
            if (!child) continue;
            Optimum suffix = self(self, child);
            Optimum skipped = free_block(node.var+1, b.nodes[child].var);
            suffix.score += skipped.score + (value && weight(node.var));
            suffix.assignment |= skipped.assignment;
            if (value) suffix.assignment |= Count(1) << (b.variables-1-node.var);
            if (suffix.score > best.score) best = suffix;
        }
        memo.emplace(f, best);
        return best;
    };
    if (!root) return {};
    Optimum best = visit(visit, root), prefix = free_block(0, b.nodes[root].var);
    best.score += prefix.score + (r > 1);
    best.assignment |= prefix.assignment;
    return best;
}

int main(int argc, char** argv) {
    try {
        if (argc != 4) throw std::runtime_error("usage: lower_probe r cut tape");
        int r = std::stoi(argv[1]), cut = std::stoi(argv[2]);
        std::string requested = argv[3];
        if (r < 1 || r > 35 || cut < 1 || cut > r || requested.empty() ||
            requested.size() > 60 || requested.find_first_not_of("01") != std::string::npos)
            throw std::runtime_error("invalid_arguments");
        auto budget = std::make_shared<Budget>(12);
        BDD b(2*r-1, budget);
        auto variable = [&](Id i) { return b.make(b.variables-1-i, 0, 1); };
        Word word = {{1, variable(0)}};
        for (int i = 1; i < r; ++i) word.emplace_back(variable(2*i-1), variable(2*i));
        Id care = 1;
        std::string tape;
        for (char s : requested) {
            Count count = advance(b, word, care, s-'0', cut);
            tape += s;
            Optimum best = most_erased(b, care, r);
            std::string original;
            if (care) {
                original += char('2' + (best.assignment & 1));
                for (int i = 1; i < r; ++i)
                    original += char('0' + 2*((best.assignment >> (2*i-1)) & 1)
                                             + ((best.assignment >> (2*i)) & 1));
                int actual = 0;
                for (int i = 0; i < r-1; ++i) actual += (original[i]-'0') >> 1;
                if (actual != best.score) throw std::runtime_error("witness_weight_mismatch");
            }
            int d = repeats(tape);
            std::cout << "{\"r\":" << r << ",\"tape\":\"" << tape
                      << "\",\"G\":\"" << decimal(count) << "\",\"D\":" << d
                      << ",\"maximum_erased_original_lows\":" << (care ? best.score : -1)
                      << ",\"witness\":\"" << original << "\",\"erasure_lemma_passes\":"
                      << (!care || best.score >= d ? "true" : "false")
                      << ",\"lower_bound_passes\":"
                      << (!care || count >= (Count(1) << d) ? "true" : "false")
                      << "}" << std::endl;
            if (!care) break;
        }
        std::cout << "{\"complete\":true,\"nodes_peak\":" << budget->peak << "}" << std::endl;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}
