/** Interrumpir la marcha guiada en 18 puntos, con el saco S2 y el ramal. */
import assert from 'node:assert/strict';
import {estado,World,bearing,L,wall,dist,banco,paso,guardar,T,bajoArco,techoPaso} from './banco.mjs';
function prueba(sentido){
 const d=structuredClone(estado),origen=sentido>0?154:181.5,fin=sentido>0?182:154;
 Object.assign(d,{lab:true,entry:-1,t:0});d.s.ramal=true;delete d.paseo;delete d.rondaLope;
 d.p=L.at(origen);d.a=d.yaw=bearing(d.p,L.at(origen+sentido*2));d.m=L.at(origen-sentido*1.8);d.ma=d.yaw;
 const w=new World(d),st=banco();
 const metros=[161.3,163.5,165.2,167.2,169.5,170.8,172.5,174.5,176.1];if(sentido>0)metros.reverse();
 w.startWalk(L,sentido,1.65,fin);
 const r=[];
 for(let i=0;i<30*60;i++){
  paso(w,st,60);
  if(!w.follow||!metros.length)break;
  const pk=L.near(d.p).m;
  if((pk-metros.at(-1))*sentido<0)continue;
  const objetivo=metros.pop();
  // Cada bifurcación reanuda el mismo estado de cámara de la ruta continua.
  const c=new World(structuredClone(d));
  c.startWalk(L,sentido,1.65,fin);
  for(const k of ['pan','panTarget','side','arm','camLead','slope','guiaPaso','ms','speed'])c[k]=w[k];
  c.vel=w.vel.slice();
  let ultimo=st.cam.position.clone(),salto=0,inicio=0,accion=0,dentroRadio=0,peligro=0;
  for(let j=0;j<68;j++){
   c.step(1/60,{y:j<29?1:0});
   assert.equal(c.follow,null);
   c.camera(1/60,false,false);
   const v=c.camera(0,false,false);
   const p=new T.Vector3(v.position[0],v.z,-v.position[1]),delta=ultimo.distanceTo(p);
   if(j===0)inicio=delta;
   if(delta>salto){salto=delta;accion=j}
   if(dist(v.position,c.data.m)<1.28)dentroRadio++;
   if(wall(v.position,.18,true,v.z)||bajoArco(v.position)&&v.z>techoPaso-.14)peligro++;
   ultimo=p;
  }
  r.push({sentido,objetivo,pk,inicio,salto,accion,dentroRadio,peligro});
 }
 return r;
}
const casos=[...prueba(-1),...prueba(1)];
console.table(casos.map(c=>Object.fromEntries(Object.entries(c).map(([k,v])=>[k,+v.toFixed(3)]))));
guardar('interrumpir',casos);
assert.equal(casos.length,18);
assert.ok(casos.every(x=>x.peligro===0&&Number.isFinite(x.salto)));
