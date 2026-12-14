// Dos centros en zonas distantes, ramal suelto. Compara cada posición con su rescate aislado.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import C from '../../../../../../PrototipoWeb/control.json' with {type:'json'}
import {PLANO,adaptarPlano,rozandoJamba} from '../../../../../../PrototipoWeb/continuidad.js'
import {World,spawn,comienzo,restore} from '../../../../../../PrototipoWeb/motor.js'
import {enLevante,estorbaLevante,salvarLevante} from '../../../../../../PrototipoWeb/recuperarLevante.js'
import {dist,closest,clear,wall,height,enCierre,invadido,feet,parts,onStairs} from '../../../../../../PrototipoWeb/geo.js'
const url=f=>new URL(f,import.meta.url),leer=f=>JSON.parse(readFileSync(url(f))),fuente=f=>createHash('sha256').update(readFileSync(url(f))).digest('hex')
const rec=leer('../../Recinto.json')
const cont=leer('../../../../../../PrototipoWeb/contornos.json')
const per=leer('../../../../../Precision/Fueros/Perfil.json')
const prim=leer('Prismas_estudio.json')
const radios=[C.radioElvira-.0005,C.radioMula-.0005]
const copiar=o=>JSON.parse(JSON.stringify(o))
const adaptar=adaptarPlano
function barrido(poligono,paso=.2){
 const minimo=[0,1].map(k=>Math.min(...poligono.map(p=>p[k])))
 const maximo=[0,1].map(k=>Math.max(...poligono.map(p=>p[k])))
 const puntos=[]
 for(let x=minimo[0];x<=maximo[0];x+=paso)for(let y=minimo[1];y<=maximo[1];y+=paso)puntos.push([x,y])
 return puntos
}
const prom=v=>v[0].map((x,i)=>v.reduce((s,p)=>s+p[i],0)/v.length)
// También muestras normales al muro. El propio eje del zócalo quedaba
// demasiado cerca de la fachada antigua para alojar el radio de la mula.
function pared(){
 const [a,b]=cont.find(t=>t.id==='Sur19'&&t.elemento?.startsWith('España 19 · plano')).puntos
 const [x,y]=[b[0]-a[0],b[1]-a[1]],L=Math.hypot(x,y)
 const pos=[]
 for(let j=0;j<=40;j++)for(const d of [.29,.35,.4,.43,.57,.61,.67,.705])
  pos.push([a[0]+x*j/40+d*y/L,a[1]+y*j/40-d*x/L])
 return pos
}
const listados={
 Giro:barrido(rec.bolsa_segregada,.45).concat(rec.frente_exterior),
 Fueros:[...per.calle,...per.exterior],
 Jambas:feet.flatMap(t=>barrido(t,.2)),
 Espana19:cont.filter(t=>t.id==='Sur19'&&t.elemento?.startsWith('España 19')).flatMap(t=>[...t.puntos,prom(t.puntos)]),
 Espana19_frente:pared(),
 Otros:cont.filter(t=>!['Levante','Cierre','Fueros','Sur19','Pretil'].includes(t.id)).map(t=>prom(t.puntos))
}
const act=[[-75.24,45.10],[-74.35,42.5],[-74.45,41.30],[-73.5,42.80]]
const ajena=[[-75.20,45.12],[-74.35,42.51],[-74.1,41.42],[-73.37,42.58]]
const valido=(p,k)=>!wall(p,radios[k],true)&&!invadido(p,radios[k])&&!enLevante(p,radios[k])&&!rozandoJamba(p,radios[k])&&(!k||!onStairs(p))
const crear=(p,m,ma=0)=>({p,m,ma,lab:true,plano:1,s:{ramal:false},impulso:[0.,.3],trail:[[12,-48],[13,-47]],hilo:{resta:0,distancia:1}})
const datos={plano:PLANO,archivos:Object.fromEntries(['continuidad.js','recuperarLevante.js','recuperarPretil.js','rescate.js'].map(k=>[k,fuente('../../../../../../PrototipoWeb/'+k)])),grupos:{},casos:0,fallos:0,distintas:0,rastro:0,muestras:[]}
const town=spawn()
const muestrasUE=new Map()
const ne=p=>[p[1]*100,p[0]*100]
const fila=(...a)=>a.flat().map(n=>+n.toFixed(11)).join(' ')
for(const [zona,puntos] of Object.entries(listados))for(const k of [0,1]){
 const reg=datos.grupos[zona+(k?'_mula':'_persona')]={validos:0,casos:0,fallos:0,distintas:0,rastro:0}
 const r=radios[k]
 for(const p of puntos){
  if(dist(p,act[0])<8.)continue
  if(zona!=='Jambas'&&wall(p,r,false))continue
  if(zona==='Giro'&&!enCierre(p,r)||zona==='Jambas'&&!rozandoJamba(p,r)||zona!=='Jambas'&&!invadido(p,r))continue
  const solo=crear(k?town.p:p,k?p:town.m)
  try{
   if(!adaptarPlano(solo)||!valido(k?solo.m:solo.p,k))continue
  }catch{continue}
  reg.validos++
  for(let i=0;i<act.length;i++){
   const est=crear(k?act[i]:p,k?p:ajena[i]),ini=copiar(est)
   if(!estorbaLevante(est)||wall(k?est.p:est.m,radios[1-k],false))continue
   reg.casos++;datos.casos++
   let fallo
   try{
    if(!adaptar(est)||est.plano!==PLANO)throw Error('sin migración')
    if(!valido(est.p,0)||!valido(est.m,1)||estorbaLevante(est))throw Error('posición sin resolver')
    if(dist(k?est.m:est.p,k?solo.m:solo.p)>.001){reg.distintas++;datos.distintas++}
    if(JSON.stringify(ini.trail)!==JSON.stringify(est.trail)){reg.rastro++;datos.rastro++}
    if(adaptar(est))throw Error('nuevo traslado en la segunda carga')
    if(['Giro','Fueros'].includes(zona)){
     const grupo=(zona==='Giro'?4:6)+k
     if(!muestrasUE.has(grupo))muestrasUE.set(grupo,[])
     muestrasUE.get(grupo).push(fila(0,grupo,ini.ma,est.ma,ne(ini.p),ne(ini.m),ne(est.p),ne(est.m)))
    }
   }catch(e){fallo=e.message}
   if(fallo){
    if(reg.fallos<2)datos.muestras.push({zona,k,p:ini.p,m:ini.m,fallo})
    reg.fallos++;datos.fallos++
   }
  }
 }
 console.log(zona,k,reg)
}
console.log('total',datos.casos,datos.fallos,datos.distintas,datos.rastro,datos.muestras.slice(0,2))
if(process.argv.includes('--guardar'))writeFileSync(url('Mixtas.json'),JSON.stringify(datos,null,1)+'\n')
assert.equal(datos.fallos+datos.distintas+datos.rastro,0)

const ue=process.argv.indexOf('--ue')
if(ue>0){
 const casos=[]
 for(const v of muestrasUE.values())for(let i=0;i<24;i++)casos.push(v[Math.floor((i+.5)*v.length/24)])
 writeFileSync(process.argv[ue+1],[casos.length,...casos].join('\n')+'\n')
}
