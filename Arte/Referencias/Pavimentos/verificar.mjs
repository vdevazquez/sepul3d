// Geometría Three.js, texturas de intercambio y coordenadas del juego. No modifica la web.
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {superficie} from '../../../PrototipoWeb/tramado.js'
import {height,places} from '../../../PrototipoWeb/geo.js'
import {uvCarcel,patronCarcel,superficieCarcel,matrizCarcel} from './carcel.js'
import mod from './Modulo.json' with {type:'json'}
import tramos from '../../Geometria/firmes.json' with {type:'json'}
const leer=f=>readFileSync(new URL(f,import.meta.url))
const hash=b=>createHash('sha256').update(b).digest('hex')
const r=a=>+a.toFixed(7)
const pieza=tramos.find(o=>o.id==='T02')
const prueba=superficie(pieza)
const pos=prueba.attributes.position,uv=prueba.attributes.uv,idx=prueba.index.array
const plano=i=>[pos.getX(i),-pos.getZ(i),pos.getY(i)]
const inicial={vertices:hash(pos.array),indices:hash(idx),normales:hash(prueba.attributes.normal.array)}
let error=0,diferencia=0,distancia=0,minimo=1,activa=0
for(let i=0;i<pos.count;i++){
 const [x,y,z]=plano(i)
 error=Math.max(error,Math.abs(height([x,y])-z))
 const [u,v]=uvCarcel(x,y)
 if(Math.hypot(u-uv.getX(i),v-uv.getY(i))<1e-6)activa++
 const [a,b]=matrizCarcel.map(([l,m,n])=>x*l+y*m+n)
 diferencia=Math.max(diferencia,Math.hypot(a-u,b-v))
 distancia=Math.max(distancia,Math.hypot((Math.fround(u)-u)*mod.ancho_m,(Math.fround(v)-v)*mod.fondo_m))
 minimo=Math.min(minimo,u,1-u,v,1-v)
}
assert(activa===0||activa===pos.count)
assert(diferencia<1e-12&&minimo>.03&&distancia<1e-6)
let area=0,centros=0,peor=0
const clases={piedra:0,faja:0,cenefa:0}
for(let i=0;i<idx.length;i+=3){
 const a=plano(idx[i]),b=plano(idx[i+1]),c=plano(idx[i+2])
 const m=.5*((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))
 assert(m>0);area+=m
 for(const [x,y]of [[1/3,1/3],[.2,.2],[.6,.2],[.2,.6]]){
  const pt=a.map((t,k)=>t*(1-x-y)+x*b[k]+y*c[k])
  const h=height(pt)
  peor=Math.max(peor,Math.abs(pt[2]-h));centros++
 }
 for(let s=0;s<8;s++)for(let d=0;d<8;d++){
  const u=(s+.55)/8,v=(d+.55)/8,du=u+v>1?1-u:u,dv=u+v>1?1-v:v
  const p=a.map((t,k)=>t*(1-du-dv)+du*b[k]+dv*c[k])
  clases[patronCarcel(p[0],p[1]).tipo]+=m/64
 }
}
assert(Math.abs(area-prueba.userData.area)<.001)
assert(Math.max(peor,error)<.00002)
const gl={}
for(const ancho of [1024,2048]){
 const {w,h,color,relieve}=superficieCarcel(ancho)
 const pre=w===1024?'Ligero/':''
 const meta=JSON.parse(leer(pre+'Texturas.json'))
 assert.equal(w,meta.w);assert.equal(h,meta.h)
 assert.deepEqual(meta.uv_blender_desde_abajo,matrizCarcel)
 for(const nombre of ['Color','Altura','Rugosidad']){
  assert.equal(hash(leer(pre+nombre+'.png')),meta[nombre.toLowerCase()])
 }
 assert.equal(hash(color),meta.web_rgba8.color)
 assert.equal(hash(relieve),meta.web_rgba8.relieve)
 let mip=0
 for(let a=w,b=h;true;a=Math.max(1,a>>1),b=Math.max(1,b>>1)){
  mip+=a*b*8
  if(a===1&&b===1)break
 }
 gl[ancho]={huella:hash(leer(pre+'Texturas.json')),tamano_pixel_mm:r(1000*mod.ancho_m/w),
  bytes_2_rgba8:color.length+relieve.length,bytes_2_rgba8_con_mipmaps:mip,
  ficheros_png_bytes:['Color','Altura','Rugosidad'].reduce((s,k)=>s+leer(pre+k+'.png').length,0)}
}
const salida={
 criterio:'Coincidencia interna con la malla de rasante. La cota real requiere medidas externas. Los nombres de paño describen la interpretación gráfica.',
 sha256:{carcel:hash(leer('carcel.js')),modulo:hash(leer('Modulo.json')),T02:hash(JSON.stringify(pieza)),...inicial},
 superficie_m2:r(area),vertices:pos.count,triangulos:idx.length/3,uv_integradas:activa===pos.count,
 muestras_interiores:centros,maxima_diferencia_Z_mm:r(1000*Math.max(peor,error)),error_metrico_UV_mm:r(1000*distancia),
 menor_distancia_UV_a_borde:r(minimo),estimacion_area_m2:Object.fromEntries(Object.entries(clases).map(([k,v])=>[k,r(v)])),
 mapas:gl,notas_memoria:'Solo pares de RGBA8 residentes sin comprimir. Se excluyen cachés del navegador, copias intermedias, otros paños, atlas de oclusión y pantalla.',
 personajes:{ines:patronCarcel(...places.ines),puesto:patronCarcel(...places.puesto)}
}
console.log(salida)
if(process.argv[2])writeFileSync(process.argv[2],JSON.stringify(salida,null,1)+'\n')
