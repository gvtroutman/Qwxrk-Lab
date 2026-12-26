#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <bit>
using namespace std;
constexpr int L=64,D[]={1,-1,L,-L,L*L,-L*L};
struct Pattern {int id,parts,h,weight,cap; vector<int> holes; int index; vector<array<int,10>> group;};
struct State {
    int8_t occ[L*L*L]={};
    int8_t shadow[3*L*L]={};
    int n=0,room=0; uint64_t stamp=0,mark[L*L*L]={};
    int cells[32];
    unsigned comps[32];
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
    const Pattern *job;
    int image(int p,const int *g){
        int v[]={p%L-24,p/L%L-24,p/(L*L)-24}, t=0;
        for(int j=2;j>=0;--j){
            int x=v[g[1+j]]*g[4+j]+g[7+j]+24;
            if(x<2||x>=L-2)return -1;
            t=t*L+x;
        }
        return t;
    }
    void search(){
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
        unsigned save[24];copy_n(comps,n,save);
        for(int a=0;a<m;a++){
            int q=choices[a];
            int old=n;
            bool ok=true;
            for(auto &g:job->group){
                int r=image(q,g.data());
                if(r<0 || occ[r]<0){ok=false;break;}
                if(occ[r]>0)continue;
                if(n==24){ok=false;break;}
                put(r);
            }
            if(ok && room>=0)search();
            while(n>old)pop();
            copy_n(save,n,comps);
            occ[q]=-1;
        }
        for(int a=0;a<m;a++)occ[choices[a]]=0;
    }
    void run(const Pattern &p){
        job=&p; room=p.cap;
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
            p.holes.push_back(x+24+L*(y+24+L*(z+24)));
        }
        int size; cin>>p.index>>size;p.group.resize(size);for(auto &g:p.group)for(auto &v:g)cin>>v;
        jobs.push_back(p);
    }
    std::reverse(jobs.begin(),jobs.end());
    #pragma omp parallel for schedule(dynamic) num_threads(6)
    for(int i=0;i<(int)jobs.size();i++){
        auto &p=jobs[i];
        auto s=new State;
        s->run(p);
        #pragma omp critical
        {
            cout<<p.id<<" "<<p.parts<<" "<<p.h<<" "<<p.weight<<" "<<s->nodes;
            for(int n=0;n<=24;n++)cout<<" "<<s->counts[n];
            cout<<" "<<p.index;
            cout<<endl;
        }
        delete s;
    }
}
