// Muestreo de visibilidad en CPU sobre triángulos opacos en ambos sentidos.
// Se recorta el plano cercano en el espacio de cámara antes de proyectar.
// Distancia proyectiva y atribución calculadas directamente en cada muestra.
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <vector>
#include <limits>
struct Punto {double x,y,z;};
struct Tri {double v[9];};
struct Cara {int a,b;};
using std::max;
using std::min;
extern "C" void evaluar(int n,const Tri *t,const int *indice,int ancho,int alto,
                         const double *cam,double foco,double cerca,double lejos,
                         int *id,double *inv) {
    std::fill(id,id+ancho*alto,0);
    std::fill(inv,inv+ancho*alto,0.);
    const double ex=ancho*.5,ey=alto*.5;
    const double hx=ex/foco,hy=ey/foco;
    for(int k=0;k<n;++k){
        Punto p[3];
        int cumple=0,todo=63;
        for(int i=0;i<3;i++){
            const double x=t[k].v[i*3]-cam[0],y=t[k].v[i*3+1]-cam[1],z=t[k].v[i*3+2]-cam[2];
            const double u=x*cam[3]+y*cam[4]+z*cam[5];
            const double v=x*cam[6]+y*cam[7]+z*cam[8];
            const double w=x*cam[9]+y*cam[10]+z*cam[11];
            p[i]={u,v,w};
            cumple+=(w>=cerca);
            todo &= (w<cerca) | (w>lejos)<<1 | (u< -hx*w)<<2 | (u>hx*w)<<3 | (v< -hy*w)<<4 | (v>hy*w)<<5;
        }
        if(todo||!cumple)continue;
        Punto q[4];int m=0;
        for(int i=0;i<3;i++){
            Punto a=p[i],b=p[(i+1)%3];
            if(a.z>=cerca)q[m++]=a;
            if((a.z>=cerca)!=(b.z>=cerca)){
                double l=(cerca-a.z)/(b.z-a.z);
                q[m++]={a.x+(b.x-a.x)*l,a.y+(b.y-a.y)*l,cerca};
            }
        }
        for(int i=0;i<m;i++){
            double iw=1./q[i].z;
            q[i]={q[i].x*iw*foco+ex,ey-q[i].y*iw*foco,iw};
        }
        for(int i=2;i<m;i++){
            const Punto a=q[0],b=q[i-1],c=q[i];
            int x0=max(0,int(ceil(min({a.x,b.x,c.x})-.5)));
            int x1=min(ancho-1,int(floor(max({a.x,b.x,c.x})-.5)));
            int y0=max(0,int(ceil(min({a.y,b.y,c.y})-.5)));
            int y1=min(alto-1,int(floor(max({a.y,b.y,c.y})-.5)));
            if(x0>x1||y0>y1)continue;
            double ux=b.x-a.x,uy=b.y-a.y,vx=c.x-a.x,vy=c.y-a.y,D=ux*vy-vx*uy;
            if(fabs(D)<1.e-14)continue;
            for(int y=y0;y<=y1;++y){
                double l0=((x0+.5-a.x)*vy-(y+.5-a.y)*vx)/D;
                double l1=((y+.5-a.y)*ux-(x0+.5-a.x)*uy)/D;
                for(int x=x0;x<=x1;++x,l0+=vy/D,l1-=uy/D){
                    if(l0< -1.e-10||l1< -1.e-10||l0+l1>1.+1.e-10)continue;
                    double z=a.z+l0*(b.z-a.z)+l1*(c.z-a.z);
                    int idx=y*ancho+x;
                    if(z>inv[idx]&&z*lejos>=1.){
                        inv[idx]=z;id[idx]=indice[k];
                    }
                }
            }
        }
    }
}
