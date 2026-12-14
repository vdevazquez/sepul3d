import {banco,T}from '../../../../Apoyo/Ramal/banco.mjs'
import {empezar,avanzar,lugares,planes,paso}from '../encerrar.mjs'
import {abrir,ejecutar,guiones}from '../guiones.mjs'
const v=()=>new T.Vector3(),deg=x=>Math.round(x*180/Math.PI)
for(const plan of (process.env.PLANES||Object.keys(guiones).join(',')).split(',')){
 const w=abrir(plan),d=w.data,st=banco(),acciones=[]
 let previa=null,menor=0,mayor=0,t1,t2
 const puntos=[]
 st.draw(w,paso,false,false)
 for(let i=0;i<guiones[plan].fin;i++){
  ejecutar(w,plan,i,acciones)
  st.pisadas.avanzar(w);w.camera(paso,false,false)
  if(i%2===0)continue
  st.draw(w,paso*2,false,true)
  const r=st.gestoRamal,o=st.nodes.elvira
  if(!d.s.ramal||!r){previa=null;continue}
  const a=r.mano.getWorldPosition(v()).sub(o.position)
  const b=r.anilla.getWorldPosition(v()).sub(o.position)
  let theta=Math.atan2(a.x*b.z-a.z*b.x,a.x*b.x+a.z*b.z)
  if(previa!==null)theta+=2*Math.PI*Math.round((previa-theta)/(2*Math.PI))
  if(theta<menor){menor=theta;t1=i+1}
  if(theta>mayor){mayor=theta;t2=i+1}
  previa=theta
  if((i+1)%40===0)puntos.push(deg(theta))
 }
 console.log(plan,deg(menor),t1,deg(mayor),t2,puntos.slice(0,19).join(','))
}
