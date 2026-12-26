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
    int target;
    bool search(){
        unsigned all=(1u<<n)-1,group=comps[0];
        if(group==all)return true;
        if(n>=target || room<0)return false;
        for(unsigned rest=all^group;rest;){
            unsigned c=comps[countr_zero(rest)];
            if(popcount(c)<popcount(group))group=c;
            rest^=c;
        }
        int choices[144],m=0;
        auto tag=++stamp;
        for(unsigned b=group;b;b&=b-1){
            int p=cells[countr_zero(b)];
            for(int d:D)if(!occ[p+d] && mark[p+d]!=tag){
                mark[p+d]=tag;choices[m++]=p+d;
            }
        }
        auto score=[&](int p){
            unsigned mask=0;
            for(int d:D)if(occ[p+d]>0)mask|=comps[occ[p+d]-1];
            return popcount(mask);
        };
        stable_sort(choices,choices+m,[&](int a,int b){return score(a)>score(b);});
        unsigned save[24];copy_n(comps,n,save);
        for(int j=0;j<m;j++){
            int q=choices[j];
            put(q);
            if(search())return true;
            pop();copy_n(save,n,comps);occ[q]=-1;
        }
        for(int j=0;j<m;j++)occ[choices[j]]=0;
        return false;
    }
    void run(const Pattern &p){
        room=p.cap;
        for(int q:p.holes){
            occ[q]=-1;
            for(int k=0;k<3;k++)room-=!shadow[project(q,k)]++;
        }
        for(int q:p.holes)for(int d:D)if(!occ[q+d])put(q+d);
        if(!search() || n!=target)throw runtime_error("invalid witness");
        cout<<p.id;
        for(int i=0;i<n;i++){
            int q=cells[i];
            cout<<" "<<q%L-16<<" "<<q/L%L-16<<" "<<q/(L*L)-16;
        }
        cout<<endl;
    }
};
int main(){
    Pattern p;
    while(cin>>p.id>>p.parts>>p.h>>p.weight>>p.cap){
        p.holes.clear();
        for(int j=0,x,y,z;j<p.h;j++){
            cin>>x>>y>>z;
            p.holes.push_back(x+16+L*(y+16+L*(z+16)));
        }
        auto s=new State;
        cin>>s->target;
        s->run(p);delete s;
    }
}
