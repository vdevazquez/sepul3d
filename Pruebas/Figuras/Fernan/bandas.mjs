import {G,M,Q,guardar,fuentes,partes}from'./banco.mjs'
const {dist,height,wall,invadido,wallTramo,onStairs,nearObstacle,fixedObstacles,path,roads}=G
const {C,bearing}=M
const muebles=fixedObstacles(false,true)
const ejes=['292739207','292739247'].map(id=>path(roads.find(r=>String(r[5])===id)[2]))
export function punto(eje,m,banda=0){
 const p=eje.at(m),q=eje.at(m+.36),r=eje.at(m-.36)
 const u=(q[0]-r[0]),v=(q[1]-r[1]),l=Math.hypot(u,v)||1
 return [p[0]+banda*v/l,p[1]-banda*u/l]
}
export function margen(p,radio){
 const g=wall(p,1.99,true)
 let libre=g?g.d-radio:1.99-radio,n=g?.id
 if(invadido(p,radio-.0005)&&libre>-.0005){libre=-radio;n='contorno'}
 if(radio>.4&&onStairs(p)){libre=-1;n='peldaño'}
 for(const e of muebles)if(nearObstacle(p,e,radio-.0005)){libre=-1;n='obstáculo'}
 return {libre,n}
}
export function cuello(p,ma){
 const v=Q.cuello(p,ma)
 let d=1,id,tipo
 for(const [j,[a,r,,b]]of [v,v[3].grupa,v[3].flanco].entries()){
  const h=wallTramo(a,b.extremo,1.24,true)
  if(h&&h.d-r<d){d=h.d-r;id=h.id;tipo=['cabeza','grupa','carga'][j]}
 }
 return {d,id,tipo}
}
function examinar(eje,inicio,fin,banda){
 let anterior=null
 const r={banda,inicio,fin,peores:{}}
 const medir=(k,x,m,n)=>{
  const q=r.peores[k]
  if(!q||x<q.x)r.peores[k]={x,m,n}
 }
 for(let m=inicio;m<=fin+.00001;m+=.04){
  const p=punto(eje,m,banda)
  const pie=margen(p,C.radioElvira)
  const mula=margen(p,C.radioMula)
  medir('pie',pie.libre,m,pie.n)
  medir('mula',mula.libre,m,mula.n)
  for(const dir of [-1,1]){
   const rumbo=bearing(p,punto(eje,m+.22*dir,banda))
   const h=cuello(p,rumbo)
   medir(dir===1?'ida':'vuelta',h.d,m,[h.id,h.tipo])
  }
  if(anterior){
   const grad=Math.abs(height(anterior)-height(p))/dist(p,anterior)
   medir('pendiente',-grad,m)
  }
  anterior=p
 }
 return r
}
if(import.meta.main){
 const salida={fuentes,ejes:[]}
 for(const [i,eje]of ejes.entries()){
  const proximas=partes.flatMap(h=>h.puntos.map(p=>eje.near(p).m))
  const inicio=Math.min(...proximas)-.5,fin=Math.max(...proximas)+.5
  const filas=[]
  for(let u=-18;u<=18;u++){
   const r=examinar(eje,inicio,fin,u*.1)
   filas.push(r)
   const {pie,mula,ida,vuelta,pendiente}=r.peores
   if(!u||[pie,mula,ida,vuelta].every(h=>h.x>=-.0005))console.log(i,u*.1,...[pie,mula,ida,vuelta,pendiente].map(q=>+q.x.toFixed(3)))
  }
  salida.ejes.push({i,inicio,fin,filas})
 }
 guardar(salida,'Bandas')
}
