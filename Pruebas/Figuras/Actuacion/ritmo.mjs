/** Medir el tiempo y los apoyos de cada traslado sobre las partidas del pacto.
 * El registro procede de la pose dibujada por Three, a 60 muestras por segundo.
 * Los intervalos entre dos plantas se cuentan cuando vuelve la segunda bota
 * al suelo, también en giros. No se suponen iguales a las marcas de sonido.
 */
import assert from 'node:assert/strict'
import {fuentes,guardar} from './registro.mjs'
import {caso,montar,V} from '../../Porte/mesa.mjs'
const {min,max,abs,PI,hypot}=Math
const n=x=>Math.round(x*1e5)/1e5
const hz=60
const ficheros=[import.meta.url,...[
    '../../Porte/mesa.mjs','../../../PrototipoWeb/porte.js',
    ...['cargarS1','cargarS2','descargarS1','descargarS2'].map(k=>'../../Porte/Maniobras/'+k+'.json')
].map(k=>new URL(k,import.meta.url))]
const informe={firmas:fuentes(ficheros),hz,casos:{}}
const centro=(a,b)=>a.clone().lerp(b,.5)
function lista(v){
    const orden=v.slice().sort((a,b)=>a-b)
    const p=f=>orden[Math.floor((orden.length-1)*f)]??0
    return {n:orden.length,min:n(p(0)),q1:n(p(.25)),mediana:n(p(.5)),q3:n(p(.75)),max:n(p(1))}
}
const plano=(a,b)=>hypot(a.x-b.x,a.z-b.z)
for(const j of [1,2,-1,-2]){
   const c=caso(abs(j),j>0),m=montar(c)
   const {actor,saco,p}=m,{marcas}=p.inspeccion
   const {toma,salida,llegada}=marcas
   const torso=actor.getObjectByName('Jubón, manto y cinto')
   const hombros=torso.children.filter(o=>o.name==='Manga')
   const pies=actor.userData.apoyos
   const q=informe.casos[c.tipo]={duracion:p.duracion,marcas}
   const tomas=[]
   let ultimo,anterior
   const apoyo=[],pasos=[]
   let doble=0,aire=0,deslizamiento=0,desplazamiento=0
   for(let i=0;i<=Math.ceil(hz*p.duracion);i++){
      const t=min(p.duracion,i/hz)
      m.operar(t)
      assert(torso.geometry.userData.capa,'La mesa de porte debe medir la ropa de pantalla')
      const cadera=torso.getWorldPosition(V())
      const clavicula=centro(...hombros.map(o=>o.getWorldPosition(V())))
      const normal=V(0,0,-1).applyQuaternion(actor.quaternion)
      const angulo=Math.atan2(clavicula.clone().sub(cadera).dot(normal),clavicula.y-cadera.y)
      const pose={t,raiz:actor.position.clone(),cadera:cadera.y,tronco:angulo*180/PI,saco:saco.position.y,
        pies:pies.map(o=>o.getWorldPosition(V())),plantado:pies.map(o=>!!o.userData.plantado),
        manos:actor.userData.palmas.map(o=>o.getWorldPosition(V())),agarre:p.inspeccion.cerrar}
      tomas.push(pose)
      if(anterior){
          const camina=t>salida&&t<llegada
          if(camina){
              if(pose.plantado.every(Boolean))doble++
              if(!pose.plantado.some(Boolean))aire++
          }
          for(let k=0;k<2;k++){
              const b=pose.pies[k],a=anterior.pies[k]
              if(pose.plantado[k]&&anterior.plantado[k])deslizamiento=max(deslizamiento,b.distanceTo(a))
              if(camina&&pose.plantado[k]&&!anterior.plantado[k]){
                  const punto={t,pie:k?'D':'I',raiz:pose.raiz}
                  if(ultimo){
                      const dt=t-ultimo.t,d=plano(pose.raiz,ultimo.raiz)
                      pasos.push({dt,d,hz:1/dt,v:d/dt,avance:d>.11})
                  }
                  apoyo.push([t,punto.pie])
                  ultimo=punto
              }
              desplazamiento=max(desplazamiento,pose.manos[k].distanceTo(anterior.manos[k]))
          }
      }
      anterior=pose
   }
   m.terminar()
   const elegir=t=>tomas[Math.min(tomas.length-1,Math.round(t*hz))]
   const regular=pasos.filter(v=>v.avance)
   const marcha=tomas.filter(b=>b.t>salida&&b.t<llegada)
   const cerca=tomas.filter(b=>b.t>=toma-.1&&b.t<toma+.55)
   const fondo=cerca.reduce((a,b)=>a.cadera<b.cadera?a:b)
   const primerVuelo=cerca.find(b=>b.saco>elegir(toma).saco+.002)
   assert(primerVuelo,'No se encontró el alzado del saco')
   q.muestras=tomas.length
   q.apoyos=apoyo
   const r=q.medidas={
        deriva_mm:deslizamiento*1000,saltoPalma_mm:desplazamiento*1000,
        porcentajeAmbos:100*doble/marcha.length,sinApoyos:aire,
        todosLosPasos_Hz:lista(pasos.map(a=>a.hz)),pasosConAvance_Hz:lista(regular.map(a=>a.hz)),
        velocidad_ms:lista(regular.map(a=>a.v)),distancia_mm:lista(regular.map(a=>1000*a.d)),
        troncoGrados:lista(marcha.map(a=>a.tronco)),
        toma,fondo:fondo.t,primerVuelo:primerVuelo.t,retraso_ms:(primerVuelo.t-fondo.t)*1000,
        sacoSubidoAntesDeFondo_mm:(fondo.saco-elegir(toma).saco)*1000,
        pelvisSubidaAlAlzar_mm:(primerVuelo.cadera-fondo.cadera)*1000}
   console.log(c.tipo,q.muestras,'posturas',n(r.retraso_ms),'ms',n(r.pelvisSubidaAlAlzar_mm),'mm de cadera',r.pasosConAvance_Hz.mediana,'Hz',aire,'sin apoyo')
}
guardar('ritmo',informe,ficheros)
for(const [id,q] of Object.entries(informe.casos)){
    const r=q.medidas
    assert(r.deriva_mm<1,id+' con un pie que se desliza')
    assert(r.sinApoyos===0,id+' sin apoyo al portar')
    assert(r.retraso_ms>0&&r.pelvisSubidaAlAlzar_mm>0,id+' a destiempo')
    assert(r.sacoSubidoAntesDeFondo_mm<2,id+' con el saco en el aire antes de levantar la cadera')
}
