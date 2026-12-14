// Controles de recuperación en las coordenadas de la iglesia. No lee guardados del usuario.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {dist,closest,height,clear,invadido,wallTramo,wall,move,onStairs,nearObstacle,fixedObstacles} from '../../../../../../PrototipoWeb/geo.js'
import {enLevante,estorbaLevante,salvarLevante} from '../../../../../../PrototipoWeb/recuperarLevante.js'
import {cuello,despeje} from '../../../../../../PrototipoWeb/contactoMula.js'
import C from '../../../../../../PrototipoWeb/control.json' with {type:'json'}
import {PLANO,adaptarPlano} from '../../../../../../PrototipoWeb/continuidad.js'
import {World,spawn,restore,comienzo} from '../../../../../../PrototipoWeb/motor.js'
const url=f=>new URL(f,import.meta.url),archivo=f=>readFileSync(url(f)),leer=f=>JSON.parse(archivo(f))
const sha=t=>createHash('sha256').update(t).digest('hex')
const archivos=['Sitios_levante.json','Reserva_estudio.json','Prismas_estudio.json','Rasante_estudio.json','Encaje_estudio.json',...['recuperarLevante.js','continuidad.js','geo.js','motor.js','control.json','contactoMula.js','borde.js'].map(t=>'../../../../../../PrototipoWeb/'+t)]
const firmas=Object.fromEntries(archivos.map(p=>[p,sha(archivo(p))]))
const [O,T,N]=leer('../OpticaPuertas/Geometria.json').ejes.E
const xy=(s,e)=>O.map((p,i)=>p+T[i]*s+N[i]*e)
const reserva=leer('Reserva_estudio.json'),sitios=leer('Sitios_levante.json')
const fijos=fixedObstacles(true,true),R=[C.radioElvira,C.radioMula]
const centro=[-74,43]
const id=x=>String(Math.round(10000*x))
const ne=p=>[p[1]*100,p[0]*100]
const fila=(...a)=>a.flat().map(n=>+n.toFixed(11)).join(' ')
const red=v=>+v.toFixed(7)
const modelos=['p','m']
function interior(p,anillo){
 let vueltas=0
 for(let j=0;j<anillo.length;j++){
  const a=anillo[j],b=anillo[(j+1)%anillo.length]
  if((a[1]>p[1])===(b[1]>p[1]))continue
  const m=(p[1]-a[1])/(b[1]-a[1]),x=a[0]*(1-m)+b[0]*m
  if(x>p[0])vueltas++
 }
 return (vueltas%2)!==0
}
function separacion(p,v){
 if(interior(p,v))return 0
 let d=Infinity
 for(let i=0;i<v.length;i++)d=Math.min(d,dist(p,closest(p,v[i],v[(i+1)%v.length])))
 return d
}
const anillos=sitios.previos.map(v=>({v,x0:Math.min(...v.map(p=>p[0])),x1:Math.max(...v.map(p=>p[0])),y0:Math.min(...v.map(p=>p[1])),y1:Math.max(...v.map(p=>p[1]))}))
function previa(p,r){
 return anillos.some(a=>p[0]>=a.x0-r&&p[0]<=a.x1+r&&p[1]>=a.y0-r&&p[1]<=a.y1+r&&separacion(p,a.v)<r)
}
const liberar=(p,k)=>!wall(p,R[k]-.0005,true)&&!invadido(p,R[k]-.0005)&&!interior(p,reserva.bolsa_xy)
function verificarLugares(){
 return modelos.map((n,k)=>{
  let d0=Infinity,dz=0
  for(const p of sitios[n]){
   assert(!onStairs(p)&&liberar(p,k)&&!wall(p,R[k]+.04,true)&&!invadido(p,R[k]+.04),JSON.stringify({p,k}))
   assert(fijos.every(o=>!nearObstacle(p,o,R[k]+.04)))
   const des=p.map((v,i)=>v+.48*N[i]),q=move(p,des,R[k],true,fijos,!!k)
   assert(dist(q,des)<.0001,JSON.stringify({p,k,q,des}))
   d0=Math.min(d0,dist(q,p));dz=Math.max(dz,Math.abs(height(q)-height(p)))
  }
  return {actor:n,n:sitios[n].length,salida_minima:red(d0),salto_maximo:red(dz)}
 })
}
const salida={node:process.version,plano:PLANO,firmas,metodo:'Comprobación sin acceso a partidas personales. Los casos sintéticos conservan carga, decisiones, ramal y rastro narrativo. Nuevos apoyos comprobados con la colisión activa y paso de 48 cm hacia la explanada.',sitios:verificarLugares(),
 grupos:{},sinCambio:0,fallos:[],recuperados:0,mundo:0,traslado_maximo_m:[0,0],giros_de_mula:0}
console.log('sitios',salida.sitios)
const casos=[],resultHash=createHash('sha256')
const rapido=process.argv.includes('--rapido'),forzar=process.argv.includes('--solo-funcion')
const usarPlano=PLANO>=8&&!forzar
const estad=grupo=>salida.grupos[grupo]??(salida.grupos[grupo]={n:0,soloElvira:0,soloMula:0,ambos:0,soloGiro:0})
const casco=(v,r,modo)=>modo?!!wallTramo(v[0],v[3].extremo,r-.0005,true):false
function probar(p,m,ma,juntos,grupo,serie=false){
 const d={p:p.slice(),m:m.slice(),ma,lab:true,plano:7,s:{ramal:juntos},trail:[],impulso:[.02,.03]}
 if(!estorbaLevante(d)){salida.sinCambio++;return}
 const estado=structuredClone(d)
 const a=estad(grupo);a.n++
 let fallo=''
 try{
  const movida=usarPlano?adaptarPlano(d):salvarLevante(d)
  if(!movida)throw Error('sin traslado')
  if(usarPlano&&d.plano!==PLANO)throw Error('versión sin avanzar')
  if(estorbaLevante(d))throw Error('persisten intersecciones')
  if(!liberar(d.p,0)||!liberar(d.m,1))throw Error('actor sobre muro o mobiliario')
  if(d.s.ramal!==juntos||d.impulso!==undefined)throw Error('estado narrativo o velocidad')
  const l=dist(d.p,d.m)
  if(l<R[0]+R[1]-1e-7||juntos&&(l<1.84-1e-6||l>3.100001))throw Error('distancia entre los cuerpos')
  if(juntos&&!clear(d.p,d.m,.09995,true))throw Error('cuerda')
  if(dist(centro,d.m)<6){
   const v=cuello(d.m,d.ma)
   if(despeje(d.p,v)<-.000501)throw Error('solape con el animal')
   if([v,v[3].grupa,v[3].flanco].some(t=>wallTramo(t[0],t[3].extremo,t[1]-.000501,true)))throw Error('animal en muro')
   if(onStairs(d.m))throw Error('mula sobre Subida')
  }
  const dx=dist(p,d.p),dm=dist(m,d.m)
  if(dx>.00001&&dm>.00001)a.ambos++
  else if(dx>.00001)a.soloElvira++
  else if(dm>.00001)a.soloMula++
  else a.soloGiro++
  if(Math.abs(ma-d.ma)>.00001)salida.giros_de_mula++
  salida.traslado_maximo_m=[red(Math.max(dx,salida.traslado_maximo_m[0])),red(Math.max(dm,salida.traslado_maximo_m[1]))]
  if(!juntos&&dist(p,m)>6.0&&dx>.000001&&dm>.000001)throw Error('recua distante movida')
  const clave=fila(+juntos,+grupo,ma,d.ma,ne(p),ne(m),ne(d.p),ne(d.m))
  if(serie)casos.push(clave)
  resultHash.update(clave+'\n')
  if(usarPlano&&a.n%(rapido?60:187)===1){
   const data=comienzo()
   Object.assign(data,{lab:true,plano:7,p:estado.p,m:estado.m,ma,entry:-1,impulso:estado.impulso})
   data.s.ramal=juntos
   const previo=JSON.stringify([data.s,data.hilo,data.trail])
   const w=new World(restore(data))
   assert(w.ajustePlano)
   assert.equal(previo,JSON.stringify([w.data.s,w.data.hilo,w.data.trail]))
   assert.deepEqual(w.data.p,d.p);assert.deepEqual(w.data.m,d.m)
   const nueva=JSON.parse(JSON.stringify(w.data))
   const otra=new World(restore(nueva))
   assert(!otra.ajustePlano);assert.deepEqual(otra.data.p,d.p);assert.deepEqual(otra.data.m,d.m)
   salida.mundo++
  }
  salida.recuperados++
 }catch(err){
  fallo=err.message
  salida.fallos.push({p,m,ma,juntos,grupo,motivo:fallo,p2:d.p,m2:d.m,a2:d.ma})
  if(salida.fallos.length<=4)console.error('error',salida.fallos.at(-1))
  if(salida.fallos.length>30)throw err
 }
}
const base=spawn(),pueblo=base.m
console.log('plano',PLANO,'pueblo',pueblo)
const paso=rapido?25:4
for(let i=-230;i<360;i+=paso)for(let j=25;j<=280;j+=paso){
 const p=xy(i*.01,j*.01)
 if(previa(p,R[0]-.0005))continue
 probar(p,pueblo,.4,false,0,((i+j)%11)===0)
}
console.log('persona',salida.grupos[0],salida.fallos.length)
let semilla=371606
const random=()=>((semilla=(Math.imul(1664525,semilla)+1013904223)>>>0)/4294967296)
for(let j=0;j<(rapido?1400:28000);j++){
 const m=xy(random()*6.98-3.14,.575+3.14*random())
 if(previa(m,R[1]-.0005))continue
 const a=random()*2*Math.PI
 if(j%11===0){probar(base.p,m,a,false,1,true);continue}
 const theta=random()*2*Math.PI
 const L=[.8452,.8459,.858,.91,1.09,1.5,1.84,2.20,2.54,2.77,3.05,3.1,3.145,3.149][Math.floor(random()*14)]
 const p=[m[0]+L*Math.sin(theta),m[1]+L*Math.cos(theta)]
 if(previa(p,R[0]-.0005))continue
 const juntos=j%4!==0
 if(juntos){
  const n=Math.ceil(L/.05);let viable=true
  for(let k=1;k<n;k++)if(previa([m[0]+(p[0]-m[0])*k/n,m[1]+(p[1]-m[1])*k/n],.06)){viable=false;break}
  if(!viable)continue
 }
 const v=cuello(m,a)
 const conSolape=despeje(p,v)<-.0005||[v,v[3].flanco,v[3].grupa].some(w=>previa(w[3].extremo,w[1]-.0005)||previa(w[0],w[1]-.0005))
 probar(p,m,a,juntos,conSolape?3:2,true)
}
salida.huella=resultHash.digest('hex');salida.muestras_ue=casos.length
console.log(salida.grupos,salida.recuperados,salida.sinCambio,salida.mundo,salida.fallos.length,salida.huella)
const arg=process.argv.indexOf('--ue')
if(arg>0)writeFileSync(process.argv[arg+1],[casos.length,...casos].join('\n')+'\n')
if(process.argv.includes('--guardar'))writeFileSync(url('Reanudacion.json'),JSON.stringify(salida,null,1)+'\n')
assert.equal(salida.fallos.length,0)
