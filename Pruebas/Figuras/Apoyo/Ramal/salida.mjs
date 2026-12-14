/** Primer arranque de la mula antes de entrar al paso y al salir. */
import assert from 'node:assert/strict';
import {estado,World,bearing,L,banco,paso,registro,revisar,cerrar,guardar} from './banco.mjs';
function prueba(sentido,origen,hz){
 const d=structuredClone(estado),fin=sentido>0?182:154;
 Object.assign(d,{lab:true,entry:-1,t:0});d.s.ramal=true;delete d.paseo;delete d.rondaLope;
 d.p=L.at(origen);d.a=d.yaw=bearing(d.p,L.at(origen+sentido*2));d.m=L.at(origen-sentido*1.8);d.ma=d.yaw;
 const w=new World(d),st=banco();
 w.startWalk(L,sentido,1.65,fin);
 const r={sentido,hz,origen,pkMula:origen-sentido*1.8,enAire:0,...registro()};
 const arranque=[];
 for(let i=0;i<1.5*hz;i++){
  const prev=r.cascos.prev.slice(),anterior=d.m;
  paso(w,st,hz);
  const x=d.m[0]-anterior[0],z=anterior[1]-d.m[1],l=Math.hypot(x,z);
  const pico=revisar(st,w,r,i);
  const cascos=r.cascos.prev;
  if(!cascos.length)continue;
  const n=cascos.filter(a=>a.apoyo).length;
  if(!n)r.enAire++;
  let retrocede=0,deriva=0;
  if(prev.length)for(let k=0;k<4;k++){
   const p=cascos[k].pos,q=prev[k].pos;
   if(cascos[k].apoyo&&prev[k].apoyo)deriva=Math.max(deriva,p.distanceTo(q));
   if(l<1e-6||cascos[k].apoyo||prev[k].apoyo)continue;
   retrocede=Math.max(retrocede,-((p.x-q.x)*x+(p.z-q.z)*z)/l);
  }
  pico('retrocesoEnVuelo',retrocede);
  if(origen===181.5&&hz===60)arranque.push([i,d.t,w.ms,n,deriva,retrocede]);
 }
 const out=cerrar(r);
 if(arranque.length)out.arranque={campos:['cuadro','s','velocidad_m_s','cascosEnTierra','deriva_m','retrocesoEnVuelo_m'],filas:arranque};
 return out;
}
const pruebas=[];
for(const hz of [30,60,120])for(const sentido of [-1,1]){
 for(const pk of sentido<0?[181.5,179,174,166,163]:[154,158,162,165,170])pruebas.push(prueba(sentido,pk,hz));
}
const max=(f)=>Math.max(...pruebas.map(f)),suma=(f)=>pruebas.reduce((n,p)=>n+f(p),0);
console.log({cuadros:suma(r=>r.muestras),sinApoyo:suma(r=>r.enAire),noDibujada:suma(r=>r.oculta),
 deslizamientos:suma(r=>r.cascos.deslizamientos),retroceso:max(r=>r.retrocesoEnVuelo??0),alcance:max(r=>r.cascos.traslacion),
 deriva:max(r=>r.cascos.deriva),giro:max(r=>r.cascos.giro),separacion:max(r=>r.cascos.apoyo)});
guardar('salida',pruebas);
for(const p of pruebas){
 assert.ok(p.cascos.apoyo<1e-5);
 if(!process.env.DIAGNOSTICO){
  assert.ok(p.cascos.deriva<1e-5);assert.equal(p.enAire,0);
 }
}
