// Oráculo de guardados anteriores. Genera solo coordenadas, sin reescribir
// las nueve partidas de Los dos sacos ni los ficheros de usuario.
import {clear,closest,dist,wall,enCierre,invadido,onStairs,parts,hill} from '../../PrototipoWeb/geo.js'
import {adaptarPlano,PLANO} from '../../PrototipoWeb/continuidad.js'
import C from '../../PrototipoWeb/control.json' with {type:'json'}
import cerca from '../../PrototipoWeb/contornos.json' with {type:'json'}
import {readFileSync,writeFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'

const destino=new URL('./rescates.txt',import.meta.url)
const origen=new URL('../Web/recinto.json',import.meta.url)
const control=JSON.parse(readFileSync(origen,'utf8'))
assert.equal(PLANO,10)
// El control histórico conserva la versión en que se introdujo el recinto.
assert(control.plano>=5&&control.plano<=PLANO)
const antiguo=[...parts[506][1],...parts[507][1],...cerca
  .filter(e=>e.id!=='Cierre'&&e.puntos.some(([x,y])=>x>-45&&x< -12&&y>14&&y<35))
  .map(e=>e.puntos)]
function legal(p,r){
  if(wall(p,r,false))return false
  for(const lados of antiguo){
    let dentro=false
    for(let i=0,j=lados.length-1;i<lados.length;j=i++){
      const a=lados[j], b=lados[i]
      if(dist(p,closest(p,a,b))<r)return false
      if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<a[0]+(p[1]-a[1])*(b[0]-a[0])/(b[1]-a[1]))dentro=!dentro
    }
    if(dentro)return false
  }
  return true
}
const registros=[]
const capital={p:0,m:0,ramal:0,pendiente:0}
const caso=(clave,p,m)=>{
  const d={lab:true,plano:4,s:{ramal:clave==='ramal'},p:p.slice(),m:m.slice(),trail:[]}
  const cambio=adaptarPlano(d)
  assert.equal(cambio,clave!=='pendiente')
  assert.equal(d.plano,PLANO)
  assert.equal(adaptarPlano(d),false)
  let linea=[clave,...p,...m,...d.p,...d.m]
  registros.push(linea.map(x=>typeof x==='number'?Number(x.toFixed(9)):x).join(' '))
  ++capital[clave]
}
const libre=[30,-34], animal=[31,-36.8]
for(const id of ['p','m']){
  const r=id==='p'?C.radioElvira:C.radioMula
  for(let x=-38.375;x< -15;x+=.25)for(let y=20.125;y<28.5;y+=.25){
    const p=[x,y]
    if(!legal(p,r)||!enCierre(p,r-.0005)||(id==='m'&&onStairs(p)))continue
    if(id==='m')caso('m',libre,p)
    else{
      if(!(capital.p%3)&&!onStairs(p))for(const [dx,dy] of [[1.7,0],[-1.45,.65],[.2,1.9],[1.35,-1.05]]){
        const m=[x+dx,y+dy]
        if(legal(m,C.radioMula)&&!onStairs(m)&&clear(m,p,.08,false))caso('ramal',p,m)
      }
      caso('p',p,animal)
    }
  }
}
for(let s=0;s<hill.length;s+=.2){
  const q=hill.at(s)
  if(!wall(q,C.radioElvira,true)&&!invadido(q,C.radioElvira))caso('pendiente',q,animal)
}
for(const [k,n] of Object.entries(capital))assert.equal(n,control.serie[k].correctos,k)
const serie=registros.join('\n')+'\n'
if(process.argv.includes('--comprobar'))assert(readFileSync(destino,'utf8')===serie,'Actualizar los controles de rescate y revisar las discrepancias')
else writeFileSync(destino,serie,'utf8')
console.log('   Plano de partida '+PLANO+' · '+registros.length+' ejemplos y segundas lecturas en Three.js para contraste con C++.')
