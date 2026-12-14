// Las posiciones de prueba se expresan en metros en el marco de Alfonso VI.
import {visitaLibre,cartografia,sitios}from '../../PrototipoWeb/territorio.js'
import {trazos,signo}from '../../PrototipoWeb/instrumentos.js'
import {fileURLToPath}from 'node:url'
import {readFileSync as leer,writeFileSync as guardar,mkdirSync}from 'node:fs'
import {resolve}from 'node:path'
import {createHash}from 'node:crypto'
import {strict as exigir}from 'node:assert'
import {local,planta,nave,umbral} from '../../PrototipoWeb/pasarelas.js'
import {height,wall,dist,path,move}from '../../PrototipoWeb/geo.js'
import {medir,red,obs,ruta,validar} from './rasantes.mjs'
const origen=fileURLToPath(new URL('../../Arte/Villa/Pares/',import.meta.url))
const json=p=>JSON.parse(leer(origen+p+'.json','utf8'))
const salida=resolve(process.argv[2]||fileURLToPath(new URL('./Pares',import.meta.url)))
mkdirSync(salida,{recursive:true})
const carta=cartografia(),v=visitaLibre(carta)
const prueba={partes:carta.resumen,estaciones:[],cubiertas:[],altitudes:medir(json),recorridos:[],barandillas:[],mandos:[],golpes:[]}
exigir.equal(signo.length,sitios.length)
exigir(signo.every(i=>trazos[i]))
exigir.equal(umbral.id,'AV04')
exigir.equal(nave.id,787)
exigir.equal(nave.cierres.length,92)
for(let i=29;i<=35;i++){
   const [nombre,,,,,p]=sitios[i]
   v.lugar(i);exigir(v.pie(undefined,true))
   const t=v.registro()
   exigir.equal(t.modo,'pie');exigir(dist(p,t.pie)<.00001)
   exigir(Math.abs(height(t.pie)+900-t.utm[2])<.00001)
   prueba.estaciones.push({i,nombre,p,utm:t.utm,via:t.zona})
}

const cubierta=json('../Casco/Control'),ids=json('../Casco/partes')
for(const [f,h]of [['../Casco/Casco_2025.glb',cubierta.sha256],['../../Geometria/Techos/Casco_2025.glb',cubierta.sha256_origen]]){
 exigir.equal(createHash('sha256').update(leer(origen+f)).digest('hex'),h)
}
const centros=json('../Exterior/Alzados')
exigir.equal(ids.length,cubierta.partes);exigir.equal(new Set(ids).size,cubierta.partes)
for(const j of [579,580,581,787]){
   const b=carta.bloques[j]
   exigir.equal(b.estado,j===580?1:2)
   exigir(b.cima>75&&b.cima<80)
   exigir(!ids.includes(j))
   exigir.equal(centros.filter(c=>c.partes.includes(j)).length,1)
   prueba.cubiertas.push({parte:j,tramos:b.conFrente.map(f=>f.id),estado:b.estado,cima:b.cima})
}
exigir.equal(new Set(prueba.cubiertas.map(c=>c.cima)).size,4)
exigir.equal(prueba.cubiertas.flatMap(p=>p.tramos).length,8)
exigir.deepEqual(cubierta.retirados,[580,581,787])
exigir.equal(cubierta.partes,95)
const ramos=[
  ['Acera de los pares',[[14.75,-24.46],[46,-24.514],[68,-24.42]]],
  ['Calzada de los pares',[[4.41,-22.274],[25.16,-21.65],[70.228,-22.719]]],
  ['Vado 2',[[56.71,-21.333],[56.68,-30.274],[53.903,-31.455]]],
  ['Taller 6',[[8.65,-25.178],[12.222,-29.154]]],
  ['Costado 6',[[9.551,-26.387],[9.248,-29.02],[9.92,-37.254],[11.3,-38.716],[19.9,-39.315]]],
  ['Cuesta al otro lado',[[5.65,-26.92],[6.06,-29.332],[5.87,-37.992],[5.041,-39.415]]],
  ['Hasta la escalera',[[68.12,-24.394],[39.318,-24.287],[38.207,-24.392],[38.207,-27.406]]]
]
for(const [nombre,p]of ramos){
 const pts=p.map(planta)
 const ida=validar(ruta(path(pts)))
 const vuelta=validar(ruta(path(pts.slice().reverse()),{...ida.fin}))
 exigir(Math.abs(ida.desnivel+vuelta.desnivel)<.0002)
 if(nombre==='Costado 6')exigir(ida.dist>21&&ida.desnivel<.6)
 if(nombre==='Cuesta al otro lado')exigir(ida.desnivel>2.1)
 if(nombre==='Hasta la escalera')exigir.equal(ida.fin.id,'AV04')
 else exigir(!Object.keys(ida.pisos).length&&!Object.keys(vuelta.pisos).length)
 prueba.recorridos.push({nombre,ida,vuelta})
}
for(const t of [-25.585,-26.328,-27.252]){
 const p=planta([umbral.u,t]),inicio=planta([umbral.u,-23.9])
 const r=validar(ruta(path([inicio,p])))
 exigir.equal(r.fin.id,'AV04')
 for(const sentido of [-1,1]){
    const z={...r.fin}
    const q=move(p,planta([umbral.u+sentido*1.72,t]),.275,true,obs,false,z)
    const hasta=umbral.ancho*.5-Math.abs(umbral.u-local(q)[0])
    exigir(hasta>.315&&hasta<.371&&z.id==='AV04',JSON.stringify({hasta,z}))
    prueba.barandillas.push({t,sentido,hasta:red(hasta),z:red(z.z)})
 }
}
function freno(desde,hasta,id){
 const p=planta(desde),meta=planta(hasta),z={z:height(p)}
 exigir(!wall(p,.275,true,-Infinity,z))
 const q=move(p,meta,.275,true,obs,false,z)
 const o=wall(q,.285,true,-Infinity,z)
 exigir.equal(o?.id,id,JSON.stringify({id,desde,hasta,q:local(q),o}))
 exigir(o.d>.2748&&o.d<.281&&dist(q,meta)>.222)
 prueba.golpes.push({desde,hasta,id,posicion:local(q).map(red),z:red(z.z),separacion_m:red(o.d)})
}
for(let t of [-29.6,-31.055,-33.5,-35.44,-37.987,-39.01]){
 freno([6,t],[9.3,t],'Alfonso_Peto7')
 freno([9.3,t],[6,t],'Alfonso_Peto7')
}
freno([8.65,-25.178],[13.2,-30.212],787)
freno([56.68,-31.45],[52.05,-31.45],579)
freno([45.1,-24.101],[45.1,-26.332],'Alfonso_Peto1')
freno([54.73,-27.756],[53.424,-28.258],'Alfonso_Poste')
const {e}=v
for(const hz of [30,60,120])for(const correr of [false,true])for(const i of [32,33,34,35]){
 const dt=1/hz
 v.lugar(i);exigir(v.pie(undefined,true))
 const x=e.pie.slice(),z0=e.apoyo.z
 let alto=0,salto=0,distancia=0,vuelta=false,fin=false
 for(let n=0;n<12*hz;n++){
    const q=e.pie.slice(),z=e.apoyo.z
    v.paso(dt,0,1,correr)
    salto=Math.max(salto,Math.abs(e.apoyo.z-z))
    alto=Math.max(alto,e.apoyo.z-height(e.pie))
    distancia+=dist(q,e.pie)
    if(!vuelta&&distancia>(i===32?4.13:3.244)){
       const {z,id}=e.apoyo,t=e.pie.slice()
       v.subir()
       exigir(!v.registro().apoyo);exigir(v.pie(undefined,true))
       exigir.equal(e.apoyo.id,id);exigir.equal(e.apoyo.z,z)
       exigir.equal(dist(e.pie,t),0)
       vuelta=true
    }
    const [u,s]=local(e.pie)
    // Al invertir en carrera, la aceleración de 6 m/s² tarda en detener la marcha.
    // Ante el portón oblicuo, dar la orden antes de empezar a deslizar por la pared.
    const anticipo=(correr?4.2:1.65)**2/12
    if(i===32?s< -27.37:i===33?s< -29.18:i===34?s< -37.415:s< -31.248+anticipo*.927){fin=true;break}
 }
 exigir(fin&&vuelta,JSON.stringify({i,hz,correr,q:local(e.pie),z:e.apoyo}))
 if(i===32){
   exigir.equal(e.apoyo.id,umbral.id)
   exigir(alto>1.91&&e.apoyo.z-z0>.91&&e.apoyo.z-z0<1.047)
   exigir(Math.abs(e.apoyo.z+900-v.registro().utm[2])<.00001)
   exigir.equal(v.registro().zona,'Alfonso VI · Acceso 4')
 }else exigir(!e.apoyo.id)
 const tope=local(e.pie).map(red),altura=e.apoyo.z
 for(let n=0;n<hz*15&&dist(e.pie,x)>.139;n++){
   const h=e.apoyo.z
   v.paso(dt,0,-1,correr)
   salto=Math.max(salto,Math.abs(h-e.apoyo.z))
 }
 exigir(dist(e.pie,x)<.207&&!e.apoyo.id&&salto<.109,JSON.stringify({i,correr,hz,x:local(x),q:local(e.pie),salto}))
 prueba.mandos.push({i,hz,correr,distancia:red(distancia),tope,desnivel:red(altura-z0),sobre_patio:red(alto),salto_max_m:red(salto),vuelta:red(dist(e.pie,x))})
}
console.log('Mandos',prueba.mandos.length,'Viales',prueba.recorridos.length,'Laterales',prueba.barandillas.length,'Contactos',prueba.golpes.length)
guardar(resolve(salida,'Paso.json'),JSON.stringify(prueba,null,2)+'\n')
