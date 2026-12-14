// Verificación directa sobre la malla que recibe el navegador.
import {fileURLToPath} from 'node:url'
import {readFileSync as leer,writeFileSync as guardar,mkdirSync}from 'node:fs'
import {resolve}from 'node:path'
import {createHash}from 'node:crypto'
import {strict as exigir}from 'node:assert'
import {parts}from '../../PrototipoWeb/geo.js'
import {anteriores,faldones,ampliacion,uvTeja}from '../../PrototipoWeb/region.js'
const raiz=fileURLToPath(new URL('../../Arte/Villa/',import.meta.url))
const json=p=>JSON.parse(leer(raiz+p,'utf8'))
const resumen=json('Faldones/Resumen.json'),indices=json('Faldones/Indices.json'),inv=json('Faldones/Inventario.json')
const total=inv.length
const sha=createHash('sha256').update(leer(raiz+'Faldones/Capa.json')).digest('hex')
exigir.equal(sha,resumen.sha256)
exigir.equal(total,resumen.piezas)
exigir.deepEqual(inv.map(q=>q.id),indices)
exigir.deepEqual([...faldones.keys()],indices)
exigir.equal(new Set(indices).size,total)
let altas=0,med=0,planos=0,caras=0,color=0,mat=0
let cantidad=0,minArea=Infinity,huella=0,ecuacion=0,difmax=0,rel=0,errUV=0,sumaArea=0,viejos=0
const restar=(a,b)=>a.map((x,j)=>x-b[j])
const cruz=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
const area=pol=>Math.abs(pol.reduce((z,p,i)=>z+cruz(p,pol[(i+1)%pol.length])[2],0))/2
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
const per=pol=>pol.reduce((z,p,i)=>z+dist(p,pol[(i+1)%pol.length]),0)
const round=n=>+n.toPrecision(10)
for(const e of inv){
 const id=e.id,p=faldones.get(id)
 exigir(p===ampliacion.get(id))
 exigir.equal(p.t.length,e.triangulos)
 exigir.equal(p.faldones.length,p.t.length)
 exigir.equal(p.muros.length,e.medianeras)
 exigir.equal(p.planos.length,e.planos)
 exigir(p.color.length===3&&p.color.every(x=>Number.isInteger(x)&&x>=9&&x<=245))
 exigir.equal(anteriores.has(id),e.grupo==='B')
 if(anteriores.has(id))viejos++
 else altas++
 const pol=parts[id][1]
 const sup=area(pol[0])-pol.slice(1).reduce((s,c)=>s+area(c),0)
 const borde=pol.reduce((s,c)=>s+per(c),0)
 let areaP=0,areaUV=0
 for(const a of pol.flat()){
    const m=Math.min(...p.v.map(b=>dist(a,b)))
    difmax=Math.max(difmax,m)
    exigir(m<.000065,'Vértice perdido en '+id+' a '+m+' m')
    cantidad++
 }
 for(const v of p.v)exigir(v.every(Number.isFinite)&&v[2]>p.suelo)
 for(const [j,t] of p.t.entries()){
   const [a,b,c]=t.map(k=>p.v[k])
   const [x,y,z]=cruz(restar(b,a),restar(c,a))
   exigir(z>0,'Normal invertida en '+id)
   areaP+=z/2
   minArea=Math.min(z/2,minArea)
   const plano=p.planos[p.faldones[j]],[h,k,w]=plano
   exigir(w>=0&&w<=1)
   const q=[a,b,c].map(([e,n,altura])=>altura-h*e-k*n)
   ecuacion=Math.max(ecuacion,Math.max(...q)-Math.min(...q))
   if(w>0){
     areaUV+=z/2
     for(const [A,B] of [[a,b],[b,c],[c,a]]){
       const [du,dv]=restar(uvTeja(A,plano),uvTeja(B,plano))
       const [dx,dy]=restar(A,B)
       const l=Math.hypot(dx,dy,dx*h+dy*k)
       errUV=Math.max(errUV,Math.abs(Math.hypot(du*2.926,dv*2.696)-l))
     }
     mat++
   }else exigir.deepEqual(uvTeja(a,plano),[0,0,0])
 }
 for(const t of p.muros){
   const [a,b,c]=t.map(k=>p.v[k])
   const [x,y,z]=cruz(restar(b,a),restar(c,a))
   exigir(Math.hypot(x,y)>0&&Math.abs(z)<1e-8,'Cara de cierre en '+id)
 }
 const err=Math.abs(sup-areaP)
 exigir(err<=.000028*borde,'Planta fuera de huella en '+id)
 exigir(Math.abs(e.m2_compatibles_con_teja-areaUV)<.000051)
 rel=Math.max(rel,err/borde);huella=Math.max(huella,err);sumaArea+=sup
 med+=p.muros.length;planos+=p.planos.length;caras+=p.t.length
 if(areaUV)color++
}
exigir.equal(viejos,resumen.revisadas.B)
exigir.equal(altas,ampliacion.size-anteriores.size)
exigir.equal(med,resumen.medianeras)
exigir.equal(planos,resumen.planos)
exigir.equal(caras,resumen.triangulos)
exigir.equal(color,resumen.partes_con_teja)
exigir(Math.abs(resumen.m2_totales-sumaArea)<.001)
exigir(ecuacion<.045&&errUV<1e-10)
const informe={sha256:sha,piezas:total,anteriores:viejos,altas,caras,medianeras:med,planos,indicacion_teja:color,caras_teja:mat,
  control:{vertices_originales:cantidad,desplazamiento_max_m:round(difmax),superficie_m2:round(sumaArea),
    area_max_delta_m2:round(huella),area_delta_por_longitud_m:round(rel),cara_min_m2:round(minArea),
    diferencia_ordenada_entre_vertices_m:round(ecuacion),error_uv_m:round(errUV)}}
console.log(informe)
const dst=resolve(process.argv[2]||fileURLToPath(new URL('./Superficie',import.meta.url)))
mkdirSync(dst,{recursive:true})
guardar(dst+'/Cubiertas.json',JSON.stringify(informe,null,2)+'\n')
