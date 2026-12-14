import {prueba,tics}from'./base.mjs'
const {T,dist}=await import(prueba('Figuras/Apoyo/Ramal/banco.mjs'))
const v=()=>new T.Vector3()
function forma(st){
 const puntos=[]
 for(const o of st.cord){
  if(!o.visible)continue
  const h=.5-.0015/o.scale.y
  if(!puntos.length)puntos.push(v().set(0,-h,0).applyMatrix4(o.matrixWorld))
  puntos.push(v().set(0,h,0).applyMatrix4(o.matrixWorld))
 }
 return puntos
}
const punto=v(),r=v(),segmento=new T.Line3()
function distCurvas(p,q){
 // Distancia de Hausdorff discreta al polígono opuesto. Paso <= 2 cm.
 let maxima=0
 for(let i=1;i<p.length;i++){
  const a=p[i-1],b=p[i],n=Math.max(1,Math.ceil(a.distanceTo(b)/.02))
  for(let k=0;k<=n;k++){
   if(!k&&i>1)continue
   punto.lerpVectors(a,b,k/n)
   let d=Infinity
   for(let j=1;j<q.length;j++){
    segmento.set(q[j-1],q[j]).closestPointToPoint(punto,true,r)
    d=Math.min(d,punto.distanceToSquared(r))
   }
   maxima=Math.max(maxima,d)
  }
 }
 return Math.sqrt(maxima)
}
function comparar(st,w){
 const d=w.data
 const {mano,anilla,bajo}=st.gestoRamal
 const eje=st.cam.getWorldDirection(v())
 const ojo=st.cam.position.clone()
 const activa=d.s.ramal
 const q=forma(st)
 const cabeza=st.cabeza.getWorldPosition(v())
 const fin=anilla.getWorldPosition(v()),a=mano.getWorldPosition(v())
 const giro=st.cam.quaternion.clone()
 const t=window.i
 return {t,instante:t/60,s:activa,mano:a,anilla:fin,codo:bajo.getWorldPosition(v()),ojo,cabeza,eje,giro,q,
  cuerpo:st.nodes.mula.position.clone(),pie:st.nodes.elvira.position.clone(),longitud:q.reduce((l,p,j)=>l+(j?p.distanceTo(q[j-1]):0),0)}
}
export function gestos(st,w){
 let prev
 const datos={ventanas:[],cambios:[],maximos:{},trayectorias:[]}
 const lista=[]
 let anterior
 function cuadro(){
  const q=comparar(st,w),{t,instante,s}=q,p=prev
  prev=q
  if(!p)return
  const seg=tics/60
  const info={t,instante,s,cambio:s!==p.s,distancia:q.pie.distanceTo(q.cuerpo),longitud:q.longitud}
  for(const k of ['mano','anilla','codo','ojo','cabeza','cuerpo','pie']){
   const d=q[k].distanceTo(p[k])
   info[k]=d
   const prev=k==='mano'||k==='codo'?'pie':k==='anilla'||k==='cabeza'?'cuerpo':null
   if(prev)info[k+'Local']=v().subVectors(q[k],q[prev]).distanceTo(r.subVectors(p[k],p[prev]))
  }
  info.grados=q.eje.angleTo(p.eje)*180/Math.PI
  info.grados_s=info.grados/seg
  if(anterior)info.saltoAngular=Math.abs(info.grados_s-anterior.grados_s)
  info.deltaL=Math.abs(q.longitud-p.longitud)
  if(q.q.length&&p.q.length){
   info.hausdorff=Math.max(distCurvas(q.q,p.q),distCurvas(p.q,q.q))
   info.cabo=q.q[0].distanceTo(p.q[0])
   info.anterior_a_mano=p.q[0].distanceTo(q.mano)
  }
  if(q.q.length)info.a_mano=q.q[0].distanceTo(q.mano)
  const picos=(m)=>{
   for(const [k,x]of Object.entries(info)){
    if(['t','instante','s','cambio','a_mano','anterior_a_mano','distancia'].includes(k))continue
    if(!m[k]||m[k].x<x)m[k]={x,t}
   }
  }
  picos(datos.maximos)
  if(info.cambio)datos.cambios.push(info)
  if(t%30===0||info.cambio||Math.abs(t-1636)<=20||Math.abs(t-3075)<=30||Math.abs(t-3180)<=30){
   datos.trayectorias.push({t,p:w.data.p,m:w.data.m,ojo:q.ojo.toArray(),frente:q.eje.toArray(),codo:q.codo.toArray(),
    mano:q.mano.toArray(),boca:q.anilla.toArray(),cabo:q.q[0]?.toArray(),longitud:q.longitud})
  }
  lista.push(info)
  anterior=info
 }
 function cerrar(){
  for(const k of [55,1170,1310,1636,2487,2820,2896,2934,3060,3075,3180,3240,3360]){
   const segmento=lista.filter(q=>q.t>=k-12&&q.t<=k+26)
   const maximos={}
   for(const campo of ['manoLocal','codoLocal','anillaLocal','cabezaLocal','hausdorff','cabo','deltaL','grados_s','saltoAngular','ojo']){
    for(const {t,[campo]:x}of segmento)if(x!==undefined&&(!maximos[campo]||x>maximos[campo].x))maximos[campo]={x,t}
   }
   datos.ventanas.push({k,maximos})
  }
  return datos
 }
 return {cuadro,cerrar}
}
