/** Inicio de marcha, espera y pivote. Controles de apoyo y separación. */
import {volumen} from './volumen.mjs'
import {casos} from './casos.mjs'
import {mula,sueloVisual,T,pisar,apoyos} from '../../Apoyo/Ramal/banco.mjs'
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const archivo=s=>new URL(s,import.meta.url),firma=s=>createHash('sha256').update(fs.readFileSync(s)).digest('hex')
const nombres=(process.env.CASOS||'marcha,doble,reposo,trigo,fueros,azogue,ida,positivo,negativo,cambios').split(',')
const datos={figuras:firma(process.env.FIGURAS||archivo('../AN2/figuras.js.txt')),
 motor:firma(process.env.MOTOR||archivo('../AN2/motor.js.txt')),partida:firma(process.env.PARTIDA||archivo('../Carga/05.json')),
 hz:60,unidades:'Distancias en metros, rotación en grados. Índices de 0 a 3 en orden anterior y posterior de ambos lados.',casos:{}}
const lista=casos(nombres)
const v=()=>new T.Vector3(),u=v(),y=v(),q=new T.Quaternion()
const rad=180/Math.PI
function medir(nombre,secuencia){
 const o=mula(),patas=o.userData.apoyos,prev=[]
 const medir=volumen(o)
 const a=apoyos(),suma=(key,n=1)=>a[key]=(a[key]||0)+n
 const testigos=createHash('sha256')
 const marcas=[],muestras=[]
 for(const [i,[t,e,n,ma,ms,carga,ramal,S1,S2]]of secuencia.entries()){
  const base=sueloVisual([e,n]),c=Math.cos(ma),s=Math.sin(ma)
  o.position.set(e,base,-n);o.rotation.y=-ma
  o.userData.animate(t,ms,carga,ramal,(x,z)=>sueloVisual([e+c*x-s*z,n-s*x-c*z])-base,{S1,S2})
  o.updateMatrixWorld(true)
  const marcar=()=>({i,ms,t})
  pisar(o,a,marcar)
  const pico=(k,x,inverso=false,j)=>{if(a[k]===undefined||(inverso?x<a[k]:x>a[k])){a[k]=x;a.picos[k]={i,ms,j}}}
  if(!process.env.RAPIDO)medir(a,i,pico)
  const apoyo=patas.filter(p=>p.userData.vuelo<=1e-6).length
  pico('plantados',apoyo,true)
  if(ms<=.09){pico('plantadosGiro',apoyo,true);suma('parada');if(apoyo<2)suma('escasosGiro')}
  if(!apoyo)suma('sinApoyo')
  let ang=0
  for(const [k,p] of patas.entries()){
   const ant=prev[k],index=o.children.indexOf(p),alto=o.children[index-2],bajo=o.children[index-1],m=p.userData
   const posicion=p.getWorldPosition(v()),b=bajo.getWorldPosition(v())
   const angulo=(alto.rotation.x-bajo.rotation.x)*rad
   const enTierra=m.vuelo<=1e-6
   if(ant){
    const paso=ant.p.distanceTo(posicion)
    const giro=ant.a.angleTo(alto.quaternion)*rad
    ang=Math.max(ang,giro)
    pico('rotacionAlta',giro,false,k)
    pico('rodilla',ant.b.distanceTo(b),false,k)
    if(ms<=.09)pico('pasoGiro',paso,false,k)
    if(enTierra&&ant.fija){
     if(k%2===0)pico('derivaMano',paso,false,k)
     if(ms<=.09)pico('derivaGiro',paso,false,k)
    }
    if(enTierra&&ant.vuelo>=.012)marcas.push([i,k])
    if(process.env.DETALLE&&i>=Number(process.env.DESDE||0)&&i<=Number(process.env.HASTA||9999)&&k===Number(process.env.PATA||0)){
     console.log(i,k,[ms,paso,m.vuelo,m.anguloRaiz,p.position.x,p.position.z,angulo,giro].map(x=>x.toFixed(4)).join(' '),enTierra?'Apoyo':'Vuelo')
    }
   }
   if(k%2===0){
    const par=patas[k+1].position
    const sep=Math.hypot(par.x-p.position.x,par.z-p.position.z)
    pico('mismoLado',sep,true,k)
    pico('longitud',par.z-p.position.z,true,k)
   }
   if(k<2){
    const par=patas[k+2].position
    const minDist=Math.hypot(par.x-p.position.x,par.z-p.position.z)
    pico('separacion',minDist,true,k)
    if(ms<=.09)pico('separacionGiro',minDist,true,k)
   }
   const altoPie=u.copy(posicion);altoPie.y+=.104
   const extremo=y.set(0,-.434,0).applyMatrix4(bajo.matrixWorld)
   pico('ancla',extremo.distanceTo(altoPie),false,k)
   prev[k]={p:posicion,b,a:alto.quaternion.clone(),fija:enTierra,vuelo:enTierra?0:Math.max(ant?.vuelo||0,m.vuelo)}
  }
  if(process.env.TRAZA)muestras.push([ms,ma,...patas.map((p,k)=>[p.position.x,p.position.z,p.userData.vuelo,prev[k].p.x,prev[k].p.z,prev[k].b.x,prev[k].b.z])])
  testigos.update(JSON.stringify([o.userData.agarre.matrixWorld.elements,o.getObjectByName('Saco 1').matrixWorld.elements,o.getObjectByName('Saco 2').matrixWorld.elements]))
 }
 a.testigos=testigos.digest('hex');a.pisadas=marcas.length;a.tiempos=marcas
 if(process.env.TRAZA)fs.writeFileSync(process.env.TRAZA+nombre+'.json',JSON.stringify(muestras))
 delete a.prev
 if(!a.pares)throw Error('sin apoyo')
 assert(a.ancla<1e-6)
 console.log(nombre,[a.deriva,a.traslacion,a.pasoGiro,a.separacion,a.rotacionAlta,a.rodilla,a.plantadosGiro,a.sinApoyo,a.deslizamientos,a.pisadas].map(x=>x?.toFixed(4)).join(' '),a.picos.deriva.i,a.picos.traslacion.i,a.picos.rotacionAlta.i)
 return a
}
for(const n of nombres)datos.casos[n]=medir(n,lista[n])
if(process.env.SERIE)fs.writeFileSync(archivo(process.env.SERIE+'.json'),JSON.stringify(datos,null,2)+'\n')
