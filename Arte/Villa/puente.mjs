// Prepara el intercambio con Blender sin evaluador web ni copia de las fórmulas.
// node --no-warnings Arte/Villa/puente.mjs DIRECTORIO
import {fileURLToPath}from 'node:url'
import {createRequire}from 'node:module'
import {mkdirSync,writeFileSync as guardar,readFileSync as leer}from 'node:fs'
import {resolve}from 'node:path'
import {strict as exigir}from 'node:assert'
import {createHash}from 'node:crypto'
import {height,parts,heights}from '../../PrototipoWeb/geo.js'
import {ampliacion,alturasVilla,radio}from '../../PrototipoWeb/region.js'
import {cuenca}from '../../PrototipoWeb/cuenca.js'
import {paisajeExterior}from '../../PrototipoWeb/terrazas.js'
import {plantacion,copa,tronco}from '../../PrototipoWeb/arboleda.js'
import {texturaCorteza}from '../../PrototipoWeb/corteza.js'
import {miradaEscalera}from '../../PrototipoWeb/parches.js'
import {sitios,cartografia,visitaLibre}from '../../PrototipoWeb/territorio.js'
import alzados from './Exterior/Alzados.json' with {type:'json'}
import iniciales from './Preexistentes.json' with {type:'json'}
import apoyoVuelo from '../Geometria/apoyos_2025.json' with {type:'json'}
import esquina from '../Precision/PieAzogue/Apoyo0583.json' with {type:'json'}
import nuevasBases from './Exterior/Bases.json' with {type:'json'}
import terreno from './Exterior/Terreno.json' with {type:'json'}
const raiz=fileURLToPath(new URL('../..',import.meta.url)),destino=resolve(process.argv[2])
const T=createRequire(raiz+'/PrototipoWeb/package.json')('three')
const hashes={}
const sha=bytes=>createHash('sha256').update(bytes).digest('hex')
function emitir(f,b){
 const s=typeof b==='string'||Buffer.isBuffer(b)?b:Buffer.from(b.buffer,b.byteOffset,b.byteLength)
 hashes[f]=sha(s)
 guardar(resolve(destino,f),s)
}
exigir(new Uint8Array(new Uint16Array([0x1234]).buffer)[0]===0x34)
exigir.equal(sha(Buffer.from(alturasVilla.buffer)),terreno.sha256_cm)
mkdirSync(destino,{recursive:true})
const resumen={epsg:25830,origen_m:[437250,4572050,900],
  ejes:'Todas las posiciones están en metros locales E,N,Z. Formato binario little-endian. Índices desde 0.',
  suelo:{},censo:{},vegetacion:{}}
function volcar(nombre,grupo){
 const lotes=[]
 let vs=0,fs=0
 const v=[],f=[]
 let area=0,min=Infinity,errores=0,error=0,pares=0
 for(const m of grupo.children){
    const g=m.geometry,p=g.getAttribute('position'),q=g.index
    const a=new Float32Array(p.count*3)
    const b=new Uint32Array(q?q.count:p.count)
    for(let i=0;i<p.count;i++){
       a[3*i]=p.getX(i)
       a[3*i+1]=-p.getZ(i)
       a[3*i+2]=p.getY(i)
    }
    for(let i=0;i<b.length;i+=3){
      const x=q?q.getX(i):i,y=q?q.getX(i+1):i+1,z=q?q.getX(i+2):i+2
      b[i]=x+vs;b[i+1]=y+vs;b[i+2]=z+vs
      const sup=(a[y*3]-a[x*3])*(a[z*3+1]-a[x*3+1])-(a[y*3+1]-a[x*3+1])*(a[z*3]-a[x*3])
      area+=.5*sup
      min=Math.min(min,.5*sup)
      if(sup<=0)errores++
      if(nombre==='Cuenca'){
          for(const [u,w]of [[3*x,3*y],[3*y,3*z],[3*z,3*x]]){
              if(Math.max(Math.abs(a[u]),Math.abs(a[u+1]))!==radio||Math.max(Math.abs(a[w]),Math.abs(a[w+1]))!==radio)continue
              pares++
              exigir(Math.abs(Math.hypot(a[w]-a[u],a[w+1]-a[u+1])-1.25)<1e-6)
              for(let j=0;j<=4;j++){
                 const [x,y,z]=[0,1,2].map(k=>(j*a[w+k]+(4-j)*a[u+k])*.25)
                 error=Math.max(error,Math.abs(height([x,y])-z))
              }
          }
      }
    }
    v.push(Buffer.from(a.buffer));f.push(Buffer.from(b.buffer))
    lotes.push([vs,p.count,fs,b.length/3,m.name])
    vs+=p.count;fs+=b.length/3
 }
 const info={vertices:vs,triangulos:fs,area_m2:area,minima_m2:min,no_positivos:errores,lotes:lotes.length}
 if(nombre==='Cuenca'){
    info.secciones=pares;info.maximo_desfase_m=error
    exigir.equal(pares,4784)
    exigir(error<.00001)
 }
 console.log(nombre,info)
 exigir.equal(errores,0)
 exigir(Math.abs(area-(nombre==='Cuenca'?4995**2-1495**2:1495**2-305**2))<.003)
 emitir(nombre+'.xyz',Buffer.concat(v))
 emitir(nombre+'.tri',Buffer.concat(f))
 emitir(nombre+'.json',JSON.stringify(lotes)+'\n')
 resumen.suelo[nombre]=info
}
globalThis.location={search:'?terrenoCompleto'}
const e=new T.Group()
paisajeExterior(e,null)
volcar('Exterior',e)
volcar('Cuenca',cuenca())
// Los estudios superpuestos (p. ej. zócalos) requieren que el bloque de
// debajo siga presente. Solo las sustituciones expresas retiran un volumen.
const ocupados=new Set([...JSON.parse(leer(raiz+'/Arte/Geometria/Techos/partes.json')),551,591,586,540,821,817,819,394,395,396])
for(const [,r]of leer(raiz+'/PrototipoWeb/lotes.js','utf8').matchAll(/ partes:(\[.*?\])/g))
 for(const id of JSON.parse(r))ocupados.add(id)
const catalogo=new Set([...iniciales,...alzados.flatMap(q=>q.partes)])
exigir([...ocupados].every(k=>catalogo.has(k)))
exigir(alzados.every(q=>q.partes.every(k=>ocupados.has(k))))
resumen.superposicion=[...catalogo].filter(k=>!ocupados.has(k))
const apoyos={...apoyoVuelo,...esquina,...nuevasBases},casas=[]
let conCubierta=0
for(const [id,[,anillos]]of parts.entries()){
   if(ocupados.has(id))continue
   const ajuste=ampliacion.get(id)
   if(ajuste){
      conCubierta++
      casas.push(ajuste)
   }else{
      const [abajo,arriba]=heights[id]
      const an=anillos.map((a,i)=>{
        const v=a.filter((p,j)=>new T.Vector2(...p).distanceTo(new T.Vector2(...a[(j+1)%a.length]))>.0001).map(p=>new T.Vector2(...p))
        if(T.ShapeUtils.isClockWise(v)===(i===0))v.reverse()
        return v
      })
      const t=T.ShapeUtils.triangulateShape(an[0],an.slice(1)),l=[]
      let ini=0
      for(const q of an){
          for(let i=0;i<q.length;i++)l.push([ini+i,ini+(i+1)%q.length])
          ini+=q.length
      }
      casas.push({id,v:an.flat().map(p=>[p.x,p.y,arriba]),t,l,suelo:apoyos[id]??abajo,cima:arriba})
   }
}
resumen.censo={partes:parts.length,de_estudio:ocupados.size,cubiertas:conCubierta,volumenes:casas.length-conCubierta}
exigir(casas.length+ocupados.size===parts.length)
emitir('Edificios.json',JSON.stringify(casas)+'\n')
const {lista,cantidad,copasM,troncosM,tintes}=plantacion()
const arbolado=new Float32Array(cantidad*36)
const prototipos={}
for(let i=0;i<cantidad;i++){
   // Convertir la matriz columna de WebGL a tres filas afines en ENU.
   // Los vértices locales se expresan directamente en la base de estas filas.
   for(const [tipo,m]of [copasM,troncosM].entries()){
      const a=i*36+tipo*12
      for(let j=0;j<4;j++){
          arbolado[a+j]=m[16*i+4*j];arbolado[a+4+j]=-m[16*i+4*j+2];arbolado[a+8+j]=m[16*i+4*j+1]
      }
   }
   const o=lista[i]
   arbolado.set(tintes.subarray(3*i,3*i+3),i*36+24)
   arbolado.set([o.x,o.y,o.z,o.a,o.b,o.giro,o.base,o.indice,o.luz],i*36+27)
}
for(const [tipo,forma]of [['Copa',copa],['Tronco',tronco]])for(const nivel of [1,2,3,4]){
   const g=forma(nivel)
   const {position,uv,color,normal}=g.attributes
   prototipos[tipo+nivel]={v:[...position.array],t:[...g.index.array],uv:[...uv.array],luz:[...color.array],n:[...normal.array]}
}
emitir('Arbolado.f32',arbolado)
emitir('Prototipos.json',JSON.stringify(prototipos)+'\n')
emitir('Corteza.rgba',texturaCorteza().image.data)
const visita=visitaLibre(cartografia()),estaciones=[]
for(const [i,[nombre,centro,radio,picada,rumbo]] of sitios.entries()){
    visita.lugar(i)
    const p={nombre,centro,suelo:height(centro),radio,picada,rumbo}
    const {e}=visita
    const [u,v]=centro,r=e.radio*Math.cos(e.picada),x=u-r*Math.sin(e.rumbo),y=v-r*Math.cos(e.rumbo)
    p.ojoAereo=e.vertical?[u,v,p.suelo+1600]:[x,y,Math.max(p.suelo+e.radio*Math.sin(e.picada),height([x,y])+5)]
    if(visita.pie(undefined,true)){
        const pie=e.pie
        Object.assign(p,{pie,angulo:e.rumbo,inclinacion:e.inclinacion,apoyo:height(pie),ojos:miradaEscalera(pie,height)+1.65})
    }
    estaciones.push(p)
}
emitir('Estaciones.json',JSON.stringify(estaciones)+'\n')
resumen.vegetacion={copas:cantidad,fustes:lista.filter(p=>p.pie).length,
  contenido:'36 float por grupo. Dos matrices afines 3 × 4 en fila, desde el prototipo local hasta el este, norte y altura. Color lineal RGB de copa. X, Y, Z, dos radios, ángulo, base, índice, luminosidad. Matriz de tronco nula si es copa compartida.'}
resumen.archivos=hashes
guardar(destino+'/Puente.json',JSON.stringify(resumen,null,2)+'\n')
console.log(resumen.censo,resumen.vegetacion.copas)

