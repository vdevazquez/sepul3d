import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {superficie} from '../PrototipoWeb/tramado.js'
import {height} from '../PrototipoWeb/geo.js'
import {bordeApoyo} from '../PrototipoWeb/borde.js'
import plazas from '../Arte/Geometria/firmes.json' with {type:'json'}
import cuesta from '../Arte/Subida/firme.json' with {type:'json'}
import lf1 from '../Arte/Precision/Fueros/LF01.json' with {type:'json'}
import lf2 from '../Arte/Precision/Fueros/LF02.json' with {type:'json'}
import jardin from '../Arte/Precision/Paso591/J01.json' with {type:'json'}
import ba1 from '../Arte/Calzada/BA01.json' with {type:'json'}
import ba2 from '../Arte/Calzada/BA02.json' with {type:'json'}
const report={descripcion:'Recorte de zonas por los triángulos del suelo en Three.js. Cifras solo sobre el modelo.',zonas:[],t_antes:0,t_actual:0,n:0,antes:0,ahora:0}
function z0(x,y){
 const a=Math.floor(x*2)/2,b=Math.ceil(y*2)/2,u=(x-a)*2,v=(b-y)*2
 const h=(dx,dy)=>height([a+dx*.5,b-dy*.5])
 return u+v<=1?h(0,0)*(1-u-v)+h(1,0)*u+h(0,1)*v:h(1,1)*(u+v-1)+h(0,1)*(1-u)+h(1,0)*(1-v)
}
for(const zona of [...plazas,...cuesta,lf1,lf2,jardin,ba1,ba2]){
 const geo=superficie(zona),p=geo.attributes.position,J=geo.index.array
 const info={...geo.userData,t:J.length/3,n:0,errorMax_m:0,errorAnterior_m:0,diferenciaMarcha_m:0,exceso1cm:0,perdida_m2:0}
 const v=i=>[p.getX(i),-p.getZ(i),p.getY(i)]
 let total=0
 for(let k=0;k<J.length;k+=3){
  const a=v(J[k]),b=v(J[k+1]),c=v(J[k+2])
  const area=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
  total+=area/2
  for(let i=0;i<8;i++)for(let j=0;j<8-i;j++){
   const u=(i+.3333)/8,t=(j+.3333)/8,r=1-u-t
   const x=a[0]*r+b[0]*u+c[0]*t,y=a[1]*r+b[1]*u+c[1]*t,z=a[2]*r+b[2]*u+c[2]*t
   const marcha=height([x,y]),s=bordeApoyo(x,y)??marcha,err=Math.abs(z-s),old=Math.abs(z0(x,y)-s)
   info.diferenciaMarcha_m=Math.max(info.diferenciaMarcha_m,Math.abs(z-marcha))
   if(err>info.errorMax_m){info.errorMax_m=err;info.critico=[x,y,z,s]}
   info.errorAnterior_m=Math.max(info.errorAnterior_m,old)
   if(old>.01)info.exceso1cm++
   info.n++
  }
 }
 const ref=Math.abs(zona.puntos.reduce((v,p,i,g)=>v+p[0]*g[(i+1)%g.length][1]-p[1]*g[(i+1)%g.length][0],0))/2
 info.perdida_m2=ref-total-info.vertical
 report.zonas.push(info)
 report.t_antes+=info.anterior;report.t_actual+=info.t;report.n+=info.n
 report.antes=Math.max(report.antes,info.errorAnterior_m);report.ahora=Math.max(report.ahora,info.errorMax_m)
}
if(process.argv.includes('--guardar'))writeFileSync(new URL('Web/firmes.json',import.meta.url),JSON.stringify(report,null,2)+'\n')
console.table(report.zonas.map(a=>[a.id,a.anterior,a.t,+a.errorAnterior_m.toFixed(5),+a.errorMax_m.toFixed(6),+a.perdida_m2.toFixed(5),+a.vertical.toFixed(2)]))
console.log(report.t_antes,report.t_actual,report.n,report.antes,report.ahora)
assert(report.ahora<.0005)
assert(report.zonas.every(q=>q.diferenciaMarcha_m<(q.id==='ES01'?.08:.0005)))
assert(report.zonas.every(q=>Math.abs(q.perdida_m2)<.002))
