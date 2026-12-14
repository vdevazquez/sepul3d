/** Maniobra de entrada y salida por el corredor provisional del Azogue. */
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {estado,previo,World,C,bearing,L,wall,banco,paso,registro,revisar,cerrar,guardar,mula,sueloVisual,centros} from './banco.mjs';
import {medirMalla,proyectar,lente} from './distancia.mjs';
function prueba(sentido,carga,hz=60,gentle=false){
 const d=structuredClone(estado),origen=sentido>0?154:181.5,fin=sentido>0?182:154;
 if(!carga)d.s.sacos.S2='corral';
 if(carga===2)d.s.sacos.S1='mula';
 Object.assign(d,{lab:true,entry:-1,t:0});d.s.ramal=true;delete d.paseo;delete d.rondaLope;
 d.p=L.at(origen);d.a=d.yaw=bearing(d.p,L.at(origen+sentido*2));d.m=L.at(origen-sentido*1.8);d.ma=d.yaw;
 const w=new World(d),st=banco(gentle),animal=st.nodes.mula,testigo=mula();
 w.startWalk(L,sentido,1.65,fin);
 const r={sentido,carga,hz,gentle,origen,mula:origen-sentido*1.8,radio:C.radioMula,dentro:0,cruces:0,vertices:0,aristas:0,ocultaEnMalla:0,escasas:0,...registro()};
 const trayectoria=[],tomar=process.env.PLANTA&&sentido===1&&carga===1&&hz===60&&!gentle;
 let vista;
 const umbrales=centros.map(a=>L.near(a).m);
 for(let i=0;i<30*hz;i++){
  paso(w,st,hz);
  // Réplica continua para medir incluso cuando Stage retira la figura al pasar la cámara.
  const [x,y]=d.m,co=Math.cos(d.ma),si=Math.sin(d.ma),cota=sueloVisual(d.m);
  testigo.position.set(x,cota,-y);testigo.rotation.y=-d.ma;
  testigo.userData.animate(d.t,w.ms,w.state.carga,d.s.ramal,(u,v)=>sueloVisual([x+co*u-si*v,y-si*u-co*v])-cota,d.s.sacos);
  testigo.updateMatrixWorld(true);
  const m=L.near(d.p).m;
  if(!w.follow){r.fin=m;r.cuadros=i+1;break}
  if(m<161||m>177)continue;
  const pico=revisar(st,w,r,i);
  const h=wall(d.m,1.2,true);
  if(h?.id===591){
    const holgura=h.d-C.radioMula;
    pico('disco',holgura,true);if(holgura<.055)r.escasas++;
  }
  const alCentro=L.near(d.m).m;
  if(alCentro>Math.min(...umbrales)&&alCentro<Math.max(...umbrales)){
   pico('desvioCentro',L.near(d.m).d);
  }
  if(tomar||process.env.TRAZA)trayectoria.push([i,m,alCentro,...d.p,...d.m,d.ma,...st.view.position,st.view.z,st.view.arm,animal.visible,h?.d]);
  // Se mide la figura visible. Donde desaparece se anota la cota de la réplica.
  const figura=animal.visible?animal:testigo;
  if(!animal.visible)r.ocultaEnMalla++;
  figura.traverseVisible(o=>{if(o.isMesh)medirMalla(o,r,pico)});
  lente(st,figura,r,pico,i,m);
  if(tomar&&r.picos['Saco 2']?.i===i)vista={visible:animal.visible,partes:proyectar(figura)};
  if(st.cord[0].visible)for(const o of st.cord)medirMalla(o,r,pico,'Ramal');
 }
 if(tomar){
  for(const p of vista.partes){p.xy=Array.from(p.xy);p.caras=Array.from(p.caras)}
  const datos={...vista,tramo:L.points,centros,trayectoria,detalle:r.picos['Saco 2'],minimo:r['Saco 2'],disco:r.disco,radio:C.radioMula};
  writeFileSync(process.env.PLANTA,JSON.stringify(datos));
 }
 if(process.env.TRAZA)r.trayectoria=trayectoria;
 console.log(sentido,carga,hz,gentle,'fin',r.fin,'disco',r.disco,'malla',r.malla,'S2',r['Saco 2'],'deriva',r.cascos.deriva,'oculta',r.oculta,'cam',r.camara);
 assert.ok(Math.abs(r.fin-fin)<.13&&r.muestras>8*hz);
 assert.equal(r.ramal+r.oculta,r.muestras);
 assert.ok(r.mano<1e-5&&r.anilla<1e-5&&r.union<1e-5);
 return cerrar(r);
}
const casos=[];
for(const hz of (process.env.HZ||'60').split(',').map(Number))
 for(const c of process.env.BREVE?[1]:[0,1,2])
  for(const s of [-1,1])for(const suave of process.env.SUAVE?[false,true]:[false])
   casos.push(prueba(s,c,hz,suave));
guardar(previo?'antes':'despues',casos);
if(!previo&&!process.env.DIAGNOSTICO)for(const r of casos){
 assert.ok(r.disco>.055&&r.malla>0&&r.cuerda>0&&r.vertical>0);
 assert.equal(r.dentro+r.cruces,0);
 assert.equal(r.encuadre.intrusiones||0,0);assert.ok(r.margen>0);
 assert.ok(r.cascos.deriva<.00001&&r.cascos.apoyo<.00001&&r.botas.deriva<.00001);
}
