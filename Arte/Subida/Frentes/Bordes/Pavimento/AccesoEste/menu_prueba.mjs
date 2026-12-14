// Testigos del cambio de capas en el pórtico. No se leen partidas personales.
import {readFileSync} from 'node:fs'
import {wall,invadido,dist,clear} from '../../../../../../PrototipoWeb/geo.js'
import {estorbaLevante,enLevante} from '../../../../../../PrototipoWeb/recuperarLevante.js'
import {PLANO,adaptarPlano} from '../../../../../../PrototipoWeb/continuidad.js'
const dato=n=>JSON.parse(readFileSync(new URL('../../../../../../Pruebas/Mision/Partidas/'+n+'.json',import.meta.url)))
const original=dato('01_Antes_de_la_queja'),carga=dato('05_Camino_del_Trigo')
const ficha=(p,m,ma,j=false)=>({...structuredClone(j?carga:original),p,m,ma,lab:false,plano:PLANO})
const libre=(p,r)=>!wall(p,r,true)&&!invadido(p,r)
const validos={}
const add=(k,d)=>{
 if(k in validos)return
 const antiguo={...structuredClone(d),plano:7,lab:true}
 const destino=structuredClone(antiguo)
 const cambio=adaptarPlano(destino)
 if(cambio!==estorbaLevante(d))throw Error(k)
 validos[k]={d,antiguo,p:destino.p,m:destino.m,ma:destino.ma,cambio}
}
const v=[-69.1,42.1]
add('libre',ficha([-67,41.2],v,.3))
add('piedra',ficha([-74.35,42.51],v,.3))
for(let x=-76.2;x<=-74.65&&!validos.bolsa;x+=.025)for(let y=40.6;y<=45.8&&!validos.bolsa;y+=.025){
 const p=[+x.toFixed(4),+y.toFixed(4)]
 if(libre(p,.276)&&enLevante(p,.2745))add('bolsa',ficha(p,v,.3))
}
for(let x=-72.1;x>=-73.35&&!validos.hocico;x-=.025){
 const m=[+x.toFixed(4),42.5],d=ficha(v,m,-Math.PI/2)
 if(libre(m,.62)&&!enLevante(m,.57)&&estorbaLevante(d))add('hocico',d)
}
let semilla=324401
const rnd=()=>((semilla=(Math.imul(1664525,semilla)+1013904223)>>>0)/4294967296)
for(let t=0;t<35000&&!validos.cuerda;t++){
 const m=[-73.70+rnd()*1.65,40.10+rnd()*5.20]
 if(!libre(m,.58)||enLevante(m,.57))continue
 const yaw=rnd()*2*Math.PI,L=2.5+rnd()*.63
 const p=[m[0]+L*Math.sin(yaw),m[1]+L*Math.cos(yaw)]
 if(!libre(p,.28)||enLevante(p,.275)||!clear(p,m,.06,false))continue
 const ma=yaw+rnd()*1.65-.825
 if(!estorbaLevante(ficha(p,m,ma))&&estorbaLevante(ficha(p,m,ma,true)))add('cuerda',ficha(p,m,ma,true))
}
add('cargada',ficha([-74.4566777584,42.7109978149],[-73.6463148169,44.7563124369],5.54463929404,true))
add('mixta',ficha([-36.31547,26.85157],[-75.2,45.12],0))
for(const [id,row] of Object.entries(validos)){
 if(row.cambio!==(id!=='libre'))throw Error(id)
 if(wall(row.d.p,.2745,false)||wall(row.d.m,.5695,false))throw Error('Posición antigua ocupada '+id)
}
console.log(JSON.stringify(validos))
