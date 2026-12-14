// Dos pasadas en memoria. Una sin los obstáculos del nuevo plano y otra con sus contornos definitivos.
// Usa el mismo banco que los ensayos del murete bajo en El Salvador.
import {M,G,L,lotesActivos,antes,sumas,aislado} from '../../Subida/Ladera/banco.mjs'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const red=x=>+x.toFixed(5),hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex')
const leer=n=>JSON.parse(readFileSync(new URL(n,import.meta.url)))
const {dist,path,lerp,height}=G
const prismas=leer('Prismas.json')
const lote=lotesActivos.find(l=>l.id==='Curva')
assert(lote&&lote.nuevas.length===14)
assert.deepEqual(prismas.map(a=>a.puntos),lote.nuevas.map(n=>n.p))
const via=path(G.roads.find(k=>k[5]==='32451179')[2].slice(0,8))
const hitos=prismas.map(({puntos:[a,b]})=>[a,b]).concat([[prismas.at(-1).puntos[3],prismas.at(-1).puntos[2]]])
function ancho(a,b,u){return lerp(a,b,.5+u/dist(a,b))}
const lados=[-1.42,1.42].map(v=>path(hitos.map(([a,b])=>ancho(a,b,v))))
const objetos=G.fixedObstacles(true,true)
function avanzar(geo,camino,dir,hz,vel,r,usarObjetos=true,estricto=true){
 const largo=camino.length,p0=dir>0?0:largo,delta=vel/hz,N=Math.ceil(largo/delta)
 const lista=usarObjetos?objetos:[]
 let p=camino.at(p0),t=0,alt=0,error=0,vueltas=0,choca=0,menor=Infinity
 if(geo.invadido(p,r-.0005)||geo.wall(p,r-.0005,true)||lista.some(a=>geo.nearObstacle(p,a,r-.0005)))return {inicio:false,exito:false}
 for(let i=1;i<=N;i++){
  const q=camino.at(p0+dir*Math.min(i*delta,largo))
  const fin=lerp(p,q,Math.min(1,delta/Math.max(1e-8,dist(p,q))))
  const a=geo.move(p,fin,r,true,lista,r>.4)
  error=Math.max(error,dist(a,q));vueltas++
  if(geo.invadido(a,r-.0005)||geo.wall(a,r-.0005,true))choca++
  alt=Math.max(alt,Math.abs(geo.height(a)-geo.height(p)))
  const w=geo.wall(a,1.92,true)
  menor=Math.min(menor,(w?.d??1.92)-r)
  if(dist(p,a)<.00001||estricto&&error>.25)break
  p=a
 }
 t=dist(p,camino.at(largo-p0))
 return {inicio:true,exito:t<.025,residuo_m:red(t),error_m:red(error),pasos:vueltas,salto_max_m:red(alt),invasiones:choca,margen_hasta_192cm_m:red(menor)}
}
const radios=[M.C.radioElvira,M.C.radioMula], velocidades=[[.50,1.65,3.85],[.50,1.77]]
function serie(geo,camino){
 const filas=[]
 for(const dir of [-1,1])for(const hz of [30,60,120])for(const k of [0,1])for(const v of velocidades[k]){
  const r=radios[k]
  filas.push({dir,hz,k,v,r,...avanzar(geo,camino,dir,hz,v,r)})
 }
 return {casos:filas.length,completados:filas.filter(a=>a.exito).length,invasiones:filas.reduce((s,a)=>s+(a.invasiones||0),0),longitud_m:red(camino.length),firmas:hash(filas),
  margen_m:Math.min(...filas.filter(a=>a.inicio).map(a=>a.margen_hasta_192cm_m)),mayor_paso_vertical_m:Math.max(...filas.filter(a=>a.inicio).map(a=>a.salto_max_m)),fallos:filas.filter(a=>!a.exito).slice(0,4)}
}
function trasvases(geo){
 const filas=[]
 const cruzar=(i,a,b,abscisa)=>{
  for(const d of [-1,1])for(const k of [0,1])for(const giro of [-.35,0,.35]){
   const nariz=(a[0]-b[0])/dist(a,b),ty=(a[1]-b[1])/dist(a,b)
   const p=ancho(a,b,-1.30),q=ancho(a,b,1.30)
   const camino=path([[p[0]-ty*giro,p[1]+nariz*giro],[q[0]+ty*giro,q[1]-nariz*giro]])
   const caso=avanzar(geo,camino,d,60,velocidades[k][1],radios[k],false)
   filas.push({i,abscisa,d,k,giro,...caso})
  }
 }
 let altos=0,bajos=0,brazo=0,tomas=0
 for(const [i,{puntos:[a,b,c,d],Zcorona:[z,,,Z]}] of prismas.entries()){
  for(const u of [0,.25,.5,.75,1]){
   const p=lerp(a,d,u),q=lerp(b,c,u),cota=z+(Z-z)*u
   if(u<1||i===13)cruzar(i,p,q,u)
   for(const r of [-1,1]){
    const ini=ancho(p,q,-1.3*r),fin=ancho(p,q,1.3*r)
    const prueba=h=>geo.cameraRay(ini,cota+h,fin,cota+h,true,[],true)
    if(prueba(-.28)<1)bajos++
    if(prueba(.72)<1)altos++
    if(geo.cameraRay(ini,height(ini)+1.65,fin,height(fin)+1.65,true,[],true)<1)brazo++
    tomas++
   }
  }
 }
 const iniciadas=filas.filter(v=>v.inicio)
 return {intentados:filas.length,posibles:iniciadas.length,completados:iniciadas.filter(a=>a.exito).length,invasiones:iniciadas.reduce((s,a)=>s+a.invasiones,0),trazas:hash(filas),rayos:{por_serie:tomas,cortados_bajo_corona:bajos,cortados_sobre_corona:altos,cortados_altura_ojo:brazo}}
}
function probar(geo){
 return {eje:serie(geo,via),lado_calle:serie(geo,lados[1]),lado_patio:serie(geo,lados[0]),transversales:trasvases(geo)}
}
const base=probar(antes),conPretil=probar(G)
const resultado={nota:'Análisis de marcha en el entorno de la curva. Los trayectos paralelos a 1,42 m del eje del pretil son sondas físicas en zona libre. Se mantienen los ejes OSM. Las pruebas perpendiculares excluyen los árboles y vehículos.',Ejes:[-1,1],frecuencias:[30,60,120],rapidez_m_s:velocidades,radios_m:radios,plano:L.PLANO,aislado,sumas,base,conPretil}
if(process.argv[2]&&!process.argv[2].startsWith('-'))writeFileSync(process.argv[2],JSON.stringify(resultado,null,1)+'\n')
console.log(JSON.stringify({base,conPretil}))
assert.equal(conPretil.eje.completados,30)
assert.equal(conPretil.lado_calle.completados,30)
assert.equal(conPretil.transversales.completados,0)
assert.equal(conPretil.transversales.invasiones,0)
assert.equal(conPretil.transversales.rayos.cortados_sobre_corona,0)
assert.equal(conPretil.transversales.rayos.cortados_altura_ojo,0)
assert.equal(conPretil.transversales.rayos.cortados_bajo_corona,conPretil.transversales.rayos.por_serie)
