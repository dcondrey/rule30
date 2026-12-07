// Independent numerical-Rule-30 replay of the exported cubic certificates.
// Build with: clang++ -O2 -std=c++17 verify_mask_cubic_span.cpp -o /tmp/verify_mask_cubic_span
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

static void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

static int rule30(int left, int center, int right) {
    return (30 >> (4*left + 2*center + right)) & 1;
}

static int right_mask(int code, int seed) {
    std::array<int,12> row{};
    for (int i=0;i<12;++i) row[i]=(seed>>i)&1;
    int mask=0, width=12;
    for (int t=0;t<12;++t) {
        int boundary=(code>>t)&1;
        mask |= ((1-boundary)*row[0]) << t;
        int previous=boundary;
        for (int j=0;j<width-1;++j) {
            int old=row[j];
            row[j]=rule30(previous,old,row[j+1]);
            previous=old;
        }
        --width;
    }
    return mask;
}

static std::array<int,13> left_initial(int center, int mask) {
    int columns[13][13]{};
    for (int t=0;t<13;++t) columns[0][t]=(center>>t)&1;
    for (int t=0;t<12;++t)
        columns[1][t]=columns[0][t+1]^columns[0][t]^((mask>>t)&1);
    for (int depth=2;depth<=12;++depth)
        for (int t=0;t<=12-depth;++t)
            columns[depth][t]=columns[depth-1][t+1]
                ^(columns[depth-1][t]|columns[depth-2][t]);
    std::array<int,13> out{};
    for (int depth=0;depth<=12;++depth) out[depth]=columns[depth][0];
    return out;
}

static void replay(int center, int mask, int seed, const std::array<int,13>& left) {
    constexpr int offset=32, size=65;
    std::array<int,size> row{},next{};
    for (int depth=0;depth<=12;++depth) row[offset-depth]=left[depth];
    for (int j=0;j<12;++j) row[offset+j+1]=(seed>>j)&1;
    for (int t=0;t<=12;++t) {
        require(row[offset]==((center>>t)&1),"forward center mismatch");
        if (t<12) {
            require((1-row[offset])*row[offset+1]==((mask>>t)&1),"forward mask mismatch");
            next.fill(0);
            for (int i=1;i<size-1;++i) next[i]=rule30(row[i-1],row[i],row[i+1]);
            row=next;
        }
    }
}

int main(int argc,char** argv) {
    try {
        require(argc==2,"supply certificate text path");
        std::ifstream input(argv[1]);
        require(bool(input),"cannot open certificate");
        int depth,count;
        input>>depth>>count;
        require(depth==12 && count==4096,"wrong coverage header");
        std::array<bool,4096> centers{};
        std::uint64_t pairs=0, distinct_masks=0, full_replays=0;
        for (int entry=0;entry<count;++entry) {
            int code,nterms,expected_masks;
            input>>code>>nterms>>expected_masks;
            require(bool(input),"missing center entry");
            require(code>=0 && code<4096 && !centers[code],"duplicate/out-of-range center");
            require(nterms>=0 && nterms<=299,"bad formula size");
            centers[code]=true;
            std::vector<int> terms(nterms);
            for (int& term:terms) {
                input>>term;
                require(bool(input) && term>=0 && term<4096 && __builtin_popcount(unsigned(term))<=3,
                        "noncubic formula term");
            }
            std::array<bool,4096> seen{};
            int unique=0;
            for (int seed=0;seed<4096;++seed) {
                int mask=right_mask(code,seed);
                ++pairs;
                if (seen[mask]) continue;
                seen[mask]=true;
                ++unique;
                auto left=left_initial(code,mask);
                int value=0;
                for (int term:terms) value^=((mask&term)==term);
                require(value==left[12],"cubic formula mismatch");
                replay(code,mask,seed,left);
                ++full_replays;
            }
            require(unique==expected_masks,"mask image size mismatch");
            distinct_masks+=unique;
        }
        for (bool present:centers) require(present,"uncovered center");
        std::string trailing;
        require(!(input>>trailing),"extra certificate data");
        std::cout<<"{\"verified\":true,\"center_prefixes\":4096,\"center_seed_pairs\":"<<pairs
                 <<",\"distinct_center_mask_pairs\":"<<distinct_masks
                 <<",\"full_finite_row_replays\":"<<full_replays
                 <<",\"maximum_allowed_mask_degree\":3}"<<std::endl;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<std::endl;
        return 1;
    }
}
