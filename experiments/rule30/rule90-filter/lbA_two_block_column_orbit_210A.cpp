// Exact joint closure for prefix body1^a seam body2^b suffix, a,b>=0.
// All 2*n+1 column bits are retained. Caps always produce incomplete output.
// Binary sidecars are explicit little-endian uint64 records, sorted by state.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

using Clock = std::chrono::steady_clock;

struct Config {
    unsigned depth = 4;
    std::string prefix = "213", body1 = "13", seam = "1213", body2 = "13", suffix = "03";
    std::string initial_tape = "00", output_prefix = "two-block-column-orbit";
    uint64_t max_states = 2000000;
    double seconds = 60;
};

uint64_t column_step(uint64_t q, unsigned depth, unsigned symbol) {
    unsigned previous = q & 1, a = symbol >> 1, b = symbol & 1;
    uint64_t target = a;
    for (unsigned j = 0; j < depth; ++j) {
        unsigned pair = unsigned((q >> (2*j+1)) & 3);
        unsigned v = (pair & 1) ^ ((previous ^ 1) & b);
        unsigned u = (pair >> 1) ^ ((v ^ 1) & a);
        target |= uint64_t(2*u+v) << (2*j+1);
        previous = pair >> 1;
        a = u;
        b = v;
    }
    return target;
}

uint64_t read_word(uint64_t q, unsigned depth, const std::string& word) {
    for (char symbol : word) q = column_step(q, depth, unsigned(symbol-'0'));
    return q;
}

uint64_t prefix_column(const Config& config) {
    unsigned beta = unsigned(config.prefix.front()-'0') & 1;
    uint64_t q = 1;
    for (unsigned j = 0; j < config.depth; ++j)
        q |= uint64_t(2+beta) << (2*j+1);
    for (size_t i = 1; i < config.prefix.size(); ++i)
        q = column_step(q, config.depth, unsigned(config.prefix[i]-'0'));
    return q;
}

struct Record { uint64_t state, a, b; };
struct GuardResult { uint64_t tape_code = 0; unsigned successes = 0; };

GuardResult decode_guards(uint64_t column, unsigned depth) {
    std::array<unsigned, 32> births{}, emitted{};
    unsigned birth_length = 0, previous_bulk_high = column & 1;
    GuardResult result;
    for (unsigned j = 0; j < depth; ++j) {
        unsigned pair = unsigned((column >> (2*j+1)) & 3);
        unsigned u = pair >> 1, v = pair & 1, previous = previous_bulk_high;
        for (unsigned k = 0; k < birth_length; ++k) {
            unsigned a = births[k] >> 1, b = births[k] & 1;
            v ^= (previous ^ 1) & b;
            u ^= (v ^ 1) & a;
            emitted[k] = 2*u+v;
            previous = a;
        }
        if (u != v) break;
        result.tape_code |= uint64_t(v) << j;
        ++result.successes;
        for (unsigned k = 0; k < birth_length; ++k) births[k] = emitted[k];
        births[birth_length++] = 3-v;
        previous_bulk_high = pair >> 1;
    }
    return result;
}

std::string tape_text(uint64_t code, unsigned length) {
    std::string result;
    for (unsigned j = 0; j < length; ++j) result += char('0'+((code >> j) & 1));
    return result;
}

unsigned repeats(const std::string& text) {
    unsigned result = 0;
    for (size_t i = 1; i < text.size(); ++i) result += text[i] == text[i-1];
    return result;
}

std::string quote(const std::string& value) {
    std::ostringstream out;
    out << '"';
    for (char raw : value) {
        unsigned char c = static_cast<unsigned char>(raw);
        if (c == '"' || c == '\\') out << '\\' << c;
        else if (c == '\n') out << "\\n";
        else if (c == '\r') out << "\\r";
        else if (c == '\t') out << "\\t";
        else if (c < 32) out << "\\u" << std::hex << std::setw(4) << std::setfill('0') << unsigned(c) << std::dec;
        else out << c;
    }
    out << '"';
    return out.str();
}

struct TapeRecord {
    uint64_t code, successes, count, state, a, b, final_state, total_repeats;
};
struct Survivor { uint64_t state, a, b, final_state, tape_code; };
struct Witness {
    Record origin{};
    uint64_t final_state = 0;
    GuardResult guard{};
    unsigned total_repeats = 0;
    bool present = false;
};

std::string witness_json(const Witness& witness, const Config& config) {
    if (!witness.present) return "null";
    std::string further = tape_text(witness.guard.tape_code, witness.guard.successes);
    std::ostringstream out;
    out << "{\"state\":" << quote(std::to_string(witness.origin.state))
        << ",\"a\":" << witness.origin.a << ",\"b\":" << witness.origin.b
        << ",\"final_state\":" << quote(std::to_string(witness.final_state))
        << ",\"further_tape\":" << quote(further)
        << ",\"total_tape\":" << quote(config.initial_tape+further)
        << ",\"further_successes\":" << witness.guard.successes
        << ",\"total_successes\":" << config.initial_tape.size()+witness.guard.successes
        << ",\"total_repeats\":" << witness.total_repeats
        << ",\"survives_depth\":" << (witness.guard.successes == config.depth ? "true" : "false") << "}";
    return out.str();
}

void write_u64(std::ostream& out, uint64_t value) {
    char bytes[8];
    for (unsigned i = 0; i < 8; ++i) bytes[i] = char((value >> (8*i)) & 255);
    out.write(bytes, 8);
}

template<class T, class Emit>
void write_sorted(const std::filesystem::path& path, const std::vector<T>& records, Emit emit) {
    std::vector<size_t> order(records.size());
    for (size_t i = 0; i < order.size(); ++i) order[i] = i;
    std::sort(order.begin(), order.end(), [&](size_t a, size_t b) {
        const auto& x = records[a]; const auto& y = records[b];
        if (x.state != y.state) return x.state < y.state;
        if (x.a != y.a) return x.a < y.a;
        return x.b < y.b;
    });
    std::ofstream out(path, std::ios::binary);
    if (!out) throw std::runtime_error("Cannot create "+path.string());
    for (size_t index : order) emit(out, records[index]);
    out.close();
    if (!out) throw std::runtime_error("Failed writing "+path.string());
}

Config parse(int argc, char** argv) {
    Config config;
    for (int i = 1; i < argc; ++i) {
        std::string option = argv[i];
        if (option == "--help") {
            std::cout << "--depth N --prefix WORD --body1 WORD --seam WORD --body2 WORD --suffix WORD "
                         "--initial-tape BITS --max-states N --seconds S --output-prefix PATH\n";
            std::exit(0);
        }
        if (i+1 == argc) throw std::runtime_error("Missing value for "+option);
        std::string value = argv[++i];
        if (option == "--depth") config.depth = unsigned(std::stoul(value));
        else if (option == "--prefix") config.prefix = value;
        else if (option == "--body1") config.body1 = value;
        else if (option == "--seam") config.seam = value;
        else if (option == "--body2") config.body2 = value;
        else if (option == "--suffix") config.suffix = value;
        else if (option == "--initial-tape") config.initial_tape = value;
        else if (option == "--max-states") config.max_states = std::stoull(value);
        else if (option == "--seconds") config.seconds = std::stod(value);
        else if (option == "--output-prefix") config.output_prefix = value;
        else throw std::runtime_error("Unknown option "+option);
    }
    if (config.depth < 1 || config.depth > 31 || config.max_states < 1 || !(config.seconds > 0))
        throw std::runtime_error("Depth must be 1..31; state/time caps must be positive");
    if (config.prefix.empty() || (config.prefix[0] != '2' && config.prefix[0] != '3') ||
        config.body1.empty() || config.body2.empty())
        throw std::runtime_error("Legal nonempty prefix and nonempty repeated blocks required");
    for (char c : config.prefix+config.body1+config.seam+config.body2+config.suffix)
        if (c < '0' || c > '3') throw std::runtime_error("Words must use symbols 0,1,2,3");
    for (char c : config.initial_tape)
        if (c != '0' && c != '1') throw std::runtime_error("Initial tape must be binary");
    return config;
}

int main(int argc, char** argv) {
    try {
        Config config = parse(argc, argv);
        const auto start = Clock::now();
        auto elapsed = [&] { return std::chrono::duration<double>(Clock::now()-start).count(); };
        auto expired = [&] { return elapsed() >= config.seconds; };
        std::vector<Record> first, seeds, joint;
        std::unordered_map<uint64_t, uint64_t> first_index, joint_index;
        first_index.reserve(size_t(std::min<uint64_t>(config.max_states, 65536)));
        joint_index.reserve(size_t(std::min<uint64_t>(config.max_states, 65536)));
        bool first_closed = false, all_seeds = false, joint_closed = false, evaluated = false;
        uint64_t preperiod = 0, period = 0, successors_checked = 0, states_checked = 0;
        uint64_t q = prefix_column(config), repeat_state = q;
        const uint64_t initial_column = q;
        std::string reason = "exact_joint_closure";
        for (;;) {
            auto found = first_index.find(q);
            if (found != first_index.end()) {
                first_closed = true; preperiod = found->second;
                period = first.size()-preperiod; repeat_state = q;
                break;
            }
            if (first.size() >= config.max_states) { reason = "first_orbit_state_cap"; break; }
            if (!(first.size() & 1023) && expired()) { reason = "first_orbit_time_cap"; break; }
            first_index.emplace(q, first.size());
            first.push_back({q, first.size(), 0});
            q = read_word(q, config.depth, config.body1);
            repeat_state = q;
        }
        if (first_closed) {
            all_seeds = true;
            for (const auto& row : first) {
                if (!(seeds.size() & 1023) && expired()) {
                    all_seeds = false; reason = "joint_seed_time_cap"; break;
                }
                uint64_t seed = read_word(row.state, config.depth, config.seam);
                seeds.push_back({seed, row.a, 0}); // Keep every seam image, including duplicates.
                if (joint_index.find(seed) == joint_index.end()) {
                    if (joint.size() >= config.max_states) {
                        all_seeds = false; reason = "joint_seed_state_cap"; break;
                    }
                    joint_index.emplace(seed, joint.size());
                    joint.push_back({seed, row.a, 0});
                }
            }
        }
        if (all_seeds) {
            joint_closed = true;
            for (size_t cursor = 0; cursor < joint.size(); ++cursor) {
                if (!(cursor & 1023) && expired()) {
                    joint_closed = false; reason = "joint_time_cap"; break;
                }
                Record row = joint[cursor];
                uint64_t next = read_word(row.state, config.depth, config.body2);
                ++successors_checked;
                if (joint_index.find(next) == joint_index.end()) {
                    if (joint.size() >= config.max_states) {
                        joint_closed = false; reason = "joint_state_cap"; break;
                    }
                    joint_index.emplace(next, joint.size());
                    joint.push_back({next, row.a, row.b+1});
                }
            }
        }
        std::vector<Survivor> survivors;
        std::vector<TapeRecord> tapes;
        std::unordered_map<uint64_t, size_t> tape_index;
        Witness max_success, max_repeat;
        unsigned max_further_successes = 0, max_total_repeats = repeats(config.initial_tape);
        if (joint_closed) {
            evaluated = true;
            for (const auto& row : joint) {
                if (!(states_checked & 1023) && expired()) {
                    evaluated = false; reason = "guard_evaluation_time_cap"; break;
                }
                uint64_t final_state = read_word(row.state, config.depth, config.suffix);
                GuardResult guard = decode_guards(final_state, config.depth);
                unsigned total_repeats = repeats(config.initial_tape+tape_text(guard.tape_code, guard.successes));
                Witness witness{row, final_state, guard, total_repeats, true};
                if (!max_success.present || guard.successes > max_further_successes) max_success = witness;
                if (!max_repeat.present || total_repeats > max_total_repeats) max_repeat = witness;
                max_further_successes = std::max(max_further_successes, guard.successes);
                max_total_repeats = std::max(max_total_repeats, total_repeats);
                if (guard.successes == config.depth)
                    survivors.push_back({row.state, row.a, row.b, final_state, guard.tape_code});
                uint64_t tape_key = (uint64_t(1) << guard.successes) | guard.tape_code;
                auto found = tape_index.find(tape_key);
                if (found == tape_index.end()) {
                    tape_index.emplace(tape_key, tapes.size());
                    tapes.push_back({guard.tape_code, guard.successes, 1, row.state, row.a, row.b,
                                     final_state, total_repeats});
                } else ++tapes[found->second].count;
                ++states_checked;
            }
        }
        bool complete = first_closed && all_seeds && joint_closed && evaluated;
        bool mortality = complete && survivors.empty();
        const auto computational_seconds = elapsed();
        std::filesystem::path output(config.output_prefix);
        if (output.has_parent_path()) std::filesystem::create_directories(output.parent_path());
        auto path = [&](const std::string& role) { return std::filesystem::path(config.output_prefix+"."+role+".bin"); };
        auto write_record = [](std::ostream& out, const Record& row) {
            write_u64(out, row.state); write_u64(out, row.a); write_u64(out, row.b);
        };
        write_sorted(path("first"), first, write_record);
        write_sorted(path("seeds"), seeds, write_record);
        write_sorted(path("joint"), joint, write_record);
        write_sorted(path("survivors"), survivors, [](std::ostream& out, const Survivor& row) {
            write_u64(out, row.state); write_u64(out, row.a); write_u64(out, row.b);
            write_u64(out, row.final_state); write_u64(out, row.tape_code);
        });
        std::sort(tapes.begin(), tapes.end(), [](const TapeRecord& a, const TapeRecord& b) {
            return a.successes < b.successes || (a.successes == b.successes && a.code < b.code);
        });
        std::ofstream tape_out(path("tapes"), std::ios::binary);
        if (!tape_out) throw std::runtime_error("Cannot create tape sidecar");
        for (const auto& row : tapes) {
            write_u64(tape_out, row.code); write_u64(tape_out, row.successes); write_u64(tape_out, row.count);
            write_u64(tape_out, row.state); write_u64(tape_out, row.a); write_u64(tape_out, row.b);
            write_u64(tape_out, row.final_state); write_u64(tape_out, row.total_repeats);
        }
        tape_out.close();
        if (!tape_out) throw std::runtime_error("Failed writing tape sidecar");
        auto boolean = [](bool value) { return value ? "true" : "false"; };
        std::ostringstream out;
        out << std::setprecision(12)
            << "{\"schema\":\"rule30.two-block-column-orbit.v1\",\"config\":{\"depth\":" << config.depth
            << ",\"prefix\":" << quote(config.prefix) << ",\"body1\":" << quote(config.body1)
            << ",\"seam\":" << quote(config.seam) << ",\"body2\":" << quote(config.body2)
            << ",\"suffix\":" << quote(config.suffix) << ",\"initial_tape\":" << quote(config.initial_tape)
            << ",\"max_states\":" << config.max_states << ",\"seconds\":" << config.seconds
            << ",\"state_cap_applies_to\":\"each visited set\"},\"depth\":" << config.depth
            << ",\"prefix\":" << quote(config.prefix) << ",\"body1\":" << quote(config.body1)
            << ",\"seam\":" << quote(config.seam) << ",\"body2\":" << quote(config.body2)
            << ",\"suffix\":" << quote(config.suffix) << ",\"initial_scalar_tape\":" << quote(config.initial_tape)
            << ",\"state_encoding\":\"A0 in bit0; pair(A_j,B_j)=2*A_j+B_j in bits2*j-1,2*j for j=1..depth\""
            << ",\"tape_encoding\":\"bit0 is the first FURTHER scalar; initial tape supplied separately\""
            << ",\"first_orbit\":{\"closed\":" << boolean(first_closed) << ",\"states\":" << first.size()
            << ",\"preperiod\":" << preperiod << ",\"period\":" << period
            << ",\"initial_state\":" << quote(std::to_string(initial_column))
            << ",\"repeat_state\":" << quote(std::to_string(repeat_state)) << "}"
            << ",\"joint\":{\"all_seeds_included\":" << boolean(all_seeds)
            << ",\"closed\":" << boolean(joint_closed) << ",\"states\":" << joint.size()
            << ",\"seeds\":" << seeds.size() << ",\"successors_checked\":" << successors_checked << "}"
            << ",\"evaluation\":{\"complete\":" << boolean(evaluated) << ",\"states_checked\":" << states_checked
            << ",\"survivors\":" << survivors.size() << ",\"distinct_tapes\":" << tapes.size()
            << ",\"max_further_successes\":" << max_further_successes
            << ",\"max_total_repeats\":" << max_total_repeats
            << ",\"max_success_witness\":" << witness_json(max_success, config)
            << ",\"max_repeat_witness\":" << witness_json(max_repeat, config) << "}"
            << ",\"first_count\":" << first.size() << ",\"first_preperiod\":" << preperiod
            << ",\"first_period\":" << period << ",\"seed_count\":" << seeds.size()
            << ",\"joint_count\":" << joint.size() << ",\"survivor_count\":" << survivors.size()
            << ",\"max_original_successful_updates\":";
        if (mortality) out << config.initial_tape.size()+max_further_successes; else out << "null";
        out << ",\"max_original_repeats\":";
        if (mortality) out << max_total_repeats; else out << "null";
        out << ",\"max_tape_witness\":" << witness_json(max_success, config)
            << ",\"complete\":" << boolean(complete)
            << ",\"uniform_family_mortality_proved\":" << boolean(mortality)
            << ",\"status\":" << quote(complete ? (mortality ? "closed_no_survivors" : "closed_with_survivors") : "incomplete")
            << ",\"stop_reason\":" << quote(reason) << ",\"files\":{";
        auto file = [&](const std::string& role, uint64_t count, const std::string& columns, bool comma) {
            if (comma) out << ',';
            out << quote(role) << ":{\"path\":" << quote(path(role).filename().string())
                << ",\"format\":\"uint64_le\",\"records\":" << count << ",\"columns\":" << columns << "}";
        };
        file("first", first.size(), "[\"state\",\"a\",\"b\"]", false);
        file("seeds", seeds.size(), "[\"state\",\"a\",\"b\"]", true);
        file("joint", joint.size(), "[\"state\",\"a\",\"b\"]", true);
        file("survivors", survivors.size(), "[\"state\",\"a\",\"b\",\"final_state\",\"tape_code\"]", true);
        file("tapes", tapes.size(), "[\"tape_code\",\"successful_steps\",\"state_count\",\"state\",\"a\",\"b\",\"final_state\",\"total_repeats\"]", true);
        out << "},\"computational_seconds\":" << computational_seconds << ",\"seconds\":" << elapsed()
            << ",\"scope\":\"Exact joint family closure only. Initial tape is supplied from the capacity-language classification; the scanner checks every further guard. A cap is incomplete, and survivor counts count joint states, not parameter pairs or original ancestors.\"}\n";
        std::ofstream manifest(config.output_prefix+".json");
        if (!manifest) throw std::runtime_error("Cannot create manifest");
        manifest << out.str(); manifest.close();
        if (!manifest) throw std::runtime_error("Failed writing manifest");
        std::cout << out.str();
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "two_block_column_orbit: " << error.what() << '\n';
        return 2;
    }
}
