/** Apoyo y aviso de pisadas en la franja lateral de la Subida.
 * Usa las mismas condiciones que marcha_foco.mjs, con la animación real.
 * Se observan las botas con independencia de la visibilidad de Elvira.
 */
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {World,bearing,C,spawn} from '../../../PrototipoWeb/motor.js';
import {pisadas} from '../../../PrototipoWeb/pisadas.js';
import {persona,mula} from '../../../PrototipoWeb/figuras.js';
import {apoyos,pisar} from './Ramal/banco.mjs';
import datos from '../../../Arte/Subida/medicion_desembarco.json' with {type:'json'};
const base=nombre=>new URL(nombre,import.meta.url),leer=k=>readFileSync(base(k));
const detalle='../../../Arte/Subida/Planeamiento/Detalle_nativo.json.gz';
const referencias=JSON.parse(gunzipSync(leer(detalle))).carrera.filter(c=>!c.primera);
const fuentes=[detalle,'../../../Arte/Subida/Planeamiento/Perfil_2.json','../../../Arte/Subida/medicion_desembarco.json',
 ...['borde','geo','motor','figuras','pisadas'].map(k=>'../../../PrototipoWeb/'+k+'.js')];
const hash=k=>createHash('sha256').update(leer(k)).digest('hex');
const firmas=Object.fromEntries(fuentes.map(k=>[k,hash(k)]));
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=datos;
const posicion=(m,r)=>o.map((n,i)=>n+(m-L)*u[i]+r*v[i]);
const proyectar=(p,e)=>p.reduce((t,y,i)=>t+(y-o[i])*e[i],0);
const dt=1/C.simulacionHz;
function recorrer({clase,sentido,valor,carrera,pasos}){
 const transversal=clase==='cruce';
 const [x,y]=transversal?[-.50,2.50]:[75.85,89.30];
 const desde=sentido===1?x:y,hasta=sentido===1?y:x;
 const punto=a=>transversal?posicion(valor,a):posicion(a,valor);
 const s=spawn();s.lab=true;s.entry=-1;s.p=punto(desde);s.a=s.yaw=bearing(s.p,punto(hasta));
 const w=new World(s);
 assert.ok(w.configure(false,true));w.updateNPCs();
 const elvira=persona('elvira'),sonido=pisadas({elvira,mula:mula()});
 const pies=apoyos();let completa=false,golpes=0,velocidad=0,huecosLentos=0;
 const huellas=[0,0],vuelos=[0,0],instantes=[];
 for(let i=0;i<3500;i++){
   w.step(dt,{y:1,run:carrera});
   const avisos=sonido.avanzar(w).elvira;
   w.camera(dt,false,false);
   const p=w.data.p,m=L+proyectar(p,u),r=proyectar(p,v);
   const aqui=m>=77.50&&m<=87.85;
   elvira.updateMatrixWorld(true);
   let enTierra=0;
   for(const [k,pie] of elvira.userData.apoyos.entries()){
     const d=pie.userData,vuelo=d.despeje??d.vuelo??0;
     if(d.cambioForzado)vuelos[k]=0;
     vuelos[k]=Math.max(vuelos[k],vuelo);
     const descansa=vuelo<=1e-6;
     const aviso=avisos.includes(k);
     assert.equal(aviso,descansa&&vuelos[k]>=.012&&!d.cambioForzado);
     if(aviso&&aqui){golpes++;huellas[k]++;instantes.push([i,k]);}
     if(descansa){enTierra++;vuelos[k]=0}
   }
   if(aqui){
     pisar(elvira,pies,()=>({i,m,r}));
     velocidad=Math.max(velocidad,w.speed);
     if(!enTierra&&w.speed<1.7)huecosLentos++;
   }else pies.prev.length=0;
   if((hasta-(transversal?r:m))*sentido<=0){completa=true;break}
 }
 delete pies.prev;
 assert.equal(completa,true);
 assert.equal(pies.cuadros,pasos);
 assert.equal(huellas[0]+huellas[1],golpes);
 return {clase,sentido,valor,carrera,velocidad,golpes,huecosLentos,huellas,instantes,pies};
}
const casos=referencias.map(recorrer);
for(const k of fuentes)assert.equal(hash(k),firmas[k]);
const suma=f=>casos.reduce((a,b)=>a+f(b),0),max=f=>Math.max(...casos.map(f));
const resumen={casos:casos.length,cuadros:suma(r=>r.pies.cuadros),apoyos:suma(r=>r.pies.apoyos),pares:suma(r=>r.pies.pares),
 deslizamientos:suma(r=>r.pies.deslizamientos),huecosLentos:suma(r=>r.huecosLentos),golpes:suma(r=>r.golpes),
 deriva_mm:max(r=>r.pies.deriva)*1000,errorApoyo_mm:max(r=>r.pies.apoyo)*1000,saltoLibre_mm:max(r=>r.pies.traslacion)*1000};
console.log(resumen);
writeFileSync(base('lateral.json'),JSON.stringify({firmas,resumen,unidades:'Metros, segundos y grados salvo sufijo. Avisos de pisada como pares de cuadro desde cero e índice de bota.',casos},null,2)+'\n');
assert.equal(casos.length,50);
assert.equal(resumen.deslizamientos,0);
assert.ok(resumen.deriva_mm<.01&&resumen.errorApoyo_mm<.01);
