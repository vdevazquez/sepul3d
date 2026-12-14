/** Suelta y nueva toma a pie, en la ruta normal y en la salida de la puerta. */
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {estado,World,spawn,bearing,L,main,dist,banco,paso,registro,revisar,cerrar,guardar,techoPaso} from './banco.mjs';
import {medirMalla,lente} from './distancia.mjs';
function prueba(sentido,retomar,gentle,hz=60){
 const vuelta=sentido===-1;
 const dt=1/hz,d=sentido?structuredClone(estado):spawn();
 const r={sentido,vuelta,retomar,gentle,hz,acciones:[],cruces:[],atado:0,ocultaAtada:0,...registro()};
 const st=banco(gentle);
 const origen=st.nodes.mula.getObjectByName('Oreja');
 const vertices=origen.geometry.attributes.position;
 let punta=0;
 for(let j=1;j<vertices.count;j++)if(vertices.getY(j)>vertices.getY(punta))punta=j;
 const puntaLocal=origen.position.clone().fromBufferAttribute(vertices,punta);
 const huella=createHash('sha256');
 let base,extremo,yaw;
 let w;
 if(sentido){
  const origen=vuelta?181.5:154,fin=vuelta?154:182;
  Object.assign(d,{lab:true,entry:-1,t:0});d.s.ramal=true;delete d.paseo;delete d.rondaLope;
  d.p=L.at(origen);d.a=d.yaw=bearing(d.p,L.at(origen+sentido*2));d.m=L.at(origen-sentido*1.8);d.ma=d.yaw;
  w=new World(d);w.startWalk(L,sentido,1.65,fin);
 }else{
  w=new World(d);w.camera(dt,false,gentle);
  d.lab=true;d.entry=8.24;d.m=main.at(d.entry);d.ma=1.28;
  w.configure(false,true);w.updateNPCs();w.startWalk(main);
 }
 const inicioSuelta=sentido?12*hz:47*hz;
 let ultima;
 for(let i=0;i<(sentido?30:75)*hz;i++){
  function actuar(accion){
   const q=w.act('mula',accion);
   r.acciones.push({accion,i,t:i/hz,ok:q.ok,texto:q.texto,d:dist(d.p,d.m),pk:L.near(d.p).m});
  }
  if(!sentido&&i===55)actuar('tomar');
  if(i===inicioSuelta)actuar('soltar');
  if(retomar&&i===inicioSuelta+hz/2)actuar('tomar');
  const entrada=!sentido&&i>=2880&&i<3000?{turn:i<2940?.73:-.73,look:true}:{};
  paso(w,st,hz,entrada);
  const pico=revisar(st,w,r,i);
  huella.update(JSON.stringify([i,d.p,d.m]));
  const actual=origen.getWorldPosition(st.cam.position.clone());
  const alta=puntaLocal.clone().applyMatrix4(origen.matrixWorld);
  const a=r.acciones.at(-1),delta=i-a?.i;
  if(base){
   const angular=Math.abs(Math.atan2(Math.sin(d.ma-yaw),Math.cos(d.ma-yaw)))*180/Math.PI;
   const movimiento=actual.distanceTo(base),punta=alta.distanceTo(extremo);
   pico('oreja',movimiento);pico('puntaOreja',punta);pico('cambioRumbo',angular);
   if(a&&delta<16){
    (a.secuencia??=[]).push({i,giro:angular,oreja:movimiento,punta,rumbo:d.ma,p:d.p,q:d.m});
   }
  }
  base=actual;extremo=alta;yaw=d.ma;
  if(dist(st.view.position,d.m)<1.28){
   const o=st.nodes.mula,anterior=o.visible;
   // pisadas.avanzar conserva la animación aunque draw retire la malla.
   o.visible=true;o.updateMatrixWorld(true);
   const p={cruces:0,dentro:0,aristas:0,vertices:0};
   const medir=(k,v)=>{p[k]=Math.min(p[k]??Infinity,v)};
   o.traverseVisible(q=>{if(q.isMesh)medirMalla(q,p,medir)});
   lente(st,o,p,medir,i,L.near(d.p).m);
   o.visible=anterior;
   const cerca=r.proximidad??={muestras:0,visible:0,retirada:0,interposiciones:0};
   cerca.muestras++;cerca[anterior?'visible':'retirada']++;
   cerca.interposiciones+=p.encuadre.juntos;
   const alto=techoPaso-p.verticalGlobal-o.position.y;
   pico('altoMulaProxima',alto);
   pico('ojoProximo',st.view.z-o.position.y,true);
   pico('verticalProxima',st.view.z-o.position.y-alto,true);
   pico('lenteProxima',p.lente,true);
   if(anterior)pico('lenteVisibleProxima',p.lente,true);
  }
  if(d.s.ramal){
   r.atado++;
   if(!st.nodes.mula.visible)r.ocultaAtada++;
   pico('radio',dist(d.p,d.m));
  }
  if(ultima){
   const v=st.view,delta=v.z-ultima.z;
   pico('cambioAltura',Math.abs(delta));
   pico('cambioCamara',Math.hypot(delta,dist(v.position,ultima.position)));
   if(i>=inicioSuelta&&i<inicioSuelta+hz){
    pico('cambioAlSoltar',Math.abs(delta));
    pico('saltoAlSoltar',Math.hypot(delta,dist(v.position,ultima.position)));
    if(d.s.ramal&&!st.nodes.mula.visible)r.ocultaAlRetomar=(r.ocultaAlRetomar||0)+1;
   }
  }
  ultima=st.view;
  for(const [k,n] of w.vecinos.gente.entries()){
   if(!n)continue;
   const cerca=dist(d.p,n.p),animal=dist(d.m,n.p);
   const p=r.cruces[k]??={elvira:Infinity,mula:Infinity};
   if(cerca<p.elvira){p.elvira=cerca;p.tElvira=d.t}
   if(animal<p.mula){p.mula=animal;p.tMula=d.t}
  }
  if(!w.follow)break;
 }
 r.trayectoria=huella.digest('hex');
 console.log(sentido,retomar,gentle,'acciones',r.acciones.map(a=>a.ok),'deriva',r.cascos.deriva,'en',r.cascos.picos.deriva?.i,
 'giro',r.cascos.giro,'paso libre',r.cascos.traslacion,'oculta',r.ocultaAtada,'cambio cámara',r.cambioAlSoltar);
 return cerrar(r);
}
const casos=[];
for(const gentle of process.env.BREVE?[false]:[false,true]){
 for(const [sentido,retomar] of [[0,false],[0,true],[-1,true],[1,true]])casos.push(prueba(sentido,retomar,gentle));
}
guardar('retomar',casos);
for(const r of casos){
 assert.ok(r.acciones.every(a=>a.ok));
 assert.ok(r.ramal+r.ocultaAtada===r.atado);
 assert.ok(r.mano<1e-5&&r.anilla<1e-5&&r.union<1e-5);
 if(!r.sentido)assert.equal(r.cruces.filter(p=>p?.elvira<2.1).length,2);
}
