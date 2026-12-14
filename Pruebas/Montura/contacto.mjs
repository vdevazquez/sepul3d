/**
 * Banco de escala y contactos sobre planos con pendiente conocida. El
 * recorrido del casco y la bota se contrasta además en la calle en recorrido.mjs.
 */
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {T,V,Q,tau} from '../../Arte/Montura/taller.mjs'
import {crearCaballo,POSADERO,BORREN} from '../../Arte/Montura/caballo.mjs'
import {crearArriera,montar,HITO,clave,DURACION,BOLA,TOBILLO} from '../../Arte/Montura/arriera.mjs'
import {llano,marco,avanzar,ajuste} from '../../Arte/Montura/apoyo.mjs'
import {Marcha,frecuenciaEstable} from '../../Arte/Montura/marcha.mjs'
import {Envolvente,margen} from './envolvente.mjs'
import {PERFIL} from '../../Arte/Montura/calles.mjs'
const {abs,min,max,hypot,sin,cos}=Math
const n=x=>Math.round(x*1e8)/1e8
const c=crearCaballo(),a=crearArriera()
const gc=c.objeto.geometry,ga=a.objeto.geometry
const hc=new Envolvente(c),ha=new Envolvente(a)
const pos=(g,i)=>V().fromBufferAttribute(g.attributes.position,i)
let cruz=0,ancho=0
for(let i=0;i<gc.userData.lotes[1][1];i++){
 const v=pos(gc,i)
 if(v.z<-.3&&v.z>-.56)cruz=max(cruz,v.y)
 ancho=max(ancho,abs(v.x)*2)
}
const banco={unidad:'metro, segundo y radián',paso:1/60,
 medidas:{cruz,ancho_caja_toracica:ancho,asiento:POSADERO[1],hierro:c.estribos[0].estribo.o.y,
  distancia_entre_estribos:c.estribos[0].estribo.o.distanceTo(c.estribos[1].estribo.o),
  herraduras:c.patas.map(p=>({pata:p.codigo,suelo:p.contorno.map(v=>v.toArray())}))},
 mallas:[c,a].map(({objeto})=>({nombre:objeto.name,vertices:objeto.geometry.attributes.position.count,
  triangulos:objeto.geometry.index.count/3,huesos:objeto.skeleton.bones.length})),
 hitos:{},maniobras:[],aires:[]}
for(const [id,t] of Object.entries(HITO)){
 let bajo=0,alto=DURACION
 for(let k=0;k<32;k++){
  const m=(bajo+alto)/2
  if(clave(m)<t)bajo=m;else alto=m
 }
 banco.hitos[id]={subir:alto,bajar:DURACION-alto}
}
function transferir(sx,sz){
 const piso=!sx&&!sz?llano:(x,z)=>sx*x-sz*z
 const base=marco(0,0,0,piso),m=new Marcha(c,base,piso)
 const extremos={},minimos={},episodios={}
 const reg=(k,t,v,id='')=>{
  if(!Number.isFinite(v))throw Error('Dato no finito '+k)
  if(!extremos[k]||extremos[k].valor<v)extremos[k]={valor:v,t,id}
 }
 const bajo=(k,t,v)=>{if(!minimos[k]||minimos[k].valor>v)minimos[k]={valor:v,t}}
 a.neutral=null
 let prev
 for(let k=0;k<=520;k++){
  const tiempo=k/60,fase=k<265?min(DURACION,tiempo):max(0,DURACION-(k-265)/60)
  m.actualizar(base,1/60,0,0)
  const d=montar(a,c,m,base,piso,fase)
  const evento=[...d.botas.map(b=>b.enSuelo?'S':b.enHierro?'E':'V'),...d.manos.map(h=>h.recoge?'R':'L')].join('')
  episodios[evento]=(episodios[evento]??0)+1
  reg('ajuste_pelvis',tiempo,d.ajustePelvis)
  const sentada=d.asiento!=null
  if(sentada)reg('asiento',tiempo,a.cadera.p.distanceTo(c.cuerpo.punto(...POSADERO)))
  for(const [i,p] of d.manos.entries()){
   const id=i?'D':'I',j=a.brazos[i]
   const m=a.palmas()[i]
   if(p.recoge)reg('agarre',tiempo,m.distanceTo(c.riendas[i].anillas.at(-1).p),id)
   if(d.clave>=HITO.tomar&&d.clave<=HITO.soltar){
    if(i===1)reg('borren',tiempo,m.distanceTo(c.cuerpo.punto(-BORREN[0],BORREN[1],BORREN[2])),id)
    reg('alcance_mano',tiempo,p.meta,id)
   }
   reg('desplazamiento_hombro',tiempo,a.torso.punto(...j.hombro.o).distanceTo(j.hombro.p),id)
  }
  for(const [i,p] of d.botas.entries()){
   const id=i?'D':'I',{pie,muslo,pantorrilla,contorno}=a.piernas[i]
   const objetivo=c.estribos[i].estribo.p
   reg('muslo',tiempo,abs(muslo.p.distanceTo(pantorrilla.p)-.401),id)
   reg('pierna',tiempo,abs(pantorrilla.p.distanceTo(pie.local(...TOBILLO))-.401),id)
   if(p.enHierro)reg('estribo',tiempo,pie.local(...BOLA).distanceTo(objetivo),id)
   if(p.enSuelo)reg('bota_apoyada',tiempo,abs(ajuste(contorno,pie.p,pie.q,piso)),id)
   reg('redireccion_libre',tiempo,p.ajuste,id)
   const g=a.piezas.find(o=>o.nudo===pie).origen.geometry
   for(let j=0;j<g.attributes.position.count;j++){
    const q=pos(g,j).applyQuaternion(pie.q).add(pie.p)
    reg('suelo',tiempo,max(0,piso(q.x,q.z)-q.y),id)
   }
  }
  const r=ha.medir()
  bajo('margen',tiempo,margen(r,PERFIL.maniobra))
  reg('alcance_vertical',tiempo,r.alto[1])
  if(prev)for(const [i,p] of a.rig.nudos.entries()){
   const [q,o,v]=prev[i]
   reg('giro_por_tic',tiempo,q.angleTo(p.q),p.nombre)
   reg('velocidad',tiempo,p.p.distanceTo(o)*60,p.nombre)
   if(v)reg('aceleracion',tiempo,p.p.clone().sub(o).sub(v).length()*3600,p.nombre)
  }
  prev=a.rig.nudos.map((n,i)=>[n.q.clone(),n.p.clone(),prev?n.p.clone().sub(prev[i][1]):null])
 }
 const caso={lateral:sx,longitudinal:sz,cuadros:521,extremos,minimos,episodios}
 banco.maniobras.push(caso)
 console.log('Maniobra',sx,sz,...['alcance_mano','borren','estribo','bota_apoyada','suelo','pierna','ajuste_pelvis','giro_por_tic'].map(k=>n(extremos[k].valor)))
}
for(const [x,z] of [[0,0],[0,.12],[0,-.16],[.15,0],[-.15,0],[.16,-.15],[-.16,-.15],[.16,.15],[-.16,.15]])transferir(x,z)
function medirAire(id,v,w){
 let r=marco(0,0,0,llano)
 const m=new Marcha(c,r,llano)
 const cuenta={id,v,w,frecuencia:frecuenciaEstable(v,w),tics:480,apoyos:[0,0,0,0,0],parejas:{},deriva:0,
  maximo_agarre:0,maximo_estribo:0,maximo_asiento:0,maximo_alza:0,maximo_ajuste:0,minimo_margen:10,impactos:[]}
 let anterior,libres=[]
 const desde=150
 for(let k=0;k<desde+cuenta.tics;k++){
  const f=min(1,k/90)
  r=avanzar(r,f*v,f*w,1/60,llano)
  m.actualizar(r,1/60,f*v,f*w)
  const datos=montar(a,c,m,r,llano,DURACION)
  if(k>=desde){
   const pie=m.cascos.map(p=>!p.vuelo)
   const apoyos=pie.reduce((s,p)=>s+Number(p),0),aqui=pie.map((p,j)=>p?j:'').join('')||'vuelo'
   cuenta.parejas[aqui]=(cuenta.parejas[aqui]??0)+1;cuenta.apoyos[apoyos]++
   for(const [j,p] of m.cascos.entries()){
    if(pie[j]&&libres[j])cuenta.impactos.push([k-desde,j])
    if(pie[j]&&!libres[j])cuenta.deriva=max(cuenta.deriva,p.p.distanceTo(anterior[j]))
   }
   cuenta.maximo_asiento=max(cuenta.maximo_asiento,datos.asiento)
   cuenta.maximo_alza=max(cuenta.maximo_alza,datos.elevacion)
   cuenta.maximo_ajuste=max(cuenta.maximo_ajuste,m.pose.baja)
   cuenta.maximo_estribo=max(cuenta.maximo_estribo,...datos.botas.map(p=>p.apoyo))
   cuenta.maximo_agarre=max(cuenta.maximo_agarre,...datos.manos.map(p=>p.rienda))
   cuenta.minimo_margen=min(cuenta.minimo_margen,margen(hc.medir(),PERFIL.montada),margen(ha.medir(),PERFIL.montada))
  }
  anterior=m.cascos.map(p=>p.p.clone());libres=m.cascos.map(p=>Boolean(p.vuelo))
 }
 banco.aires.push(cuenta);console.log(id,cuenta.apoyos,n(cuenta.minimo_margen))
}
for(const p of [['Alto',0,0],['Paso',1.482,0],['Trote',3.12,0],['Atrás',-.621,0],['Giro',0,1.034],['Arco',1.48,-1.034]])medirAire(...p)
fs.writeFileSync(new URL('Contacto.json',import.meta.url),JSON.stringify(banco,(_,v)=>typeof v==='number'?n(v):v,2)+'\n')
for(const s of banco.maniobras){
 assert(s.minimos.margen.valor>0)
 for(const k of ['muslo','pierna','estribo','agarre','suelo','asiento','bota_apoyada'])assert(s.extremos[k].valor<.0005,k+' '+s.extremos[k].valor)
}
for(const s of banco.aires){
 assert(s.minimo_margen>0)
 assert(max(s.deriva,s.maximo_asiento,s.maximo_agarre,s.maximo_estribo)<.00001)
 if(s.id==='Paso')assert(s.apoyos[2]+s.apoyos[3]===s.tics)
 if(s.id==='Trote')assert(s.parejas['03']+s.parejas['12']+s.parejas.vuelo===s.tics)
}
