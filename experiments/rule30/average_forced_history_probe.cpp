// Exact cumulative coding statistics on the maintained original-variable BDD.
#define main guarded_counter_main
#define emit original_counter_emit
#define walk original_counter_walk
#include "guarded_history_bdd.cpp"
#undef walk
#undef emit
#undef main

struct Coding {
    Count count = 0, sum = 0, kraft = 0;
    int minimum = 1000;
};

static Coding coding(const BDD& b, Id root) {
    std::unordered_map<Id, Coding> memo;
    auto visit = [&](auto&& self, Id f) -> Coding {
        if (f < 2) return f ? Coding{1, 0, 1, 0} : Coding{};
        auto found = memo.find(f);
        if (found != memo.end()) return found->second;
        auto node = b.nodes[f];
        Coding low = self(self, node.low), high = self(self, node.high);
        int sl = b.nodes[node.low].var - node.var - 1;
        int sh = b.nodes[node.high].var - node.var - 1;
        bool forced = !node.low || !node.high;
        Coding out;
        out.count = (low.count << sl) + (high.count << sh);
        out.sum = (low.sum << sl) + (high.sum << sh) + (forced ? out.count : 0);
        out.kraft = ((low.kraft << sl) + (high.kraft << sh)) << int(forced);
        out.minimum = std::min(low.minimum, high.minimum) + int(forced);
        if (out.kraft != (Count(1) << (b.variables - node.var)))
            throw std::runtime_error("kraft_identity_failed");
        memo.emplace(f, out);
        return out;
    };
    Coding result = visit(visit, root);
    int skipped = b.nodes[root].var;
    result.count <<= skipped;
    result.sum <<= skipped;
    result.kraft <<= skipped;
    return result;
}

static void record(const char* kind, const BDD& b, Id care, const std::string& tape) {
    Coding c = coding(b, care);
    if (c.count != b.count(care)) throw std::runtime_error("count_mismatch");
    int d = repeats(tape);
    std::cout << "{\"kind\":\"" << kind << "\",\"tape\":\"" << tape
              << "\",\"count\":\"" << decimal(c.count)
              << "\",\"forced_sum\":\"" << decimal(c.sum)
              << "\",\"forced_minimum\":" << c.minimum
              << ",\"D\":" << d << ",\"half_rate_passes\":"
              << (2*c.sum >= d*c.count ? "true" : "false") << "}" << std::endl;
}

static void traverse(BDD& b, Word& word, Id care, const std::string& tape, int cut) {
    b.budget->check();
    if (++b.budget->visits > 5000) throw std::runtime_error("branch_cap");
    record("node", b, care, tape);
    if (tape.size() >= 60) throw std::runtime_error("depth_cap");
    for (Id scalar = 0; scalar < 2; ++scalar) {
        BDD child(b);
        Word next = word;
        Id next_care = care;
        if (advance(child, next, next_care, scalar, cut))
            traverse(child, next, next_care, tape + char('0'+scalar), cut);
    }
}

int main(int argc, char** argv) {
    try {
        if (argc != 5) throw std::runtime_error("usage: probe {count|tree} r cut tape");
        std::string mode = argv[1], requested = argv[4];
        int r = std::stoi(argv[2]), cut = std::stoi(argv[3]);
        // This probe's 128-bit totals have at most 69 original variables.
        if ((mode != "count" && mode != "tree") || r < 1 || r > 35 || cut < 1 || cut > r ||
            requested.empty() || requested.size() > 60 ||
            requested.find_first_not_of("01") != std::string::npos)
            throw std::runtime_error("invalid_arguments");
        auto budget = std::make_shared<Budget>(12);
        BDD b(2*r-1, budget);
        auto variable = [&](Id i) { return b.make(b.variables-1-i, 0, 1); };
        Word word = {{1, variable(0)}};
        for (int i = 1; i < r; ++i) word.emplace_back(variable(2*i-1), variable(2*i));
        Id care = 1;
        std::string tape;
        for (char s : requested) {
            Count size = advance(b, word, care, s-'0', cut);
            tape += s;
            record("prefix", b, care, tape);
            if (!size) break;
        }
        if (mode == "tree" && care) traverse(b, word, care, tape, cut);
        std::cout << "{\"kind\":\"summary\",\"complete\":true,\"visits\":"
                  << budget->visits << "}" << std::endl;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;  // An interrupted calculation is not a completed certificate.
    }
}
