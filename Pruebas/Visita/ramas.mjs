import {ejemplares} from '../../PrototipoWeb/silva.js'
import {tronco} from '../../PrototipoWeb/arboleda.js'
import {copas,abrirRamas} from '../../PrototipoWeb/ramas.js'
import {height,wall,roads,dist,path,closest}from '../../PrototipoWeb/geo.js'
import {createHash}from 'node:crypto'
import {readFileSync as leer,writeFileSync as guardar,mkdirSync}from 'node:fs'
import {strict as exigir}from 'node:assert'
import {resolve}from 'node:path'
import {fileURLToPath}from 'node:url'
const destino=resolve(process.argv[2]||fileURLToPath(new URL('./Vegetacion',import.meta.url)))
mkdirSync(destino,{recursive:true})
const raiz=fileURLToPath(new URL('../../Arte/Villa/Vegetacion/',import.meta.url))
const info=JSON.parse(leer(raiz+'Lecturas.json','utf8')),p=copas()
const sha=createHash('sha256').update(abrirRamas()).digest('hex')
exigir.equal(sha,info.hash)
exigir.equal(p.length,info.grupos)
const salida=ejemplares(),ajustes=salida.filter(o=>!o.pie||o.x!==o.pie[0]||o.y!==o.pie[1])
exigir.equal(salida.length,p.length+1)
const R=JSON.parse(leer(raiz+'../Ortigales/Ramaje.json','utf8')).grupos
exigir.equal(ajustes.filter(o=>!o.pie).length,2+R.filter(g=>!g.envolvente.pie).length)
for(const g of R){
 const grupo=salida.filter(o=>o.medicion?.[0]===g.x&&o.medicion[1]===g.y)
 exigir.equal(grupo.length,1)
 exigir.equal(grupo[0].z,g.envolvente.z)
 exigir(g.grupos>=15)
}
const veto=[],formas=[],viales=[]
const lineas=roads.filter(a=>!a[4]).flatMap(([via,clase,r])=>r.slice(1).map((b,i)=>{
  const a=r[i];return {via,a,b,clase,
    x0:Math.min(a[0],b[0])-2,y0:Math.min(a[1],b[1])-2,
    x1:Math.max(a[0],b[0])+2,y1:Math.max(a[1],b[1])+2}
}))
let cerca=1e6,junto=1e6
const muestra=[]
const raices=[1,2,3,4].map(n=>tronco(n).getAttribute('position'))
const chequeo={anterior:{radio:'5,5 % del semieje mayor',perimetro:0,sin_cubrir:0,defecto_max_m:0},
  actual:{perimetro:0,sin_cubrir:0,penetracion_min_m:999}}

for(const o of salida){
 if(!o.pie)continue
 const {pie:[x,y],z,base,a,b,indice}=o
 const q=[x,y],suelo=height(q),h=z-suelo
 exigir(Number.isFinite(h)&&a>.3&&b>.3&&base>0&&base<1&&indice>.28)
 if(h<2.35||h>39.)formas.push([x,y,suelo,z,h])
 const {anterior,actual}=chequeo
 const c=Math.cos(o.giro),s=Math.sin(o.giro)
 let max=0
 for(let k=0;k<24;k++){
   const u=2*Math.PI*k/24
   const D=.055*a
   max=Math.max(max,suelo-.073*h-height([x+D*Math.cos(u),y+D*Math.sin(u)]));anterior.perimetro++
 }
 if(max>0)anterior.sin_cubrir++
 anterior.defecto_max_m=Math.max(max,anterior.defecto_max_m)
 for(let j=0;j<4;j++){
   const m=raices[j],n=[3,6,8,12][j]
   for(let k=0;k<n;k++){
     const u=m.getX(k)*a,v=m.getZ(k)*b
     const f=height([x+c*u+s*v,y+s*u-c*v])-(suelo+m.getY(k)*h)
     actual.perimetro++
     actual.penetracion_min_m=Math.min(f,actual.penetracion_min_m)
     if(f<=0)actual.sin_cubrir++
   }
 }
 const d=wall(q,1.1,true)
 if(d){
   if(d.d<.225)veto.push([x,y,d.id,d.d])
   cerca=Math.min(cerca,d.d)
 }
 for(const v of lineas){
   if(x<v.x0||x>v.x1||y<v.y0||y>v.y1)continue
   const d=dist(q,closest(q,v.a,v.b))
   junto=Math.min(junto,d)
   if(d<.65)viales.push([x,y,v.via,d])
 }
 if(Math.abs(x)<65&&Math.abs(y)<98)muestra.push([x,y,h,a,b])
}
console.log('Muros',veto.length,cerca,veto.slice(0,4))
console.log('Vías',viales.length,junto,viales.slice(0,4))
console.log('Intervalo',formas.length,formas.slice(0,8))
console.log('Central',muestra.length)
console.log(chequeo)
exigir(!veto.length&&!formas.length&&!viales.length)
exigir(!chequeo.actual.sin_cubrir)
guardar(resolve(destino,'Lectura.json'),JSON.stringify({sha,grupos:p.length,copasEnVisita:salida.length,apoyos:salida.filter(o=>o.pie).length,ajustes,chequeo,veto,viales,formas,cerca,junto,muestra},null,2)+'\n')
