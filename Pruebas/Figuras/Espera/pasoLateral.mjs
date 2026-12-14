// Aísla el esqueleto. El tiempo de la misión se congela durante todo el ensayo.
// Las fases de prueba deliberadamente repiten la orden a idéntica posición.
import {partida,personaFila,rumboFila,sueloVisual,situar,T,tmp,f} from './fuente.mjs'
import {createHash}from'node:crypto'
import {readFileSync,writeFileSync}from'node:fs'
import assert from'node:assert/strict'
const b=personaFila(0),w=partida(9),raiz=w.pos.fila0,rumbo=rumboFila(0,raiz,w.pos.ines)
const suelo=situar(b,raiz,rumbo)
b.userData.animate(w.data.t,0,0,false,suelo)
b.updateMatrixWorld(true)
const serie={origen:raiz,rumbo,t:w.data.t,figuras:createHash('sha256').update(readFileSync(f('figuras.js'))).digest('hex'),medidas:[]}
const bloque=()=>{const a=[];b.traverse(o=>a.push(...o.matrixWorld.elements));return a}
const referencia=bloque(),caña=b.children[0].children.filter(o=>o.name==='Pierna y caña')
const esc=b.children[0].scale,bolsa=b.getObjectByName('Puesto · bolsa'),palma=b.getObjectByName('Antebrazo y mano')
const ri=rumbo,co=Math.cos(ri),si=Math.sin(ri)
const x0=raiz[0],n0=raiz[1]
const lugar=(x,z=0)=>[x0+x*co-z*si,n0-x*si-z*co]
const p=()=>new T.Vector3()
const m=(u=0)=>Math.min(1,Math.max(0,u))
const s=t=>t*t*(3-2*t)
for(const amplitud of [.44,.52,.60]){
 let error=0,zMin=1,zMax=-1,pausa=0,contacto=0,rodilla=0,maxVert=0,anterior
 for(let i=0;i<=120;i++){
  const fase=i/60,regreso=fase>1,progreso=regreso?fase-1:fase
  const f=t=>regreso?1-s(t):s(t)
  const pasos=regreso?[m(progreso*2),m(progreso*2-1)]:[m(progreso*2-1),m(progreso*2)]
  const q=amplitud*f(progreso),P=lugar(q)
  const alzadas=pasos.map(t=>.082*Math.sin(Math.PI*t)**2)
  const huellas=pasos.map((t,k)=>[amplitud*f(t)-q,0,alzadas[k]])
  const posar=()=>{
   const suelo=situar(b,P,ri)
   b.userData.animate(w.data.t,0,0,false,suelo)
   b.userData.pasoLateral(huellas);b.updateMatrixWorld(true)
  }
  posar()
  const nominal=bloque()
  posar()
  pausa=Math.max(pausa,...bloque().map((v,i)=>Math.abs(v-nominal[i])))
  const centro=p().setFromMatrixPosition(bolsa.matrixWorld),mano=p().set(0,-.287,-.008).applyMatrix4(palma.matrixWorld)
  contacto=Math.max(contacto,centro.distanceTo(mano))
  if(anterior)maxVert=Math.max(maxVert,Math.abs(centro.y-anterior.y))
  anterior=centro
  for(const [k,pie]of b.userData.apoyos.entries()){
   const obs=p().setFromMatrixPosition(pie.matrixWorld),signo=k?1:-1
   const a=lugar(signo*.096*esc.x+q+huellas[k][0],signo*.024*esc.z)
   error=Math.max(error,Math.hypot(obs.x-a[0],-obs.z-a[1]))
   rodilla=Math.max(rodilla,p().set(0,-.401,0).applyMatrix4(caña[k].matrixWorld).distanceTo(p().copy(pie.position).add(p().set(0,.087,0)).applyMatrix4(pie.parent.matrixWorld)))
   const min=Math.min(...pie.userData.contorno.map(q=>{
    const u=p().copy(q).applyMatrix4(pie.matrixWorld)
    return u.y-sueloVisual([u.x,-u.z])-alzadas[k]
   }))
   zMin=Math.min(zMin,min);zMax=Math.max(zMax,min)
  }
 }
 const suelo=situar(b,raiz,ri)
 b.userData.animate(w.data.t,0,0,false,suelo)
 b.updateMatrixWorld(true)
 const retorno=Math.max(...bloque().map((v,i)=>Math.abs(v-referencia[i])))
 for(const x of [error,pausa,retorno,contacto,rodilla])assert(x<1e-10)
 assert(zMin>-.0001&&zMax<.0001)
 serie.medidas.push({amplitud,cuadros:121,error,zMin,zMax,pausa,retorno,contacto,rodilla,maxVert})
}
console.log(serie.medidas)
writeFileSync(tmp('PasoLateral.json'),JSON.stringify(serie,null,2)+'\n')
