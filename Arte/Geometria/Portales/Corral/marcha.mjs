// La única mutación de importación es la sustitución de este recorte en memoria.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const raiz=new URL('../../../../',import.meta.url)
const u=(r,p=import.meta.url)=>new URL(r,p)
const cargar=(a,p)=>JSON.parse(readFileSync(u(a,p),'utf-8'))
const huella=f=>createHash('sha256').update(readFileSync(f)).digest('hex')
const nombre=process.argv.includes('--estrecha')?'Estrecha':'Pie0556'
const datos=cargar('Control.json'),parche=cargar(nombre+'.json')
const raizWeb=u('PrototipoWeb/',raiz),aplicado=readFileSync(u('borde.js',raizWeb),'utf-8').includes('/Pie0556.json')
const urlB=u('Arte/Nube/Borde.json',raiz),original=cargar(urlB.href)
const anexado={celdas:[...original.celdas,...parche.celdas],vertices:[...original.vertices,...parche.vertices],
 triangulos:[...original.triangulos,...parche.triangulos.map(([a,b,c,t])=>[a+original.vertices.length,b+original.vertices.length,c+original.vertices.length,t])]}
const bases=['PrototipoWeb/geo.js','PrototipoWeb/motor.js','PrototipoWeb/borde.js','PrototipoWeb/contornos.json','Arte/Geometria/Alfonso_ensayo.glb','Arte/Nube/suelo2025.json','Arte/Nube/Borde.json','Pruebas/Mision/Llegada/AN10/Aventura.json']
const informe={propuesta:nombre,integrado:aplicado,sha256:huella(u(nombre+'.json')),archivos:Object.fromEntries(bases.map(r=>[r,huella(u(r,raiz))]))}
async function mod(prueba){
 const sufijo='?control_556_'+Number(prueba)
 let interceptado=0
 const hook=registerHooks({resolve(n,c,next){
    const rec=next(n,c)
    if(!c.parentURL?.endsWith(sufijo))return rec
    if(prueba&&!aplicado&&rec.url===urlB.href){interceptado++;return {...rec,url:'data:application/json,'+encodeURIComponent(JSON.stringify(anexado)),format:'json'}}
    if((!prueba||nombre==='Estrecha')&&aplicado&&rec.url.endsWith('/Pie0556.json')){interceptado++;return {...rec,url:'data:application/json,'+encodeURIComponent(JSON.stringify(prueba?parche:{vertices:[],celdas:[],triangulos:[]})),format:'json'}}
    return rec.url.endsWith('.js')?{...rec,url:rec.url+sufijo}:rec
 }})
 try{
  const g=await Promise.all(['geo.js','motor.js','borde.js'].map(nombre=>import(u(nombre+sufijo,raizWeb))))
  assert.equal(interceptado,Number(prueba!==aplicado||nombre==='Estrecha'&&aplicado))
  const m=Object.assign({},...g)
  for(const [f,c] of parche.celdas)assert.equal(m.bordeCells.has(1000*f+c),prueba)
  return m
 }finally{hook.deregister()}
}
const a=await mod(false),b=await mod(true),dt=1/60
const r=x=>+x.toFixed(7),celdas=new Set(parche.celdas.map(([i,j])=>i*1000+j))
const xmin=Math.min(...parche.vertices.map(v=>v[0])),ymin=Math.min(...parche.vertices.map(v=>v[1]))
const zona=([x,y])=>celdas.has(Math.floor(305-y*2)*1000+Math.floor(305+x*2))
const ue=new Map()
for(const f of parche.triangulos)for(let j=0;j<3;j++){
 const a=f[j],b=f[(j+1)%3],k=[a,b].sort((a,b)=>a-b).join('/')
 if(ue.has(k))ue.delete(k)
 else ue.set(k,[parche.vertices[a],parche.vertices[b]])
}
const ext=[...ue.values()]
let delta=0,n=0,dv=0,dentro=0
for(let j=0;j<ext.length;j++)for(let i=0;i<=200;i++){
 let p=a.lerp(ext[j][0],ext[j][1],i/200)
 delta=Math.max(delta,Math.abs(a.height(p)-b.height(p)));n++
}
for(let p of parche.vertices)dv=Math.max(dv,Math.abs(b.height(p)-p[2]))
for(let i=1;i<200;i++)for(let j=1;j<200;j++){
 const p=[xmin+.01*i,ymin+.01*j];if(!zona(p))continue
 assert(Number.isFinite(b.bordeZ(...p)))
 dentro++
}
assert(delta<1.e-5&&dv<1.e-5,JSON.stringify({delta,dv}))
informe.cierre={limite_m:r(delta),limite_n:n,prueba_n:dentro,max_error_nodos_m:r(dv)}
const texto=cargar('Pruebas/Mision/Llegada/AN10/Aventura.json',raiz).tramos[9]
function ruta(m){
 const d=m.spawn()
 Object.assign(d,{p:texto.inicio.slice(),m:texto.animal.slice(),t:texto.inicioT,yaw:1.04,lab:true})
 d.s.ramal=false;d.s.minuto=560
 let w=new m.World(d),hash=createHash('sha256'),total=0,paso=[]
 let cerca=Infinity,cam=Infinity
 for(const pk of [158,183]){
   w.startWalk(m.main,1,1.65,pk)
   let i=0
   while(w.follow&&i<5400){
    w.step(dt,{});i++
    const c=w.camera(dt,false,false)
    const sep=([x,y])=>Math.hypot(Math.max(xmin-x,0,x-11),Math.max(80.5-y,0,y-82.5))
    cerca=Math.min(cerca,sep(d.p));cam=Math.min(cam,sep(c.position))
    hash.update(JSON.stringify([d.p,m.height(d.p),d.m,m.height(d.m),d.t,c]))
   }
   paso.push({pk,n:i,x:d.p[0],y:d.p[1]})
   assert(i<5400)
   total+=i
 }
 return{paso,total,dist_elvira_m:r(cerca),dist_camara_m:r(cam),sha256:hash.digest('hex')}
}
informe.ruta={actual:ruta(a),propuesta:ruta(b)}
assert.deepEqual(informe.ruta.actual,informe.ruta.propuesta)
const posicion=(q,x,y)=>q.eje.map((v,i)=>v+x*q.T[i]+y*q.N[i])
function paso(m,origen,destino,radio,vel){
 const n=Math.ceil(m.dist(origen,destino)/(vel*dt)),avance=destino.map((q,i)=>(q-origen[i])/n)
 let p=origen.slice(),dz=0,frenos=0,solapes=0
 for(let i=0;i<n;i++){
   const q=m.move(p,[p[0]+avance[0],p[1]+avance[1]],radio,true,[],radio>.5)
   dz=Math.max(dz,Math.abs(m.height(p)-m.height(q)))
   if(m.dist(q,p)<.0001)frenos++
   if(m.wall(q,radio-.0006,true))solapes++
   p=q
 }
 return {ok:m.dist(p,destino)<.003,frenos,solapes,dz,fin:p.map(r)}
}
function trayectos(m,frontal){
 const casos=[]
 for(const nombre of ['madera','derecha'])for(const [actor,R]of[['Elvira',.275],['Mula',.57]])for(const v of [1.65,3.2])for(const sentido of [1,-1]){
  const q=datos[nombre],o={nombre,actor,R,v,sentido,n:0,llegan:0,solapes:0,max_dz:0,fallos:[]}
  for(let i=0;i<=24;i++){
    const d=R+.045+i*.025,alfa=(i-12)*.05
    let desde=frontal?posicion(q,alfa,2.01):posicion(q,-1.35,d)
    let hasta=frontal?posicion(q,alfa,R+.045):posicion(q,1.35,d)
    if(sentido<0)[desde,hasta]=[hasta,desde]
    if(m.wall(desde,R-.0006,true)||m.wall(hasta,R-.0006,true))continue
    const res=paso(m,desde,hasta,R,v)
    o.n++;o.solapes+=res.solapes;o.max_dz=Math.max(o.max_dz,res.dz)
    if(res.ok)o.llegan++
    else o.fallos.push([r(frontal?alfa:d),res.fin])
  }
  o.max_dz=r(o.max_dz)
  casos.push(o)
 }
 return casos
}
for(const [k,f]of[['frente',true],['a_traves',false]]){
 const result={actual:trayectos(a,f),propuesta:trayectos(b,f)}
 for(const m of ['actual','propuesta']){
   for(const h of ['madera','derecha']){
    const v=result[m].filter(q=>q.nombre===h)
    console.log(k,m,h,v.reduce((s,x)=>s+x.n,0),v.reduce((s,x)=>s+x.llegan,0),v.reduce((s,x)=>s+x.solapes,0),Math.max(...v.map(x=>x.max_dz)))
   }
 }
 informe[k]=result
}
function escapes(m,radius,vel){
 const t={evaluados:0,bloqueos:0,calle:0,arranques:0,vacios:0,max_z:0,interiores:0,atrapados:0,ejemplo:[]}
 for(let k=0;k<=200;k+=2)for(let j=0;j<=200;j+=2){
  const p=[xmin+k*.01,ymin+j*.01]
  if(m.wall(p,radius-.0006,true))continue
  const d=p.map((v,i)=>v-datos.madera.eje[i]).reduce((q,x,i)=>q+x*datos.madera.N[i],0)
  if(d<0)continue
  t.evaluados++
  if(!zona(p))continue
  t.calle++
  let escapes=0,rechazados=0
  for(let a=0;a<16;a++){
   const b=2*Math.PI*a/16
   const hacia=[p[0]+Math.sin(b)*vel*dt,p[1]+Math.cos(b)*vel*dt]
   const q=m.move(p,hacia,radius,true,[],radius>.5)
   if(m.dist(q,p)>.002)escapes++
   else rechazados++
   if(m.wall(q,radius-.0006,true))t.bloqueos++
   t.max_z=Math.max(t.max_z,Math.abs(m.height(q)-m.height(p)))
  }
  t.arranques+=escapes+rechazados;t.vacios+=rechazados
  if(!escapes)t.atrapados++
  // Camino de salida local a la calle, incluidos arranques en el talud.
  let libre=false
  for(const k of [-2,-1,0,1,2]){
   const vx=.19*k,vy=-Math.sqrt(1-vx*vx)
   let z=p
   for(let j=0;j<Math.ceil(1.7/(dt*vel));j++){
     const q=m.move(z,[z[0]+dt*vel*vx,z[1]+dt*vel*vy],radius,true,[],radius>.5)
     if(q[1]<=80.495){libre=true;break}
     if(m.dist(z,q)<.0005)break
     z=q
   }
   if(libre)break
  }
  if(!libre){t.interiores++;if(t.ejemplo.length<3)t.ejemplo.push(p)}
 }
 t.max_z=r(t.max_z)
 return t
}
informe.salidas=[]
for(const radio of [.275,.57])for(const vel of [1.65,3.2]){
 const salida={radio,vel,actual:escapes(a,radio,vel),propuesta:escapes(b,radio,vel)}
 console.log(JSON.stringify(salida));informe.salidas.push(salida)
}
console.log(JSON.stringify(informe.ruta),JSON.stringify(informe.cierre))
assert.equal(informe.sha256,datos.lotes[nombre])
if(nombre==='Pie0556'){
 for(const k of ['frente','a_traves'])for(const res of informe[k].propuesta){
   assert.equal(res.n,res.llegan);assert.equal(res.solapes,0);assert(res.max_dz<.09)
 }
 for(const t of informe.salidas)for(const k of ['bloqueos','interiores','atrapados','vacios'])assert.equal(t.propuesta[k],0)
}
writeFileSync(u('Marcha_' +nombre+'.json'),JSON.stringify(informe,null,1)+'\n')
