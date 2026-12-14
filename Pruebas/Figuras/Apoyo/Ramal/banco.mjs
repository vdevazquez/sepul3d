/** Banco Node de los personajes y los diez tramos de ramal de Stage.
 * Requiere Node 24. Conserva World, Stage.draw y la cámara del proyecto.
 * No crea canvas, ortofoto, luz, tarjeta de vídeo ni geometría de calles.
 */
import {createRequire,registerHooks} from 'node:module';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const web=new URL('../../../../PrototipoWeb/',import.meta.url),f=n=>new URL(n,web);
export const T=createRequire(f('package.json'))('three');
const V=()=>new T.Vector3(),Q=()=>new T.Quaternion();
export const previo=process.env.ANTES==='1';
const archivoMotor=process.env.MOTOR||(previo?new URL('motorPrevio.js.txt',import.meta.url):f('motor.js'));
const escena=previo?new URL('escenaPrevia.js.txt',import.meta.url):f('escena.js');
const sha=r=>createHash('sha256').update(readFileSync(r)).digest('hex');
const paisaje=readFileSync(f('paisaje.js'),'utf8').match(/^export const world=.*$/m)[0];
const partida=process.env.PARTIDA||new URL('../../../Mision/Partidas/05_Camino_del_Trigo.json',import.meta.url);
export const estado=JSON.parse(readFileSync(partida));
const hooks=registerHooks({load(url,ctx,siguiente){
 if(url===f('paisaje.js').href)return {format:'module',shortCircuit:true,
  source:"import * as T from 'three';import {height} from './geo.js';export function landscape(){};"+paisaje};
 if(previo&&url===f('escena.js').href)return {format:'module',shortCircuit:true,source:readFileSync(escena,'utf8')};
 if((previo||process.env.MOTOR)&&url===f('motor.js').href)return {format:'module',shortCircuit:true,source:readFileSync(archivoMotor,'utf8')};
 if(process.env.FIGURAS&&url===f('figuras.js').href)return {format:'module',shortCircuit:true,source:readFileSync(process.env.FIGURAS,'utf8')};
 return siguiente(url,ctx);
}});
export const {World,C,bearing,spawn,comienzo,people,offset}=await import(f('motor.js'));
export const {main,pasoLab:L,wall,dist,feet,techoPaso,bajoArco,centros,roads,parts,path,move,onStairs,height,clear,clamp,nearObstacle}=await import(f('geo.js'));
const {Stage}=await import(f('escena.js'));
const {pisadas}=await import(f('pisadas.js'));
const {enElAire}=await import(f('semillas.js'));
export const {persona,mula,objeto,sueloVisual}=await import(f('figuras.js'));
hooks.deregister();
globalThis.innerWidth=1280;globalThis.innerHeight=720;
const firmas={motor:sha(archivoMotor),figuras:sha(process.env.FIGURAS||f('figuras.js')),escena:sha(escena),pisadas:sha(f('pisadas.js')),
 geo:sha(f('geo.js')),partida:sha(partida),azogue:sha(f('../Arte/Geometria/azogue_pies.json'))};
export function guardar(nombre,casos){
 assert.equal(firmas.motor,sha(archivoMotor),'Ha cambiado el código del motor durante la prueba');
 const datos={firmas,node:process.version,three:T.REVISION,medidas:'Distancias en metros. Giros en grados. Cuadros numerados desde cero. Tiempo en segundos.',
  coordenadas:'Coordenadas locales E−437250, N−4572050 en EPSG 25830. Metros de eje sobre pasoLab.',casos};
 writeFileSync(process.env.SALIDA||new URL(nombre+'.json',import.meta.url),JSON.stringify(datos,null,2)+'\n');
}
export function banco(gentle=false) {
 const nodes={elvira:persona('elvira'),mula:mula()},scene=new T.Scene();
 const cord=Array.from({length:10},()=>new T.Mesh(new T.CylinderGeometry(.012,.012,1,6)));
 scene.add(...Object.values(nodes),...cord);
 return Object.assign(Object.create(Stage.prototype),{nodes,scene,cord,caida:enElAire(scene),pisadas:pisadas(nodes),cabeza:nodes.mula.getObjectByName('Testera y cabezada'),centroCabeza:V(),opt:{gentle},cam:new T.PerspectiveCamera(C.fovVertical,16/9,.052,740),
  flight(){},light(){},labels:{ines:{}},shadows:{},angles:{},marker:new T.Object3D(),
  ahorro(){},renderizar(){scene.updateMatrixWorld(true)},renderer:{render(){scene.updateMatrixWorld(true)}}});
}
export function paso(w,st,hz,entrada={}) {
 const dt=1/hz;
 w.step(dt,entrada);
 st.pisadas.avanzar(w);
 w.camera(dt,false,st.opt.gentle);
 st.draw(w,dt,false,true);
}
// El cilindro de cada tramo se prolonga 1,5 mm por cada extremo.
const a=V(),b=V(),q=V();
export function ramal(st,r,pico){
 if(!st.cord[0].visible)return;
 r.ramal++;
 for(const [i,c] of st.cord.entries()) {
  const pos=.5-.0015/c.scale.y;
  a.set(0,-pos,0).applyMatrix4(c.matrixWorld);
  if(i)pico('union',a.distanceTo(b));
  else pico('mano',a.distanceTo(st.nodes.elvira.userData.agarre.getWorldPosition(q)));
  b.set(0,pos,0).applyMatrix4(c.matrixWorld);
 }
 pico('anilla',b.distanceTo(st.nodes.mula.userData.agarre.getWorldPosition(q)));
}
export function apoyos(){
 return {prev:[],cuadros:0,apoyos:0,pares:0,deslizamientos:0,puntos:0,picos:{}};
}
export function maximo(r,marca){
 return (k,v,min=false,detalle)=>{
  if(r[k]===undefined||(min?v<r[k]:v>r[k])){
   assert.ok(Number.isFinite(v));
   r[k]=v;r.picos[k]={...marca(),detalle};
  }
 };
}
const punto=V();
function cota(v){return v.y-sueloVisual([v.x,-v.z])}
export function pisar(figura,r,marca){
 if(!figura.visible){r.prev.length=0;return}
 const pico=maximo(r,marca);
 r.cuadros++;
 for(const [k,p] of figura.userData.apoyos.entries()){
  const pos=p.getWorldPosition(V()),q=p.getWorldQuaternion(Q());
  const apoyo=p.userData.vuelo<=1e-6,ant=r.prev[k];
  if(ant){
   const delta=pos.distanceTo(ant.pos);
   pico('traslacion',delta,false,k);
   if(apoyo&&ant.apoyo){
    r.pares++;pico('deriva',delta,false,k);pico('giro',q.angleTo(ant.q)*180/Math.PI,false,k);
    if(delta>.00001)r.deslizamientos++;
   }
  }
  if(apoyo){
   r.apoyos++;
   const a=p.geometry.attributes.position,n=p.userData.n;
   let bajo=Infinity;
   for(let j=0;j<n;j++){
    const u=(j+1)%n;
    punto.fromBufferAttribute(a,j).applyMatrix4(p.matrixWorld);
    bajo=Math.min(bajo,cota(punto));
    punto.set(.5*(a.getX(j)+a.getX(u)),0,.5*(a.getZ(j)+a.getZ(u))).applyMatrix4(p.matrixWorld);
    bajo=Math.min(bajo,cota(punto));
   }
   bajo=Math.min(bajo,cota(pos));
   r.puntos+=2*n+1;
   if(p.userData.testigoMundo){
    bajo=Math.min(bajo,cota(punto.fromArray(p.userData.testigoMundo)));
    r.puntos++;
   }
   pico('apoyo',Math.abs(bajo),false,k);
  }
  r.prev[k]={pos,q,apoyo};
 }
}
export function registro(){
 return {muestras:0,oculta:0,ramal:0,borrada:[],picos:{},cascos:apoyos(),botas:apoyos()};
}
export function revisar(st,w,r,i){
 const d=w.data,marca=()=>({i,t:d.t,pkElvira:L.near(d.p).m,pkMula:L.near(d.m).m,
  p:d.p,q:d.m,rumbo:d.ma,v:w.speed,velMula:w.ms});
 const pico=maximo(r,marca);
 r.muestras++;
 const cam=st.view.position,sep=dist(cam,d.m);
 pico('camara',sep,true,[st.view.arm,cam,st.view.z]);
 if(!st.nodes.mula.visible){
  r.oculta++;
  const tramo=r.borrada.at(-1),m=L.near(d.p).m;
  if(tramo?.fin===i-1){tramo.fin=i;tramo.pkFin=m}
  else r.borrada.push({inicio:i,fin:i,pkInicio:m,pkFin:m});
 }
 ramal(st,r,pico);
 pisar(st.nodes.mula,r.cascos,marca);pisar(st.nodes.elvira,r.botas,marca);
 return pico;
}
export function cerrar(r){
 for(const tipo of ['cascos','botas']){
  const z=r[tipo];
  z.inicios=z.apoyos-z.pares;
  delete z.prev;
 }
 return r;
}
