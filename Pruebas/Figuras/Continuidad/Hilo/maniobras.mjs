/**
 * Prueba de contacto en la entrada. Los intervalos indican el instante de
 * pulsar una tecla y la duración en tics de 1/60 s. El vector de entrada
 * sigue la vista inicial, sin girarla ni corregir las posiciones del mapa.
 */
import {banco,T,C,World,comienzo,dist} from '../../Apoyo/Ramal/banco.mjs'
import {cuello,hueco} from '../../../../PrototipoWeb/contactoMula.js'
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const prefijo=s=>new URL(s,import.meta.url)
const sello=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const version=process.env.VERSION||'AN7',fuentes={}
for(const id of ['contactoMula','geo','motor'])fuentes[id]=sello(prefijo(version+'/'+id+'.js.txt'))
fuentes.figuras=sello(process.env.FIGURAS)
fuentes.guion=sello(prefijo('maniobras.mjs'))
const salida={version,fuentes,hz:60,orden:'tic, duración en tics, derecha, avance. Las pulsaciones se procesan antes de avanzar.',datos:[]}
const fin=900,desde=440,dt=1/60
const tomar=[480],tomarOtra=[480,811],soltar=[863],soltarOtra=[766,863]
const planes=[
 ['original',[480],[612],[[510,60,0,.7]]],
 ['frente',tomar,soltar,[[510,86,0,1],[604,88,0,-1],[711,65,0,1]]],
 ['frente_doble',tomarOtra,soltarOtra,[[510,74,0,1],[590,69,0,-1],[696,62,0,1]]],
 ...[-1,1].flatMap(k=>[
  ['roce_'+(k<0?'izquierda':'derecha'),tomar,soltar,[[510,43,0,1],[553,54,k,1],[616,42,0,1],[661,94,-k,-1]]],
  ['cruce_'+(k<0?'izquierda':'derecha'),tomar,soltar,[[510,62,k,0],[572,80,0,1],[652,77,-k,0],[729,85,0,-1]]],
  ['salir_'+(k<0?'izquierda':'derecha'),tomar,soltar,[[510,69,0,1],[579,27,k,0],[606,125,0,-1]]]
 ])
]
const p=new T.Vector3(),y=new T.Vector3()
function perfil(o){
 const cuerpo=o.getObjectByName('Lomo, cinchas, aparejo y esquila'),cabeza=o.getObjectByName('Testera y cabezada')
 const inicio=135+104*2+54*4
 return [[cuerpo,inicio,inicio+56],[cabeza],...cabeza.children.filter(x=>x.name==='Oreja').map(x=>[x])]
}
function modelo(figuras,r){
 const {d,grupo,i}=r
 grupo.updateMatrixWorld(true)
 let c=Infinity
 for(const [o,ini,fin]of figuras){
  const g=o.geometry.attributes.position
  for(let j=ini||0;j<(fin||g.count);j++){
   p.fromBufferAttribute(g,j).applyMatrix4(o.matrixWorld)
   const a=p.x-d.p[0],b=p.z+d.p[1]
   c=Math.min(c,a*a+b*b)
  }
 }
 return Math.sqrt(c)-C.radioElvira
}
const nombra=process.env.CASOS?.split(',')
for(const [nombre,tomas,sueltas,movimientos]of planes){
 if(nombra&&!nombra.includes(nombre))continue
 const partida=comienzo();partida.lab=true
 const w=new World(partida),s=banco(),d=w.data
 assert(w.configure(false,true))
 const grupo=s.nodes.mula,e=s.nodes.elvira,cabeza=grupo.getObjectByName('Testera y cabezada')
 const figuras=perfil(grupo),arr=s.nodes.elvira.userData.agarre,ring=grupo.userData.agarre
 const r={nombre,tomas,sueltas,movimientos,acciones:[],extremos:{},contactos:0,contactoDisco:0,tiempoParada:0,
  totales:{},oculta:0,ocultaCerca:0,ramal:0,testigos:[]}
 const vigilar=(k,valor,i,menos=false)=>{
  const b=r.extremos[k]
  assert(Number.isFinite(valor))
  if(!b||(menos?valor<b.valor:valor>b.valor))r.extremos[k]={valor,tic:i}
 }
 let prev=null
 for(let i=0;i<fin;i++){
  const accion=tomas.includes(i)?'tomar':sueltas.includes(i)?'soltar':null
  if(accion){
   const q=w.act('mula',accion)
   r.acciones.push([i,accion,q.ok,q.texto,dist(d.p,d.m)])
  }
  const [, ,x=0,v=0]=movimientos.find(([a,n])=>a<=i&&i<a+n)||[]
  w.step(dt,{x,y:v})
  if(i>=desde-60)s.pisadas.avanzar(w)
  w.camera(dt,false,false)
  if(i<desde)continue
  const tic=i+1,disco=dist(d.p,d.m)-C.radioElvira-C.radioMula,capsula=hueco(d.p,cuello(d.m,d.ma))
  const malla=modelo(figuras,{d,grupo,i})
  if(capsula<.0002)r.contactos++
  if(disco<.0002)r.contactoDisco++
  if(d.s.ramal&&(x||v)&&w.speed<.005)r.tiempoParada++
  vigilar('holguraDisco',disco,tic,true);vigilar('holguraCuello',capsula,tic,true);vigilar('vertice',malla,tic,true)
  vigilar('velocidad',w.speed,tic);vigilar('mula',w.ms,tic)
  if(tic%2===0){
   s.draw(w,dt*2,false,true)
   if(!grupo.visible)r.oculta++
   s.cam.updateMatrixWorld(true)
   s.scene.updateMatrixWorld(true)
   const mano=arr.getWorldPosition(new T.Vector3()),boca=ring.getWorldPosition(new T.Vector3())
   const pc=cabeza.getWorldPosition(y)
   vigilar('testeraCamara',pc.distanceTo(s.cam.position),tic,true)
   if(prev){
    vigilar('dMano',prev.mano.distanceTo(mano),tic)
    vigilar('dAnilla',prev.boca.distanceTo(boca),tic)
    vigilar('dCamara',prev.ojo.distanceTo(s.cam.position),tic)
    vigilar('dRumbo',Math.abs(Math.atan2(Math.sin(d.ma-prev.ma),Math.cos(d.ma-prev.ma))),tic)
   }
   prev={mano,boca,ojo:s.cam.position.clone(),ma:d.ma}
   if(s.cord[0].visible){
    r.ramal++
    const punto=(c,a)=>p.set(0,a*(.5-.0015/c.scale.y),0).applyMatrix4(c.matrixWorld)
    vigilar('manoCuerda',punto(s.cord[0],-1).distanceTo(mano),tic)
    if(s.cord.at(-1).visible)vigilar('bocaCuerda',punto(s.cord.at(-1),1).distanceTo(boca),tic)
   }
  }
  if(tic%12===0||[480,482,508,510,520,562,612,766,812,864].includes(tic))
   r.testigos.push({tic,p:d.p.slice(),m:d.m.slice(),ma:d.ma,distancia:dist(d.p,d.m),capsula,disco,malla,ramal:d.s.ramal,v:w.speed,ms:w.ms})
 }
 salida.datos.push(r)
 fs.writeFileSync(prefijo((process.env.SERIE||version)+'/Maniobras.json'),JSON.stringify(salida,(k,v)=>typeof v==='number'?+v.toFixed(8):v,2)+'\n')
 console.log(nombre,r.acciones.map(a=>a[2]),...['holguraDisco','holguraCuello','vertice','dMano','dAnilla'].map(k=>+r.extremos[k].valor.toFixed(6)))
}
