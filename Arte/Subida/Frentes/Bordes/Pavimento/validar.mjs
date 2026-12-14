// Control de recorte del motor y error submétrico de los atributos del material.
import {superficie} from '../../../../../PrototipoWeb/tramado.js'
import {height,hill} from '../../../../../PrototipoWeb/geo.js'
import {sobreCanal} from './canaleta.js'
import bandas from './Bandas_estudio.json' with {type:'json'}
import estudio from './Firme_estudio.json' with {type:'json'}
import original from './Firme_anterior.json' with {type:'json'}
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const xy=(x,y)=>[x,-y],r=x=>Math.round(x*1e8)/1e8
const exterior=(p,q)=>{
 let a=false
 for(let i=0,j=q.length-1;i<q.length;j=i++){
   const [x,y]=q[i],[u,v]=q[j]
   if((y>p[1])!==(v>p[1])&&p[0]<(u-x)*(p[1]-y)/(v-y)+x)a=!a
 }
 return !a
}
const valores=x=>{
 const s=x.toSorted((a,b)=>a-b)
 return [.5,.95,1].map(p=>r(s[Math.floor((s.length-1)*p)]))
}
function triangulos(g){
 const coord=g.attributes.position,a=g.index.array
 const vs=Array.from({length:coord.count},(_,i)=>{
  const x=coord.getX(i),y=-coord.getZ(i),z=coord.getY(i)
  return [x,y,z,...sobreCanal(x,y)]
 })
 const datos=[];let inc=0,col=0,area=0,neg=0,inc_m2=0
 const err=[],curva=[],lado=[],camino=[]
 for(let j=0;j<a.length;j+=3){
  const A=vs[a[j]],B=vs[a[j+1]],C=vs[a[j+2]]
  const ab=[B[0]-A[0],B[1]-A[1]],ac=[C[0]-A[0],C[1]-A[1]]
  const d=ab[0]*ac[1]-ab[1]*ac[0]
  if(d<0){inc++;inc_m2-=.5*d}
  if(d===0){col++;continue}
  area+=.5*d
  const u=A.map((v,i)=>(v+B[i]+C[i])/3)
  err.push(Math.abs(height(u)-u[2]))
  if(u[3]>0&&u[3]<bandas.datos.at(-1)[5]){
    const v=sobreCanal(u[0],u[1])
    curva.push(Math.abs(v[1]-u[4]))
    lado.push(Math.max(Math.abs(v[2]-u[5]),Math.abs(v[3]-u[6])))
    camino.push(Math.abs(v[0]-u[3]))
  }
  datos.push([A,B,C,d,ab,ac])
 }
 return {res:{caras:a.length/3,vertices:coord.count,area_xy_m2:r(area),area_antes_redondeo:g.userData.area,vertical:g.userData.vertical,incidencias_en_float32:{negativas:inc,area_m2:inc_m2,colineales:col},
    error_bari_altura_m:valores(err),error_en_canal_m:valores(curva),error_en_lateral_m:valores(lado),error_abscisa_m:valores(camino)},datos}
}
function seccion(geom){
 let vacios=0;const maxima=[[],[],[]]
 for(const [,x,y,i,j,,nx,ny] of bandas.datos){
   for(const [idx,v]of [0,i,j].entries()){
     const px=x+nx*v,py=y+ny*v
     let hallado=false
     for(const [A,B,C,d,ab,ac]of geom){
       const dx=px-A[0],dy=py-A[1],u=(dx*ac[1]-dy*ac[0])/d,v=(ab[0]*dy-ab[1]*dx)/d
       if(u< -1.e-7||v< -1.e-7||u+v>1.0000001)continue
       const k=4+idx
       maxima[idx].push(Math.abs(A[k]*(1-u-v)+u*B[k]+v*C[k]))
       hallado=true;break
     }
     if(!hallado)vacios++
   }
 }
 return {n:3*bandas.datos.length,vacios,desfase_canal_derecha_izquierda_m:maxima.map(valores)}
}
const t1=triangulos(superficie(original[0])),t2=triangulos(superficie(estudio[0]))
const fuera=[],cambio=[]
for(let i=0;i<=Math.ceil(hill.length/.01);i++){
 const m=Math.min(hill.length,i*.01)
 const p=hill.at(m),es=exterior(p,estudio[0].puntos)
 if(es)fuera.push(m)
 if(es!==exterior(p,original[0].puntos))cambio.push(m)
}
const informe={explicacion:'Mediana, percentil 95 y máximo. El baricentro de cada triángulo se coteja con la función de altura del motor. Los atributos se contrastan antes de la rasterización de WebGL.',original:t1.res,estudio:t2.res,seccion:seccion(t2.datos),
 eje:{paso_m:.01,n:Math.ceil(hill.length/.01)+1,fuera_del_estudio:fuera.length,cambio_de_pisada:cambio.length,intervalo_de_cambio:cambio.length?[r(cambio[0]),r(cambio.at(-1))]:[]}}
console.log(JSON.stringify(informe))
if(process.argv.includes('--guardar'))writeFileSync(new URL('./Control_motor.json',import.meta.url),JSON.stringify(informe,null,1)+'\n')
