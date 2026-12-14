// Compara siluetas.js con rayos de Three.js a centros de píxel. Las cuatro
// poses parten de los guardados de maniobras.py y se calculan sin WebGL.
import {montar,caso,huella} from '../../Porte/mesa.mjs'
import {createRequire} from 'node:module'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

const T=createRequire(new URL('../../../PrototipoWeb/package.json',import.meta.url))('three')
const leer=src=>readFileSync(new URL(src,import.meta.url))
const sha=src=>createHash('sha256').update(leer(src)).digest('hex')
const ancho=960,alto=540
const raster=Function('return ('+leer('siluetas.js')+'\n)')()(ancho,alto)
const fuentes=['siluetas.js','validarSiluetas.mjs','../../Porte/mesa.mjs',
  ...['figuras','porte','cederPaso','pisadas','motor','geo'].map(n=>'../../../PrototipoWeb/'+n+'.js')]
const versiones=()=>Object.fromEntries(fuentes.map(s=>[s,sha(s)]))
const inicial=versiones()
const mitad=(a,b)=>a+(b-a)*.5
// Repartir los rayos entre rasgos del rostro, manos, paño del saco, fondo
// y objetos que tapan la figura. Una retícula uniforme apenas vería los ojos.
function muestra({capas,clase},maximo){
  const lotes=Array.from({length:10},()=>[])
  for(let i=0;i<clase.length;i++){
    let k=capas[i]
    if(k){
      if(clase[i]>6)lotes[7].push(i)
      for(let j=0;k;k>>=1,j++)if(k&1)lotes[1+j].push(i)
    }else lotes[clase[i]?8:0].push(i)
  }
  const a=new Set()
  for(const grupo of lotes){
    const n=Math.min(grupo.length,maximo)
    for(let i=0;i<n;i++)a.add(grupo[Math.floor(grupo.length*(i+.5)/n)])
  }
  return a
}
function comparar(m,t){
  m.operar(t)
  const {clase,capas,recortadas,partes}=raster(m.stage,true)
  const pixeles=muestra({clase,capas},32)
  const rayo=new T.Raycaster(),ndc=new T.Vector2(),z=new T.Vector3()
  const superficies=new Map()
  function incorporar(raiz,k){
    if(raiz.visible)raiz.traverseVisible(o=>{
      if(o.isMesh&&o.material.visible)superficies.set(o,k)
    })
  }
  incorporar(m.saco,1);incorporar(m.actor,7)
  const grupo={fila0:8,ines:10,puesto:11,mula:12,corral:13}
  for(const [id,o] of Object.entries(m.stage.nodes))incorporar(o,grupo[id]??(id.startsWith('fila')?9:15))
  const objetos=[...superficies.keys()]
  const manos=m.actor.userData.palmas.map(o=>o.parent)
  const cabeza=m.actor.getObjectByName('Cabeza y tocado')
  function tipo({object:o,face}){
    if(o===m.saco)return 1
    if(o.name==='Saco 1'||o.name==='Saco 2')return 14
    if(o===cabeza||manos.includes(o)){
      const atributo=o.geometry.attributes.hilo
      const k=Math.trunc(atributo.getW(face.a))%32
      if(o===cabeza)return [4,14].includes(k)?5:[8,18].includes(k)?4:6
      if(k===5)return o===manos[0]?2:3
    }
    return superficies.get(o)
  }
  const clasificacion={},fallos=[]
  for(const i of pixeles){
    const x=i%ancho,y=(i-x)/ancho
    ndc.set((x+.5)/ancho*2-1,1-(y+.5)/alto*2)
    rayo.setFromCamera(ndc,m.cam)
    let frente=0,cobertura=0
    for(const a of rayo.intersectObjects(objetos,false)){
      const fondo=-z.copy(a.point).applyMatrix4(m.cam.matrixWorldInverse).z
      if(fondo<m.cam.near||fondo>m.cam.far)continue
      const k=tipo(a)
      if(!frente)frente=k
      if(k<7)cobertura|=2**(k-1)
    }
    clasificacion[frente]=(clasificacion[frente]||0)+1
    if(clase[i]!==frente||capas[i]!==cobertura)
      fallos.push({x,y,frente,cobertura,raster:[clase[i],capas[i]]})
  }
  return {t,rayos:pixeles.size,clasificacion,fallos,recortadas,partes}
}
const resultados={}
for(const carga of [true,false])for(const numero of [1,2]){
  const c=caso(numero,carga),m=montar(c),a=m.p.inspeccion.marcas
  const t=carga?a.toma:mitad(a.salida,a.llegada)
  try{
    resultados[c.tipo]={partida:huella(c.estado),...comparar(m,t)}
  } finally {m.terminar()}
}
assert.deepEqual(versiones(),inicial,'Han cambiado las fuentes durante la comprobación.')
const total=Object.values(resultados).reduce((n,r)=>n+r.rayos,0)
const fallos=Object.values(resultados).reduce((n,r)=>n+r.fallos.length,0)
console.log(JSON.stringify({ancho,alto,three:T.REVISION,total,fallos,fuentes:inicial,resultados},null,1))
assert.equal(fallos,0)
