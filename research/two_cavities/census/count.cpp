#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <bit>
using namespace std;
constexpr int L=48,D[]={1,-1,L,-L,L*L,-L*L};
struct Pattern {int id,parts,h,weight,cap; vector<int> holes;};
struct State {
    int8_t occ[L*L*L]={};
    int8_t shadow[3*L*L]={};
    int n=0,room=0; uint64_t stamp=0,mark[L*L*L]={};
    int8_t degree[L*L*L]={};
    int cells[32]={};
    unsigned comps[32]={};
    uint64_t counts[25]={},nodes=0;
    int project(int p,int k){
        return k==0?p/L:k==1?p%(L*L)+L*L:(p/(L*L)*L+p%L)+2*L*L;
    }
    void put(int p){
        cells[n]=p;
        unsigned c=1u<<n;
        for(int d:D)if(occ[p+d]>0)c|=comps[occ[p+d]-1];
        for(unsigned b=c;b;b&=b-1)comps[countr_zero(b)]=c;
        occ[p]=++n;
        for(int k=0;k<3;k++)room-=!shadow[project(p,k)]++;
    }
    void pop(){
        int p=cells[--n];
        occ[p]=0;
        for(int k=0;k<3;k++)room+=!--shadow[project(p,k)];
    }
    void search(int depth=0){
        nodes++;
        unsigned all=(1u<<n)-1,group=comps[0];
        if(group==all){
            counts[n]++;
            if(n==24)return;
        }else{
            if(n==24)return;
            int groups=1;
            for(unsigned rest=all^group;rest;){
                unsigned c=comps[countr_zero(rest)];
                if(popcount(c)<popcount(group))group=c;
                rest^=c;groups++;
            }
            if(groups>1+5*(24-n))return;
        }
        // Partition all completions by the first included member of the cut.
        int choices[144],m=0;
        auto tag=++stamp;
        for(unsigned b=group;b;b&=b-1){
            int p=cells[countr_zero(b)];
            for(int d:D){
                int q=p+d;
                if(occ[q] || mark[q]==tag)continue;
                mark[q]=tag;
                if(group!=all && room<3){
                    int extra=0;
                    for(int k=0;k<3;k++)extra+=!shadow[project(q,k)];
                    if(extra>room)continue;
                }
                choices[m++]=q;
            }
        }
        // Finish a connected prefix by counting unordered pairs in the cut
        // and paths through a unique cut cell into the second layer.
        // Three additions: classify by the number already in the cut.
        if(group==all && n==21){
            counts[22]+=m;
            counts[23]+=m*(m-1)/2;
            counts[24]+=m*(m-1)*(m-2)/6;
            int outside[864],t=0;
            for(int i=0;i<m;i++){
                int edges=0;
                for(int d:D){
                    int q=choices[i]+d;
                    if(occ[q] || mark[q]==tag)continue;
                    edges++;
                    if(!degree[q])outside[t++]=q;
                    degree[q]++;
                }
                counts[23]+=edges;
                counts[24]+=edges*(edges-1)/2;
            }
            for(int i=0;i<t;i++){
                int q=outside[i],k=degree[q];
                degree[q]=0;
                counts[24]+=k*(m-1)-k*(k-1)/2;
                // Paths have no triangle in the cubic lattice.
                for(int d:D)if(!occ[q+d] && mark[q+d]!=tag)counts[24]+=k;
            }
            return;
        }
        if(group==all && n>=22){
            counts[n+1]+=m;
            if(n==22){
                counts[24]+=m*(m-1)/2;
                for(int i=0;i<m;i++)for(int d:D){
                    int q=choices[i]+d;
                    counts[24]+=(!occ[q] && mark[q]!=tag);
                }
            }
            return;
        }
        if(n==23){
            for(int i=0;i<m;i++){
                unsigned touch=group;
                for(int d:D)if(occ[choices[i]+d]>0)touch|=comps[occ[choices[i]+d]-1];
                counts[24]+=touch==all;
            }
            return;
        }
        unsigned save[24];copy_n(comps,n,save);
        for(int a=0;a<m;a++){
            int q=choices[a];
            put(q);
            if(depth<3 && n<=13){
                State *child;
                #pragma omp critical(merge_counts)
                {child=new State(*this);}
                child->nodes=0;
                fill_n(child->counts,25,0);
                #pragma omp task firstprivate(child,depth)
                {
                    child->search(depth+1);
                    #pragma omp critical(merge_counts)
                    {
                        nodes+=child->nodes;
                        for(int j=0;j<25;j++)counts[j]+=child->counts[j];
                    }
                    delete child;
                }
            }else search(depth+1);
            pop();
            copy_n(save,n,comps);
            occ[q]=-1;
        }
        if(depth<3 && n<=12){
            #pragma omp taskwait
        }
        for(int a=0;a<m;a++)occ[choices[a]]=0;
    }
    void run(const Pattern &p){
        room=p.cap;
        for(int q:p.holes){
            occ[q]=-1;
            for(int k=0;k<3;k++)room-=!shadow[project(q,k)]++;
        }
        for(int q:p.holes)for(int d:D)if(!occ[q+d])put(q+d);
        if(n<=24 && room>=0)search();
    }
};
int main(int argc,char**argv){
    vector<Pattern> jobs;
    Pattern p;
    while(cin>>p.id>>p.parts>>p.h>>p.weight>>p.cap){
        p.holes.clear();
        for(int a=0,x,y,z;a<p.h;a++){
            if(!(cin>>x>>y>>z))return 2;
            p.holes.push_back(x+16+L*(y+16+L*(z+16)));
        }
        jobs.push_back(p);
    }
    std::reverse(jobs.begin(),jobs.end());
    #pragma omp parallel num_threads(12)
    #pragma omp single
    #pragma omp taskloop grainsize(1)
    for(int i=0;i<(int)jobs.size();i++){
        auto &p=jobs[i];
        auto s=new State;
        s->run(p);
        #pragma omp critical
        {
            cout<<p.id<<" "<<p.parts<<" "<<p.h<<" "<<p.weight<<" "<<s->nodes;
            for(int n=0;n<=24;n++)cout<<" "<<s->counts[n];
            cout<<endl;
        }
        delete s;
    }
}
