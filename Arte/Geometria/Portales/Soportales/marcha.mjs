/** Muestreo sin compilación de la aplicación. Usa la colisión publicada y rasante del ensayo. */
import {readFileSync, writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {wall,move,height,dist,clear,invadido,cameraRay} from '../../../../PrototipoWeb/geo.js'
const get=p=>readFileSync(new URL(p,import.meta.url))
const data=JSON.parse(get('Luces.json'))
const conf=JSON.parse(get('../../../../PrototipoWeb/control.json'))
const dig=p=>createHash('sha256').update(get(p)).digest('hex')
const archivo={luces:dig('Luces.json'),motor:dig('../../../../PrototipoWeb/geo.js'),contornos:dig('../../../../PrototipoWeb/contornos.json'),control:dig('../../../../PrototipoWeb/control.json')}
const muestra=[], round=x=>Math.round(x*1e5)/1e5
const intervalos=(arr,s)=>{
 const lista=[]
 let p=null
 for(let i=0;i<arr.length;i++){
  if(arr[i]&&p==null)p=s[i]
  if(p!=null&&(!arr[i]||i+1===arr.length)){
   lista.push([p,s[i-(arr[i]?0:1)]])
   p=null
  }
 }
 return lista
}
function traza(f,radio){
 const tr=(x,d)=>[0,1].map(i=>f.A[i]+x*f.T[i]+d*f.N[i])
 const s=f.s_abscisa
 const rango=radio===conf.radioElvira?f.intervalos_m:[]
 const ensayos=s.map(u=>{
  const ini=tr(u,-.75),fin=tr(u,.80)
  let libre=true,bloq=null,primero=null
  for(let i=0;i<=124;i++){
   const q=tr(u,(i-60)*.0125)
   const o=wall(q,radio,true)
   if(o||invadido(q,radio)){
    libre=false
    if(bloq===null)bloq=o?.id??'objeto'
    if(primero===null)primero=[q,height(q),height(q)-height(ini)]
   }
  }
  const llegada=move(ini,fin,radio,true,[],radio===conf.radioMula)
  const desvio=dist(llegada,fin)
  const marcha=libre&&desvio<.002
  const altura=rango.some(([a,b])=>u>=a-.0001&&u<=b+.0001)
  return {u,libre,bloq,primero,marcha,desvio,altura,completo:marcha&&altura}
 })
 const lectura=ensayos[Math.floor(ensayos.length/2)]
 const ini=tr(f.L/2,-.75),fin=tr(f.L/2,.8)
 const camara=cameraRay(ini,height(ini)+conf.ojo,fin,height(fin)+conf.ojo,true)
 const error=Math.max(...f.niveles_centro.map(([d,c])=>Math.abs(height(tr(f.L/2,d))-c)))
 if(error>.0001)throw Error('La rasante ya no es la cubierta por Luces.json en la boca '+f.boca+' con error '+error)
 const prueba={radio_m:radio,centro:lectura,fraccion_rayo_camara:round(camara),error_altura_m:round(error),bandas:{}}
 for(const k of ['libre','marcha','completo']){
  if(k==='completo'&&radio!==conf.radioElvira)continue
  const trozos=intervalos(ensayos.map(a=>a[k]),s)
  prueba.bandas[k]={tramos_m:trozos,maximo_m:round(Math.max(0,...trozos.map(([a,b])=>b-a)))}
 }
 return prueba
}
for(const f of data.bocas){
 const a=traza(f,conf.radioElvira),b=traza(f,conf.radioMula)
 const h={boca:f.boca,elvira:a,disco_mula:b}
 console.log(f.boca,a.centro.libre,a.centro.marcha,a.bandas.libre.maximo_m,a.bandas.completo.maximo_m,b.bandas.marcha.maximo_m,a.centro.bloq,a.fraccion_rayo_camara)
 muestra.push(h)
}
const salida={sha256:archivo,metodo:'Caminatas rectas perpendiculares a la línea de apoyos, cada 12,5 mm en ancho y fondo. Originales de geo.js, con lab=true. Se excluyen actores y elementos transitorios. Sólo en Elvira se cruza con la holgura de techos para un cilindro de 1,84 m. El disco de la mula no incluye cuello, carga ni giro. Los resultados en el suelo interpolado no representan pendientes reales.',bocas:muestra}
writeFileSync(new URL('./Marcha.json',import.meta.url),JSON.stringify(salida,null,2)+'\n')
