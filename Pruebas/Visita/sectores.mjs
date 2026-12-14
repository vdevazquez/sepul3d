// Lectura directa de los sectores con Three.js. No se infiere la
// correspondencia por la caja exterior: se verifica el orden de caras.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {fileURLToPath}from 'node:url'
import {resolve}from 'node:path'
import {strict as exigir} from 'node:assert'
import {createHash}from 'node:crypto'
import {GLTFLoader} from '../../PrototipoWeb/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import {orientar} from '../../PrototipoWeb/sectores.js'
const base=fileURLToPath(new URL('../../Arte/Villa/Casco/',import.meta.url))
const leer=f=>readFileSync(base+f),json=f=>JSON.parse(leer(f+'.json'))
const control=json('Control'),b=leer(control.archivo),fuente=json('Orientaciones')
const sha=q=>createHash('sha256').update(q).digest('hex')
exigir.equal(sha(b),control.sha256)
exigir.equal(sha(leer('Tonos.json')),fuente.sha256)
exigir.equal(fuente.geometria,control.sha256)
const r=await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'')
const ids=[],resumen={sectores:0,dobles:0,cubiertas:0,teja:0,caras:0,piezas:0,planos:0,mediciones:0}
r.scene.traverse(m=>{
 if(!m.isMesh)return
 const g=m.geometry
 const firma=()=>sha(Buffer.concat([g.index,g.attributes.position,g.attributes.normal].map(a=>new Uint8Array(a.array.buffer,a.array.byteOffset,a.array.byteLength))))
 const antes=firma()
 const v=orientar(m)
 exigir.equal(antes,firma())
 const {position:p,color:c,tejaUV:t,uv}=g.attributes
 for(let a of [t,uv,c]){exigir.equal(a.count,p.count);exigir(a.array.every(Number.isFinite))}
 exigir(m.userData.masa)
 ids.push(...m.userData.candidatas)
 resumen.sectores++;resumen.caras+=g.index.count/3
 for(const k of ['cubiertas','teja','piezas','planos','dobles'])resumen[k]+=v[k]
 const ix=g.index
 for(let i=0;i<ix.count;i+=3){
   const [a,b,r]=[0,1,2].map(j=>ix.getX(i+j))
   exigir.equal(t.getZ(a),t.getZ(b));exigir.equal(t.getZ(a),t.getZ(r))
   if(!t.getZ(a))continue
   exigir(t.getZ(a)>.12&&t.getZ(a)<=1)
   const [A,B,C]=[a,b,r].map(q=>[p.getX(q),-p.getZ(q)])
   const xy=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1])
   const dt=(t.getX(b)-t.getX(a))*(t.getY(r)-t.getY(a))-(t.getX(r)-t.getX(a))*(t.getY(b)-t.getY(a))
   const k=dt/xy*2.926*2.696
   exigir(xy>0&&k>.975&&k<1.566,k+' en '+m.name)
   resumen.mediciones++
 }
 if(v.dobles)console.log(m.name,'cruces',v.dobles)
})
console.log(resumen)
exigir.deepEqual(ids.sort((a,b)=>a-b),json('partes'))
exigir.equal(resumen.dobles,0)
exigir.equal(resumen.sectores,control.sectores)
exigir.equal(resumen.caras,control.triangulos)
exigir.equal(resumen.piezas,control.partes)
exigir.equal(resumen.cubiertas,fuente.cara_cubierta)
exigir.equal(resumen.teja,fuente.caras_teja)
exigir.equal(resumen.planos,fuente.planos)
exigir.equal(resumen.mediciones,resumen.teja)
const d=resolve(process.argv[2]||fileURLToPath(new URL('./Casco',import.meta.url)))
mkdirSync(d,{recursive:true})
writeFileSync(resolve(d,'Sectores.json'),JSON.stringify({sha256:control.sha256,superficie_m2:fuente.superficie_m2,...resumen},null,2)+'\n')
