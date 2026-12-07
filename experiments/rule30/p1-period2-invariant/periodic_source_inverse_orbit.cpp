// Exact inverse-orbit engine. Input and output are streamed by the Python checker.
#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using State = uint64_t;
constexpr int cone[4][4] = {{0,1,3,2},{3,2,1,0},{3,2,0,1},{3,2,1,0}};
int forward_table[4][4];

int swap_bits(int s) { return 2*(s&1)+(s>>1); }

void init_tables() {
    for (int a=0; a<4; ++a) for (int s=0; s<4; ++s) {
        int ah=a>>1, al=a&1, sh=s>>1, sl=s&1;
        forward_table[a][s]=2*(sh^(ah|al))+(sl^(sh|ah));
    }
    for (int left=0; left<4; ++left) for (int y=0; y<4; ++y)
        if (cone[left][forward_table[swap_bits(left)][y]] != y)
            throw std::runtime_error("local inverse mismatch");
}

State inverse_letter_packed(State state, int letter, int width) {
    State out=0;
    int previous=letter;
    for (int i=0; i<width; ++i) {
        int old=forward_table[swap_bits(previous)][(state>>(2*i))&3];
        out |= State(old)<<(2*i);
        previous=old;
    }
    return out;
}

State inverse_letter_scalar(State state, int letter, int width) {
    std::array<int,32> output{};
    int previous=letter;
    for (int i=0; i<width; ++i) {
        int found=-1, wanted=(state>>(2*i))&3;
        for (int candidate=0; candidate<4; ++candidate)
            if (cone[previous][candidate]==wanted) {
                if (found!=-1) throw std::runtime_error("nonunique inverse");
                found=candidate;
            }
        if (found<0) throw std::runtime_error("missing inverse");
        output[i]=found;
        previous=found;
    }
    State result=0;
    for (int i=0; i<width; ++i) result |= State(output[i])<<(2*i);
    return result;
}

State inverse_word(State state, const std::string &word, int width, bool scalar) {
    for (auto it=word.rbegin(); it!=word.rend(); ++it)
        state=scalar ? inverse_letter_scalar(state,*it-'0',width)
                     : inverse_letter_packed(state,*it-'0',width);
    return state;
}

struct Decoded { int run; std::string prefix; };

Decoded decode(State input, int last, int width) {
    // I^{-1}: feed terminal 3 at starts 0,1,...; coordinate j is final after start j.
    std::array<int,32> row{};
    for (int i=0; i<width; ++i) row[i]=(input>>(2*i))&3;
    std::string prefix;
    for (int start=0; start<width; ++start) {
        int symbol=3;
        for (int i=start; i<width; ++i) {
            int value=forward_table[symbol][row[i]];
            row[i]=value;
            symbol=swap_bits(value);
        }
        int value=row[start];
        if ((value!=1 && value!=2) || (last==1 && value==1))
            return {start,prefix};
        prefix.push_back('0'+value);
        last=value;
    }
    return {width,prefix};
}

std::string decode_all(State input, int width) {
    std::array<int,32> row{};
    for (int i=0; i<width; ++i) row[i]=(input>>(2*i))&3;
    for (int start=0; start<width; ++start) {
        int symbol=3;
        for (int i=start; i<width; ++i) {
            row[i]=forward_table[symbol][row[i]];
            symbol=swap_bits(row[i]);
        }
    }
    std::string out;
    for (int i=0; i<width; ++i) out.push_back('0'+row[i]);
    return out;
}

int inverse_scalar_cell(int previous,int wanted) {
    for (int s=0; s<4; ++s) if (cone[previous][s]==wanted) return s;
    throw std::runtime_error("missing scalar fiber inverse");
}

void lift(bool scalar) {
    int width,c,period,count;
    std::string prefix,block;
    while (std::cin>>width>>c>>period>>prefix>>block>>count) {
        if (width<1 || width>=24 || c<0 || c>3 || period<1 || period>(1<<20))
            throw std::runtime_error("invalid lift");
        std::vector<int> offsets(count);
        for (int &k: offsets) std::cin>>k;
        if (!std::is_sorted(offsets.begin(),offsets.end()) ||
            std::adjacent_find(offsets.begin(),offsets.end())!=offsets.end() ||
            (!offsets.empty() && (offsets.front()<0 || offsets.back()>=period)))
            throw std::runtime_error("invalid offsets");
        State initial=0;
        for (int i=0; i<width; ++i) initial |= State(c)<<(2*i);
        State state=initial;
        std::array<int,4> fiber{0,1,2,3};
        size_t next=0;
        std::cout<<"{\"width\":"<<width<<",\"period\":"<<period
                 <<",\"initial_state\":"<<initial<<",\"sections\":[";
        for (int k=0; k<period; ++k) {
            if (next<offsets.size() && offsets[next]==k) {
                std::array<int,4> output{};
                std::string lower;
                for (int y=0; y<4; ++y) {
                    State extended=state | (State(fiber[y])<<(2*width));
                    auto endpoint=decode_all(inverse_word(extended,prefix,width+1,scalar),width+1);
                    if (y==0) lower=endpoint.substr(0,width);
                    else if (endpoint.substr(0,width)!=lower)
                        throw std::runtime_error("nontriangular decoder");
                    output[y]=endpoint.back()-'0';
                }
                auto sorted=output;
                std::sort(sorted.begin(),sorted.end());
                if (sorted!=std::array<int,4>{0,1,2,3})
                    throw std::runtime_error("nonpermutation section");
                if (next) std::cout<<',';
                std::cout<<"{\"k\":"<<k<<",\"lower_state\":"<<state
                         <<",\"endpoint_prefix\":\""<<lower<<"\",\"map\":["
                         <<output[0]<<','<<output[1]<<','<<output[2]<<','<<output[3]<<"]}";
                ++next;
            }
            for (auto it=block.rbegin(); it!=block.rend(); ++it) {
                state=scalar ? inverse_letter_scalar(state,*it-'0',width)
                             : inverse_letter_packed(state,*it-'0',width);
                int left=(state>>(2*(width-1)))&3;
                for (int &y:fiber)
                    y=scalar ? inverse_scalar_cell(left,y) : forward_table[swap_bits(left)][y];
            }
            if (state==initial && k+1<period)
                throw std::runtime_error("claimed lower period is not minimal");
        }
        if (state!=initial || next!=offsets.size())
            throw std::runtime_error("lower return failed");
        std::cout<<"],\"final_state\":"<<state<<",\"return_map\":["
                 <<fiber[0]<<','<<fiber[1]<<','<<fiber[2]<<','<<fiber[3]<<"]}\n"<<std::flush;
    }
}

int main(int argc,char **argv) {
    try {
        init_tables();
        if (argc==2 && (std::string(argv[1])=="--lift" || std::string(argv[1])=="--lift-scalar")) {
            lift(std::string(argv[1])=="--lift-scalar");
            return 0;
        }
        bool scalar=argc==2 && std::string(argv[1])=="--scalar";
        int id,width,c,last,limit;
        uint64_t base,stride;
        std::string prefix,block;
        while (std::cin>>id>>width>>c>>last>>base>>stride>>limit>>prefix>>block) {
            if (width<1 || width>16 || c<2 || c>3 || limit<1)
                throw std::runtime_error("invalid task");
            if (block=="-") block.clear();
            State initial=0;
            for (int i=0; i<width; ++i) initial |= State(c)<<(2*i);
            State state=initial;
            int maximum=-1, period=0, steps=0;
            uint64_t max_n=0, first_full_n=0;
            std::string max_prefix, full_prefix;
            std::vector<std::pair<uint64_t,std::string>> full_residues;
            bool closed=false;
            for (int k=0; k<limit; ++k) {
                auto decoded=decode(inverse_word(state,prefix,width,scalar),last,width);
                uint64_t n=base+stride*uint64_t(k);
                if (decoded.run>maximum) {
                    maximum=decoded.run; max_n=n; max_prefix=decoded.prefix;
                }
                if (decoded.run==width && full_prefix.empty()) {
                    first_full_n=n; full_prefix=decoded.prefix;
                }
                if (decoded.run==width) full_residues.emplace_back(n,decoded.prefix);
                ++steps;
                if (block.empty()) { closed=true; break; }
                state=inverse_word(state,block,width,scalar);
                if (state==initial) { closed=true; period=k+1; break; }
            }
            std::cout<<"{\"id\":"<<id<<",\"width\":"<<width
                     <<",\"closed\":"<<(closed?"true":"false")
                     <<",\"period\":"<<period<<",\"steps\":"<<steps
                     <<",\"initial_state\":"<<initial<<",\"final_state\":"<<state
                     <<",\"max_run\":"<<maximum<<",\"max_n\":"<<max_n
                     <<",\"max_prefix\":\""<<max_prefix<<"\""
                     <<",\"first_full_n\":"<<first_full_n
                     <<",\"full_prefix\":\""<<full_prefix<<"\",\"full_residues\":[";
            for (size_t i=0; i<full_residues.size(); ++i) {
                if (i) std::cout<<',';
                std::cout<<"{\"n\":"<<full_residues[i].first
                         <<",\"append\":\""<<full_residues[i].second<<"\"}";
            }
            std::cout<<"]}\n"<<std::flush;
        }
    } catch (const std::exception &e) {
        std::cerr<<e.what()<<'\n'; return 1;
    }
}
