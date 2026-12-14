// Prueba extrema de la fila. Se coloca a Elvira en el límite físico de
// cada cuerpo, cuando el motor permitiría estar en ese punto. Se comparan
// los mismos ángulos en la espera anterior y en la variante más expresiva.
import {partida,persona,personaFila,formar,T,dist,f,tmp,situar}from'./fuente.mjs'
import {writeFileSync}from'node:fs'
const {wall,invadido,nearObstacle}=await import(f('geo.js'))
const {C}=await import(f('motor.js'))
import {probarContacto}from'./choque.mjs'
const v=()=>new T.Vector3()
const choque=probarContacto(T)
const mallas=o=>{
 const piezas=[]
 o.traverseVisible(m=>{
  if(!m.isMesh)return
  const i=m.geometry.index.array,p=Array.from({length:m.geometry.attributes.position.count},v)
  piezas.push({m,i,p,caja:new T.Box3()})
 })
 return piezas
}
const actualizar=piezas=>{
 for(const {m,p,caja}of piezas){
  const a=m.geometry.attributes.position
  for(let j=0;j<p.length;j++)p[j].fromBufferAttribute(a,j).applyMatrix4(m.matrixWorld)
  caja.setFromPoints(p)
 }
}
const w=partida()
const e=persona('elvira'),fig=mallas(e)
const filas=[]
for(const actual of [false,true]){
 for(let k=0;k<7;k++){
  const o=actual?personaFila(k):persona(k%2?'vecina':'vecino')
  const mm=mallas(o)
  const a=formar(o,k,w,actual)
  const origen=w.pos['fila'+k]
  const m={k,actual,n:0,casos:0,vestuario:0,articulos:0,cuerpos:0,pares:{},peor:0}
  a(w.data.t)
  actualizar(mm)
  for(const g of mm){
   for(const p of g.p){
    const r=Math.hypot(p.x-origen[0],p.z+origen[1])
    if(r>m.peor){m.peor=r;m.pieza=g.m.name}
   }
  }
  const n=Number(process.env.N||32)
  for(let j=0;j<n;j++){
   const ang=j/n*2*Math.PI
   const r=C.radioElvira+.257+Number(process.env.MARGEN||.002)
   const p=[origen[0]+r*Math.sin(ang),origen[1]+r*Math.cos(ang)]
   if(wall(p,C.radioElvira-.0005,w.data.lab)||invadido(p,C.radioElvira-.0005))continue
   if(w.solid.some(z=>nearObstacle(p,z,C.radioElvira-.0005)))continue
   if(dist(w.data.m,p)<C.radioElvira+C.radioMula)continue
   for(const mirada of [0,1,2,3]){
    const yaw=ang+mirada*Math.PI*.5
    const suelo=situar(e,p,yaw)
    e.userData.animate(w.data.t,0,0,false,suelo)
    e.updateMatrixWorld(true)
    actualizar(fig)
    let articulo=false,cuerpo=false,vestuario=false
    m.n++
    for(const g of mm)for(const h of fig){
     if(!choque(g,h))continue
     const k=g.m.name+'/'+h.m.name
     m.pares[k]=(m.pares[k]||0)+1
     if(k.startsWith('Puesto ·'))articulo=true
     else if(/Cabeza|Pierna|Antebrazo/.test(k))cuerpo=true
     else vestuario=true
    }
    m.casos+=+(vestuario||articulo||cuerpo)
    m.cuerpos+=+cuerpo;m.vestuario+=+vestuario;m.articulos+=+articulo
   }
  }
  filas.push(m)
  console.log(+actual,k,m.n,m.casos,m.cuerpos,m.articulos,m.vestuario,+m.peor.toFixed(3),m.pieza)
 }
}
const salida=tmp('Anillo'+(process.env.ENSAYO||'Actual')+'.json')
writeFileSync(salida,JSON.stringify(filas,null,2)+'\n')
