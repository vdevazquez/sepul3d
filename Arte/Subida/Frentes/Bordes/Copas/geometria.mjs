// Lee las superficies, la máscara procedimental y la madera del motor de la prueba.
// Escribe en stdout sin modificar el motor ni crear nuevas texturas.
import {readFileSync as file} from 'node:fs'
import {fileURLToPath} from 'node:url'
import * as T from '../../../../../PrototipoWeb/node_modules/three/build/three.module.js'
const rama=process.argv[2]||'Version'
if(!['Version','Curva'].includes(rama))throw Error('Indicar Version o Curva')
const {copasCierre}=await import('./'+rama+'/ramaje.js')
const web=new URL('../../../../../PrototipoWeb/',import.meta.url)
const original=file(new URL('vuelo.js',web),'utf8')
function tramo(a,b){
 const i=original.indexOf(a),j=original.indexOf(b,i+1)
 if(i<0||j<i)throw Error('Ha cambiado vuelo.js')
 return original.slice(i,j)
}
const m='const nervios=[];'+tramo('const {PI,abs','function colocar(')+tramo('function textura(){','function arbol(').replace('function palo(x,y,u,v,r){','function palo(x,y,u,v,r){nervios.push([x,y,u,v,r])')
const js='import * as T from '+ JSON.stringify(new URL('node_modules/three/build/three.module.js',web).href)+';\n'+m+'\nexport {Pieza,superficieHojas,textura,nervios}'
const {Pieza,superficieHojas,textura,nervios}=await import('data:text/javascript;base64,'+Buffer.from(js).toString('base64'))
const lista=new T.Group(),hoja=superficieHojas(),mat=new T.MeshBasicMaterial()
const raiz=copasCierre(T,lista,hoja,mat,Pieza,mat)
lista.updateMatrixWorld(true)
const tex=textura().image
const out={rama,nervios,rgba:Buffer.from(tex.data).toString('base64'),alpha:Buffer.from(tex.data.filter((_,i)=>i%4===3)).toString('base64'),tam:tex.width,niveles:[]}
function local(g,m){
 const pos=g.attributes.position
 const temp=new T.Vector3(),v=[]
 for(let a=0;a<pos.count;a++){
   temp.fromBufferAttribute(pos,a).applyMatrix4(m)
   v.push([temp.x,-temp.z,temp.y])
 }
 return v
}
const madera=raiz.children.find(o=>o.isMesh)
out.ramas={rgb:Array.from(madera.geometry.attributes.color.array),xyz:local(madera.geometry,madera.matrixWorld),tri:Array.from(madera.geometry.index.array)}
out.hoja={tri:Array.from(hoja.index.array),uv:Array.from(hoja.attributes.uv.array)}
const lomos=raiz.children.find(o=>o.isLOD)
for(const l of lomos.levels){
 const folios=[],tintes=[]
 for(const malla of l.object.children) {
   const xyz=[],m=new T.Matrix4()
   for(let j=0;j<malla.count;j++){
      malla.getMatrixAt(j,m);m.premultiply(malla.matrixWorld)
      xyz.push(local(malla.geometry,m))
   }
   folios.push(xyz);tintes.push(Array.from(malla.instanceColor.array))
 }
 out.niveles.push({m:l.distance,grupos:folios,tintes})
}
process.stdout.write(JSON.stringify(out))
