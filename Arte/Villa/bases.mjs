// Se evalúan los dos extremos y todos los cortes triangulares sobre el
// perímetro. En superficies locales se añaden muestras a 2 cm y sus cortes.
import {readFileSync as leer,writeFileSync as guardar,mkdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
import {parts,heights,height} from '../../PrototipoWeb/geo.js'
import {ampliacion} from '../../PrototipoWeb/region.js'
import {caras} from '../../PrototipoWeb/niveles.js'
import corregidos from '../Geometria/apoyos_2025.json' with {type:'json'}
import esquina from '../Precision/PieAzogue/Apoyo0583.json' with {type:'json'}
import techos from '../Geometria/Techos/partes.json' with {type:'json'}
const raiz=fileURLToPath(new URL('../..',import.meta.url))
const dir=resolve(process.argv[2]||fileURLToPath(new URL('./Exterior',import.meta.url)))
mkdirSync(dir,{recursive:true})
const previos={...corregidos,...esquina}
const integrados=new Set([...techos,551,591,586,540,821,817,819,394,395,396])
for(const [,r] of leer(raiz+'/PrototipoWeb/lotes.js','utf8').matchAll(/ partes:(\[.*?\])/g))
 for(const id of JSON.parse(r))integrados.add(id)
const corte=(p,r,a,b)=>{
 const dx=b[0]-a[0],dy=b[1]-a[1],x=a[0]-p[0],y=a[1]-p[1]
 const den=r[0]*dy-r[1]*dx
 if(Math.abs(den)<1e-11)return null
 const t=(x*dy-y*dx)/den,u=(x*r[1]-y*r[0])/den
 return t>=0&&t<=1&&u>=0&&u<=1?t:null
}
export function examinar(anillos){
 let n=0,menor=Infinity,mayor=-Infinity,lugar=null
 for(const r of anillos)for(let k=0;k<r.length;k++){
  const p=r[k],q=r[(k+1)%r.length]
  const u=[q[0]-p[0],q[1]-p[1]],ts=[0,1]
  for(const paso of [.5,1.25])for(const [a,b] of [[p[0],q[0]],[p[1],q[1]],[p[0]-p[1],q[0]-q[1]]]){
    if(Math.abs(a-b)<1e-7)continue
    for(let i=Math.ceil(Math.min(a,b)/paso);i<=Math.floor(Math.max(a,b)/paso);i++)ts.push((i*paso-a)/(b-a))
  }
  if(Math.max(p[0],q[0])>=232&&Math.min(p[0],q[0])<=294&&Math.max(p[1],q[1])>=-59&&Math.min(p[1],q[1])<=-51)
   for(const t of caras)for(let i=0;i<3;i++){
     const a=corte(p,u,t[i],t[(i+1)%3])
     if(a!=null)ts.push(a)
   }
  const m=Math.ceil(Math.hypot(...u)*50)
  for(let i=1;i<m;i++)ts.push(i/m)
  for(const t of ts){
    const xy=[p[0]+u[0]*t,p[1]+u[1]*t]
    const z=height(xy)
    if(!Number.isFinite(z))throw Error('Cota inesperada '+xy)
    if(z<menor){menor=z;lugar=xy}
    if(z>mayor)mayor=z
    n++
  }
 }
 return {menor,mayor,n,lugar}
}
const apoyo={},filas=[['parte','familia','minimo','maximo','base_origen','base_anterior','despegue','base_actual','E','N','muestras','margen']]
const totales={volumenes:0,cubiertas:0,muestras:0,antes:0,antes_5cm:0,gran_hueco:0,completados:0,despues_5cm:0,despues_max:0}
for(let id=0;id<parts.length;id++){
 if(integrados.has(id))continue
 const r=examinar(parts[id][1]),estudio=ampliacion.get(id)
 const [lo,hi]=heights[id],p=estudio?.suelo??previos[id]??lo
 const hueco=Math.max(0,p-r.menor)
 let base=p
 if(hueco>.0001){
   base=apoyo[id]=Math.floor((r.menor-.15)*100)/100
   totales.completados++
 }
 const familia=estudio?'cubiertas':'volumenes'
 totales[familia]++
 if(lo-r.menor>.05&&!estudio)totales.antes++
 if(hueco>.05)totales.antes_5cm++
 if(hueco>.50)totales.gran_hueco++
 if(base-r.menor>.05)totales.despues_5cm++
 totales.despues_max=Math.max(totales.despues_max,base-r.menor)
 totales.muestras+=r.n
 filas.push([id,familia,r.menor,r.mayor,lo,p,hueco,base,...r.lugar,r.n,estudio?null:hi-r.mayor])
}
const num=x=>typeof x==='number'?Number(x.toFixed(5)):x
guardar(dir+'/Bases.csv','\ufeff'+filas.map(f=>f.map(num).join(';')).join('\r\n')+'\r\n')
guardar(dir+'/Bases.json',JSON.stringify(apoyo)+'\n')
guardar(dir+'/Contacto.json',JSON.stringify(totales,null,2)+'\n')
console.log(JSON.stringify(totales))
