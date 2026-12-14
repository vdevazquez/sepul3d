// Pruebas de la visita sin renderer. Las filas de prueba llevan coordenadas
// del marco de Ortigales para poder volver al mismo punto en Blender.
import {visitaLibre,cartografia,sitios}from '../../PrototipoWeb/territorio.js'
import {trazos,signo}from '../../PrototipoWeb/instrumentos.js'
import {medir,red,obs,ruta,validar} from './rasantes.mjs'
import {fileURLToPath}from 'node:url'
import {readFileSync as leer,writeFileSync as guardar,mkdirSync}from 'node:fs'
import {resolve}from 'node:path'
import {strict as exigir}from 'node:assert'
import {local,planta,tableros,perfiles,superficiePaso} from '../../PrototipoWeb/pasarelas.js'
import {height,wall,dist,path,move,fixedObstacles}from '../../PrototipoWeb/geo.js'
import {plantacion,copa,tronco} from '../../PrototipoWeb/arboleda.js'
import {createRequire} from 'node:module'
const T=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url))('three')
const {lista,copasM,troncosM}=plantacion()
const local3=(p)=>new T.Vector3(...local([p.x,-p.z]),p.y)
function interferencia(){
 const tabla=[]
 const vrc=new T.Matrix4(),v1=new T.Vector3()
 const r=new T.Triangle()
 const soportes=tableros.map(p=>({p,obstaculo:new T.Box3(new T.Vector3(p.u-.383,p.v0-.56,Math.min(...p.rasante.map(q=>q[1]))),new T.Vector3(p.u+.383,p.v1,Math.max(...p.rasante.map(q=>q[1]))+2.01))}))
 for(let nivel of [1,2,3,4])for(let [clase,c,m]of [['Copa',copa,copasM],['Tronco',tronco,troncosM]]){
    const g=c(nivel)
    const v=g.attributes.position
    const caras=g.index
    let cajas=0,vistos=0,golpes=0,parcial=[]
    for(let i=0;i<lista.length;i++){
       const o=lista[i]
       if(clase==='Tronco'&&!o.pie)continue
       if(o.x<16||o.x>102||o.y<12||o.y>98)continue
       const [u,s]=local([o.x,o.y])
       if(u< -6||u>84||s>6||s< -24)continue
       vrc.fromArray(m,i*16)
       const pos=[]
       for(let j=0;j<v.count;j++){
          v1.fromBufferAttribute(v,j).applyMatrix4(vrc);pos.push(local3(v1))
       }
       const envolvente=new T.Box3().setFromPoints(pos)
       for(let {p,obstaculo}of soportes){
          cajas++;if(!envolvente.intersectsBox(obstaculo))continue
          let total=0
          for(let j=0;j<caras.count;j+=3){
             r.set(pos[caras.getX(j)],pos[caras.getX(j+1)],pos[caras.getX(j+2)])
             vistos++
             if(obstaculo.intersectsTriangle(r)){total++;golpes++}
          }
          if(total)parcial.push([p.id,i,+u.toFixed(2),+s.toFixed(2),total])
       }
    }
    tabla.push({nivel,clase,cajas,vistos,golpes,parcial})
 }
 return tabla
}

const origen=fileURLToPath(new URL('../../Arte/Villa/Ortigales/',import.meta.url))
const json=p=>JSON.parse(leer(origen+p+'.json','utf8'))
const salida=resolve(process.argv[2]||fileURLToPath(new URL('./Ortigales',import.meta.url)))
mkdirSync(salida,{recursive:true})
const carta=cartografia(),v=visitaLibre(carta)
const prueba={partes:carta.resumen,estaciones:[],cubiertas:[],altitudes:{},pasarelas:[],recorridos:[],barandillas:[],mandos:[],ramas:interferencia()}
for(const r of prueba.ramas){exigir(r.cajas>0);exigir.equal(r.golpes,0)}
exigir.equal(signo.length,sitios.length)
exigir(signo.every(i=>trazos[i]))
exigir.equal(tableros.length,11)
for(let i=21;i<=28;i++){
   const [nombre,,,,,p]=sitios[i]
   v.lugar(i);exigir(v.pie(undefined,true))
   const t=v.registro()
   exigir.equal(t.modo,'pie');exigir(dist(p,t.pie)<.00001)
   exigir(Math.abs(height(t.pie)+900-t.utm[2])<.00001)
   prueba.estaciones.push({i,nombre,p,utm:t.utm,via:t.zona})
}
for(const j of [836,837,838]){
   const b=carta.bloques[j]
   exigir.equal(b.estado,2);exigir(b.cima>75&&b.cima<84)
   prueba.cubiertas.push({parte:j,tramos:b.conFrente.map(f=>f.id),estado:b.estado,cima:b.cima})
}
exigir.equal(prueba.cubiertas.flatMap(p=>p.tramos).length,8)
prueba.altitudes=medir(json)
for(const t of tableros){
 const ini=planta([t.u,t.v0-.445]),medio=(t.v0+t.v1)*.5
 const f=planta([t.u,medio]),b=planta([t.u,t.v1-.35])
 const r=validar(ruta(path([ini,b])))
 exigir.equal(r.fin.id,t.id);exigir(Math.abs(r.fin.z-t.umbral)<.002)
 const atras=validar(ruta(path([b,ini]),{...r.fin}))
 exigir(!atras.fin.id);exigir(Math.abs(r.desnivel+atras.desnivel)<.0002)
 exigir(r.delta>4.5)
 prueba.pasarelas.push({id:t.id,ida:r,vuelta:atras})
 const estado=validar(ruta(path([ini,f])))
 for(const dir of [-1,1]){
    let z={...estado.fin},q=move(f,planta([t.u+dir*1.17,medio]),.275,true,obs,false,z)
    const hasta=t.ancho*.5-Math.abs(t.u-local(q)[0])
    exigir(hasta>.2748&&hasta<.29);exigir.equal(z.id,t.id)
    prueba.barandillas.push({id:t.id,lado:dir,distancia_m:red(hasta)})
 }
}
const ramos=[
  ['Alfonso VI',[[-5.65,-20.3],[8,-21.5],[54,-21.1],[65,-20.96]]],
  ['Acera',[[-5.67,-15.86],[6.,-16.76],[63.2,-16.37]]],
  ['Rampa',[[-3,-14.53],[6.,-15.15],[61.3,-14.74],[63.2,-14.67]]],
  ['Paso inferior',[[-5.,-12.65],[64.01,-12.63]]],
  ['Plaza de Ortigales',[[64.01,-12.63],[64.01,4.8],[.12,3.8]]],
  ['Llegada al Vado',[[103.735,1.198],[94.64,1.76],[90.42,2.77],[87.01,3.26]]],
  ['Curva hacia la pasarela larga',[[63.2,-14.71],[64.045,-14.862],[66.72,-15.374],[70.5,-15.3],[75.16,-14.13],[75.16,-11.63]]],
  ['Encuentro de la acera y la rampa',[[64.86,-16.37],[64.39,-14.88],[62.54,-14.735],[61.36,-14.75]]],
  ['Curva y acera',[[68.67561,-18.534],[65.88,-16.57],[63.2,-16.37],[62,-16.354]]],
  ['Paso inferior a rampa',[[1.,-12.54],[.75,-14.17],[.8,-14.68],[4.67,-15.13]]],
  ['Bajada a plaza',[[-4.,-12.65],[-6.58,-12.56],[-6.88,-9.41],[-6.57,-1.03],[-6.33,1.77],[-1.533,3.271]]],
  ['Paso central entre bloques',[[37.34,-12.35],[37.34,3.87]]],
  ['Por la plaza',[[61.25,8.52],[45.62,8.75],[38.8,5.25],[30,6.52],[2.5,6.07],[-5.5,4.0]]],
]
for(const [nombre,p]of ramos){
 const pts=p.map(planta)
 const ida=validar(ruta(path(pts)))
 const vuelta=validar(ruta(path(pts.slice().reverse()),{...ida.fin}))
 exigir(Math.abs(ida.desnivel+vuelta.desnivel)<.0002)
 if(nombre==='Paso inferior'){
    exigir(ida.dist>68&&!Object.keys(ida.pisos).length&&!Object.keys(vuelta.pisos).length)
    exigir(ida.delta===0&&vuelta.delta===0)
 }
 if(nombre==='Rampa')exigir(ida.desnivel>8.5&&ida.desnivel<8.76&&!Object.keys(ida.pisos).length)
 prueba.recorridos.push({nombre,ida,vuelta})
}
// Ensayo del mismo integrador del teclado que Visitar.html, incluido el
// retorno al tablero exacto después de elevar la vista y consultarla.
for(const [i,id]of [[25,'AV23'],[26,'AV07'],[27,'AV03']]){
 const p=tableros.find(p=>p.id===id)
 for(const hz of [30,60,120])for(const correr of [false,true]){
    const dt=1/hz
    v.lugar(i);exigir(v.pie(undefined,true))
    const {e}=v,x=[...e.pie]
    let max=0,distancia=0,vuelta=false,fin=false
    for(let n=0;n<12*hz;n++){
       const q=[...e.pie],ultimo=e.apoyo.z
       v.paso(dt,0,1,correr)
       max=Math.max(max,Math.abs(e.apoyo.z-ultimo))
       distancia+=dist(q,e.pie)
       if(!vuelta&&e.apoyo.id&&local(e.pie)[1]>p.v0+.611){
          const z=e.apoyo.z,[r,s]=e.pie
          v.subir()
          exigir.equal(v.registro().apoyo,null)
          exigir(v.pie(undefined,true));exigir.equal(e.apoyo.id,id)
          exigir.equal(e.apoyo.z,z);exigir.equal(e.pie[0],r);exigir.equal(e.pie[1],s)
          vuelta=true
       }
       if(e.apoyo.id&&Math.abs(local(e.pie)[1]-p.v1)<.35){fin=true;break}
    }
    exigir(fin&&vuelta,id+' '+hz+' '+correr+' '+JSON.stringify([local(e.pie),e.apoyo]))
    exigir.equal(e.apoyo.id,id);exigir(Math.abs(e.apoyo.z-p.umbral)<.002)
    exigir(Math.abs(v.registro().utm[2]-900-p.umbral)<.002)
    exigir(v.registro().zona.includes('Acceso'))
    const desnivel=e.apoyo.z-height(x)
    const q=[...e.pie]
    for(let n=0;n<14*hz&&local(e.pie)[1]>local(x)[1]+.031;n++)v.paso(dt,0,-1,correr)
    exigir(!e.apoyo.id&&dist(e.pie,x)<.207,id+' regreso '+JSON.stringify([local(x),local(e.pie),e.apoyo]))
    prueba.mandos.push({i,id,hz,correr,desnivel:red(desnivel),distancia:red(distancia),mayor_paso_vertical:red(max),fin_ida:local(q),error_vuelta:red(dist(e.pie,x))})
 }
}
// En las pruebas de navegador entre pulsar, leer la posición y soltar
// transcurre un número variable de cuadros. Medir aparte el frenado completo
// con la marcha sostenida del nº 3, sin modificar la velocidad del motor.
prueba.frenadas=[]
for(const hz of [30,60,120])for(const correr of [false,true]){
 for(const sentido of [1,-1]){
   const dt=1/hz,{e}=v,vel=correr?4.2:1.65
   v.lugar(27);exigir(v.pie(undefined,true))
   const inicio=e.pie.slice()
   for(let n=0;n<10*hz&&dist(inicio,e.pie)<(sentido===1?4.1:8.64);n++)v.paso(dt,0,1,correr)
   exigir.equal(e.apoyo.id,'AV03')
   if(sentido<0){
     v.subir();exigir(v.pie(undefined,true));exigir.equal(e.apoyo.id,'AV03')
     for(let n=0;n<10*hz&&local(e.pie)[1]>local(inicio)[1]+.026;n++)v.paso(dt,0,-1,correr)
   }
   const q=e.pie.slice(),a0=e.apoyo.id
   exigir(Math.abs(Math.hypot(...e.velocidad)-vel)<1e-6)
   let n=0
   for(;n<hz&&Math.hypot(...e.velocidad)>.00001;n++){
     v.paso(dt,0,0,false)
     exigir.equal(e.apoyo.id,a0)
   }
   const d=dist(q,e.pie)
   // Integración semiimplícita a paso fijo frente a la solución continua.
   const ideal=vel**2/(2*9.6)
   exigir(Math.abs(ideal-d)<vel*dt*.51+1e-5)
   exigir(Math.abs(vel/9.6-n*dt)<dt+.00001&&n<hz)
   exigir.equal(a0,sentido>0?'AV03':null)
   prueba.frenadas.push({hz,correr,sentido,velocidad_ms:vel,distancia_m:red(d),continuo_m:red(ideal),segundos:red(n*dt),apoyo:a0})
 }
}
console.log('Frenadas',prueba.frenadas.length,'Mandos',prueba.mandos.length,'Pasarelas',prueba.pasarelas.length,'Viales',prueba.recorridos.length,'Laterales',prueba.barandillas.length)
guardar(resolve(salida,'Paso.json'),JSON.stringify(prueba,null,2)+'\n')
