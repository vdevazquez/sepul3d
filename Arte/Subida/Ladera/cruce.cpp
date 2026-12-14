// Intersección de rayos de comprobación con la geometría de las ramas y cada hoja.
// No sustituye la colisión del juego. Se utiliza el texel más próximo del calado.
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
struct P { double x,y,z;
 double at(int k) const {return k==0?x:k==1?y:z;}
 P operator+(P a)const{return{x+a.x,y+a.y,z+a.z};}
 P operator-(P a)const{return{x-a.x,y-a.y,z-a.z};}
 P operator*(double a)const{return{x*a,y*a,z*a};}
 double dot(P a)const{return x*a.x+y*a.y+z*a.z;}
 P cruz(P b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
struct T{P p[3];double uv[6];int tipo;};
struct Nodo{P bajo,alto;int left=-1,right=-1,i,j;};
class Bosque{
 std::vector<T> caras;
 std::vector<Nodo> n;
 int W;
 std::vector<unsigned char> alpha;
 int insertar(int i,int j){
  int k=n.size();n.push_back({});
  P lo{1e90,1e90,1e90},hi{-1e90,-1e90,-1e90};
  for(int f=i;f<j;f++)for(auto p:caras[f].p){
   lo.x=std::min(lo.x,p.x);lo.y=std::min(lo.y,p.y);lo.z=std::min(lo.z,p.z);
   hi.x=std::max(hi.x,p.x);hi.y=std::max(hi.y,p.y);hi.z=std::max(hi.z,p.z);
  }
  n[k].bajo=lo;n[k].alto=hi;n[k].i=i;n[k].j=j;
  if(j-i>10){
   P d=hi-lo;
   int a=(d.x>d.y?0:1);if(d.z>d.at(a))a=2;
   int h=(i+j)/2;
   std::nth_element(caras.begin()+i,caras.begin()+h,caras.begin()+j,[a](const T& x,const T& y){
     return (x.p[0]+x.p[1]+x.p[2]).at(a)<(y.p[0]+y.p[1]+y.p[2]).at(a);
   });
   int l=insertar(i,h),r=insertar(h,j);n[k].left=l;n[k].right=r;
  }
  return k;
 }
 void cerca(int k,P o,P d,P inv,double &t,int &tipo,double inicio)const{
    const auto &b=n[k];double a=inicio,r=t;
    for(int z=0;z<3;z++){
      double lo=(b.bajo.at(z)-o.at(z))*inv.at(z),hi=(b.alto.at(z)-o.at(z))*inv.at(z);
      a=std::max(a,std::min(lo,hi));r=std::min(r,std::max(lo,hi));if(a>r)return;
    }
    if(b.left>=0){
       cerca(b.left,o,d,inv,t,tipo,inicio);cerca(b.right,o,d,inv,t,tipo,inicio);return;
    }
    for(int i=b.i;i<b.j;i++){
      auto &f=caras[i];P e=f.p[1]-f.p[0],g=f.p[2]-f.p[0],p=d.cruz(g);
      double det=e.dot(p);if(std::abs(det)<1e-11)continue;
      P s=o-f.p[0];double u=s.dot(p)/det;if(u<0||u>1)continue;
      P q=s.cruz(e);double v=d.dot(q)/det;if(v<0||v+u>1)continue;
      double f0=g.dot(q)/det;if(f0<=inicio||f0>t)continue;
      if(f.tipo==1){
        int x=std::clamp(int(W*((1-u-v)*f.uv[0]+u*f.uv[2]+v*f.uv[4])),0,W-1);
        int y=std::clamp(int(W*((1-u-v)*f.uv[1]+u*f.uv[3]+v*f.uv[5])),0,W-1);
        if(alpha[x+W*y]<=86)continue;
      }
      t=f0;tipo=f.tipo;
    }
 }
public:
 Bosque(const P*p,const double*u,const int*c,int m,int w,const unsigned char*a):W(w),alpha(a,a+w*w){
    caras.resize(m);
    for(int j=0;j<m;j++){
      for(int k=0;k<3;k++)caras[j].p[k]=p[3*j+k];
      for(int k=0;k<6;k++)caras[j].uv[k]=u[6*j+k];
      caras[j].tipo=c[j];
    }
    insertar(0,m);
 }
 void medir(P p,P d,double inicio,double &fin,int &tipo)const{
    auto div=[](double a){return std::abs(a)>1e-16?1./a:(a<0?-1e18:1e18);};
    P inv{div(d.x),div(d.y),div(d.z)};tipo=0;cerca(0,p,d,inv,fin,tipo,inicio);
 }
};
extern "C" Bosque* crear(const P*p,const double*u,const int*c,int m,int w,const unsigned char*a){return new Bosque(p,u,c,m,w,a);}
extern "C" void rayos(Bosque*b,int M,const P*p,const P*d,double inicio,double*fin,int*tipo){
 for(int j=0;j<M;j++)b->medir(p[j],d[j],inicio,fin[j],tipo[j]);
}
extern "C" void liberar(Bosque*b){delete b;}
