// Closed spatial-column orbits for prefix (13)^k 03, with arbitrary k>=0.
// A cap is explicitly incomplete. Only exact return to the initial full column
// certifies coverage of all repetition counts k at a temporal depth.
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <unordered_set>
#include <utility>
#include <vector>

uint64_t column_step(uint64_t q, unsigned n, unsigned symbol) {
    unsigned previous=q&1, a=symbol>>1, b=symbol&1;
    uint64_t target=a;
    for(unsigned j=0;j<n;j++) {
        unsigned pair=(q>>(2*j+1))&3;
        unsigned v=(pair&1)^(previous|b), u=(pair>>1)^(v|a);
        target|=uint64_t(2*u+v)<<(2*j+1);
        previous=pair>>1; a=u; b=v;
    }
    return target;
}

int main(int argc,char** argv) {
    if(argc<9) return 2;
    unsigned n=std::stoul(argv[1]);
    uint64_t cap=std::stoull(argv[2]), old_period=std::stoull(argv[3]);
    std::string prefix=argv[4];
    std::string body=argv[5], suffix=argv[6];
    double seconds=std::stod(argv[7]);
    if(n<1||n>31||!old_period||!cap||prefix.empty()) return 2;
    std::unordered_set<uint64_t> accepted;
    for(int i=8;i<argc;i++) accepted.insert(std::stoull(argv[i]));
    uint64_t q=1, beta=(prefix[0]-'0')&1;
    for(unsigned j=0;j<n;j++) q|=(2+beta)<<(2*j+1);
    for(size_t i=1;i<prefix.size();i++) q=column_step(q,n,prefix[i]-'0');
    const uint64_t initial=q;
    std::vector<std::pair<uint64_t,uint64_t>> candidates;
    auto start=std::chrono::steady_clock::now();
    uint64_t count=0; bool closed=false; std::string reason="period_cap";
    while(count<cap) {
        if(accepted.count(count%old_period)) {
            uint64_t last=q;
            for(char x:suffix) last=column_step(last,n,x-'0');
            candidates.emplace_back(count,last&~uint64_t(1));
        }
        for(char x:body) q=column_step(q,n,x-'0');
        count++;
        if(q==initial) {closed=true;reason="exact_return";break;}
        if(!(count&65535) && std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>seconds) {
            reason="wall_cap";break;
        }
    }
    std::cout<<"{\"depth\":"<<n<<",\"closed\":"<<(closed?"true":"false")
             <<",\"reason\":\""<<reason<<"\",\"period_or_steps\":"<<count
             <<",\"initial_column\":"<<initial<<",\"final_column\":"<<q<<",\"candidates\":[";
    for(size_t i=0;i<candidates.size();i++) {
        if(i) std::cout<<",";
        std::cout<<"["<<candidates[i].first<<","<<candidates[i].second<<"]";
    }
    std::cout<<"],\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}\n";
}
