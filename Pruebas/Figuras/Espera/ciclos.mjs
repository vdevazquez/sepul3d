/** Espera en doce segundos. El cuerpo trabaja en el punto nominal de cada
 * cliente, con la misma inclinación de bota que en la partida de origen. */
import {T,partida,personaFila,formar,tmp}from'./fuente.mjs'
import {recorrerFigura}from'../exportar.mjs'
import {readFileSync,writeFileSync}from'node:fs'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
const redondear=n=>+n.toFixed(7),matriz=m=>m.toArray().map(redondear)
const destino=process.env.DESTINO||'./'
const salida=s=>new URL('GLB/'+s,tmp(destino)),base=JSON.parse(readFileSync(salida('Fila.json')))
const fps=10,duracion=12,cantidad=fps*duracion
const w=partida(),datos=[]
// Ajuste por mínimos cuadrados de una matriz afín a la sección de tela deformada.
// Se mantiene la coordenada vertical del punto inicial como variable independiente.
function deformar(a,b,k,n) {
    const A=new T.Matrix3().set(0,0,0,0,0,0,0,0,0);
    const B=new T.Matrix3().set(0,0,0,0,0,0,0,0,0);
    for(let i=k;i<k+n;i++) {
        const p=[a.getX(i),a.getZ(i),1],q=[b.getX(i),b.getY(i)-a.getY(i),b.getZ(i)];
        for(let j=0;j<3;j++)for(let r=0;r<3;r++) {
            A.elements[j*3+r]+=p[r]*p[j];
            B.elements[j*3+r]+=q[r]*p[j];
        }
    }
    // En los arcos de dos vértices se regulariza la transformación hacia identidad.
    const eps=1e-10;
    A.elements[0]+=eps;A.elements[4]+=eps;A.elements[8]+=eps;
    B.elements[0]+=eps;B.elements[5]+=eps;
    const e=B.multiply(A.invert()).elements;
    return new T.Matrix4().set(e[0],0,e[3],e[6],e[1],1,e[4],e[7],e[2],0,e[5],e[8],0,0,0,1);
}
const v=()=>new T.Vector3()
for(const [i,d]of base.integrantes.entries()){
 const id=d.id,figura=personaFila(i),animar=formar(figura,i,w)
 animar(base.tiempo)
 figura.position.set(0,0,0);figura.rotation.set(0,0,0)
 figura.updateMatrixWorld(true)
 const glb=readFileSync(salida(id+'.glb'))
 assert.equal(createHash('sha256').update(glb).digest('hex'),d.sha256)
 const fin=20+glb.readUInt32LE(12)
 const meta=JSON.parse(glb.toString('utf8',20,fin))
 const pos=new Float32Array(glb.buffer,glb.byteOffset+fin+8+meta.bufferViews[0].byteOffset,meta.accessors[0].count*3)
 const partes=[],mallas=[],todos=[],series=[]
 figura.traverse(n=>todos.push(n))
 let n=0,desvio=0
 const punto=v(),esperado=v()
 recorrerFigura(figura,o=>{
  const p=o.geometry.attributes.position
  mallas.push(o)
  if(o.name==='Saya y bajos'){
   assert.equal(p.count,288)
   const a=p.clone()
   // En los cinco anillos inferiores los pliegues de cada pierna cambian
   // de dirección por separado. Arriba basta una transformación por anillo.
   for(let i=0;i<a.count;i+=32){
    const lado=j=>i<160&&Math.abs(a.getX(j))>.5/4.6?Math.sign(a.getX(j)):0
    for(let j=i;j<i+32;){
     const k=j
     while(j<i+32&&lado(j)===lado(k))j++
     const qn=j-k
    partes.push({nombre:o.name+' '+k,inicio:n+k,cantidad:qn,base:matriz(o.matrixWorld)})
    series.push(()=>{
     const q=deformar(a,p,k,qn)
     for(let v=k;v<k+qn;v++){
      punto.fromBufferAttribute(a,v).applyMatrix4(q)
      esperado.fromBufferAttribute(p,v)
      desvioTela=Math.max(desvioTela,punto.distanceTo(esperado))
     }
     return o.matrixWorld.clone().multiply(q)
    })
    }
   }
  }else{
   partes.push({nombre:o.name,inicio:n,cantidad:p.count,base:matriz(o.matrixWorld)})
   series.push(()=>o.matrixWorld)
  }
  for(let j=0;j<p.count;j++){
   punto.fromBufferAttribute(p,j).applyMatrix4(o.matrixWorld)
   esperado.fromArray(pos,(n+j)*3)
   desvio=Math.max(desvio,punto.distanceTo(esperado))
  }
  n+=p.count
 })
 assert.equal(n,d.vertices);assert(desvio<1e-6,'La pose se aparta de la malla de referencia')
 const cuadros=[],anclajes=[]
 const tela=mallas.find(o=>o.name==='Saya y bajos'),paño=tela.geometry.attributes.position
 const inicio=paño.array.slice()
 let errorTela=0,cierre=0,desvioTela=0
 function posar(s){
  animar(base.tiempo+s)
  if(s>9){
   // En los tres últimos segundos se hace coincidir la fase siguiente.
   // Se interpolan articulaciones locales, evitando separar brazos y manos.
   const prev=todos.map(o=>[o.position.clone(),o.quaternion.clone()])
   const telaPrevia=paño.array.slice()
   animar(base.tiempo+s-duracion)
   const t=(s-9)/3,k=1-t*t*(3-2*t)
   for(let j=0;j<paño.array.length;j++)paño.array[j]+=k*(telaPrevia[j]-paño.array[j])
   for(const [j,o]of todos.entries()){
    const [p,q]=prev[j]
    o.position.lerp(p,k);o.quaternion.slerp(q,k)
   }
   figura.updateMatrixWorld(true)
  }
  for(let j=0;j<paño.count;j++){
   punto.fromBufferAttribute(paño,j)
   esperado.fromArray(inicio,j*3)
   errorTela=Math.max(errorTela,esperado.distanceTo(punto))
  }
 }
 for(let j=0;j<cantidad;j++){
  posar(j/fps)
  cuadros.push(series.map(fn=>matriz(fn())))
  anclajes.push(figura.userData.agarre.getWorldPosition(v()).toArray().map(redondear))
 }
 posar(duracion)
 for(const [j,fn]of series.entries()){
  const m=matriz(fn())
  for(let k=0;k<16;k++)cierre=Math.max(cierre,Math.abs(m[k]-cuadros[0][j][k]))
 }
 assert(cierre<1e-6)
 const registro={fps,velocidad:0,duracion,partes,cuadros,anclajes}
 for(const pose of cuadros)for(const m of pose)assert(m.every(Number.isFinite))
 writeFileSync(salida(id+'.json'),JSON.stringify(registro)+'\n')
 const fila={id,n,partes:partes.length,desvio,cierre,errorTela,desvioTela}
 console.log(id,fila.n,fila.partes,desvio,cierre,errorTela,desvioTela)
 datos.push(fila)
}
writeFileSync(new URL('Ciclos.json',tmp(destino)),JSON.stringify(datos,null,2)+'\n')

