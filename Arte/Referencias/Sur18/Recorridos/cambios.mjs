import {readFileSync as f,writeFileSync as w}from'node:fs'
import {gunzipSync as g}from'node:zlib'
const lista=process.argv.slice(2)
const red=x=>Math.round(x*1e5)/1e5
const quant=(l,q)=>l.length?red(l[Math.floor((l.length-1)*q)]):null
const medidas=l=>{
 l.sort((a,b)=>a-b)
 return {n:l.length,t:[.05,.5,.95,.99,1].map(q=>quant(l,q)),media:red(l.reduce((x,y)=>x+y,0)/(l.length||1))}
}
const sum=(q,fn)=>q.reduce((n,x)=>n+(fn(x)?1:0),0)
const abs=x=>Math.abs(x),hyp=Math.hypot
function analizar(datos,v,lec,mech){
 const nombres=datos.registros.map(s=>s.nombre)
 const act=mech.filter(s=>s[1]!==-1)
 const pasos=[],tope=(x,l,h)=>Math.max(l,Math.min(x,h))
 for(const [j,b] of v.entries()){
  const a=v[j-1];if(!j||b[0]!==a[0])continue
  const p=v[j-2],anterior=p&&p[0]===a[0]?p:a
  const k=lec[j],t=act[j]
  const metro=Math.hypot(b[4]-a[4],b[5]-a[5],b[6]-a[6])
  const z=Math.abs(b[6]-a[6]),r=abs(k[8]-lec[j-1][8])
  const curva=Math.hypot(b[4]-2*a[4]+anterior[4],b[5]-2*a[5]+anterior[5],b[6]-2*a[6]+anterior[6])
  const yaw=abs(b[8]-a[8]),pitch=abs(b[9]-a[9]),vista=abs(k[2]-lec[j-1][2])
  const ojos=abs(k[3]-lec[j-1][3])
  const giro=abs((b[8]-a[8])-(k[2]-lec[j-1][2])),cabeza=abs((b[9]-a[9])-(k[3]-lec[j-1][3]))
  const avance=Math.hypot(b[1]-a[1],b[2]-a[2],b[3]-a[3])
  const angular=2*Math.sin(vista*.5)*Math.min(k[9],lec[j-1][9])
  const excedente=Math.max(0,metro-angular-avance)
  const i=b[0],o=datos.registros[i]
  let causa=t[3]<=0?'fuera':k[4]+1e-5<k[7]?'recupera':k[6]-.00001<=k[7]?'rayo':'limite'
  pasos.push({i,j,nombre:o.nombre,clase:o.clase,hz:o.hz,t:b.at(-1),d:k[8],presencia:k[0],near:k[0]<.5,metro,z,r,curva,yaw:yaw*180/Math.PI,pitch:pitch*180/Math.PI,giro:giro*180/Math.PI,cabeza:cabeza*180/Math.PI,excedente,causa,interior:k[5]>.95})
 }
 const extremos=(p,k,n=5)=>{
  const elegidas=[]
  for(const s of p.slice().sort((x,y)=>y[k]-x[k])){
    if(elegidas.some(v=>v.i===s.i&&Math.abs(v.j-s.j)<10))continue
    elegidas.push({...s,[k]:red(s[k]),P:v[s.j].slice(1,4).map(red),antes:lec[s.j-1].map(red),luego:lec[s.j].map(red)})
    if(elegidas.length>=n)break
  }
  return elegidas
 }
 function resumir(p){
  const q={n:p.length,primer_plano:sum(p,v=>v.near),avance40:sum(p,v=>v.metro>.4),avance100:sum(p,v=>v.metro>1),radio40:sum(p,v=>v.r>.4),radio100:sum(p,v=>v.r>1),giro5:sum(p,v=>v.giro>5),inclinacion5:sum(p,v=>v.cabeza>5)}
  for(const k of ['d','presencia','metro','z','r','curva','yaw','pitch','giro','cabeza','excedente'])q[k]=medidas(p.map(s=>s[k]))
  return q
 }
 const claves=['total','interior','borde','suave','normal30','normal60','normal120','extremos']
 const selec=[p=>1,p=>p.interior,p=>!p.interior,p=>p.clase==='Suave',...[30,60,120].map(hz=>p=>p.hz===hz&&p.clase==='WASD'),p=>p.clase==='Extremo']
 const resumen=Object.fromEntries(claves.map((k,i)=>[k,resumir(pasos.filter(selec[i]))]))
 const picos=Object.fromEntries(['metro','r','giro','cabeza','curva'].map(k=>[k,extremos(pasos,k,24)]))
 return {resumen,picos}
}
const leer=(n,suf='')=>JSON.parse(g(f(n+suf+'.gz')))
for(const n of lista){
 const doc=JSON.parse(f(n+'.json'))
 const {resumen,picos}=analizar(doc,leer(n),leer(n,'_lectura'),leer(n,'_pasos'))
 w(n+'_estad.json',JSON.stringify({resumen,picos}))
 console.log(n,doc.pasadas,doc.lecturas,doc.errores)
 for(const q of ['total','normal60','borde','extremos']){
  const d=resumen[q]
  console.log(q,d.n,d.primer_plano,d.avance40,d.avance100,d.radio40,d.radio100,d.giro5,d.inclinacion5,d.d.t[1],d.d.media,d.metro.t[4],d.r.t[4],d.giro.t[4],d.cabeza.t[4])
 }
 for(const k of ['metro','r','giro','cabeza'])console.log(k,picos[k].slice(0,4).map(v=>[v.i,v.nombre,v.hz,+v.t.toFixed(2),v[k],v.causa]))
}
