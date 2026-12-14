/* Simula cargas desde el plano anterior. Las posiciones antiguas se filtran
 * por el mapa público anterior. Los casos de la calle no se inventan. */
import {G,M,Q,F,anterior as original,aparejoAnterior,leer,guardar,fuentes,partes,muro,web}from'./banco.mjs'
import {readFileSync,writeFileSync}from'node:fs'
import assert from'node:assert/strict'
const {height,wall,invadido,dist,closest,clear,wallTramo,move}=G
const {World,bearing,C}=M

const dir='../Pruebas/Figuras/Continuidad/Hilo/Flanco/'
const archivo=s=>JSON.parse(readFileSync(web(dir+s)))
const referencia=archivo('Peldaños/05.json')
const radios=[C.radioElvira,C.radioMula]
const primer=archivo('Lugares.json').lugares
const pasos=archivo('C/Altura.json')[0].pruebasAltura
const {origen:o,T:t,N:n}=muro
const normal=(u,v)=>[o[0]+t[0]*u+n[0]*v,o[1]+t[1]*u+n[1]*v]
const tramo=u=>{
 const j=muro.uvw.slice(1).findIndex(x=>x[0]>=u),[a,v]=muro.uvw[(j<0?muro.uvw.length-2:j)],[b,w]=muro.uvw[(j<0?muro.uvw.length-2:j)+1]
 return v+(w-v)*(u-a)/(b-a)
}
function colocar(u,v){return normal(u,tramo(u)+v)}
const libre=(g,p,i)=>!g.wall(p,radios[i]-.0005,true)&&!g.invadido(p,radios[i]-.0005)&&!g.onStairs(p)
function tropiezo(g,v,solo=false){
 for(const [a,r,h,e]of [v,v[3].grupa,v[3].flanco]){
  const hit=g.wallTramo(a,e.extremo,r-.0005,true)
  if(hit&&(!solo||hit.id==='Fernan12'))return true
 }
 return false
}
function clara(p,m,ma,juntos){
 if(!libre(original,p,0)||!libre(original,m,1))return false
 if(tropiezo(original,aparejoAnterior.cuello(m,ma)))return false
 return !juntos||dist(m,p)>1.84&&dist(m,p)<3.1&&original.clear(p,m,.08,true)&&aparejoAnterior.despeje(p,aparejoAnterior.cuello(m,ma))>.005
}
function medir(d){
 const {p,m,ma,s}=d,zp=height(p),zm=height(m),l=dist(m,p)
 const v=Q.cuello(m,ma)
 const cruza=!!s.ramal&&(!clear(p,m,.06,true)||F.cruzaFernan(p,m))
 const jugador=!libre(G,p,0),mula=!libre(G,m,1)
 const animal=tropiezo(G,v,true)||F.afectaFernan(p,m,ma,s.ramal),otro=tropiezo(G,v,false)
 const toca=!!s.ramal&&Q.despeje(p,v)<-.0005
 const vertical=!!s.ramal&&Math.abs(zp-zm)>.48*l
 return {p,m,ma,zp,zm,distancia:l,cruza,jugador,mula,animal,otro,toca,vertical,
  fallo:cruza||jugador||mula||animal||toca}
}
const cambios={medidos:0,ajustados:0,cambiosInnecesarios:0,antes:0,choque:0,desnivel:0,errores:0,reanudar:0,
 mayores:{persona:0,mula:0,personaZ:0,mulaZ:0}}
const casos=[]
const salida={fuentes,n:0,grupos:{},trazas:[],control:[]}
function probar(grupo,k,origen,juntos,conservar=false){
 const {p,m,ma}=origen
 if(!conservar&&!clara(p,m,ma,juntos))return
 const g=salida.grupos[grupo]??=structuredClone(cambios)
 g.medidos++;salida.n++
 const prev=structuredClone(referencia)
 Object.assign(prev,{lab:true,plano:8,entry:-1,p:p.slice(),m:m.slice(),a:bearing(p,m),yaw:bearing(p,m),ma,t:0})
 prev.s.ramal=juntos;delete prev.paseo;delete prev.rondaLope
 const antes=medir(prev),r={grupo,k,antes}
 if(antes.fallo)g.antes++
 try{
  const w=new World(structuredClone(prev)),d=w.data
  const tras=r.tras=medir(d)
  casos.push({grupo,k,ramal:juntos,p,m,ma,z:[G.cuadricula(p),G.cuadricula(m)],tras:{p:d.p,m:d.m,ma:d.ma,ajuste:!!w.ajustePlano}})
  assert.equal(d.plano,9)
  assert.deepEqual(d.s,prev.s)
  const dd=dist(p,d.p),mm=dist(m,d.m),cambio=dd+mm>1e-8||d.ma!==ma
  r.ajuste=w.ajustePlano
  if(cambio)g.ajustados++
  if(cambio&&!antes.fallo)g.cambiosInnecesarios++
  if(tras.fallo)g.choque++
  if(tras.vertical)g.desnivel++
  g.mayores.persona=Math.max(g.mayores.persona,dd)
  g.mayores.mula=Math.max(g.mayores.mula,mm)
  g.mayores.personaZ=Math.max(g.mayores.personaZ,Math.abs(tras.zp-antes.zp))
  g.mayores.mulaZ=Math.max(g.mayores.mulaZ,Math.abs(tras.zm-antes.zm))
  const w2=new World(structuredClone(d))
  const igual=dist(w2.data.p,d.p)+dist(w2.data.m,d.m)
  if(igual>1e-8)g.reanudar++
  if(conservar||tras.fallo||tras.vertical||igual>1e-8||cambio&&!antes.fallo||g.medidos<=4)salida.trazas.push(r)
 }catch(e){
  g.errores++;r.error=String(e)
  if(conservar||g.errores<6)salida.trazas.push(r)
 }
}
for(const k of [1,15])probar('inicial',k,primer[k],true,true)
for(const p of pasos)probar('vuelta',p.i,p,true,true)
for(let i=0;i<=Math.floor(4*(muro.uvw.at(-1)[0]-.12));i++){
 const u=.12+.25*i
 for(const v of [-1.1,-.47,-.085,.12,.46,.81]){
  const ip=i+'/'+v
  const p=colocar(u,v),m=referencia.m,ma=referencia.ma
  probar('andante',ip,{p,m,ma},false)
  probar('suelta',ip,{p:referencia.p,m:p,ma:bearing(p,colocar(u+1,v))},false)
  for(const f of [-1,1]){
   const mm=colocar(u+1.96*f,v)
   probar('mismoLado',ip+'/'+f,{p,m:mm,ma:bearing(mm,p)},true)
   const bajo=colocar(u+1.08*f,v+1.86)
   probar('entreNiveles',ip+'/'+f,{p,m:bajo,ma:bearing(bajo,p)},true)
  }
 }
}
for(let i=0;i<19;i++)for(let j=0;j<23;j++){
 const p=[-30.4+i*.25,73.4+j*.25]
 const k=i+'/'+j
 probar('patioPie',k,{p,m:referencia.m,ma:referencia.ma},false)
 probar('patioMula',k,{p:referencia.p,m:p,ma:1.62},false)
 for(const h of [0,1.47,3.14,5.06]){
  const m=[p[0]+2.16*Math.sin(h),p[1]+2.16*Math.cos(h)]
  probar('patioJuntos',k+'/'+h,{p,m,ma:bearing(m,p)},true)
 }
}
for(const k of [1,2,3,4,5,6,7,8,9]){
 const nombre=['','Antes_de_la_queja','Antes_del_pacto','Tras_acusar_por_el_aro','Uno_entregado','Camino_del_Trigo',
 'Ultima_entrega','Alba_publica','Alba_privada','Alba_silencio'][k]
 const previo=JSON.parse(readFileSync(web('../Pruebas/Mision/Partidas/0'+k+'_'+nombre+'.json')))
 const {data:d}=new World(structuredClone(previo))
 assert.deepEqual(d.s,previo.s)
 assert.deepEqual([d.p,d.m,d.ma],[previo.p,previo.m,previo.ma])
 salida.control.push({k,plano:d.plano})
}
console.log(salida.n)
for(const [nombre,d]of Object.entries(salida.grupos))console.log(nombre,d.medidos,d.antes,d.ajustados,d.cambiosInnecesarios,
 d.choque,d.errores,d.desnivel,d.reanudar,JSON.stringify(Object.values(d.mayores).map(v=>+v.toFixed(2))))
guardar(salida,'Migracion')
writeFileSync(new URL('Casos.json',import.meta.url),JSON.stringify(casos)+'\n')
for(const grupo of Object.values(salida.grupos))assert.equal(grupo.choque+grupo.errores+grupo.reanudar,0)
