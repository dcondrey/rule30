// Guard-aware exact four-sheet lifts of joint two-block families.
// Return edges retain the ACTUAL word body2^length at every depth.
// A route cache shares ordered skipped paths; hitting any cap is incomplete.
#define main two_block_closed_graph_cli
#include "two_block_column_orbit.cpp"
#undef main
#include <deque>
#include <numeric>

namespace guarded_lift {
constexpr uint64_t NONE = std::numeric_limits<uint64_t>::max();
constexpr unsigned IDENTITY = 228;
struct Stop : std::runtime_error { using std::runtime_error::runtime_error; };
struct Options {
    Config config;
    std::string base;
    unsigned max_depth = 31;
    uint64_t max_block_steps = 50000000;
};
struct Budget {
    Clock::time_point start = Clock::now();
    double seconds;
    uint64_t cap, max_steps, steps = 0;
    double elapsed() const { return std::chrono::duration<double>(Clock::now()-start).count(); }
    void check() const { if (elapsed() >= seconds) throw Stop("wall_cap"); }
    void block() { if (++steps > max_steps) throw Stop("ordered_block_step_cap"); if (!(steps&4095)) check(); }
};
struct Graph { std::vector<Record> vertices; std::vector<uint64_t> next, length; };
struct Entry { uint64_t vertex = NONE, distance = NONE; };
struct Compressed { Graph graph; std::vector<Entry> route; };
struct State {
    unsigned depth;
    std::vector<uint64_t> first;
    Graph graph;
    std::vector<Entry> entries;
};
struct Route {
    uint64_t state, target, distance;
    unsigned perm;
    uint64_t next;
    unsigned local;
};
struct CoverRow { uint64_t state,a,b,next,length,code,successes,repeats; };
struct SeedRow { uint64_t a,old_a,seed,entry,distance; };

unsigned apply(unsigned p, unsigned x) { return (p>>(2*x))&3; }
unsigned compose(unsigned after, unsigned before) {
    unsigned result = 0;
    for (unsigned x=0;x<4;++x) result |= apply(after,apply(before,x))<<(2*x);
    return result;
}
uint64_t mask(unsigned n) { return (uint64_t(1)<<(2*n+1))-1; }

std::pair<uint64_t,unsigned> block_with_fibre(uint64_t q, unsigned n, const std::string& word, Budget& budget) {
    budget.block();
    unsigned perm = IDENTITY;
    for (char symbol : word) {
        unsigned previous=q&1, a=unsigned(symbol-'0')>>1, b=unsigned(symbol-'0')&1;
        uint64_t next=a;
        for (unsigned j=0;j<n;++j) {
            unsigned pair=unsigned((q>>(2*j+1))&3);
            unsigned v=(pair&1)^(previous|b), u=(pair>>1)^(v|a);
            next |= uint64_t(2*u+v)<<(2*j+1);
            previous=pair>>1; a=u; b=v;
        }
        unsigned local=0;
        for (unsigned x=0;x<4;++x) {
            unsigned v=(x&1)^(previous|b), u=(x>>1)^(v|a);
            local |= (2*u+v)<<(2*x);
        }
        perm=compose(local,perm); q=next;
    }
    return {q,perm};
}

class RouteCache {
    const State& state;
    const Config& config;
    Budget& budget;
    std::unordered_map<uint64_t,size_t> index;
public:
    std::vector<Route> rows;
    RouteCache(const State& s,const Config& c,Budget& b):state(s),config(c),budget(b) {
        index.reserve(size_t(std::min<uint64_t>(b.cap,65536)));
        for (const auto& vertex:s.graph.vertices) {
            auto step=block_with_fibre(vertex.state,s.depth,c.body2,b);
            index.emplace(vertex.state,rows.size());
            rows.push_back({vertex.state,vertex.state,0,IDENTITY,step.first,step.second});
        }
    }
    Route get(uint64_t source) {
        std::vector<Route> path;
        uint64_t q=source;
        for (;;) {
            auto found=index.find(q);
            if (found!=index.end()) break;
            if (rows.size()+path.size()>=budget.cap) throw Stop("route_cache_state_cap");
            auto step=block_with_fibre(q,state.depth,config.body2,budget);
            path.push_back({q,0,0,0,step.first,step.second});
            q=step.first;
        }
        Route following=rows[index.at(q)];
        for (auto it=path.rbegin();it!=path.rend();++it) {
            Route row=*it;
            row.target=following.target; row.distance=following.distance+1;
            row.perm=compose(following.perm,row.local);
            if (!index.emplace(row.state,rows.size()).second)
                throw std::runtime_error("Unexpected route cycle before known survivor");
            rows.push_back(row); following=row;
        }
        return rows[index.at(source)];
    }
    Route first_return(size_t vertex) {
        uint64_t q=state.graph.vertices[vertex].state;
        Route initial=rows[index.at(q)];
        Route tail=get(initial.next);
        Route result{q,tail.target,tail.distance+1,compose(tail.perm,initial.local),initial.next,initial.local};
        if (result.target!=state.graph.vertices[state.graph.next[vertex]].state ||
            result.distance!=state.graph.length[vertex])
            throw std::runtime_error("Old ordered first-return edge does not replay");
        return result;
    }
};

std::vector<std::array<uint64_t,3>> read_records3(const std::string& path) {
    std::ifstream in(path,std::ios::binary);
    if (!in) throw std::runtime_error("Cannot read "+path);
    std::vector<std::array<uint64_t,3>> result;
    std::array<unsigned char,24> bytes{};
    while (in.read(reinterpret_cast<char*>(bytes.data()),24)) {
        std::array<uint64_t,3> row{};
        for (unsigned k=0;k<3;++k) for(unsigned j=0;j<8;++j) row[k]|=uint64_t(bytes[8*k+j])<<(8*j);
        result.push_back(row);
    }
    if (in.gcount()!=0) throw std::runtime_error("Truncated record file "+path);
    return result;
}

Compressed compress(const Graph& source,const std::vector<bool>& alive) {
    const size_t n=source.vertices.size();
    if (alive.size()!=n) throw std::runtime_error("Bad alive-vector size");
    std::vector<uint64_t> degree(n,0), new_index(n,NONE);
    for (uint64_t next:source.next) {
        if (next>=n) throw std::runtime_error("Unclosed graph");
        ++degree[next];
    }
    if (std::any_of(degree.begin(),degree.end(),[](uint64_t x){return x!=1;}))
        throw std::runtime_error("Guarded lift currently requires the certified fixed-A0 permutation slice");
    Compressed result;
    result.route.resize(n);
    for (size_t i=0;i<n;++i) if(alive[i]) {
        new_index[i]=result.graph.vertices.size();
        result.graph.vertices.push_back(source.vertices[i]);
        result.graph.next.push_back(0); result.graph.length.push_back(0);
    }
    std::vector<bool> visited(n,false);
    for (size_t initial=0;initial<n;++initial) if(!visited[initial]) {
        std::vector<uint64_t> cycle, offset{0}, positions;
        uint64_t q=initial;
        do {
            if (visited[q]) throw std::runtime_error("Noncyclic permutation component");
            visited[q]=true;
            if (alive[q]) positions.push_back(cycle.size());
            cycle.push_back(q);
            if (NONE-offset.back()<source.length[q]) throw std::runtime_error("Return length overflow");
            offset.push_back(offset.back()+source.length[q]);
            q=source.next[q];
        } while(q!=initial);
        if (positions.empty()) continue;
        size_t cursor=0;
        for (size_t p=0;p<cycle.size();++p) {
            while(cursor<positions.size() && positions[cursor]<p) ++cursor;
            uint64_t target=positions[cursor%positions.size()];
            uint64_t distance=offset[target]+(cursor==positions.size()?offset.back():0)-offset[p];
            result.route[cycle[p]]={new_index[cycle[target]],distance};
        }
        for (size_t k=0;k<positions.size();++k) {
            uint64_t p=positions[k], following=positions[(k+1)%positions.size()];
            uint64_t v=new_index[cycle[p]];
            result.graph.next[v]=new_index[cycle[following]];
            result.graph.length[v]=offset[following]+(k+1==positions.size()?offset.back():0)-offset[p];
        }
    }
    return result;
}

State load_base(const Options& options,Budget& budget,Witness& best_n,Witness& best_d,
                unsigned& observed_n,unsigned& observed_d,uint64_t& joint_count) {
    Config config=options.config;
    auto first_raw=read_records3(options.base+".first.bin");
    auto joint_raw=read_records3(options.base+".joint.bin");
    if(first_raw.empty()||joint_raw.empty()||first_raw.size()>budget.cap||joint_raw.size()>budget.cap)
        throw std::runtime_error("Invalid or oversized base graph");
    State state; state.depth=config.depth; state.first.resize(first_raw.size());
    std::vector<bool> phase_seen(first_raw.size(),false);
    for (const auto& row:first_raw) {
        if(row[1]>=first_raw.size()||phase_seen[row[1]]||row[2]) throw std::runtime_error("Bad first-orbit labels");
        phase_seen[row[1]]=true; state.first[row[1]]=row[0];
    }
    if(state.first[0]!=prefix_column(config)) throw std::runtime_error("Wrong base prefix column");
    for(size_t i=0;i<state.first.size();++i) {
        budget.check();
        if(read_word(state.first[i],state.depth,config.body1)!=state.first[(i+1)%state.first.size()])
            throw std::runtime_error("Base first orbit is not a pure closed cycle");
    }
    Graph full; std::unordered_map<uint64_t,uint64_t> index;
    full.vertices.reserve(joint_raw.size()); index.reserve(joint_raw.size());
    for(const auto& row:joint_raw) {
        if(!index.emplace(row[0],full.vertices.size()).second) throw std::runtime_error("Duplicate base column");
        full.vertices.push_back({row[0],NONE,NONE});
    }
    joint_count=full.vertices.size();
    full.next.resize(joint_count); full.length.assign(joint_count,1);
    for(size_t i=0;i<joint_count;++i) {
        if(!(i&4095)) budget.check();
        auto found=index.find(read_word(full.vertices[i].state,state.depth,config.body2));
        if(found==index.end()) throw std::runtime_error("Base joint graph not closed");
        full.next[i]=found->second;
    }
    std::vector<uint64_t> seeds;
    std::deque<uint64_t> queue;
    for(size_t a=0;a<state.first.size();++a) {
        uint64_t seed=index.at(read_word(state.first[a],state.depth,config.seam));
        seeds.push_back(seed);
        if(full.vertices[seed].a==NONE) {full.vertices[seed].a=a;full.vertices[seed].b=0;queue.push_back(seed);}
    }
    uint64_t reached=0;
    while(!queue.empty()) {
        uint64_t i=queue.front();queue.pop_front();++reached;
        uint64_t following=full.next[i];
        if(full.vertices[following].a==NONE) {
            full.vertices[following].a=full.vertices[i].a;
            full.vertices[following].b=full.vertices[i].b+1;queue.push_back(following);
        }
    }
    if(reached!=joint_count) throw std::runtime_error("Base contains unreachable joint columns");
    std::vector<bool> alive(joint_count,false);
    for(size_t i=0;i<joint_count;++i) {
        if(!(i&4095)) budget.check();
        uint64_t final=read_word(full.vertices[i].state,state.depth,config.suffix);
        GuardResult guard=decode_guards(final,state.depth);
        unsigned d=repeats(config.initial_tape+tape_text(guard.tape_code,guard.successes));
        Witness witness{full.vertices[i],final,guard,d,true};
        if(!best_n.present||guard.successes>observed_n)best_n=witness;
        if(!best_d.present||d>observed_d)best_d=witness;
        observed_n=std::max(observed_n,guard.successes);observed_d=std::max(observed_d,d);
        alive[i]=guard.successes==state.depth;
    }
    auto reduced=compress(full,alive);
    for(uint64_t seed:seeds) state.entries.push_back(reduced.route[seed]);
    state.graph=std::move(reduced.graph);
    return state;
}

template<class T,class Writer>
void write_rows(const std::string& path,const std::vector<T>& rows,Writer writer) {
    std::ofstream out(path,std::ios::binary);
    if(!out)throw std::runtime_error("Cannot write "+path);
    for(const auto& row:rows)writer(out,row);
    out.close();if(!out)throw std::runtime_error("Failed writing "+path);
}

std::string lift(State& old,const Options& options,Budget& budget,Witness& best_n,Witness& best_d,
                 unsigned& observed_n,unsigned& observed_d) {
    const Config& config=options.config;
    const unsigned n=old.depth, depth=n+1;
    Config lifted_config=config;lifted_config.depth=depth;
    State following;following.depth=depth;
    uint64_t q=prefix_column(lifted_config),initial=q;
    do {
        budget.check();
        if(following.first.size()>=budget.cap)throw Stop("first_orbit_state_cap");
        size_t a=following.first.size();
        if((q&mask(n))!=old.first[a%old.first.size()])throw std::runtime_error("First orbit lift projection mismatch");
        following.first.push_back(q);q=read_word(q,depth,config.body1);
        if(following.first.size()>4*old.first.size())throw std::runtime_error("D8 first orbit lift failed to close");
    } while(q!=initial);
    if(following.first.size()%old.first.size())throw std::runtime_error("Nonmultiple first orbit period");
    RouteCache cache(old,config,budget);
    std::unordered_map<uint64_t,uint64_t> old_index,cover_index;
    for(size_t i=0;i<old.graph.vertices.size();++i)old_index.emplace(old.graph.vertices[i].state,i);
    Graph cover;
    auto insert=[&](uint64_t state,uint64_t a,uint64_t b) {
        auto found=cover_index.find(state);
        if(found!=cover_index.end())return found->second;
        if(cover.vertices.size()>=budget.cap)throw Stop("lift_cover_state_cap");
        uint64_t index=cover.vertices.size();cover_index.emplace(state,index);
        cover.vertices.push_back({state,a,b});return index;
    };
    std::vector<SeedRow> seeds;
    std::vector<uint64_t> seed_indices;
    for(size_t a=0;a<following.first.size();++a) {
        budget.check();
        size_t old_a=a%old.first.size();
        uint64_t seed=read_word(following.first[a],depth,config.seam);
        Entry old_entry=old.entries[old_a];
        if(old_entry.vertex==NONE) {
            seeds.push_back({a,old_a,seed,NONE,NONE});seed_indices.push_back(NONE);continue;
        }
        Route route=cache.get(seed&mask(n));
        if(route.target!=old.graph.vertices[old_entry.vertex].state||route.distance!=old_entry.distance)
            throw std::runtime_error("First-star seam entry does not replay");
        unsigned high=unsigned((seed>>(2*n+1))&3);
        uint64_t entered=route.target|(uint64_t(apply(route.perm,high))<<(2*n+1));
        seeds.push_back({a,old_a,seed,entered,route.distance});
        seed_indices.push_back(insert(entered,a,route.distance));
    }
    std::vector<Route> returns(old.graph.vertices.size());
    std::vector<bool> return_known(old.graph.vertices.size(),false);
    for(size_t cursor=0;cursor<cover.vertices.size();++cursor) {
        budget.check();Record vertex=cover.vertices[cursor];
        uint64_t index=old_index.at(vertex.state&mask(n));
        if(!return_known[index]) {returns[index]=cache.first_return(index);return_known[index]=true;}
        Route route=returns[index];
        unsigned high=unsigned((vertex.state>>(2*n+1))&3);
        uint64_t next=route.target|(uint64_t(apply(route.perm,high))<<(2*n+1));
        uint64_t next_index=insert(next,vertex.a,vertex.b+route.distance);
        cover.next.push_back(next_index);cover.length.push_back(route.distance);
    }
    if(cover.vertices.size()>4*old.graph.vertices.size())throw std::runtime_error("More than four lifted sheets");
    std::vector<bool> alive(cover.vertices.size(),false);
    std::vector<CoverRow> records;
    for(size_t i=0;i<cover.vertices.size();++i) {
        budget.check();Record vertex=cover.vertices[i];
        uint64_t final=read_word(vertex.state,depth,config.suffix);
        GuardResult guard=decode_guards(final,depth);
        if(guard.successes<n)throw std::runtime_error("Lift dropped an earlier guard");
        unsigned d=repeats(config.initial_tape+tape_text(guard.tape_code,guard.successes));
        Witness witness{vertex,final,guard,d,true};
        if(!best_n.present||guard.successes>observed_n)best_n=witness;
        if(!best_d.present||d>observed_d)best_d=witness;
        observed_n=std::max(observed_n,guard.successes);observed_d=std::max(observed_d,d);
        alive[i]=guard.successes==depth;
        records.push_back({vertex.state,vertex.a,vertex.b,cover.vertices[cover.next[i]].state,
                           cover.length[i],guard.tape_code,guard.successes,d});
    }
    auto reduced=compress(cover,alive);
    for(size_t a=0;a<seeds.size();++a) {
        Entry entry;
        if(seed_indices[a]!=NONE) {
            entry=reduced.route[seed_indices[a]];
            if(entry.vertex!=NONE)entry.distance+=seeds[a].distance;
        }
        following.entries.push_back(entry);
    }
    following.graph=std::move(reduced.graph);
    std::string stem=options.config.output_prefix+".depth-"+std::to_string(depth);
    std::filesystem::path parent=std::filesystem::path(stem).parent_path();
    if(!parent.empty())std::filesystem::create_directories(parent);
    std::vector<Record> first_records;
    for(size_t a=0;a<following.first.size();++a)first_records.push_back({following.first[a],a,0});
    write_sorted(stem+".first.bin",first_records,[](std::ostream& out,const Record& row){
        write_u64(out,row.state);write_u64(out,row.a);write_u64(out,row.b);
    });
    std::sort(cache.rows.begin(),cache.rows.end(),[](const Route&a,const Route&b){return a.state<b.state;});
    write_rows(stem+".routes.bin",cache.rows,[](std::ostream&out,const Route&r){
        for(uint64_t x:{r.state,r.target,r.distance,uint64_t(r.perm),r.next,uint64_t(r.local)})write_u64(out,x);
    });
    std::sort(records.begin(),records.end(),[](const CoverRow&a,const CoverRow&b){return a.state<b.state;});
    write_rows(stem+".cover.bin",records,[](std::ostream&out,const CoverRow&r){
        for(uint64_t x:{r.state,r.a,r.b,r.next,r.length,r.code,r.successes,r.repeats})write_u64(out,x);
    });
    write_rows(stem+".entries.bin",seeds,[](std::ostream&out,const SeedRow&r){
        for(uint64_t x:{r.a,r.old_a,r.seed,r.entry,r.distance})write_u64(out,x);
    });
    std::ostringstream summary;
    summary << "{\"depth\":"<<depth<<",\"old_depth\":"<<n
            <<",\"complete\":true,\"first_count\":"<<following.first.size()
            <<",\"old_survivors\":"<<old.graph.vertices.size()<<",\"cover_count\":"<<records.size()
            <<",\"survivors\":"<<following.graph.vertices.size()<<",\"route_count\":"<<cache.rows.size()
            <<",\"entry_count\":"<<seeds.size()<<",\"files\":{";
    auto file=[&](const std::string&name,size_t count,const std::string&columns,bool comma){
        if(comma)summary<<',';
        summary<<quote(name)<<":{\"path\":"<<quote(std::filesystem::path(stem+"."+name+".bin").filename().string())
               <<",\"format\":\"uint64_le\",\"records\":"<<count<<",\"columns\":"<<columns<<"}";
    };
    file("first",first_records.size(),"[\"state\",\"a\",\"b\"]",false);
    file("routes",cache.rows.size(),"[\"state\",\"target_state\",\"distance\",\"packed_perm\",\"next_state\",\"local_perm\"]",true);
    file("cover",records.size(),"[\"state\",\"a\",\"b\",\"next_state\",\"body2_length\",\"tape_code\",\"successful_steps\",\"total_repeats\"]",true);
    file("entries",seeds.size(),"[\"a\",\"old_a\",\"seed_state\",\"entry_state\",\"entry_b\"]",true);
    summary<<"},\"observed_max_further_successes\":"<<observed_n<<",\"observed_max_total_repeats\":"<<observed_d
           <<",\"ordered_block_steps_total\":"<<budget.steps<<",\"seconds_total\":"<<budget.elapsed()<<"}";
    old=std::move(following);
    return summary.str();
}

Options parse_options(int argc,char**argv) {
    Options options;options.config.depth=12;options.config.output_prefix="two-block-guarded-lift";
    for(int i=1;i<argc;++i) {
        std::string key=argv[i];if(i+1==argc)throw std::runtime_error("Missing value for "+key);
        std::string value=argv[++i];
        if(key=="--base-prefix")options.base=value;
        else if(key=="--base-depth")options.config.depth=unsigned(std::stoul(value));
        else if(key=="--max-depth")options.max_depth=unsigned(std::stoul(value));
        else if(key=="--prefix")options.config.prefix=value;
        else if(key=="--body1")options.config.body1=value;
        else if(key=="--seam")options.config.seam=value;
        else if(key=="--body2")options.config.body2=value;
        else if(key=="--suffix")options.config.suffix=value;
        else if(key=="--initial-tape")options.config.initial_tape=value;
        else if(key=="--max-states")options.config.max_states=std::stoull(value);
        else if(key=="--max-block-steps")options.max_block_steps=std::stoull(value);
        else if(key=="--seconds")options.config.seconds=std::stod(value);
        else if(key=="--output-prefix")options.config.output_prefix=value;
        else throw std::runtime_error("Unknown option "+key);
    }
    if(options.base.empty()||options.config.depth<1||options.max_depth<=options.config.depth||options.max_depth>31||
       !options.config.max_states||!options.max_block_steps||!(options.config.seconds>0))throw std::runtime_error("Invalid limits");
    auto& c=options.config;
    if(c.prefix.empty()||(c.prefix[0]!='2'&&c.prefix[0]!='3')||c.body1.empty()||c.body2.empty()||c.seam.empty())
        throw std::runtime_error("Nonempty legal family words required");
    for(char x:c.prefix+c.body1+c.seam+c.body2+c.suffix)if(x<'0'||x>'3')throw std::runtime_error("Invalid family symbol");
    for(char x:c.initial_tape)if(x!='0'&&x!='1')throw std::runtime_error("Invalid initial tape");
    if(((c.prefix.back()-'0')>>1)!=((c.body1.back()-'0')>>1)||
       ((c.seam.back()-'0')>>1)!=((c.body2.back()-'0')>>1))
        throw std::runtime_error("This lift requires both pure fixed-A0 body slices");
    return options;
}
} // namespace guarded_lift

int main(int argc,char**argv) {
    using namespace guarded_lift;
    try {
        Options options=parse_options(argc,argv);
        Budget budget{Clock::now(),options.config.seconds,options.config.max_states,options.max_block_steps};
        Witness best_n,best_d;unsigned observed_n=0,observed_d=repeats(options.config.initial_tape);
        uint64_t base_joint_count=0;
        State state=load_base(options,budget,best_n,best_d,observed_n,observed_d,base_joint_count);
        uint64_t base_first_count=state.first.size(),base_survivors=state.graph.vertices.size();
        std::vector<std::string> layers;
        std::string reason="depth_cap";
        try {
            while(!state.graph.vertices.empty()&&state.depth<options.max_depth) {
                layers.push_back(lift(state,options,budget,best_n,best_d,observed_n,observed_d));
                std::cout<<layers.back()<<'\n'<<std::flush;
            }
            if(state.graph.vertices.empty())reason="closed_empty_guarded_cover";
        } catch(const Stop&stop) {reason=stop.what();}
        bool mortality=state.graph.vertices.empty();
        std::ostringstream out;
        out<<"{\"schema\":\"rule30.two-block-guarded-lift.v1\",\"base_manifest\":"<<quote(std::filesystem::absolute(options.base+".json").string())
           <<",\"config\":{\"base_depth\":"<<options.config.depth<<",\"max_depth\":"<<options.max_depth
           <<",\"prefix\":"<<quote(options.config.prefix)<<",\"body1\":"<<quote(options.config.body1)
           <<",\"seam\":"<<quote(options.config.seam)<<",\"body2\":"<<quote(options.config.body2)
           <<",\"suffix\":"<<quote(options.config.suffix)<<",\"initial_tape\":"<<quote(options.config.initial_tape)
           <<",\"max_states\":"<<budget.cap<<",\"max_block_steps\":"<<budget.max_steps<<",\"seconds\":"<<budget.seconds<<"}"
           <<",\"base\":{\"first_count\":"<<base_first_count<<",\"joint_count\":"<<base_joint_count<<",\"survivors\":"<<base_survivors<<"}"
           <<",\"layers\":[";
        for(size_t i=0;i<layers.size();++i){if(i)out<<',';out<<layers[i];}
        Config witness_config=options.config;witness_config.depth=state.depth;
        out<<"],\"last_completed_depth\":"<<state.depth<<",\"uniform_family_mortality_proved\":"<<(mortality?"true":"false")
           <<",\"stop_reason\":"<<quote(reason)<<",\"observed_max_original_successes\":"<<observed_n+options.config.initial_tape.size()
           <<",\"observed_max_original_repeats\":"<<observed_d
           <<",\"max_success_witness\":"<<witness_json(best_n,witness_config)
           <<",\"max_repeat_witness\":"<<witness_json(best_d,witness_config)
           <<",\"ordered_block_steps\":"<<budget.steps<<",\"seconds\":"<<budget.elapsed()
           <<",\"scope\":\"All correlated parameter lifts, with actual ordered body2 paths and every guard. A capped continuation remains incomplete.\"}\n";
        std::filesystem::path manifest=options.config.output_prefix+".json";
        if(manifest.has_parent_path())std::filesystem::create_directories(manifest.parent_path());
        std::ofstream file(manifest);file<<out.str();file.close();if(!file)throw std::runtime_error("Cannot save lift manifest");
        std::cout<<out.str();return 0;
    } catch(const std::exception&error) {std::cerr<<"two_block_guarded_lift: "<<error.what()<<'\n';return 2;}
}
