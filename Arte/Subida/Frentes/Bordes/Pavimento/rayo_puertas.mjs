// Intersección con el suelo en coordenadas de juego a partir de la cámara nativa.
import {height,wall} from '../../../../../PrototipoWeb/geo.js'
import {readFileSync} from 'node:fs'
const datos=JSON.parse(readFileSync(0,'utf8'))
function resolver({cam,v}){
 const p=t=>[cam[0]+v[0]*t,cam[1]+v[1]*t,cam[2]+v[2]*t]
 const residual=t=>{const c=p(t);return c[2]-height(c)}
 for(let t=.06;t<=42;t+=.01){
   if(residual(t)<=0){
     let a=t-.01,b=t
     for(let i=0;i<30;i++){
       const h=(a+b)/2
       if(residual(h)>0)a=h;else b=h
     }
     const q=p(b)
     const [x,y]=q
     const dzdx=(height([x+.005,y])-height([x-.005,y]))/.01
     const dzdy=(height([x,y+.005])-height([x,y-.005]))/.01
     return {t:b,xyz:q,grado:Math.atan(Math.hypot(dzdx,dzdy))*180/Math.PI,obstaculo:wall(q,.275,true)?.id??null}
   }
 }
 return null
}
console.log(JSON.stringify(datos.map(resolver)))
