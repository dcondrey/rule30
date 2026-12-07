// Exact original-variable counting of chronological, guarded Z histories.
// See RESULTS-guarded-history-bdd.md for the invariant and seam proof.
// No third-party BDD library, seed data, or floating-point count arithmetic.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

using Id = uint32_t;
using Key = uint64_t;
using Count = __uint128_t;
using Word = std::vector<std::pair<Id, Id>>;

struct Budget {
    static constexpr size_t node_limit = 2000000;
    static constexpr size_t live_limit = 4000000;
    static constexpr size_t cache_limit = 3000000;
    size_t live = 0, peak = 0, cache_entries = 0;
    unsigned visits = 0, cache_evictions = 0;
    double seconds;
    std::chrono::steady_clock::time_point start = std::chrono::steady_clock::now();

    explicit Budget(double seconds_) : seconds(seconds_) {}
    void check() const {
        if (std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count() > seconds)
            throw std::runtime_error("time_cap");
    }
    void add_nodes(size_t n) {
        if (live + n > live_limit) throw std::runtime_error("live_node_cap");
        live += n;
        peak = std::max(peak, live);
    }
};

struct Node { Id var, low, high; };

struct BDD {
    Id variables;
    std::vector<Node> nodes;
    std::unordered_map<Key, Id> unique, cache;
    std::shared_ptr<Budget> budget;

    BDD(Id n, std::shared_ptr<Budget> bounds)
        : variables(n), nodes({{n, 0, 0}, {n, 1, 1}}), budget(std::move(bounds)) {
        budget->add_nodes(2);
    }
    // Branches keep their original Boolean functions. Apply caches need not be copied.
    BDD(const BDD& other)
        : variables(other.variables), budget(other.budget) {
        budget->add_nodes(other.nodes.size());
        try {
            nodes = other.nodes;
            unique = other.unique;
        } catch (...) {
            budget->live -= other.nodes.size();
            throw;
        }
    }
    BDD& operator=(const BDD&) = delete;
    ~BDD() {
        budget->live -= nodes.size();
        budget->cache_entries -= cache.size();
    }

    Id make(Id var, Id low, Id high) {
        if (low == high) return low;
        // Node caps keep identifiers below 2^24; var < 128.
        Key key = (Key(var) << 48) | (Key(low) << 24) | high;
        auto it = unique.find(key);
        if (it != unique.end()) return it->second;
        if (nodes.size() >= Budget::node_limit) throw std::runtime_error("node_cap");
        if ((nodes.size() & 16383) == 0) budget->check();
        budget->add_nodes(1);
        Id id = static_cast<Id>(nodes.size());
        nodes.push_back({var, low, high});
        unique.emplace(key, id);
        return id;
    }

    // 0 = OR, 1 = AND, 2 = XOR; all three are commutative.
    Id apply(Id operation, Id a, Id b) {
        if (a > b) std::swap(a, b);
        if (operation == 0) {
            if (!a) return b;
            if (a == 1) return 1;
            if (a == b) return a;
        } else if (operation == 1) {
            if (!a) return 0;
            if (a == 1 || a == b) return b;
        } else {
            if (!a) return b;
            if (a == b) return 0;
        }
        if (a < 2 && b < 2)
            return operation == 0 ? (a | b) : operation == 1 ? (a & b) : (a ^ b);
        Key key = (Key(operation) << 48) | (Key(a) << 24) | b;
        auto it = cache.find(key);
        if (it != cache.end()) return it->second;
        Node aa = nodes[a], bb = nodes[b];
        Id var = std::min(aa.var, bb.var);
        Id low = apply(operation, aa.var == var ? aa.low : a, bb.var == var ? bb.low : b);
        Id high = apply(operation, aa.var == var ? aa.high : a, bb.var == var ? bb.high : b);
        Id out = make(var, low, high);
        if (budget->cache_entries >= Budget::cache_limit) {
            // This table only memoizes Boolean operations; eviction is exact.
            budget->cache_entries -= cache.size();
            cache.clear();
            ++budget->cache_evictions;
            if (budget->cache_entries >= Budget::cache_limit) throw std::runtime_error("cache_cap");
        }
        if (cache.emplace(key, out).second) ++budget->cache_entries;
        return out;
    }

    Count count_below(Id f, std::unordered_map<Id, Count>& memo) const {
        if (f < 2) return f;
        auto it = memo.find(f);
        if (it != memo.end()) return it->second;
        Node a = nodes[f];
        Count total = (count_below(a.low, memo) << (nodes[a.low].var - a.var - 1))
                    + (count_below(a.high, memo) << (nodes[a.high].var - a.var - 1));
        memo.emplace(f, total);
        return total;
    }
    Count count(Id f) const {
        std::unordered_map<Id, Count> memo;
        return count_below(f, memo) << nodes[f].var;
    }

    void collect(std::vector<Id>& roots) {
        budget->add_nodes(2);
        auto old = std::move(nodes);
        nodes = {{variables, 0, 0}, {variables, 1, 1}};
        unique.clear();
        budget->cache_entries -= cache.size();
        cache.clear();
        std::vector<Id> remap(old.size(), 0);
        remap[1] = 1;
        auto copy = [&](auto&& self, Id f) -> Id {
            if (f < 2) return f;
            if (remap[f]) return remap[f];
            Node a = old[f];
            Id low = self(self, a.low), high = self(self, a.high);
            return remap[f] = make(a.var, low, high);
        };
        try {
            for (Id& f : roots) f = copy(copy, f);
        } catch (...) {
            budget->live -= old.size();
            throw;
        }
        budget->live -= old.size();
    }

    bool evaluate(Id f, uint64_t assignment) const {
        while (f >= 2) {
            Node a = nodes[f];
            f = ((assignment >> (variables - 1 - a.var)) & 1) ? a.high : a.low;
        }
        return f;
    }
};

std::string decimal(Count x) {
    if (!x) return "0";
    std::string out;
    while (x) { out += char('0' + x % 10); x /= 10; }
    std::reverse(out.begin(), out.end());
    return out;
}

int repeats(const std::string& tape) {
    int d = 0;
    for (size_t i = 1; i < tape.size(); ++i) d += tape[i] == tape[i - 1];
    return d;
}

Count advance(BDD& b, Word& word, Id& care, Id scalar, int cut) {
    b.budget->check();
    // Actual left scan, including the true origin. cut is a prefix LENGTH.
    Id pu = 0, pv = 0, previous = 0;
    Word prefix;
    for (int i = 0; i < cut; ++i) {
        pv = b.apply(2, pv, b.apply(0, previous, word[i].second));
        pu = b.apply(2, pu, b.apply(0, pv, word[i].first));
        prefix.emplace_back(pu, pv);
        previous = word[i].first;
    }
    // Unique right transport of the required guarded terminal pair (s,s).
    Id u = scalar, v = scalar;
    Word out(word.size());
    out.back() = {u, v};
    for (int i = static_cast<int>(word.size()) - 1; i >= cut; --i) {
        Id preceding_u = b.apply(2, u, b.apply(0, v, word[i].first));
        Id preceding_v = b.apply(2, v, b.apply(0, word[i - 1].first, word[i].second));
        u = preceding_u;
        v = preceding_v;
        out[i - 1] = {u, v};
    }
    Id equal_u = b.apply(2, 1, b.apply(2, u, pu));
    Id equal_v = b.apply(2, 1, b.apply(2, v, pv));
    care = b.apply(1, care, b.apply(1, equal_u, equal_v));
    Count total = b.count(care);
    if (!care) return 0;
    for (int i = 0; i < cut; ++i) out[i] = prefix[i];
    word = std::move(out);
    word.emplace_back(1, 1 - scalar);  // 3-s
    std::vector<Id> roots = {care};
    for (auto [a, z] : word) { roots.push_back(a); roots.push_back(z); }
    b.collect(roots);
    care = roots[0];
    for (size_t i = 0; i < word.size(); ++i) word[i] = {roots[1 + 2*i], roots[2 + 2*i]};
    return total;
}

void emit(const char* kind, int r, const std::string& tape, Count count,
          const BDD& b, const Word& word, Id care) {
    int d = repeats(tape), bits = 2*r - 1;
    bool passes = !count || (d <= bits && count <= (Count(1) << (bits - d)));
    std::cout << "{\"kind\":\"" << kind << "\",\"tape\":\"" << tape
              << "\",\"count\":\"" << decimal(count) << "\",\"D\":" << d
              << ",\"one_bit_passes\":" << (passes ? "true" : "false");
    // Exact membership/endpoint export only for tiny independent regression controls.
    if (r <= 4 && care) {
        std::cout << ",\"members\":[";
        bool first = true;
        for (uint64_t x = 0; x < (uint64_t(1) << bits); ++x) if (b.evaluate(care, x)) {
            std::string original(1, char('2' + (x & 1))), endpoint;
            for (int i = 1; i < r; ++i)
                original += char('0' + 2*((x >> (2*i-1)) & 1) + ((x >> (2*i)) & 1));
            for (auto [a, z] : word)
                endpoint += char('0' + 2*b.evaluate(a, x) + b.evaluate(z, x));
            if (!first) std::cout << ',';
            first = false;
            std::cout << "[\"" << original << "\",\"" << endpoint << "\"]";
        }
        std::cout << ']';
    }
    std::cout << "}" << std::endl;
}

void walk(BDD& b, Word& word, Id care, const std::string& tape, int r, int cut) {
    b.budget->check();
    if (++b.budget->visits > 5000) throw std::runtime_error("branch_cap");
    emit("node", r, tape, b.count(care), b, word, care);
    if (tape.size() >= 60) throw std::runtime_error("depth_cap");
    for (Id scalar = 0; scalar < 2; ++scalar) {
        BDD child(b);
        Word following = word;
        Id next_care = care;
        if (advance(child, following, next_care, scalar, cut))
            walk(child, following, next_care, tape + char('0' + scalar), r, cut);
    }
}

int main(int argc, char** argv) {
    if (argc < 5 || argc > 6) {
        std::cerr << "Usage: guarded_history_bdd {count|tree} r cut tape [seconds]\n";
        return 1;
    }
    try {
        std::string mode = argv[1], requested = argv[4];
        int r = std::stoi(argv[2]), cut = std::stoi(argv[3]);
        double seconds = argc == 6 ? std::stod(argv[5]) : 35.0;
        if ((mode != "count" && mode != "tree") || r < 1 || r > 63 || cut < 1 || cut > r ||
            requested.size() > 60 || requested.find_first_not_of("01") != std::string::npos ||
            !(seconds > 0 && seconds <= 60)) throw std::runtime_error("invalid_arguments");
        auto budget = std::make_shared<Budget>(seconds);
        BDD b(2*r - 1, budget);
        Word word;
        auto variable = [&](Id index) { return b.make(b.variables - 1 - index, 0, 1); };
        word.emplace_back(1, variable(0));
        for (int i = 1; i < r; ++i) word.emplace_back(variable(2*i-1), variable(2*i));
        Id care = 1;
        std::string completed, status = "complete";
        Count base = b.count(care);
        bool have_base = requested.empty();
        try {
            for (char scalar : requested) {
                Count total = advance(b, word, care, scalar - '0', cut);
                completed += scalar;
                emit("prefix", r, completed, total, b, word, care);
                if (!total) { base = 0; have_base = true; status = "complete_empty"; break; }
                if (completed == requested) { base = total; have_base = true; }
            }
            if (mode == "tree" && care) walk(b, word, care, completed, r, cut);
        } catch (const std::runtime_error& error) { status = error.what(); }
        bool complete = status == "complete" || status == "complete_empty";
        std::cout << "{\"kind\":\"summary\",\"mode\":\"" << mode << "\",\"r\":" << r
                  << ",\"cut\":" << cut << ",\"requested_prefix\":\"" << requested
                  << "\",\"completed_prefix\":\"" << completed << "\",\"base_count\":";
        if (have_base) std::cout << '"' << decimal(base) << '"'; else std::cout << "null";
        std::cout << ",\"status\":\"" << status << "\",\"complete\":" << (complete ? "true" : "false")
                  << ",\"visits\":" << budget->visits << ",\"peak_live_nodes\":" << budget->peak
                  << ",\"cache_evictions\":" << budget->cache_evictions
                  << "}" << std::endl;
        return complete ? 0 : 2;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
