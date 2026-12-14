/** Ensayo aislado del controlador real sobre la geometría temporal de 0571.
No modifica ni importa recorridos operativos. Node 24. */
import {registerHooks} from 'node:module'
import fs from 'node:fs'
import {createHash}from'node:crypto'
import {fileURLToPath,pathToFileURL}from'node:url'
const h=new URL('./',import.meta.url), P=new URL('../../../PrototipoWeb/',h)
const variante=process.argv[2]??'Recinto'
const margen=Number(process.argv[3]||1.41)
if(!['Base','Completa','Recinto'].includes(variante)||!(margen>=.50&&margen<=1.50))throw Error('Variante o margen fuera de rango')
const firma=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex')
const leer=p=>JSON.parse(fs.readFileSync(new URL(p,h)))
const ps=leer('Contorno.json').slice(0,({Base:0,Parcial:5,Completa:8,Recinto:8})[variante])
if(variante==='Recinto')ps.push(...leer('Puerta.json'))
const geo=new URL('geo.js',P), moduleURL=new URL('malla.mjs',h)
registerHooks({load(url,ctx,next){
 if(url===new URL('borde.js',P).href){
  const src=fs.readFileSync(new URL(url),'utf8')
  const source=src.replace(/const piezas=\[([^\]\n]+)\]/, 'const piezas=[$1].filter(p=>!(p.celdas.length===382&&p.vertices.length===1018&&p.triangulos.length===1908))')
  return {source,format:'module',shortCircuit:true}
 }
 if(url===geo.href){
  let source=fs.readFileSync(geo,'utf8')
  // Separar esta zona aun cuando ya haya sido integrada por el empaquetador.
  source=source.replace('import contornos from', 'import todos from').replace('// Coordenadas de simulación', "const contornos=todos.filter(k=>k.id!=='Fernan12')\n// Coordenadas de simulación")
  if(!source.includes('const contornos=todos.filter'))throw Error('Ha cambiado la declaración de contornos. Revisar integración.')
  if(variante!=='Base'){
   source="import {ensayoFG} from '"+moduleURL.href+"'\n"+source.replace('return cuadricula([x,y])','return ensayoFG(x,y,cuadricula([x,y]))')
   source=source.replace('const contornos=todos.filter','const anteriores=todos.filter').replace('// Coordenadas de simulación', 'const contornos=[...anteriores,...'+JSON.stringify(ps)+']\n// Coordenadas de simulación')
  }
  return{source,format:'module',shortCircuit:true}
 }
 return next(url,ctx)
}})
const {path,roads,move,wall,height,dist,invadido,fixedObstacles,nearObstacle,onStairs,wallTramo}=await import(geo.href)
import {guiaAlto} from './guia.mjs'
const tr=[...leer('Ajuste.json').uvw.slice(0,7),[13.35,.415,88],[14.31,.527,87.84]]
const a=-30.55,b=75.9,x=9.88/Math.hypot(9.88,9.84),y=-9.84/Math.hypot(9.88,9.84)
const XY=(u,v)=>[a+u*x-v*y,b+u*y+v*x],UV=([i,j])=>[(i-a)*x+(j-b)*y,(a-i)*y+(j-b)*x]
function cotaLateral(u){let i=1;while(i<tr.length-1&&tr[i][0]<u)i++;const [q,r]=tr[i-1],[s,t]=tr[i];return r+(t-r)*Math.max(0,Math.min(1,(u-q)/(s-q)))}
const via=id=>path(roads.find(p=>p[5]===String(id))[2])
const alta=via(292739207),baja=via(292739247),ob=fixedObstacles(true,true)
const guia=p=>guiaAlto(p,margen)
const A=54.55,B=75,C=20,F=baja.length
function tramo(camino,inicio,fin,fn=p=>p){
 const n=Math.ceil((fin-inicio)/.04),pts=[]
 for(let j=0;j<=n;j++)pts.push(fn(camino.at(inicio+(fin-inicio)*j/n)))
 return path(pts)
}
const rutas={alta:tramo(alta,A,B),baja:tramo(baja,C,F),guiada:tramo(alta,A,B,guia)}
rutas.reunion=path([...rutas.baja.points,...rutas.guiada.points.slice(1)])
function perfil(linea){
 let lo=Infinity,grad=0,at,mu=0,bloques=0,afectado=0,angulo,anterior,slope,menorConObjetos=Infinity,peorObstaculo
 let pts=[];const n=Math.ceil(linea.length/.023)
 for(let j=0;j<=n;j++){
  const s=linea.length*j/n,p=linea.at(s),z=height(p),res=wall(p,1.98,true)
  if(res&&res.d<lo){lo=res.d;at=[s,...p]}
  if(j>0&&Math.abs(z-anterior)>(grad*linea.length/n)){grad=Math.abs((z-anterior)*n/linea.length);angulo=[s,...p]}
  const m=invadido(p,.275)
  if(m)bloques++
  if(onStairs(p))mu++
  const dto=alta.near(p).d
  if(dto>afectado)afectado=dto
  for(const obst of ob){
   const o=nearObstacle(p,obst,1.65)
   if(o&&o.d-o.reach<menorConObjetos){menorConObjetos=o.d-o.reach;peorObstaculo=[...p,...obst[0],obst[1]]}
  }
  anterior=z
  if(j%6===0||j===n)pts.push([s,...p,z,dto,res?.d??1.98])
 }
 return{longitud:linea.length,n,lo,at,grad,angulo,bloques,pasosEscalera:mu,afectado,menorConObjetos:menorConObjetos+1.65,peorObstaculo,pts}
}
const perf=Object.fromEntries(Object.entries(rutas).map(([k,l])=>[k,perfil(l)]))
for(const [k,{lo,grad,bloques,afectado,menorConObjetos,peorObstaculo}]of Object.entries(perf))console.log(k,lo,grad,bloques,afectado,menorConObjetos,peorObstaculo)
const pruebas=[]
const T0=performance.now()
function correr(linea,dir,r,v,hz,obs=[],limite=.00005){
 const ini=dir===1?0:linea.length,fin=linea.length-ini,ds=v/hz
 let paso=0,p=linea.at(ini),error=0,desnivel=0,altura=0,anormal=0,menor=9,exceso=0,indice,dif
 const q=linea.at(fin),n=Math.ceil(linea.length/ds)
 if(invadido(p,r-.0005)||wall(p,r-.0005,true))return [false,0,'inicio',0,0,0,null]
 let indirectos=0
 for(paso=1;paso<=n;paso++){
  const z=height(p),m=linea.at(ini+dir*Math.min(linea.length,paso*ds))
  const d=dist(p,m),t=Math.min(1,ds/(d||1)),w=move(p,[p[0]+(m[0]-p[0])*t,p[1]+(m[1]-p[1])*t],r,true,obs,r>.4)
  const e=dist(w,m)
  error=Math.max(error,e)
  altura=Math.max(altura,Math.abs(z-height(w)))
  if(dist(w,p)<1e-8||e>.25)break
  if(wall(w,r-.0005,true)){anormal++;break}
  const f=wall(w,1.50,true)
  menor=Math.min(menor,(f?.d??1.50)-r)
  p=w
 }
 return [dist(p,q)<limite,paso,error,altura,menor,anormal,p]
}
const ajustes=[[.275,[.5,1.65,3.85]],[.57,[.5,1.77]]]
for(const [k,l]of Object.entries(rutas))for(const [r,vs]of ajustes)for(const v of vs)for(const hz of [30,60,120])for(const dir of [1,-1]){
 const t=correr(l,dir,r,v,hz);pruebas.push([k,dir,r,v,hz,...t])
}
const cruces=[]
for(let j=0;j<=(margen===1.41?57:-1);j++){
 const m=.1+j*.245
 for(const l of [-1,-.35,0,.35,1]){
  const p=XY(m-l,cotaLateral(m-l)-1.28),q=XY(m+l,cotaLateral(m+l)+1.23)
  if(m-Math.abs(l)<.10||m+Math.abs(l)>14.24)continue
  const eje=path([p,q])
  for(const [r,vs]of ajustes)for(const v of [vs[0],vs.at(-1)])for(const hz of [30,60,120])for(const dir of [1,-1]){
   const t=correr(eje,dir,r,v,hz)
   cruces.push([m,l,dir,r,v,hz,...t])
  }
 }
}
const vuelta=performance.now()-T0
const resultados={variante,fuente:{geo:firma(geo),malla:firma(new URL('Pie0571.json',h)),tramos:ps.length},campos:['trayecto','sentido','radio','rapidez','Hz','completo','tics','error','salto_m','holgura_m','nPenetraciones','fin'],pruebas,perf,cruces,vuelta_ms:vuelta}
for(const k of Object.keys(rutas)){const q=pruebas.filter(x=>x[0]===k);console.log('eje',k,q.filter(x=>x[5]).length,'/',q.length,'pico marcha',Math.max(...q.map(x=>x[8])))}
console.log('cruces',cruces.filter(x=>x[6]).length,cruces.length,'mal inicio',cruces.filter(x=>x[8]==='inicio').length,'ms',vuelta)
if(process.argv[4])fs.writeFileSync(process.argv[4],JSON.stringify(resultados,(k,v)=>typeof v==='number'?+v.toFixed(7):v))
