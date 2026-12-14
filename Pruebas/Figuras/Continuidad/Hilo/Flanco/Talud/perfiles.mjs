/**
 * Paso perpendicular y paralelo a la calle. Cada intento llama a move sin
 * aceleración ni otros actores. Separamos la raíz, la rapidez y el tamaño del
 * paso numérico para que un rechazo no oculte un defecto de la cámara.
 */
import {move,dist,height,wall,onStairs,roads,path}from '../../../../../../PrototipoWeb/geo.js'
import fs from 'node:fs'
import {createHash}from 'node:crypto'
const f=s=>new URL(s,import.meta.url)
const plano=process.env.ENSAYO||'Base'
const huella=createHash('sha256').update(fs.readFileSync(process.env.GEO)).digest('hex')
const via=id=>path(roads.find(x=>String(x[5])===String(id))[2])
const principal=via('292739207'),servicio=via('292739247')
const a=[-29.24,71.99],b=[-44.22,90.82],l=dist(a,b),rumbo=[(b[0]-a[0])/l,(b[1]-a[1])/l],normal=[rumbo[1],-rumbo[0]]
const origen=principal.near(a).m
const punto=(s,e)=>[a[0]+s*rumbo[0]+e*normal[0],a[1]+s*rumbo[1]+e*normal[1]]
const lineas=[],radio=[.275,.57]
function proponer(clase,pk,q,r){
 const largo=dist(q,r)
 const n=Math.ceil(largo/.014)
 const muestras=[]
 for(let j=0;j<=n;j++){
  const u=j/n,c=[q[0]+(r[0]-q[0])*u,q[1]+(r[1]-q[1])*u]
  muestras.push({c,z:height(c),h:wall(c,1,true)?.d??1,e:onStairs(c)})
 }
 const despeje=Math.min(...muestras.map(v=>v.h))
 const z0=height(q),z1=height(r),pendiente=Math.max(...muestras.slice(1).map((v,j)=>Math.abs(v.z-muestras[j].z)*n/largo))
 if(despeje<.29||muestras.some(v=>v.e))return
 if(clase==='cruce'&&(Math.abs(z0-z1)<2.05||pendiente<1.5))return
 lineas.push({clase,pk,q,r,z0,z1,largo,pendiente,despeje})
}
for(let j=0;j<=32;j++){
 const s=.1*j
 proponer('cruce',origen+s,punto(s,0),punto(s,3.4))
}
proponer('calle',origen,principal.at(origen),principal.at(origen+4.25))
proponer('servicio',27,servicio.at(27),servicio.at(32))
const salida={plano,huella,origen,radio,lineas,conteos:{},pruebas:[]}
function mover(k,hz,v,radio,sentido){
 const t=lineas[k],{largo}=t
 const a=sentido===1?t.q:t.r,b=sentido===1?t.r:t.q
 const animal=radio>.4
 let p=a,pico=0,avance=0,tics=0
 const z=height(p)
 while(tics++<largo/v*hz+12){
  const d=dist(p,b)
  if(d<1e-6)break
  const u=Math.min(1,v/hz/d),q=[p[0]+(b[0]-p[0])*u,p[1]+(b[1]-p[1])*u]
  const c=move(p,q,radio,true,[],animal)
  if(dist(c,p)<1e-8)break
  pico=Math.max(pico,Math.abs(height(c)-height(p)))
  avance+=dist(p,c);p=c
 }
 const completa=dist(p,b)<1e-5
 const key=[t.clase,animal?'mula':'a_pie',sentido,hz,v].join('/')
 const c=salida.conteos[key]??={intentos:0,pasan:0,rechazos:0,desnivel:0}
 c.intentos++;if(completa)c.pasan++;else c.rechazos++
 c.desnivel=Math.max(c.desnivel,Math.abs(height(p)-z))
 return [k,hz,v,radio,sentido,+completa,tics,avance,Math.abs(height(p)-z),pico,...p]
}
salida.campos=['perfil','Hz','m/s','radio','sentido','completo','tics','avance','desnivel','pico_por_tic','x_final','y_final']
for(const [k,t]of lineas.entries())for(const r of radio){
 if(t.despeje<r+.005)continue
 for(const hz of [30,60,120])for(const v of r>.4?[.5,1.77]:[.5,1.65,3.85])for(const sentido of [1,-1])
  salida.pruebas.push(mover(k,hz,v,r,sentido))
}
for(const clase of ['cruce','calle','servicio']){
 const t=salida.pruebas.filter(r=>lineas[r[0]].clase===clase)
 console.log(plano,clase,lineas.filter(q=>q.clase===clase).length,t.length,t.filter(q=>q[5]).length)
}
fs.writeFileSync(f(plano+'.json'),JSON.stringify(salida,(k,v)=>typeof v==='number'?+v.toFixed(6):v)+'\n')
