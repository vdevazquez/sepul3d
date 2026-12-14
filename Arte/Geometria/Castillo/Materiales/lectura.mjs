// Importa el glTF real con Three. Contrasta los datos de textura en memoria
// con los que generaron cada PNG y prueba que los demás materiales se conserven.
import * as T from '../../../../PrototipoWeb/node_modules/three/build/three.module.js'
import {GLTFLoader} from '../../../../PrototipoWeb/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {join} from 'node:path'
import {strict as assert} from 'node:assert'
import {sobreFachada} from './paramento.js'
const D=fileURLToPath(new URL('.',import.meta.url)),salida=process.env.FABRICA||D
const sha=b=>createHash('sha256').update(b).digest('hex')
const leer=k=>readFileSync(join(salida,k))
const metadatos=new Map()
for(const d of ['Regidor','Torreones']){
 const m=JSON.parse(leer(d+'/Mapas.json'))
 for(const [f,h] of Object.entries(m.entradas))assert.equal(sha(readFileSync(join(D,f))),h,f)
 for(const [f,h] of Object.entries(m.sha256))assert.equal(sha(leer(d+'/'+f)),h,f)
 metadatos.set(m.nombre,m)
}
const glb=leer('Fabrica.glb')
const grabar={three:T.REVISION,lectura:'GLTFLoader, mapas en memoria y transformación de UV de Three. No interviene el renderizador.',
 sha256:{'Fabrica.glb':sha(glb),'paramento.js':sha(readFileSync(join(D,'paramento.js'))),
         'fabrica.js':sha(readFileSync(join(D,'fabrica.js'))),'lectura.mjs':sha(readFileSync(join(D,'lectura.mjs')))},
 materiales:{},triangulos:0,primitivas:0}
function compararGrandes(t1,t2,n){
 assert.equal(t2.image.width,t1.image.width/2)
 assert.equal(t2.image.height,t1.image.height/2)
 assert.equal(t1.wrapS,t2.wrapS);assert.equal(t1.wrapT,t2.wrapT)
 assert.equal(t1.flipY,t2.flipY);assert.equal(t1.colorSpace,t2.colorSpace);assert.equal(t1.format,t2.format)
 t2.updateMatrix();assert(t1.matrix.equals(t2.matrix))
 const u=t1.image.data,v=t2.image.data,w=t1.image.width
 let ea=0,eb=0,aa=0,bb=0,ab=0,error=0,absoluto=0,cantidad=0
 for(let i=0;i<v.length;i++){
  if(n===4 && i%4===3){assert.equal(v[i],255);continue}
  const j=i/n|0,p=((j%(w/2))*2+Math.floor(j/(w/2))*w*2)*n+i%n
  const x=(u[p]+u[p+n]+u[p+w*n]+u[p+w*n+n])/4,y=v[i]
  ea+=x;eb+=y;aa+=x*x;bb+=y*y;ab+=x*y;error+=(x-y)*(x-y);absoluto+=Math.abs(x-y);cantidad++
 }
 ea/=cantidad;eb/=cantidad;aa=aa/cantidad-ea*ea;bb=bb/cantidad-eb*eb;ab=ab/cantidad-ea*eb
 const corr=ab/Math.sqrt(aa*bb)
 assert(corr>.9)
 const r=x=>Number(x.toFixed(5))
 return {promedio_detalle_2x2:r(ea),promedio_ligero:r(eb),desviacion_detalle:r(Math.sqrt(aa)),desviacion_ligera:r(Math.sqrt(bb)),
   correlacion:r(corr),error_absoluto_medio:r(absoluto/cantidad),rmse:r(Math.sqrt(error/cantidad)),sha256:sha(v),memoria_bytes:v.byteLength}
}
function comprobarLigera(mat){
 const m=mat.clone()
 const t0=process.cpuUsage()
 assert(sobreFachada(T,m,true))
 const dt=process.cpuUsage(t0)
 console.log(mat.name,'ms de CPU para el modo ligero',(dt.user+dt.system)/1000)
 assert.notEqual(m.map,mat.map);assert.notEqual(m.bumpMap,mat.bumpMap)
 assert.equal(m.bumpScale,mat.bumpScale);assert(m.color.equals(mat.color))
 const otra=m.clone()
 assert(sobreFachada(T,otra,true));assert.equal(m.map,otra.map);assert.equal(m.bumpMap,otra.bumpMap)
 assert(sobreFachada(T,otra,false));assert.equal(mat.map,otra.map);assert.equal(mat.bumpMap,otra.bumpMap)
 return {tamano_px:[m.map.image.width,m.map.image.height],color:compararGrandes(mat.map,m.map,4),altura:compararGrandes(mat.bumpMap,m.bumpMap,1)}
}
const loader=new GLTFLoader()
const {scene}=await loader.parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.length),'')
scene.updateMatrixWorld()
scene.traverse(o=>{
 if(!o.isMesh)return
 const mat=o.material,k=mat.name,meta=metadatos.get(k),rgb=mat.color.clone(),version=mat.version
 grabar.primitivas++
 grabar.triangulos+=o.geometry.index.count/3
 const t0=process.cpuUsage()
 if(!sobreFachada(T,mat)){
  assert(!meta);assert(!sobreFachada(T,mat,true));assert.equal(version,mat.version)
  return
 }
 const dt=process.cpuUsage(t0)
 console.log(k,'ms de CPU para generar y preparar los dos mapas',(dt.user+dt.system)/1000)
 assert(meta);assert(mat.color.equals(rgb));assert(rgb.equals(new T.Color(0xffffff)))
 assert(mat.vertexColors);assert.equal(mat.bumpScale,meta.relieve_m)
 const copia=mat.clone()
 assert(sobreFachada(T,copia));assert.equal(mat.map,copia.map);assert.equal(mat.bumpMap,copia.bumpMap)
 const {uv,color}=o.geometry.attributes
 assert.equal(uv.count,color.count)
 const cx=new T.Color(parseInt(meta.coeficiente_color_sRGB,16))
 let error=0,diferencia=0
 const v=new T.Vector2()
 for(const t of [mat.map,mat.bumpMap]){
  assert.equal(t.flipY,false);assert.equal(t.colorSpace,T.NoColorSpace)
  assert.deepEqual([t.image.width,t.image.height],meta.tamano_px)
  assert.equal(t.wrapS,meta.repetir?T.RepeatWrapping:T.ClampToEdgeWrapping);assert.equal(t.wrapS,t.wrapT)
  t.updateMatrix()
  for(let i=0;i<uv.count;i++){
   const x=uv.getX(i),y=uv.getY(i)
   v.set(x,y).applyMatrix3(t.matrix)
   error=Math.max(error,Math.abs((v.x-x)*t.image.width),Math.abs((v.y-y)*t.image.height))
   diferencia=Math.max(diferencia,Math.abs(color.getX(i)-cx.r),Math.abs(color.getY(i)-cx.g),Math.abs(color.getZ(i)-cx.b))
  }
 }
 assert.equal(error,0);assert(diferencia<1.e-6)
 const tex=mat.map.image.data
 assert.equal(mat.map.format,T.RGBAFormat);assert.equal(mat.bumpMap.format,T.RedFormat)
 const c=new Uint8Array(tex.length/4*3)
 for(let j=0,p=0;j<tex.length;j+=4){
  c[p++]=tex[j];c[p++]=tex[j+1];c[p++]=tex[j+2];assert.equal(tex[j+3],255)
 }
 const resumen={Color_RGB8:sha(c),Altura_L8:sha(mat.bumpMap.image.data)}
 assert.deepEqual(resumen,meta.texeles_desde_arriba)
 grabar.materiales[k]={muestras_uv:uv.count,error_matriz_px:error,diferencia_color_lineal:diferencia,
   ligera:comprobarLigera(mat),texeles_desde_arriba:resumen,memoria_bytes:tex.byteLength+mat.bumpMap.image.data.byteLength,relieve_m:meta.relieve_m}
})
assert.equal(grabar.triangulos,62368);assert.equal(grabar.primitivas,10);assert.equal(Object.keys(grabar.materiales).length,2)
writeFileSync(join(salida,'Lectura.json'),JSON.stringify(grabar,null,2)+'\n')
console.log(grabar.triangulos,'triángulos comprobados con Three',T.REVISION)
