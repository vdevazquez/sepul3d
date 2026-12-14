/** Planta sobre una retícula fija de medio metro. La dirección del eje
 * horizontal coincide con la de la vista ortográfica superior del panel.
 * Se usan las suelas reales proyectadas sobre el plano, incluso en vuelo.
 */
const {max,min,abs,round,ceil,floor,hypot,sin,cos}=Math;
const ocre=[162,79,31],verde=[24,97,102],rumbo=[57,62,64];
export function huellas(w,h,o,yaw,pies,memoria,i){
 const n=2,W=w*n,H=h*n,cx=W/2,cy=H/2;
 const l=131*n,ca=cos(yaw),sa=sin(yaw),ox=o.position.x,oz=o.position.z;
 const proyectar=([x,z])=>[cx+l*((x-ox)*ca-(z-oz)*sa),cy+l*((x-ox)*sa+(z-oz)*ca)];
 const rgb=new Uint8ClampedArray(W*H*3);
 // Trazar las dos familias de líneas en las coordenadas del juego.
 for(let j=0,k=0;j<H;j++){
   const z=(j-cy)/l;
   for(let p=0;p<W;p++){
     const x=(p-cx)/l,u=2*(ox+x*ca+z*sa),v=2*(oz-x*sa+z*ca);
     const d=min(abs(u-round(u)),abs(v-round(v)))*l/2;
     const r=(j<2?63:0)+max(0,1.5-d)*14;
     rgb[k++]=234-r;rgb[k++]=229-r;rgb[k++]=215-r;
   }
 }
 function pintar(x,y,color,alpha){
   const k=(y*W+x)*3;
   for(let c=0;c<3;c++)rgb[k+c]+=(color[c]-rgb[k+c])*alpha;
 }
 function linea(a,b,color,alpha,grosor){
   const x0=max(0,floor(min(a[0],b[0])-grosor)),x1=min(W-1,ceil(max(a[0],b[0])+grosor));
   const y0=max(0,floor(min(a[1],b[1])-grosor)),y1=min(H-1,ceil(max(a[1],b[1])+grosor));
   const dx=b[0]-a[0],dy=b[1]-a[1],f=1/(dx*dx+dy*dy||1);
   for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
     const u=x-a[0],v=y-a[1],t=max(0,min(1,(u*dx+v*dy)*f));
     const r=(u-t*dx)**2+(v-t*dy)**2;
     if(r<=grosor*grosor)pintar(x,y,color,alpha);
   }
 }
 function poligono(p,color,alpha,borde=0){
   const izq=max(0,ceil(min(...p.map(a=>a[0])))),der=min(W-1,floor(max(...p.map(a=>a[0]))));
   if(izq>der)return;
   const arriba=max(0,ceil(min(...p.map(a=>a[1])))),abajo=min(H-1,floor(max(...p.map(a=>a[1]))));
   if(arriba>abajo)return;
   for(let y=arriba;y<=abajo;y++){
     const xx=[];
     for(let k=0;k<p.length;k++){
       const u=p[k],v=p[(k+1)%p.length];
       if((u[1]>y)!==(v[1]>y))xx.push(u[0]+(v[0]-u[0])*(y-u[1])/(v[1]-u[1]));
     }
     xx.sort((a,b)=>a-b);
     for(let k=1;k<xx.length;k+=2){
        const fin=min(der,floor(xx[k]));
        for(let x=max(izq,ceil(xx[k-1]));x<=fin;x++)pintar(x,y,color,alpha);
     }
   }
   if(borde)for(let k=0;k<p.length;k++)linea(p[k],p[(k+1)%p.length],color,1,borde);
 }
 for(const q of memoria){
    const t=(i-q.i)/96;
    if(t>=1)continue;
    poligono(q.planta.map(proyectar),q.lado?verde:ocre,.45*(1-t));
 }
 for(const q of pies){
   poligono(q.planta.map(proyectar),q.lado?verde:ocre,q.contacto?.94:.04,1.72);
 }
 // Rumbo del cuerpo medido en el eje del juego.
 const a=yaw-o.rotation.y,x=sin(a)*n,y=-cos(a)*n;
 const punta=(u,v)=>[cx+x*u-y*v,cy+y*u+x*v];
 poligono([punta(7.5,0),punta(-5,5),punta(-2,0),punta(-5,-5)],rumbo,.90,.48);
 const ret=Buffer.alloc(w*h*3);
 for(let j=0,r=0;j<h;j++)for(let x=0;x<w;x++){
   const k=3*((j*W+x)*2);
   for(let c=0;c<3;c++){
     const b=k+c;
     ret[r++]=(rgb[b]+rgb[b+3]+rgb[b+W*3]+rgb[b+W*3+3]+2)>>2;
   }
 }
 return ret;
}
