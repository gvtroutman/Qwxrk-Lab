// flood.cpp with its search tree split across processes. Nodes DEPTH cells beyond the
// walls are dealt out in turn. Shallower nodes are counted by part 0 only.
#include <algorithm>
#include <cstdlib>
#include <cassert>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
const int B=52,S=B*B*B,origin=18*(1+B+B*B);
const int dir[]={-B*B,B*B,-B,B,-1,1};
int encode(int x,int y,int z){return origin+x+B*y+B*B*z;}
int projection(int u,int k){
    if(k==0)return u/B;
    if(k==1)return (u%B)*B+u/(B*B);
    return u%(B*B);
}
const int DEPTH=5;
int part=0,parts_total=1;
struct Search {
    long long branch=0;
    int label[S]={};
    int solid[25],n=0,start,aircost=0,views[3][B*B]={},area=0,contacts=0;
    int color[S]={},seen[S]={},tag=0;
    long long fixed[25]={},rot[25]={},all[25]={};
    void view(int p,int delta){
        for(int k=0;k<3;k++){
            int &v=views[k][projection(p,k)];
            if(delta==1)area+=!v++;
            else area-=!--v;
        }
    }
    void add(int p){
        for(int d:dir)contacts+=color[p+d]==1;
        solid[n++]=p;color[p]=1;view(p,1);
    }
    void drop(){
        int p=solid[--n];
        color[p]=0;view(p,-1);
        for(int d:dir)contacts-=color[p+d]==1;
    }
    void visit(){
        if(n==start+DEPTH && branch++%parts_total!=part)return;
        int stamp=++tag,queue[25],cut[140],best[140],size=141,groups=0;
        for(int i=n-1;i>=0;i--){
            int p=solid[i];
            if(seen[p]==stamp)continue;
            int len=1,m=0;
            label[p]=1<<groups;queue[0]=p;seen[p]=stamp;groups++;
            for(int j=0;j<len;j++)for(int d:dir){
                int q=queue[j]+d;
                if(color[q]==1 && seen[q]!=stamp){seen[q]=stamp;label[q]=label[p];queue[len++]=q;}
                else if(color[q]==0)cut[m++]=q;
            }
            if(m<size){size=m;copy_n(cut,m,best);}
        }
        if(groups==1 && (n>=start+DEPTH || part==0))fixed[n]++;
        if(area+aircost+contacts-n+groups>49)return;
        if(n==23){
            for(int j=0;j<size;j++){
                int v=best[j];
                if(seen[v]==stamp)continue;
                seen[v]=stamp;
                int mask=0;
                for(int d:dir)if(color[v+d]==1)mask|=label[v+d];
                fixed[24]+=mask==(1<<groups)-1;
            }
            return;
        }
        if(n==22 && groups==1){
            int m=0;
            for(int j=0;j<size;j++){
                int v=best[j];
                if(seen[v]!=stamp){seen[v]=stamp;best[m++]=v;}
            }
            fixed[23]+=m;
            for(int j=0;j<m;j++){
                fixed[24]+=j;
                for(int d:dir){
                    int q=best[j]+d;
                    if(!color[q] && seen[q]!=stamp)fixed[24]++;
                }
            }
            return;
        }
        // The raw cut can repeat sites. Skip those forbidden by earlier siblings.
        int used[140],k=0;
        for(int j=size-1;j>=0;j--){
            int v=best[j];
            if(color[v])continue;
            add(v);visit();drop();
            color[v]=-1;used[k++]=v;
        }
        while(k)color[used[--k]]=0;
    }
};
int main(int argc,char** argv){
    if(argc==3){part=atoi(argv[1]);parts_total=atoi(argv[2]);}
    int id,parts,h,ng;
    while(cin>>id>>parts>>h>>ng){
        auto s=new Search;
        set<int> walls;
        for(int j=0;j<parts;j++){
            int count;cin>>count;
            set<pair<int,int>> lines;
            for(int i=0;i<count;i++){
                int x,y,z;cin>>x>>y>>z;
                int p=encode(x,y,z);
                s->color[p]=-1;s->view(p,1);
                for(int d:dir)walls.insert(p+d);
                for(int k=0;k<3;k++)lines.insert({k,projection(p,k)});
            }
            s->aircost+=lines.size();
        }
        for(int p:walls)if(!s->color[p])s->add(p);
        s->start=s->n;
        s->visit();
        cout<<id;
        for(auto x:s->fixed)cout<<" "<<x;
        cout<<endl;
        delete s;
    }
}
