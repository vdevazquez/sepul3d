// Dos incidencias lejanas en versiones anteriores. El rastro inicial conserva los granos al migrar.
import {G,F,M,leer,web,guardar,lotesActivos} from './banco.mjs'
import {strict as assert} from 'node:assert'
const {radioMula:rm,radioElvira:rp}=M.C
const centro=p=>[0,1].map(j=>p.reduce((a,b)=>a+b[j],0)/p.length)
const fichas=leer(web('contornos.json'))
const partida=M.comienzo()
partida.trail=[partida.m.slice()]
partida.entry=-1
partida.lab=true
partida.impulso=[.39,.02]
const pruebas={},errores=[]
const nuevo=lotesActivos.map(l=>[l.id,l.nuevas.map(x=>centro(x.p))])
const antiguo=['Levante','Fernan12'].map(id=>[id,fichas.filter(h=>h.id===id).map(h=>centro(h.puntos))])
for(const [id,puntos]of nuevo)for(const [calle,sitios]of antiguo){
 const clave=id+'/'+calle
 const n=pruebas[clave]={casos:0,correctos:0,insuficientes:0,maximoP:0,maximoM:0,errores:0}
 for(let i=0;i<puntos.length;i++)for(let j=0;j<sitios.length;j++)for(const cerca of [true,false]){
  if(puntos.length>15&&i%5)continue
  const p=cerca?puntos[i]:sitios[j],m=cerca?sitios[j]:puntos[i]
  for(const ma of [0,Math.PI/2,Math.PI,-Math.PI/2]){
   if(G.dist(p,m)<8||G.wall(p,rp-.0005,false)||G.wall(m,rm-.0005,false)){n.insuficientes++;continue}
   const d={...structuredClone(partida),p,m,ma,plano:calle==='Fernan12'?8:7}
   const puntoNuevo=F.afectaMuretes(d)
   if(!puntoNuevo){n.insuficientes++;continue}
   n.casos++
   try{
    const w=new M.World(structuredClone(d)),s=w.data
    const a=G.dist(s.p,d.p),b=G.dist(s.m,d.m)
    assert(w.ajustePlano&&s.plano===10&&a>0&&b>0,'corrección incompleta')
    assert(!s.impulso&&!F.afectaMuretes(s),'impulso o solape')
    assert(!G.wall(s.p,rp-.0005,true)&&!G.wall(s.m,rm-.0005,true),'pared')
    assert.deepEqual(s.s,d.s)
    assert.deepEqual(s.hilo,d.hilo)
    assert.deepEqual(s.trail,d.trail)
    const w2=new M.World(structuredClone(s))
    assert(!w2.ajustePlano)
    assert.deepEqual(w2.data,s)
    n.maximoP=Math.max(n.maximoP,a);n.maximoM=Math.max(n.maximoM,b);n.correctos++
   }catch(e){if(++n.errores<3)errores.push({clave,i,j,p,m,ma,causa:String(e).slice(0,320)})}
  }
 }
}
console.log(pruebas,errores)
guardar('Compuestas.json',{pruebas,errores,criterio:'Centros de prismas separados más de 8 m. Se permutan posiciones, cuatro orientaciones y versiones 7 y 8 del plano. El rastro de grano y las variables de misión se cotejan tras dos aperturas.'})
if(!process.argv.includes('--diagnostico'))assert.equal(errores.length,0)
