/** Examina la separación cámara–mula sobre ejes de calle fuera del Azogue.
 * No usa escaleras. El animal conserva radio de paso y el perfil de 0,7 m
 * que inclina el lomo de la figura. No modifica ninguna partida guardada.
 */
import assert from 'node:assert/strict';
import {estado,World,C,bearing,offset,L,wall,dist,banco,paso,guardar,mula,sueloVisual,T,roads,path,move,onStairs,height,clear,clamp,nearObstacle} from './banco.mjs';
function recoger(){
 const total=[],d=structuredClone(estado),w=new World(d);
 d.lab=true;w.configure(false,true);w.updateNPCs();
 let muestras=0,via=0;
 for(const [nombre,tipo,puntos,puente,tunel,id] of roads){
  if(tipo==='steps'||puente||tunel||puntos.length<2)continue;
  const eje=path(puntos);
  if(!puntos.some(([x,y])=>Math.max(Math.abs(x),Math.abs(y))<153))continue;
  via++;
  for(let pk=.55;pk<=eje.length-.55;pk+=.25){
   const m=eje.at(pk);
   if(Math.max(...m.map(Math.abs))>146||dist(m,[0,75])<17)continue;
   if(onStairs(m)||wall(m,C.radioMula,true)||w.solid.some(o=>nearObstacle(m,o,C.radioMula)))continue;
   muestras++;
   const ang=bearing(eje.at(pk-.36),eje.at(pk+.36));
   for(const sentido of [-1,1]){
    const ma=ang+(sentido===1?0:Math.PI);
    const h=t=>height(offset(m,ma,t));
    const a=h(.35),b=h(-.35),z=h(0),pendiente=(a-b)/.7,curva=.5*(a+b)-z;
    if(pendiente<.15&&curva<.06)continue;
    const alza=curva+(1.89+.83*pendiente)/Math.hypot(1,pendiente);
    if(alza<1.98)continue;
    const despejado=[-.63,.63,1.35,1.91].every(q=>{
     const x=offset(m,ma,q);
     return dist(move(m,x,C.radioMula,true,w.solid,true),x)<.015&&!onStairs(x);
    });
    if(!despejado)continue;
    total.push({nombre,tipo,id,pk,sentido,m,ma,z,pendiente,curva,alza});
   }
  }
 }
 const elegidas=[];
 for(const a of total.sort((x,y)=>y.alza-x.alza)){
  if(elegidas.some(b=>dist(a.m,b.m)<.95))continue;
  elegidas.push(a);
  if(elegidas.length>=44)break;
 }
 return {elegidas,muestras,via,candidatas:total.length};
}
const {elegidas,muestras,via,candidatas}=recoger();
console.log({muestras,via,candidatas,seleccion:elegidas.length});
if(process.env.LISTA)console.table(elegidas.map(a=>[a.nombre||a.id,a.tipo,a.pk.toFixed(2),a.pendiente.toFixed(2),a.curva.toFixed(3),a.alza.toFixed(3)]));
const v=()=>new T.Vector3(),tri=new T.Triangle(),punto=v(),tope=v(),cerca=v(),ojo=v(),testigo=v(),cabeza=v();
function puntos(o){
 let alto=-Infinity,masAlta='',radio=0;
 const mallas=[];
 o.getObjectByName('Testera y cabezada').getWorldPosition(cabeza);
 o.traverseVisible(q=>{
  if(!q.isMesh)return;
  const p=q.geometry.attributes.position,xyz=[];
  for(let i=0;i<p.count;i++){
   punto.fromBufferAttribute(p,i).applyMatrix4(q.matrixWorld);
   if(punto.y>alto){alto=punto.y;masAlta=q.name;tope.copy(punto)}
   if(['Oreja','Testera y cabezada'].includes(q.name))radio=Math.max(radio,punto.distanceTo(cabeza));
   xyz.push(punto.clone());
  }
  mallas.push({xyz,caras:q.geometry.index.array,nombre:q.name});
 });
 return {alto:alto-o.position.y,masAlta,radio,mallas};
}
function distancia(mallas,cam){
 let min=Infinity,seccion,caras=0;
 for(const {xyz,caras:f,nombre} of mallas)for(let k=0;k<f.length;k+=3){
  tri.set(xyz[f[k]],xyz[f[k+1]],xyz[f[k+2]]);
  tri.closestPointToPoint(cam,cerca);caras++;
  const d=cam.distanceTo(cerca);
  if(d<min){min=d;seccion=nombre;testigo.copy(cerca)}
 }
 return {distancia:min,seccion,masCercano:testigo.toArray(),caras};
}
function ensayo(a){
 const d=structuredClone(estado),m=a.m,ma=a.ma;
 Object.assign(d,{lab:true,entry:-1,t:0,p:offset(m,ma,2.4),m,ma});d.s.ramal=false;delete d.paseo;delete d.rondaLope;
 d.s.sacos={S1:'corral',S2:'corral'};
 const w=new World(d),st=banco(),o=st.nodes.mula;
 w.configure(false,true);
 d.t=1;w.ms=0;st.pisadas.avanzar(w);o.updateMatrixWorld(true);
 const {alto,masAlta,radio,mallas}=puntos(o);
 const r={...a,alto,masAlta,radio,intentos:0,oculta:0,aprobadas:0,toques:0,cerca:0,visibles:0,filtradas:0,dinamica:0};
 for(const lateral of [0,.28,-.28,.6,-.6])for(const avance of [2.4,2.9,1.95]){
  const p=offset(offset(m,ma,avance),ma+Math.PI/2,lateral);
  if(onStairs(p)||wall(p,C.radioElvira,true)||w.solid.some(q=>nearObstacle(p,q,C.radioElvira)))continue;
  if(!clear(m,p,.15,true)||dist(move(m,p,C.radioElvira,true,w.solid),p)>.01)continue;
  d.p=p;
  const blancos=[[0,0],[.12,.06],[-.12,.23],[.28,0],[-.55,.28],[.5,.57]];
  for(const [delta,subir] of blancos){
  const objetivo=offset([tope.x,-tope.z],ma,delta),z=Math.max(tope.y,o.position.y+2.1205)+subir,lado=.26;
  const rayo=dist(p,objetivo),vertical=z-height(p)-1.38;
  if(rayo<=lado)continue;
  const fondo=Math.sqrt(rayo*rayo-lado*lado),largo=Math.hypot(fondo,vertical);
  const ang=bearing(objetivo,p)+Math.asin(lado/rayo);
  const pendiente=clamp((height(offset(p,ang,1.3))-height(p))/1.3,-.36,.34);
  const pitch=Math.atan2(vertical,fondo)+.48*pendiente;
  if(largo<1.15||largo>5.9||pitch<-.42||pitch>1.05)continue;
  r.intentos++;
  Object.assign(d,{a:ang,yaw:ang,pitch,zoom:largo});
  Object.assign(w,{camLead:0,side:lado,slope:pendiente,arm:1,pan:0,panTarget:0});
  w.camera(1/60,false,false);
  st.draw(w,1/60,false,true);const cam=st.view;
  const horizontal=dist(m,cam.position),alzada=cam.z-o.position.y;
  if(horizontal>=1.28||wall(cam.position,.18,true,cam.z))continue;
  if(alzada<2.12){r.oculta++;continue}
  r.aprobadas++;
  ojo.set(cam.position[0],cam.z,-cam.position[1]);
  const foto=distancia(mallas,ojo);
  const borde=ojo.distanceTo(cabeza);
  if(foto.distancia<1e-5)r.toques++;
  if(foto.distancia<.15)r.cerca++;
  if(o.visible){
   r.visibles++;
   if(foto.distancia<.15)r.dinamica++;
   r.libre=Math.min(r.libre??Infinity,foto.distancia);
  }else r.filtradas++;
  assert.equal(o.visible,borde>=.74);
  if(!r.peor||foto.distancia<r.peor.distancia){
   r.peor={...foto,p,yaw:ang,pitch,zoom:largo,camara:ojo.toArray(),horizontal,alzada,centroFrente:cabeza.toArray(),borde,visible:o.visible};
  }
  }
 }
 return r;
}
const casos=elegidas.map(ensayo);
const contar=k=>casos.reduce((n,r)=>n+(r[k]??0),0);
const validos=casos.filter(r=>r.peor).sort((a,b)=>a.peor.distancia-b.peor.distancia);
const resumen={muestras,via,candidatas,evaluadas:casos.length,utiles:validos.length,intentos:contar('intentos'),oculta:contar('oculta'),aprobadas:contar('aprobadas'),toques:contar('toques'),cerca:contar('cerca'),dinamica:contar('dinamica'),visibles:contar('visibles'),filtradas:contar('filtradas'),
 libre:Math.min(...validos.map(v=>v.libre??Infinity)),altoMaximo:Math.max(...validos.map(v=>v.alto)),radioMaximo:Math.max(...validos.map(v=>v.radio))};
console.log(resumen);
console.log('peor',validos[0]);
guardar('pendientes',{resumen,casos});
assert.ok(resumen.toques>0&&resumen.visibles>0&&resumen.libre>.15);
assert.equal(resumen.dinamica,0);
