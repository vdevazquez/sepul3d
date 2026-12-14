/** Distancia en planta entre las mallas y los dos polígonos de las jambas.
 * Se conservan las esquinas de la segunda jamba, incluida su concavidad.
 */
import {T,feet,techoPaso,bajoArco,wall,sueloVisual} from './banco.mjs';
const aristas=feet.flatMap((p,k)=>p.map(([x,y],i)=>{
 const [u,v]=p[(i+1)%p.length],a=u-x,b=v-y;
 return {x,y,a,b,r:1/(a*a+b*b),k};
}));
const cache=new WeakMap();
function datos(geo){
 if(cache.has(geo))return cache.get(geo);
 const p=geo.attributes.position,n=p.count,indices=geo.index?.array;
 const parejas=new Set(),lado=[];
 function anadir(i,j){
  if(i===j)return;
  if(i>j)[i,j]=[j,i];
  const k=i*n+j;
  if(!parejas.has(k)){parejas.add(k);lado.push(i,j)}
 }
 for(let i=0;i<(indices?.length??n);i+=3){
  const u=indices?indices[i]:i,v=indices?indices[i+1]:i+1,w=indices?indices[i+2]:i+2;
  anadir(u,v);anadir(v,w);anadir(w,u);
 }
 const ax=new Float64Array(n),ay=new Float64Array(n),az=new Float64Array(n),dist=new Float64Array(n);
 const s={p,ax,ay,az,dist,lados:Uint32Array.from(lado)};
 cache.set(geo,s);return s;
}
export function medirMalla(m,stats,pico,nombre=m.name){
 const {p,ax,ay,az,dist,lados}=datos(m.geometry),e=m.matrixWorld.elements;
 let mejor=Infinity,lado=-1,punto='',alto=-Infinity,altoTotal=-Infinity;
 let px,py,qx,qy;
 for(let i=0;i<p.count;i++){
  const u=p.getX(i),v=p.getY(i),w=p.getZ(i);
  const x=ax[i]=e[0]*u+e[4]*v+e[8]*w+e[12];
  const y=ay[i]=-e[2]*u-e[6]*v-e[10]*w-e[14];
  const z=az[i]=e[1]*u+e[5]*v+e[9]*w+e[13];
  if(z>altoTotal)altoTotal=z;
  if(z>techoPaso-1&&z>alto&&bajoArco([x,y]))alto=z;
  let mascara=0,distancia=Infinity,k0,bx,by;
  for(const a of aristas){
   const u=x-a.x,v=y-a.y;
   if((v<0)!==(v<a.b)&&u<a.a*v/a.b)mascara^=1<<a.k;
   const t=Math.max(0,Math.min(1,(u*a.a+v*a.b)*a.r));
   const h=(u-a.a*t)**2+(v-a.b*t)**2;
   if(h<distancia){distancia=h;k0=a.k;bx=a.x+a.a*t;by=a.y+a.b*t}
  }
  dist[i]=Math.sqrt(distancia);
  if(mascara)stats.dentro++;
  const d=mascara?-dist[i]:dist[i];
  if(d<mejor){mejor=d;lado=k0;punto='vértice';px=x;py=y;qx=bx;qy=by}
 }
 stats.vertices+=p.count;
 stats.aristas+=lados.length/2;
 // Distancia entre segmentos. El mínimo está en un extremo o en un cruce.
 // Para cada arista se usa la desigualdad triangular antes de revisar la jamba.
 // Si hay vértices interiores se conserva la mayor penetración de vértice.
 if(mejor>0)for(let k=0;k<lados.length;k+=2){
  const i=lados[k],j=lados[k+1],x=ax[i],y=ay[i],dx=ax[j]-x,dy=ay[j]-y;
  const r2=dx*dx+dy*dy;
  const margen=Math.max(dist[i],dist[j])-mejor;
  if(r2<1e-20||margen>0&&margen*margen>r2)continue;
  for(const a of aristas){
   const u=a.x-x,v=a.y-y;
   const f=(u*dx+v*dy)/r2;
   if(f>0&&f<1){
    const d2=(u-f*dx)**2+(v-f*dy)**2;
    if(d2<mejor*mejor){mejor=Math.sqrt(d2);lado=a.k;punto='arista';px=x+f*dx;py=y+f*dy;qx=a.x;qy=a.y}
   }
   const det=dx*a.b-dy*a.a;
   if(Math.abs(det)>1e-16){
    const t=(u*a.b-v*a.a)/det;
    if(t<0||t>1)continue;
    const s=(u*dy-v*dx)/det;
    if(s>=0&&s<=1){mejor=0;lado=a.k;punto='cruce';px=qx=x+t*dx;py=qy=y+t*dy;stats.cruces++}
   }
  }
  if(mejor===0)break;
 }
 const marca={nombre,lado,punto,origen:[px,py],jamba:[qx,qy]};
 if(nombre==='Ramal'){
  pico('cuerda',mejor,true,marca);return;
 }
 if(alto>-Infinity)pico('vertical',techoPaso-alto,true,nombre);
 pico('verticalGlobal',techoPaso-altoTotal,true,nombre);
 pico('malla',mejor,true,marca);
 pico(nombre.startsWith('Saco')?nombre:'cuerpo',mejor,true,marca);
}
export function proyectar(figura){
 const partes=[];
 figura.traverseVisible(o=>{
  if(!o.isMesh)return;
  const {p,ax,ay}=datos(o.geometry);
  const xy=new Float64Array(p.count*2);
  for(let i=0;i<p.count;i++){xy[2*i]=ax[i];xy[2*i+1]=ay[i]}
  partes.push({nombre:o.name,xy,caras:o.geometry.index.array});
 });
 return partes;
}
// Control independiente de la retirada de la mula durante el giro de cámara.
// La geometría está transformada a ejes de planta. Three.js usa X, Z, −Y.
const cara=new T.Triangle(),punto=new T.Vector3(),rayo=new T.Raycaster();
const dir=new T.Vector3(),testigo=new T.Vector3();
export function lente(st,animal,r,pico,i,pk){
 const ojo=st.cam.position,partes=[];
 animal.traverseVisible(o=>{
  if(!o.isMesh)return;
  partes.push(o);
  const {ax,ay,az}=datos(o.geometry),I=o.geometry.index.array;
  const puntoDe=(p,i)=>p.set(ax[i],az[i],-ay[i]);
  let menor=Infinity;
  for(let i=0;i<I.length;i+=3){
   puntoDe(cara.a,I[i]);puntoDe(cara.b,I[i+1]);puntoDe(cara.c,I[i+2]);
   cara.closestPointToPoint(ojo,punto);
   const d=punto.distanceToSquared(ojo);
   if(Number.isFinite(d)&&d<menor)menor=d;
  }
  if(menor<Infinity)pico('lente',Math.sqrt(menor),true,o.name);
 });
 const s=r.encuadre??={muestras:0,cabeza:0,torso:0,pieIzquierdo:0,pieDerecho:0,juntos:0,oclusiones:{}};
 s.muestras++;
 if(s.previa)pico('saltoVista',ojo.distanceTo(s.previa));
 if(!s.previa)Object.defineProperty(s,'previa',{value:new T.Vector3(),enumerable:false});
 s.previa.copy(ojo);
 const xy=[ojo.x,-ojo.z];
 pico('cotaCamara',ojo.y-sueloVisual(xy),true);
 if(wall(xy,.18,true,ojo.y)||bajoArco(xy)&&ojo.y>techoPaso-.14)s.intrusiones=(s.intrusiones||0)+1;
 const tapados=[];
 const el=st.nodes.elvira;
 for(const [k,obj,h] of [['cabeza',el,1.58],['torso',el,1.08],['pieIzquierdo',el.userData.apoyos[0],.035],
                          ['pieDerecho',el.userData.apoyos[1],.035]]){
  obj.getWorldPosition(testigo);testigo.y+=h;
  punto.copy(testigo).project(st.cam);
  pico('margen',Math.min(640*(1-Math.abs(punto.x)),360*(1-Math.abs(punto.y))),true,k);
  dir.subVectors(testigo,ojo);
  rayo.near=.052;rayo.far=dir.length();
  rayo.set(ojo,dir.normalize());
  const primer=rayo.intersectObjects(partes,false)[0];
  if(!primer)continue;
  s[k]++;tapados.push(k);
  const tramos=s.oclusiones[k]??=[],u=tramos.at(-1);
  if(u?.fin===i-1){u.fin=i;u.hasta=pk}
  else tramos.push({inicio:i,fin:i,desde:pk,hasta:pk,objeto:primer.object.name});
 }
 if(tapados.includes('cabeza')&&tapados.includes('torso'))s.juntos++;
}
