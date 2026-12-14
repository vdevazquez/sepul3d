/** Rasterizador ortográfico para revisar la silueta y los apoyos en CPU.
 * Lee las mallas, colores, normales y transformaciones de las figuras.
 * Sin mapas, materiales de WebGL ni iluminación de la escena interactiva.
 */
import {T} from './modelo.mjs';
const {Vector3,Matrix3}=T;
const {sin,cos,min,max,sqrt,exp,abs,round,ceil,floor,pow}=Math;
const v=new Vector3(),q=new Vector3(),norm=new Matrix3();
const sombraLuz=[.397,-.232];
const gamma=x=>255*pow(max(0,min(1,x)),.454545);
export function lamina(ancho,alto,muestras=1) {
 const W=ancho*muestras,H=alto*muestras;
 const rgb=new Uint8ClampedArray(W*H*3),prof=new Float32Array(W*H),sombra=new Uint8Array(W*H);
 const partes=new WeakMap();
 function proyectar(o,r,ca,sa,sube,frente,a,altura,lateral,adelante) {
   const {position:p,color:color,normal:n}=o.geometry.attributes;
   let datos=partes.get(o);
   if(!datos||datos.x.length!==p.count){
      const nuevo=()=>new Float32Array(p.count);
      datos={x:nuevo(),y:nuevo(),z:nuevo(),R:nuevo(),G:nuevo(),B:nuevo(),sx:nuevo(),sy:nuevo()};
      partes.set(o,datos);
   }
   const {x,y,z,R,G,B,sx,sy}=datos;
   norm.getNormalMatrix(o.matrixWorld);
   for(let i=0;i<p.count;i++){
      v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld).sub(r.position);
      const fondo=sa*v.x+ca*v.z;
      x[i]=W*.5+a*(ca*v.x-sa*v.z);
      y[i]=altura-a*(frente*v.y-sube*fondo);
      z[i]=frente*fondo+sube*v.y;
      const ks=(v.y-lateral*v.x-adelante*v.z)/(1-lateral*sombraLuz[0]-adelante*sombraLuz[1]);
      const xx=v.x-ks*sombraLuz[0],zz=v.z-ks*sombraLuz[1];
      sx[i]=W*.5+a*(ca*xx-sa*zz);
      sy[i]=altura-a*(frente*(v.y-ks)-sube*(sa*xx+ca*zz));
      q.fromBufferAttribute(n,i).applyNormalMatrix(norm);
      const difusa=max(0,.69*q.y+.64*q.x-.34*q.z);
      const opuesta=max(0,-.55*q.x+.46*q.y+.69*q.z);
      const base=.41+.13*q.y+.49*opuesta;
      const mezcla=base+1.35*difusa;
      const brillo=.004+.006*max(0,q.y);
      R[i]=gamma(color.getX(i)*(mezcla*1.07)+brillo);
      G[i]=gamma(color.getY(i)*mezcla+brillo);
      B[i]=gamma(color.getZ(i)*(mezcla*.91+.08)+brillo);
   }
   return datos;
 }
 function triangulo(a,b,c,mem,huella) {
   const x=huella?mem.sx:mem.x,y=huella?mem.sy:mem.y;
   const ax=x[a],ay=y[a],bx=x[b],by=y[b],cx=x[c],cy=y[c];
   const bx0=bx-ax,by0=by-ay,cx0=cx-ax,cy0=cy-ay;
   const det=bx0*cy0-by0*cx0;
   if(abs(det)<1.e-6)return;
   const i0=max(0,ceil(min(ax,bx,cx))),i1=min(W-1,floor(max(ax,bx,cx)));
   const j0=max(0,ceil(min(ay,by,cy))),j1=min(H-1,floor(max(ay,by,cy)));
   const ix=cy0/det,iy=-cx0/det,jx=-by0/det,jy=bx0/det;
   const {R,G,B,z}=mem;
   for(let row=j0;row<=j1;row++){
      let i=ix*(i0-ax)+iy*(row-ay),j=jx*(i0-ax)+jy*(row-ay);
      for(let col=i0,k=row*W+i0;col<=i1;col++,k++,i+=ix,j+=jx){
         if(i<0||j<0||i+j>1)continue;
         if(huella){sombra[k]=1;continue}
         const w=1-i-j,d=z[a]*w+z[b]*i+z[c]*j;
         if(d<=prof[k])continue;
         prof[k]=d;
         rgb[3*k]=w*R[a]+i*R[b]+j*R[c];
         rgb[3*k+1]=w*G[a]+i*G[b]+j*G[c];
         rgb[3*k+2]=w*B[a]+i*B[b]+j*B[c];
      }
   }
 }
 function fondo(o,ca,sa,sube,frente,a,altura,lateral,adelante){
    const pies=o.userData.apoyos.map(n=>{
      const b=new Vector3(0,0,-.046).applyMatrix4(n.matrixWorld).sub(o.position);
      return [b.x,b.z,max(0,b.y-lateral*b.x-adelante*b.z)];
    });
    const [ix,iz,ih]=pies[0],[dx,dz,dh]=pies[1];
    const luzI=.52*exp(-ih*15),luzD=.52*exp(-dh*15);
    const za=frente*(lateral*ca-adelante*sa);
    const zb=sube-frente*(lateral*sa+adelante*ca);
    for(let j=0;j<H;j++){
      const dep=(j-altura)/a,claro=j/H;
      for(let i=0,k=j*W;i<W;i++,k++){
        if(prof[k]>-999)continue;
        const t=(i-W*.5)/a;
        const pp=(dep+za*t)/zb;
        const x=ca*t+sa*pp,z=ca*pp-sa*t;
        let l=1-.063*t*t-.07*claro;
        let tono=0;
        if(pp>-1.9&&zb>.015){
          const a0=(x+o.position.x)*2,b0=(z+o.position.z)*2;
          const patron=min(abs(a0-round(a0)),abs(b0-round(b0)));
          const rango=min(1,max(0,(pp+1.9)/1.07));
          l-=rango*(.036+.003*pp+.074*max(0,1-patron/.036));
          tono=rango;
          if(abs(t)<1.17&&abs(pp)<1.25){
             const tierra=.18*exp(-4.3*(x*x+z*z));
             const ci=luzI*exp(-63*(x-ix)**2-44*(z-iz)**2);
             const cd=luzD*exp(-63*(x-dx)**2-44*(z-dz)**2);
             const sombraLocal=sombra[k]?.245:0;
             l*=max(.25,1-tierra-ci-cd-sombraLocal);
          }
        }
        rgb[3*k]=(243-5*tono)*l;rgb[3*k+1]=(238-7*tono)*l;rgb[3*k+2]=(225-5*tono)*l;
      }
    }
 }
 function dibujar(o,{yaw=1.38,elevacion=.17,gx=0,gz=0,escala=.47,base=.882}={}){
    const ca=cos(yaw),sa=sin(yaw),sube=sin(elevacion),frente=cos(elevacion);
    const a=escala*H,altura=H*base;
    prof.fill(-1000);sombra.fill(0);
    o.updateMatrixWorld(true);
    o.traverseVisible(p=>{
       if(!p.geometry?.index||!p.geometry?.attributes.color)return;
       const mem=proyectar(p,o,ca,sa,sube,frente,a,altura,gx,gz);
       const I=p.geometry.index.array;
       for(let i=0;i<I.length;i+=3){
         triangulo(I[i],I[i+1],I[i+2],mem,false);
         triangulo(I[i],I[i+1],I[i+2],mem,true);
       }
    });
    fondo(o,ca,sa,sube,frente,a,altura,gx,gz);
    if(muestras===1)return Buffer.from(rgb.buffer);
    const linea=Buffer.alloc(ancho*alto*3);
    const K=1/(muestras*muestras);
    for(let j=0,n=0;j<alto;j++)for(let i=0;i<ancho;i++){
      let r=0,g=0,b=0;
      for(let v=0;v<muestras;v++)for(let u=0;u<muestras;u++){
         const k=3*((j*muestras+v)*W+i*muestras+u);
         r+=rgb[k];g+=rgb[k+1];b+=rgb[k+2];
      }
      linea[n++]=round(r*K);linea[n++]=round(g*K);linea[n++]=round(b*K);
    }
    return linea;
 }
 return dibujar;
}
export function pegar(union,W,origen,i,j,w,h) {
 for(let n=0;n<h;n++)origen.copy(union,3*((j+n)*W+i),3*n*w,3*(n+1)*w);
}
