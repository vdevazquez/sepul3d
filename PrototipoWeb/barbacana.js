// Barbacana. Hipótesis de despiece sobre la calzada BA01, sin cambiar la
// geometría. En el mapa, U avanza por la calle y el índice de fila crece hacia la izquierda.
import datos from '../Arte/Calzada/Adoquin/Hiladas.json' with {type:'json'}
import {uvBanda} from '../Arte/Precision/Fueros/banda.js'
const {eje,periodo,origen_uv,hileras,columnas}=datos
export const semillaBA=20080620
export function juntasBarbacana(geo) {
 return uvBanda(geo,eje,periodo,origen_uv)
}
// Mismos números en el navegador y en el generador de PNG para Blender y Unreal.
export function superficieBarbacana(n=1024){
 if(n!==512&&n!==1024&&n!==2048)throw Error('Resolución de adoquín no ensayada.')
 let estado=semillaBA
 const a=()=>((estado=estado*16807%2147483647)/2147483647)-.5
 const sat=x=>Math.min(1,Math.max(0,x))
 const s=u=>u*u*(3-2*u)
 const mm=periodo*1000
 const bordes=[0]
 const filas=[]
 for(let i=0;i<hileras;i++){
  const ancho=mm/hileras
  const p=mm/columnas
  bordes.push((i+1)*ancho+(i+1===hileras?0:a()*8))
  const desfase=(i%2*.5+.17*a())*p
  const centros=Array.from({length:columnas},(_,j)=>desfase+j*p+a()*42)
  centros.push(mm+centros[0])
  const piezas=[]
  for(let j=0;j<columnas;j++){
   piezas.push({
     x:(bordes[i+1]+bordes[i])*.5,
     y:(centros[j+1]+centros[j])*.5,
     hx:(bordes[i+1]-bordes[i])*.5,hy:(centros[j+1]-centros[j])*.5,
     redondeo:9+a()*8,alabeo:a()*.028,erosion:a()*2.2,gris:a()*16,tono:a()*7,
     cota:a()*24,porosidad:a()*17,curva:a()*.32
   })
  }
  filas.push({inicial:centros[0],centros,piezas})
 }
 const color=new Uint8ClampedArray(n*n*4),relieve=new Uint8ClampedArray(n*n*4)
 // Campos periódicos a varias escalas, compartidos incluso entre piezas.
 function ruido(k){
  const c=Float32Array.from({length:k*k},a),izq=new Int32Array(n),der=new Int32Array(n),fase=new Float32Array(n)
  for(let i=0;i<n;i++){
   const x=(i+.5)*k/n
   izq[i]=Math.floor(x);der[i]=(izq[i]+1)%k;fase[i]=s(x-izq[i])
  }
  const r=new Float32Array(n*n)
  for(let i=0,t=0;i<n;i++){
   const b=izq[i]*k,d=der[i]*k,v=fase[i]
   for(let j=0;j<n;j++,t++){
    const l=izq[j],h=der[j],u=fase[j]
    r[t]=(1-v)*((1-u)*c[b+l]+u*c[b+h])+v*((1-u)*c[d+l]+u*c[d+h])
   }
  }
  return r
 }
 const sombra=ruido(6),pátina=ruido(17),grava=ruido(43),fisura=ruido(109),grano=ruido(261)
 for(let i=0,t=0;i<n;i++){
  const y=mm*(i+.5)/n
  let fila=0
  for(let j=0;j<n;j++,t++){
   const x=mm*(j+.5)/n
   while(x>bordes[fila+1])fila++
   const {inicial,centros,piezas}=filas[fila]
   const v=y<inicial?y+mm:y>inicial+mm?y-mm:y
   let indice=Math.min(columnas-1,Math.max(0,Math.floor((v-inicial)*columnas/mm)))
   if(v<centros[indice])indice--
   else if(v>=centros[indice+1])indice++
   const p=piezas[indice]
   const u=x-p.x,w=v-p.y
   const c=grava[t],d=fisura[t],e=grano[t]
   const dx=Math.abs(u)-p.hx+p.redondeo+p.alabeo*w
   const dy=Math.abs(w)-p.hy+p.redondeo-p.alabeo*u
   const l=p.redondeo-Math.min(Math.max(dx,dy),0)-Math.sqrt(Math.max(0,dx)**2+Math.max(0,dy)**2)
   // Juntas oscuras con la arista redondeada y pequeñas pérdidas de material.
   const perdida=Math.max(0,.35+c*-1.2+d*.62+e*.58)
   const bisel=l-2.8-p.erosion-1.6*c-1.8*d-2.1*e-5.8*perdida**4
   const piedra=s(sat((bisel+1.6)/4.3))
   const perfil=s(sat((bisel+1.4)/6.7))
   const borde=Math.max(0,1-Math.abs(bisel-4.1)*.26)
   const panza=1-((u/p.hx)**2+(w/p.hy)**2)*.5
   const azar=a(),r=a(),ch=a(),punto=ch>.469?36:ch<-.464?-30:0
   const tono=p.tono+3.1*c+2*e
   const polvo=3*sombra[t]+5*pátina[t]+c*7+d*9+e*16
   const valor=84+(28+p.gris+panza*1.9)*piedra+polvo+borde*7+azar*29+punto
   const k=t*4
   color[k]=valor+tono+1.5+r*6
   color[k+1]=valor+1
   color[k+2]=valor-.65*tono-r*3
   color[k+3]=255
   relieve[k]=46+perfil*(116+p.cota+panza*16+p.curva*w)+polvo*1.35+azar*24+punto*.35
   relieve[k+1]=218-piedra*(28+p.porosidad+panza*8)+polvo*.55+r*23
   relieve[k+2]=0;relieve[k+3]=255
  }
 }
 return {w:n,h:n,color:new Uint8Array(color.buffer),relieve:new Uint8Array(relieve.buffer),escala:.0064}
}
