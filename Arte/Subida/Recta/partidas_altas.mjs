// Muestreo de partidas en los lugares que cambiarían al materializar el estudio.
// Cada caso se filtra con las reglas de la copia anterior, incluida la anatomía de la mula.
import {fileURLToPath}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,readdirSync as ls}from'node:fs'
import {createHash}from'node:crypto'
import {ritmoDeLlegada}from'./ritmo.mjs'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..')
const leer=f=>JSON.parse(read(f))
export const sha=p=>createHash('sha256').update(read(p)).digest('hex')
const directorio=resolve(S,'../../Pruebas/Mision/Partidas')
export const partidas=ls(directorio).filter(n=>/^0[1-9]_.+\.json$/.test(n)).sort().map(f=>leer(resolve(directorio,f)))
if(partidas.length!==9)throw Error('Revisar las nueve partidas de Los dos sacos.')
const ref=leer(resolve(S,'medicion_desembarco.json'))
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=ref
const estudio=leer(resolve(D,'Taller.json')),perfil=leer(resolve(D,'Perfil_recta.json'))
const {k}=estudio,[derecha,izquierda]=estudio.extremos_e
const [[inferior],[superior]]=perfil.ajuste_2025.cambios
const tramo={k,derecha,izquierda,inferior,superior}
const {cuadro}=ritmoDeLlegada(ref,tramo)
export function grada(p){
 const {t,e}=cuadro(p)
 return t>=inferior&&t<=superior&&e>=derecha&&e<=izquierda
}
export const xy=(t,e)=>o.map((q,i)=>q+(t+k*e-L)*u[i]+e*v[i])
export const origenT=tramo
export async function leerMotor(dir){
 const web=resolve(dir,'PrototipoWeb'),c=resolve(dir,'Arte/Subida/Ladera/salvar.js')
 const archivos=Object.fromEntries(['motor.js','geo.js','borde.js','continuidad.js','contornos.json','control.json'].map(k=>[k,sha(resolve(web,k))]))
 return {archivos,M:await import(resolve(web,'motor.js')),G:await import(resolve(web,'geo.js')),A:await import(resolve(web,'contactoMula.js')),F:await import(c)}
}
export function filtro({M,G,A}){
 const {dist,closest}=G,objetos=[...M.props,...G.fixedObstacles(true,true)]
 const r=[M.C.radioElvira,M.C.radioMula],ancho=r[0]+r[1]+.06
 const radio=(p,k)=>!G.wall(p,r[k]-.0005,true)&&!G.invadido(p,r[k]-.0005)&&!objetos.some(o=>G.nearObstacle(p,o,r[k]-.0005))
 return d=>{
  if(!radio(d.p,0)||!radio(d.m,1))return 'centro'
  if(G.onStairs(d.m)||d.s.ramal&&G.onStairs(d.p))return 'escalera'
  const largo=dist(d.p,d.m)
  if(largo<(d.s.ramal?1.84:ancho)-1e-8||d.s.ramal&&largo>3.1+1e-8)return 'separación'
  const v=A.cuello(d.m,d.ma)
  for(const [x,r,,e]of [v,v[3].grupa,v[3].flanco])if(G.wallTramo(x,e.extremo,r-.0005,true))return 'mula'
  const [o,z]=M.props[1]
  for(const [x,r,,e]of [v,v[3].grupa,v[3].flanco])if(dist(o,closest(o,x,e.extremo))<r+z-.0005)return 'carro'
  if(d.s.ramal&&dist(o,closest(o,d.p,d.m))<z+.06)return 'carro'
  if(A.despeje(d.p,v)<.002-1e-8)return 'cabeza'
  if(d.s.ramal&&Math.abs(G.height(d.p)-G.height(d.m))>.46*largo+1e-8)return 'altura'
  if(d.s.ramal&&!G.clear(d.p,d.m,.06,true))return 'ramal'
  return ''
 }
}
export function muestreo(base,recibir,anillos=[],completo=false){
 const {M,G}=base,{dist,lerp}=G
 const pie=partidas[6],montura=partidas[4],valido=filtro(base)
 let n=0,intentos=0
 const bajas={}
 function dar(sector,nombre,p,m,ma,ramal=false){
  const vital=ramal?montura:pie
  const d={...vital,plano:10,lab:true,p,m,ma,impulso:[0,.83],entry:-1}
  intentos++
  const causa=valido(d)
  if(causa){bajas[causa]=(bajas[causa]||0)+1;return}
  if(n%2===0){
    const modelo=M.comienzo()
    d.hilo={resta:0,distancia:.152}
    d.trail=[modelo.m]
  }
  recibir({n,sector,nombre,d:structuredClone(d)})
  n++
 }
 function alrededor(sector,p,q){
  dar(sector,'a pie',p,pie.m,pie.ma)
  for(const giro of [0.,Math.PI*.5,-Math.PI*.5])dar(sector,'mula',pie.p,p,q+giro)
  for(const lado of [-1,1]){
    for(const a of completo?[0.,.39,1.57]:[0.,1.57]){
      const otra=M.offset(p,q+a,2.24*lado)
      dar(sector,'ramal',p,otra,M.bearing(otra,p),true)
      if(completo&&lado>0)dar(sector,'cerca',p,otra,M.bearing(otra,p)+.52,false)
    }
  }
 }
 for(let i=0;i<=(completo?35:20);i++){
   const t=87.698749+(i/(completo?35:20))*(superior-inferior+1)
   const muestras=completo?31:14
   for(let j=0;j<=muestras;j++){
    const e=derecha-.29+j*(izquierda-derecha+.58)/muestras
    alrededor('Recta',xy(t,e),M.bearing(xy(t,e),xy(t+.8,e)))
   }
 }
 for(const h of anillos){
   const b=h.puntos
   const a=lerp(b[0],b[1],.5),t=lerp(b[2],b[3],.5)
   const ang=M.bearing(a,t),fin=Math.max(1,Math.ceil(dist(a,t)/.39))
   for(let i=0;i<fin;i++){
     const z=lerp(a,t,(i+.5)/fin)
     const offsets=completo?[-1.28,-.885,-.585,-.47,-.235,.004,.243,.517,.682,.91,1.31]:[-.885,-.47,.004,.517,.91]
     for(const paso of offsets)alrededor(h.id,M.offset(z,ang+Math.PI*.5,paso),ang)
   }
 }
 return {intentos,admitidas:n,bajas}
}
