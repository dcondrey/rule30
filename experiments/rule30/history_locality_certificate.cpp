// Export exact original-variable history predicates for the locality certificate.
// The maintained guarded counter supplies the already proved seam invariant.
#define main guarded_history_counter_main
#include "guarded_history_bdd.cpp"
#undef main

static void export_predicate(const BDD& source, Id care, const std::string& tape) {
    BDD b(source);
    std::vector<Id> roots = {care};
    b.collect(roots);
    std::cout << "{\"tape\":\"" << tape << "\",\"variables\":" << b.variables
              << ",\"count\":\"" << decimal(b.count(roots[0]))
              << "\",\"root\":" << roots[0] << ",\"nodes\":[";
    for (size_t i = 0; i < b.nodes.size(); ++i) {
        if (i) std::cout << ',';
        auto n = b.nodes[i];
        std::cout << '[' << n.var << ',' << n.low << ',' << n.high << ']';
    }
    std::cout << "]}" << std::endl;
}

int main() {
    try {
        auto budget = std::make_shared<Budget>(10);
        BDD b(47, budget);
        auto variable = [&](Id i) { return b.make(46 - i, 0, 1); };
        Word word = {{1, variable(0)}};
        for (int i = 1; i < 24; ++i)
            word.emplace_back(variable(2*i - 1), variable(2*i));
        Id care = 1;
        std::string tape;
        for (char s : std::string("00011100001111111100")) {
            if (!advance(b, word, care, s - '0', 8))
                throw std::runtime_error("unexpected_empty_history");
            tape += s;
            if (tape.size() == 9 || tape.size() == 20)
                export_predicate(b, care, tape);
        }
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
