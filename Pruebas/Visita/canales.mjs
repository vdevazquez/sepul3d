// Contraste independiente de las mallas cargadas por Three. Mide el área
// en espacio real y la proyección en la base ortonormal de cada plano.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {fileURLToPath}from 'node:url'
import {resolve}from 'node:path'
import {strict as exigir} from 'node:assert'
import {createHash}from 'node:crypto'
import {GLTFLoader} from '../../PrototipoWeb/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import {canales} from '../../PrototipoWeb/canales.js'
const raiz=fileURLToPath(new URL('../../',import.meta.url))
const leer=f=>readFileSync(raiz+f),capa=f=>leer('Arte/Villa/Canales/'+f+'.json')
const sha=q=>createHash('sha256').update(q).digest('hex')
const proyecto=JSON.parse(capa('Estudio')),tabla=JSON.parse(capa('Canales'))
exigir.equal(sha(capa('Canales')),proyecto.sha256)
const suma={modelos:0,con_trama:0,paños:0,orientados:0,solo_color:0,triangulos:0,area:0,area_uv:0,aristas:0,peor_uv_m:0}
const vistos=new Set(),diferencias=[]
for(const [t,ref] of Object.entries(proyecto.modelos_origen)){
 const f=leer(ref.archivo)
 exigir.equal(sha(f),ref.sha256)
 const r=await new GLTFLoader().parseAsync(f.buffer.slice(f.byteOffset,f.byteOffset+f.byteLength),'')
 r.scene.traverse(m=>{
   if(!m.isMesh||m.material.name!==t)return
   exigir(!vistos.has(t))
   vistos.add(t)
   const g=m.geometry,{position:x,normal:n,color:c,uv:u}=g.attributes
   function estado(){return [sha(x.array),sha(n.array),sha(g.index.array),sha(u.array)]}
   const antes=estado(),orig=c.array.slice()
   const d=canales(m),uv=g.attributes.canalUV
   exigir.deepEqual(antes,estado())
   const [nv,nt,tipos,serie]=tabla[t],filas=atob(tipos)
   exigir.equal(d.paños,ref.paños.length)
   exigir.equal(d.triangulos,ref.triangulos)
   exigir(!!uv===!!d.paños)
   suma.modelos++;suma.con_trama+=d.paños?1:0
   suma.triangulos+=nt;suma.paños+=d.paños
   let tot=0,liso=0
   const conteo=serie.map(()=>0),areas=serie.map(()=>0)
   for(let i=0;i<nt;i++){
      const codigo=filas.charCodeAt(i),k=codigo&127,solo=codigo>=128
      const ids=[0,1,2].map(j=>g.index.getX(i*3+j))
      if(!k){
        for(const h of ids){
          if(uv)exigir.equal(uv.getZ(h),0)
          for(let j=0;j<3;j++)exigir.equal(orig[h*c.itemSize+j],c.getComponent(h,j))
        }
        continue
      }
      const [p,q,ro,ve,az,w]=serie[k-1]
      const h=Math.hypot(p,q),m=h/1e5
      const a=ids.map(j=>[x.getX(j),-x.getZ(j),x.getY(j)])
      let e=[]
      for(const j of ids){
         exigir.equal(uv.getZ(j),solo?0:1)
         for(const [l,col]of [ro,ve,az].entries()){
           const mezclado=(1-w/1e3)*orig[j*c.itemSize+l]+w/1e3*Math.min(.73,Math.max(.055,(col/255)**2.2))
           exigir(Math.abs(c.getComponent(j,l)-mezclado)<.000001)
         }
      }
      if(solo){liso++;continue}
      for(let j=0;j<3;j++){
        const l=(j+1)%3
        const [dx,dy,dz]=a[l].map((p,i)=>p-a[j][i])
        const u=(uv.getX(ids[l])-uv.getX(ids[j]))*2.926
        const v=(uv.getY(ids[l])-uv.getY(ids[j]))*2.696
        const angulo=Math.atan2(q,p),alpha=Math.atan(m)
        const ds=dx*Math.sin(angulo)-dy*Math.cos(angulo)
        const da=(dx*Math.cos(angulo)+dy*Math.sin(angulo))*Math.cos(alpha)+dz*Math.sin(alpha)
        const err=Math.hypot(ds-u,da-v)
        exigir(err<.000045,'Longitud o sentido de la teja')
        suma.peor_uv_m=Math.max(err,suma.peor_uv_m)
        e.push([dx,dy,dz,u,v]);suma.aristas++
      }
      const [a1,a2,a3,a4,a5]=e[0],[b1,b2,b3,b4,b5]=e[1]
      const esp=.5*Math.hypot(a2*b3-b2*a3,a1*b3-b1*a3,a1*b2-b1*a2)
      const paño=Math.abs(a4*b5-a5*b4)*.5
      exigir(esp>0&&paño>0)
      diferencias.push(1-paño/esp)
      suma.area+=esp;suma.area_uv+=paño
      conteo[k-1]++;areas[k-1]+=esp;tot++
   }
   for(const p of ref.paños){
     exigir.equal(p.caras,conteo[p.n-1])
     exigir(Math.abs(p.area_inclinada_m2-areas[p.n-1])<.000051)
   }
   exigir.equal(tot,d.orientados)
   suma.orientados+=tot
   exigir.equal(d.solo_color,liso)
   suma.solo_color+=liso
 })
}
exigir.equal(vistos.size,Object.keys(tabla).length)
for(const k of ['modelos','con_trama','paños','triangulos','orientados','solo_color'])exigir.equal(suma[k],proyecto[k])
exigir(Math.abs(suma.area-proyecto.area_inclinada_m2)<.00051)
diferencias.sort((a,b)=>a-b)
suma.merma_relativa_p95=diferencias[Math.floor(.95*diferencias.length)]
suma.merma_relativa_maxima=diferencias.at(-1)
suma.sha256=proyecto.sha256
console.log(suma)
if(process.argv[2]){
 const d=resolve(process.argv[2]);mkdirSync(d,{recursive:true})
 writeFileSync(d+'/Canales.json',JSON.stringify(suma,null,2)+'\n')
}
