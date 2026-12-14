/**
 * Transferencia del estudio. Una sola malla, 84 articulaciones y una raíz
 * común. La tendencia de avance, el giro y las anclas son curvas aparte.
 * El GLB no depende del navegador, de las calles ni de un complemento.
 */
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {T,V} from './taller.mjs'
import {crearCaballo} from './caballo.mjs'
import {crearArriera} from './arriera.mjs'
import {coleccion,generar} from './ciclos.mjs'
const destino=fileURLToPath(new URL('.',import.meta.url))
const sha=b=>createHash('sha256').update(b).digest('hex')
const a=crearArriera(),c=crearCaballo()
const blanco=[1,1,1,1],id=[0,0,0,1]
const g={
 asset:{version:'2.0',generator:'SEPÚLVEDA · taller de Castaña · exportar.mjs'},
 scenes:[{name:'Estudio_de_montura',nodes:[0]}],scene:0,nodes:[{name:'Montura',children:[]}],
 meshes:[],skins:[],animations:[],materials:[{
  name:'Color_de_vertice',pbrMetallicRoughness:{baseColorFactor:blanco,roughnessFactor:.775,metallicFactor:.017},
  doubleSided:true
 }],buffers:[],bufferViews:[],accessors:[]
}
let total=0
const trozos=[]
const alineado=(b,relleno=0)=>Buffer.concat([b,Buffer.alloc((4-b.length%4)%4,relleno)])
function dato(nombre,tipo,valores,clase=Float32Array,limites=false,target=0){
 const largo={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}[tipo]
 if(!largo||!valores.length||valores.length%largo)throw Error('Medidas de '+nombre)
 const datos=clase.from(valores),b=Buffer.from(datos.buffer)
 const vista={buffer:0,byteOffset:total,byteLength:b.length}
 if(target)vista.target=target
 const d={name:nombre,bufferView:g.bufferViews.length,componentType:clase===Uint16Array?5123:5126,
  count:datos.length/largo,type:tipo}
 if(limites){
  d.min=Array(largo).fill(Infinity);d.max=Array(largo).fill(-Infinity)
  for(let i=0;i<datos.length;i++){
   const k=i%largo
   d.min[k]=Math.min(d.min[k],datos[i]);d.max[k]=Math.max(d.max[k],datos[i])
  }
 }
 if(!datos.every(Number.isFinite))throw Error('Valor no finito en '+nombre)
 const listo=alineado(b)
 trozos.push(listo);total+=listo.length
 g.bufferViews.push(vista)
 return g.accessors.push(d)-1
}
const pos=[],normal=[],color=[],tex=[],tipo=[],juntas=[],pesos=[],indices=[]
const identidad=new T.Matrix4(),inversas=[...identidad.elements]
const referencia=[{nombre:'Montura',padre:-1,pose:[0,0,0,...id]}],modelos=[]
function incluir(m,delta){
 const g0=m.objeto.geometry,h=g0.attributes,inicio=pos.length/3,primer=g.nodes.length
 const ref=m.rig.nudos
 modelos.push({nombre:m.rig.nombre,primerVertice:inicio,vertices:h.position.count,primerHueso:primer,
  huesos:ref.length,triangulos:g0.index.count/3})
 for(const n of ref){
  const k=primer+n.i,padre=n.padre?primer+n.padre.i:0
  const p=n.o.clone().add(delta)
  const q=n.padre?n.o.clone().sub(n.padre.o):p
  if(k!==g.nodes.length||!g.nodes[padre])throw Error('Jerarquía de '+n.nombre)
  g.nodes.push({name:n.nombre,translation:q.toArray()})
  ;(g.nodes[padre].children??=[]).push(k)
  inversas.push(...identidad.makeTranslation(-p.x,-p.y,-p.z).elements)
  referencia.push({nombre:n.nombre,padre,pose:[...q,...id]})
 }
 for(let i=0;i<h.position.count;i++){
  const p=V().fromBufferAttribute(h.position,i)
  pos.push(...p.clone().add(delta))
  normal.push(...V().fromBufferAttribute(h.normal,i).normalize())
  color.push(...V().fromBufferAttribute(h.color,i))
  // La primera capa proporciona escala métrica. La segunda conserva tanto
  // el oficio de la superficie como el reparto entre caballo y arriera.
  tex.push(p.x+.34*p.z,p.y+.05*p.x+.21*p.z)
  tipo.push((h.oficio.getX(i)+.5)/8,m===a?.75:.25)
  let suma=0
  for(let k=0;k<4;k++){
   const peso=h.skinWeight.array[4*i+k]
   juntas.push(peso>0?primer+h.skinIndex.array[4*i+k]:0)
   pesos.push(peso);suma+=peso
  }
  if(Math.abs(suma-1)>1e-5)throw Error('Pesos de la piel '+i)
 }
 for(const v of g0.index.array)indices.push(v+inicio)
}
incluir(c,V())
incluir(a,V(-.982,0,0))
if(pos.length/3>=65535||new Set(referencia.map(n=>n.nombre)).size!==referencia.length)throw Error('Índices o nombres')
const atributos={}
for(const [clave,formato,lista,clase] of [
 ['POSITION','VEC3',pos],['NORMAL','VEC3',normal],['COLOR_0','VEC3',color],
 ['TEXCOORD_0','VEC2',tex],['TEXCOORD_1','VEC2',tipo],
 ['JOINTS_0','VEC4',juntas,Uint16Array],['WEIGHTS_0','VEC4',pesos]
])atributos[clave]=dato(clave,formato,lista,clase,clave==='POSITION',34962)
g.meshes.push({name:'Castana_y_Elvira',primitives:[{attributes:atributos,
 indices:dato('Triangulos','SCALAR',indices,Uint16Array,false,34963),material:0}]})
g.skins.push({name:'Esqueleto_de_montura',inverseBindMatrices:dato('Inversas','MAT4',inversas),
 skeleton:0,joints:g.nodes.map((_,k)=>k)})
g.scenes[0].nodes.push(g.nodes.length)
g.nodes.push({name:'Castana_y_Elvira',mesh:0,skin:0})
const poses={
 version:1,unidades:'metros, segundos y radianes',
 ejes:'X derecha, Y arriba, avance -Z. El rumbo positivo gira hacia la derecha.',
 orden:'La pose de cada nudo es local a su padre, [x, y, z, qx, qy, qz, qw]. Las filas siguen el orden de indices y reemplazan la referencia.',
 avance:'raiz es [x, y, z, rumbo] en la superficie. Aplicar al conjunto por fuera del GLB.',
 anclas:'Puntos en el espacio de Montura, sin avance. Los cuatro cascos van en orden mano izq., mano der., pie izq., pie der. Las parejas van de izquierda a derecha.',
 modelos,referencia,clips:[]
}
for(const config of coleccion){
 const {id,duracion,n,ciclico,cierre,pendiente,claves}=generar(a,c,config)
 if(ciclico&&(cierre.posicion>1e-6||cierre.angulo>1e-5))throw Error('Falta el cierre de '+id)
 const nombre=id
 const anim={name:nombre,channels:[],samplers:[],extras:{ciclico,pendiente}}
 const entrada=dato(id+'_t','SCALAR',claves.map(h=>h.t),Float32Array,true)
 const indices=[]
 for(let j=0;j<referencia.length;j++){
  const ref=referencia[j]
  let anima=false
  for(const [path,desde,hasta,tipo] of [['translation',0,3,'VEC3'],['rotation',3,7,'VEC4']]){
   const cambia=claves.some(h=>h.pose[j].slice(desde,hasta).some((x,i)=>Math.abs(x-ref.pose[i+desde])>1e-8))
   if(!cambia)continue
   const valores=claves.flatMap(h=>h.pose[j].slice(desde,hasta))
   const salida=dato(id+'_'+ref.nombre+'_'+path,tipo,valores)
   anim.channels.push({sampler:anim.samplers.length,target:{node:j,path}})
   anim.samplers.push({input:entrada,output:salida,interpolation:'LINEAR'})
   anima=true
  }
  if(anima)indices.push(j)
 }
 g.animations.push(anim)
 poses.clips.push({nombre,duracion,ciclico,cierre,pendiente,indices,
  claves:claves.map(({t,pose,raiz,anclas})=>({t,raiz,anclas,filas:indices.map(i=>pose[i])}))})
 console.log(id,claves.length,'claves',anim.channels.length,'curvas')
}
g.buffers.push({byteLength:total})
function glb(){
 const j=alineado(Buffer.from(JSON.stringify(g),'utf8'),32),cab=Buffer.alloc(20),bin=Buffer.alloc(8)
 cab.write('glTF');cab.writeUInt32LE(2,4);cab.writeUInt32LE(28+j.length+total,8)
 cab.writeUInt32LE(j.length,12);cab.write('JSON',16)
 bin.writeUInt32LE(total,0);bin.write('BIN\0',4)
 return Buffer.concat([cab,j,bin,...trozos])
}
const archivo=glb()
poses.glb={nombre:'Castana.glb',bytes:archivo.length,sha256:sha(archivo)}
fs.writeFileSync(destino+poses.glb.nombre,archivo)
const cadena=JSON.stringify(poses,(_,x)=>typeof x==='number'?Math.round(x*1e8)/1e8:x)
fs.writeFileSync(destino+'Poses.json',cadena+'\n')
console.log(poses.glb,modelos,cadena.length,'caracteres de pose')
