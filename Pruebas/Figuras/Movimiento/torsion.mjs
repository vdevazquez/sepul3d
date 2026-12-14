/** Diferencia angular del eje longitudinal de la bota con la pelvis.
 * El eje de la pelvis se reconstruye desde las dos cabezas femorales.
 * La dirección de avance del motor se registra aparte.
 */
import {writeFileSync} from 'node:fs';
import {despues,T,firmas} from './modelo.mjs';
import {grupos,trigo,identidad} from './series.mjs';
import {medir,ang,rad} from './medir.mjs';
const {abs,min,max,atan2}=Math;
const r=x=>Number(x.toFixed(5));
function reducir(valores){
 if(!valores?.length)return null;
 const n=valores.length;
 valores.sort((a,b)=>a-b);
 function percentil(q){
   const f=(n-1)*q,i=Math.floor(f),p=f-i;
   return r((1-p)*valores[i]+p*valores[min(n-1,i+1)]);
 }
 return {n,p50:percentil(.50),p95:percentil(.95),p99:percentil(.99),max:r(valores[n-1]),
    supera60:valores.filter(x=>x>60).length};
}
function seccion(){return {pico:null,muestras:{}}}
const salida={firmas,hz:60,unidad:'Grados de desviación absoluta de la bota respecto de la pelvis y el eje del motor. El contacto se reconoce por el despeje de la bota.',series:{}};
function contar(section,m){
 const {muestras}=section;
 const sumar=(k,x)=>(muestras[k]??=[]).push(x);
 sumar('cuerpo',m.cuerpo);
 sumar('pelvis',m.pelvis);
 sumar(m.tipo,m.pelvis);
 if(abs(m.giro_rad_s)>=1)sumar('alGirar',m.pelvis);
 if(!section.pico||m.pelvis>section.pico.pelvis)section.pico={...m};
}
function cerrar(section){
 const {pico,muestras}=section;
 if(pico)for(const [k,v] of Object.entries(pico))if(typeof v==='number')pico[k]=r(v);
 for(const [k,m] of Object.entries(muestras))muestras[k]=reducir(m);
}
const direccion=new T.Vector3();
const seleccion=process.argv.slice(2);
for(const nombre of seleccion.length?seleccion:['trigo','virajes','reversiones','cambios','calles']){
 const generador=nombre==='trigo'?trigo:grupos[nombre];
 const grupo=salida.series[nombre]=seccion();
 const tramos=nombre==='trigo'?grupo.tramos={}:null;
 for(const [id,serie] of generador()){
   const actor=despues.persona(identidad(id)),simular=medir(actor);
   let anterior;
   for(const [i,d] of serie.entries()){
     const f=simular(d),[a,b]=f.pies;
     const cadera=atan2(a.c.z-b.c.z,b.c.x-a.c.x);
     const giro=d.mando?.giro??(anterior?ang(d.a-anterior.a)*60:0);
     anterior=d;
     if(d.ocultar)continue;
     for(const [lado,q] of f.pies.entries()){
       if(q.libre>1e-6)continue;
       const pie=actor.userData.apoyos[lado];
       const contenido=pie.userData.bisagra||0;
       const dir=direccion.set(0,0,-1).transformDirection(pie.matrixWorld);
       const rumbo=atan2(-dir.x,-dir.z);
       const curso=ang(rumbo+d.a);
       const m={id,i,t:d.t,lado:lado?'D':'I',tipo:contenido>0?'talon':contenido<0?'punta':'planta',
          pelvis:abs(ang(curso-cadera))*rad,cuerpo:abs(curso)*rad,
          rodilla:q.ang,giro_rad_s:giro,v:f.v};
       contar(grupo,m);
       if(tramos){
         const tramo=i<=190?'arranque':i<=280?'A_D':i<=396?'S':i<=522?'A_carrera':
           i<=594?'D_carrera':i<=696?'WD_carrera':'S_final';
         contar(tramos[tramo]??=seccion(),m);
       }
     }
   }
 }
 cerrar(grupo);
 if(tramos)for(const tramo of Object.values(tramos))cerrar(tramo);
}
const texto=JSON.stringify(salida,null,2)+'\n';
if(process.env.SALIDA)writeFileSync(process.env.SALIDA,texto);
else console.log(texto);
