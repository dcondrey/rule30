// Exact finite observed-language criterion; no realizability assertion.
// Input: certified binary forbidden words, one per line.
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
bool legal(int word,int length,int phase){
  for(int i=0;i<length-1;i++){
    int a=(word>>(length-1-i))&1,b=(word>>(length-2-i))&1;
    if(a && b!=1-(phase+i)%2)return false;
  }
  return true;
}
int main(){
  vector<string> factors; string word;
  while(cin>>word)factors.push_back(word);
  vector<int> vertices;
  for(int w=0;w<16;w++)if(legal(w,4,0))vertices.push_back(w);
  if(vertices.size()!=7)return 2;
  int edge_index[2][32],edge_count=0;
  for(int p=0;p<2;p++)for(int w=0;w<32;w++)
    edge_index[p][w]=legal(w,5,p)?edge_count++:-1;
  if(edge_count!=22)return 3;
  uint32_t requirements[7][7]={};
  for(int a=0;a<7;a++)for(int b=0;b<7;b++)if((vertices[a]&3)==(vertices[b]>>2)){
    int first=vertices[a]*2+((vertices[b]>>1)&1);
    int second=(vertices[a]&7)*4+(vertices[b]&3);
    if(edge_index[0][first]>=0 && edge_index[1][second]>=0)
      requirements[a][b]=(1u<<edge_index[0][first])|(1u<<edge_index[1][second]);
  }
  int labels[2]={};
  for(int a=0;a<7;a++)labels[vertices[a]>>3]|=1<<a;
  uint64_t acyclic=0,killed=0,periodic=0;
  for(uint32_t selection=0;selection<(1u<<22);selection++){
    int adj[7]={},reach[7]={};
    for(int a=0;a<7;a++)for(int b=0;b<7;b++)if(requirements[a][b] &&
       (selection&requirements[a][b])==requirements[a][b])adj[a]|=1<<b;
    for(int a=0;a<7;a++)reach[a]=adj[a]|(1<<a);
    for(int b=0;b<7;b++)for(int a=0;a<7;a++)if(reach[a]&(1<<b))reach[a]|=reach[b];
    int seen=0,cyclic_count=0,safe_count=0;
    for(int a=0;a<7;a++)if(!(seen&(1<<a))){
      int component=0;
      for(int b=0;b<7;b++)if((reach[a]&(1<<b))&&(reach[b]&(1<<a)))component|=1<<b;
      seen|=component;
      if(!(component&(component-1)) && !(adj[a]&(1<<a)))continue;
      cyclic_count++;
      bool forbidden=false;
      for(const auto& factor:factors){
        int current=component;
        for(char ch:factor){
          current&=labels[ch-'0'];
          if(!current)break;
          int next=0;
          for(int b=0;b<7;b++)if(current&(1<<b))next|=adj[b];
          current=next&component;
        }
        if(current){forbidden=true;break;}
      }
      if(forbidden)continue;
      safe_count++;
      // Paired synchronous closed walks, with one remembered label mismatch.
      for(int root=0;root<7;root++)if(component&(1<<root)){
        bool visited[98]={}; int queue[98],head=0,tail=0;
        int start=14*root+2*root; visited[start]=true;queue[tail++]=start;
        while(head<tail){
          int state=queue[head++],u=state/14,v=(state/2)%7,different=state%2;
          different|=(vertices[u]>>3)!=(vertices[v]>>3);
          for(int uu=0;uu<7;uu++)if(adj[u]&(component&(1<<uu)))
            for(int vv=0;vv<7;vv++)if(adj[v]&(component&(1<<vv))){
              if(uu==root && vv==root && different){
                cout<<"LIVE "<<selection<<" "<<component<<" "<<root<<"\n";
                cout<<"COUNTS "<<selection+1<<" "<<acyclic<<" "<<killed<<" "<<periodic<<"\n";
                return 0;
              }
              int next=14*uu+2*vv+different;
              if(!visited[next]){visited[next]=true;queue[tail++]=next;}
            }
        }
      }
    }
    if(!cyclic_count)acyclic++;
    else if(!safe_count)killed++;
    else periodic++;
  }
  cout<<"NO_LIVE\nCOUNTS "<<(1u<<22)<<" "<<acyclic<<" "<<killed<<" "<<periodic<<"\n";
}
