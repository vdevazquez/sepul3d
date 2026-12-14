// Controles geométricos comunes a las dos aceras de Alfonso VI.
import {strict as exigir}from 'node:assert'
import {local} from '../../PrototipoWeb/pasarelas.js'
import {height,wall,dist,move,fixedObstacles}from '../../PrototipoWeb/geo.js'
// Coincidencia de las alturas muestreadas por el juego con los centros
// de las caras y con los lados compartidos de la retriangulación.
export function medir(json){
 const {vertices,triangulos,celdas,franjas}=json('Calzada')
 const {m2,junta}=json('Dominio')
 const H={}
 let superficie=0
 const lados=new Set()
 for(const [fila,[a,b,c,f]]of triangulos.entries()){
    exigir.equal(f,0)
    const llave=franjas[fila]
    const t=H[llave]??={caras:0,error_max_m:0,error_f32_m:0,muestras:0}
    const [x,y,z]=[a,b,c].map(i=>vertices[i])
    superficie+=((y[0]-x[0])*(z[1]-x[1])-(y[1]-x[1])*(z[0]-x[0]))*.5
    for(const [i,j]of [[a,b],[b,c],[c,a]]){
       if(!lados.delete(j+' '+i)){exigir(!lados.has(i+' '+j));lados.add(i+' '+j)}
    }
    t.caras++
    for(const [j,l,n]of [[1,1,1],[7,1,1],[1,7,1],[1,1,7]]){
       const p=x.map((q,i)=>(j*q+l*y[i]+n*z[i])/(j+l+n))
       // El dibujo y el motor de marcha redondean los vértices a float32.
       // El error de altura en caras casi verticales se mide también antes
       // de redondear las coordenadas del levantamiento.
       const q=x.map((r,i)=>(j*Math.fround(r)+l*Math.fround(y[i])+n*Math.fround(z[i]))/(j+l+n))
       t.error_f32_m=Math.max(t.error_f32_m,Math.abs(height(q)-q[2]))
       t.error_max_m=Math.max(t.error_max_m,Math.abs(height(p)-p[2]));t.muestras++
    }
 }
 exigir.equal(lados.size,junta)
 exigir(Math.abs(superficie-m2)<.00001)
 exigir(Math.abs(m2-.25*celdas.length)<.00001)
 const max=Math.max(...Object.values(H).map(q=>q.error_max_m)),visible=Math.max(...Object.values(H).map(q=>q.error_f32_m))
 const resultado={por_franja:H,superficie_m2:superficie,caras:triangulos.length,junta,error_max_m:max,visible}
 console.log('Suelo',resultado.caras,superficie,max,visible)
 exigir(max<.0004&&visible<.0000005)
 return resultado
}
export const obs=fixedObstacles(true,true)
export const red=x=>+x.toFixed(4)
export function ruta(r,p0=null,paso=.0275){
 const pisos={};let p=r.at(0),a=p0||{z:height(p)},max=0,progreso=0,delta=0,zini=a.z,error=0,choque=null
 const n=Math.ceil(r.length/paso)
 for(let i=1;i<=n;i++){
  const t=r.at(i/n*r.length),z=a.z
  const q=move(p,t,.275,true,obs,false,a)
  const d=dist(q,t);progreso+=dist(p,q)
  if(d>.003){choque={t:local(t).map(red),q:local(q).map(red),z:red(z),h:red(height(q)),desvio:red(d),w:wall(t,.276,true,-Infinity,a)?.id};break}
  error=Math.max(error,d)
  max=Math.max(max,Math.abs(a.z-z))
  delta=Math.max(delta,a.z-height(q));p=q
  if(a.id)pisos[a.id]=(pisos[a.id]||0)+1
 }
 return {dist:red(progreso),desnivel:red(a.z-zini),delta:red(delta),dz:red(max),error:red(error),pisos,choque,fin:a}
}

export function validar(r){
 exigir.equal(r.choque,null,JSON.stringify(r.choque))
 exigir(r.error<.0001)
 exigir(r.dz<.088)
 return r
}
