// Plano 7. Verifica el contorno que se sirve al motor y genera las posiciones
// del ensayo independiente de parejas junto a España 19, en centímetros NEU.
import { strict as assert } from 'node:assert'
import { readFileSync,writeFileSync } from 'node:fs'
import { PLANO,adaptarPlano } from '../../PrototipoWeb/continuidad.js'
import { cuello,hueco } from '../../PrototipoWeb/contactoMula.js'
import { height,dist,closest,lerp,wall,clear,parts,stairs,invadido } from '../../PrototipoWeb/geo.js'
const url=n=>new URL('../../'+n,import.meta.url)
const leer=n=>JSON.parse(readFileSync(url(n)))
function guardar(ruta,texto){
 const t=texto.join('\n')+'\n'
 if(process.argv.includes('--comprobar'))assert.equal(readFileSync(url(ruta),'utf8'),t)
 else writeFileSync(url(ruta),t)
}
const marco=leer('Arte/Geometria/Portales/Soportales/Medida19.json')
const cajas=leer('Arte/Referencias/mobiliario_sur19.json')
const lote=leer('Content/Datos/Ensayos.json').fuentes.find(e=>e.archivo.endsWith('Sur19_ensayo.glb'))
const contenido=leer('Content/Datos/mobiliario_lotes.json').filter(e=>e.lote===lote.parte)
assert.equal(PLANO,10)
assert.equal(contenido.length,13)
const actual=leer('PrototipoWeb/contornos.json')
const incorporada=c=>c.id==='Sur19'&&c.elemento?.startsWith('España 19 · ')
const fondo=actual.filter(incorporada)
assert.equal(fondo.length,10)
assert.deepEqual(fondo,cajas.slice(3).map(o=>({...o,id:'Sur19'})))
cajas.forEach((c,i)=>{
 for(const k of ['Zinferior','Zsuperior','puntos'])assert.deepEqual(c[k],contenido[i][k])
})
const cerca=p=>Math.min(...p.map(q=>q[0]))<88&&Math.max(...p.map(q=>q[0]))>64
 &&Math.min(...p.map(q=>q[1]))< -34&&Math.max(...p.map(q=>q[1]))> -56
const parcelas=parts.flatMap(p=>p[1]).filter(cerca)
const mueble=actual.filter(c=>cerca(c.puntos)&&!incorporada(c))
assert(stairs.every(t=>t.near([76,-45]).d>17.))
assert(mueble.every(c=>!c.Zinferior&&c.puntos.length===4))
const ne=p=>[p[1]*100,p[0]*100]
const punto=a=>'P{'+ne(a).map(x=>x.toFixed(9)).join(',')+',0.}'
const datos=['// Generado por Pruebas/UE/soportal.mjs · marco local de España 19 en cm NEU.',
 '// Huellas catastrales aportadas por el usuario y obstáculos de la capa de estudio.',
 'inline constexpr Tramo Casas[]={']
for(const p of parcelas)p.forEach((q,i)=>datos.push('    {'+punto(q)+','+punto(p[(i+1)%p.length])+'},'))
datos.push('};')
for(const [nombre,grupo] of [['Pilares',mueble],['Fondo',fondo]]){
 datos.push('inline constexpr Prisma '+nombre+'[]={')
 for(const h of grupo)datos.push('    {{'+h.puntos.map(punto).join(',')+'},'+((h.Zinferior??-1000)*100).toFixed(9)+'},')
 datos.push('};')
}
guardar('Source/Sepulveda/Nucleo/Soportal.inl',datos)
const z=(d,u)=>marco.origen.map((a,i)=>a+u*marco.direccion[i]+d*marco.exterior[i])
const antigua=(p,r)=>!!wall(p,r,false)||mueble.some(({puntos:t})=>t.some((a,i)=>dist(p,closest(p,a,t[(i+1)%t.length]))<r))
const paso=(a,b,r)=>{
 const n=Math.ceil(dist(a,b)/Math.min(.18,r))
 for(let i=1;i<=n;i++)if(antigua(lerp(a,b,i/n),r))return false
 return true
}
const fila=(...a)=>a.flat().map(n=>+n.toFixed(11)).join(' ')
const casos=[]
let ambos=0,uno=0,otra=0,sueltos=0
let heredados=0,tangencias=0
function registrar(sujeto,ma,p,b,modo){
 const d={p:p.slice(),m:b.slice(),ma,lab:true,plano:6,s:{ramal:sujeto},trail:[],impulso:[1,0]}
 assert.equal(adaptarPlano(d),true)
 assert.equal(d.plano,PLANO)
 assert.equal(d.impulso,undefined)
 if(modo!==2)assert.equal(d.ma,ma)
 assert.equal(d.s.ramal,sujeto)
 assert.equal(adaptarPlano(d),false)
 casos.push(fila(+sujeto,modo,ma,d.ma,ne(p),ne(b),ne(d.p),ne(d.m)))
 if(!sujeto)sueltos++
 if(modo===1)tangencias++
 if(modo===2)heredados++
}
const probar=(s,h,m,q,j,fino)=>{
 const avance=q*q-(h-m)**2
 if(avance<=0)return
 const ms=s+j*Math.sqrt(avance)
 if(ms<.16||ms>marco.ancho_m-.18)return
 const p=z(h,s),b=z(m,ms)
 const tocaP=invadido(p,.2745),tocaM=invadido(b,.5695)
 if(!tocaP&&!tocaM||antigua(p,.2745)||antigua(b,.5695)||!paso(b,p,.06))return
 const theta=Math.atan2(j*marco.direccion[0],j*marco.direccion[1])
 const phi=Math.atan2(p[0]-b[0],p[1]-b[1])
 const orientaciones=[theta,theta+Math.PI,theta-.9*j,theta+1.2*j]
 if(fino){
  if(hueco(p,cuello(b,phi))>.001)return
  orientaciones.length=0
  for(const lado of [1,-1]){
   let a=0,z=Math.PI*.5
   for(let k=0;k<22;k++){
    const t=(a+z)*.5
    if(hueco(p,cuello(b,phi+t*lado))<.001)a=t
    else z=t
   }
   orientaciones.push(phi+z*lado)
  }
 }
 const ma=orientaciones.find(g=>{
  const v=cuello(b,g)
  return hueco(p,v)>=-.0005&&!antigua(v[0],.3645)&&!antigua(v[3].extremo,.3645)&&paso(v[0],v[3].extremo,.3645)
 })
 if(ma===undefined)return
 if(fino){registrar(true,ma,p,b,1);return}
 if(tocaP&&tocaM)ambos++
 else if(tocaP)uno++
 else otra++
 registrar(true,ma,p,b,0)
 if((ambos+uno+otra)%8===0)registrar(false,ma,p,b,0)
 if((ambos+uno+otra)%6===0&&hueco(p,cuello(b,phi))<-.03)registrar(true,phi,p,b,2)
}
const distancias=[.8452,.846,.858,.883,.94,1.10,1.60,2.95,3.08,3.097,3.125,3.149]
const offsets=[[.29,.582],[.306,.735],[.31,.933],[.425,1.044],[.46,.645],[.59,.61],[.61,.824],[.99,.59],[1.10,.813],[1.14,.854],[.29,.90],[.533,.942]]
for(let x=.30;x<7.5;x+=.3)
 for(const [h,m] of offsets)for(const q of distancias)for(const j of [1,-1])probar(x,h,m,q,j)
for(let x=.30;x<7.5;x+=.3)
 for(const [h,m] of offsets)for(const q of [.8452,.86,.91,1.02,1.16,1.25,1.40,1.65])for(const j of [1,-1])probar(x,h,m,q,j,true)
guardar('Pruebas/UE/soportal.txt',[casos.length,...casos])
console.log('   Portal ·',tangencias,'tangencias a 1 mm y',heredados,'solapes de testera anteriores.')
console.log('109 OK  Portal 19 ·',ambos+uno+otra,'guardados del plano 6 con ramal y',sueltos,'sin él. Ocupados ambos apoyos en',ambos,'casos, solo Elvira en',uno,'y solo la mula en',otra+'.')
