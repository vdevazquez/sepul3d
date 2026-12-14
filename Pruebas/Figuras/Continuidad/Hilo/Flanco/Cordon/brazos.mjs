import {banco,T,wall,sueloVisual}from '../../../../Apoyo/Ramal/banco.mjs'
import {empezar,avanzar,lugares,planes,paso}from '../encerrar.mjs'
import {abrir,ejecutar,guiones}from '../guiones.mjs'
const v=()=>new T.Vector3()
const redondear=q=>q.toArray().map(x=>x.toFixed(3))
const k=+(process.env.LUGAR??13),plan=process.env.PLAN??'flanco'
const w=k<0?abrir(plan):empezar(k),d=w.data,st=banco(),acciones=[]
for(let i=0;i<(k<0?guiones:planes)[plan].fin;i++){
 if(k<0)ejecutar(w,plan,i,acciones);else avanzar(w,k,plan,i,acciones)
 st.pisadas.avanzar(w);w.camera(paso,false,false)
 if(i%2===0)continue
 st.draw(w,paso*2,false,true)
 const c=wall(d.p,.92,d.lab)
 const r=st.gestoRamal,o=st.nodes.elvira
 if(k>=0&&!c||!d.s.ramal||!r)continue
 if(process.env.TICS&&!process.env.TICS.split(',').includes(String(i+1)))continue
 if(!process.env.TICS&&(i+1)%12)continue
 const root=o.getWorldPosition(v())
 const plano=v()
 if(c)plano.set(c.c[0],root.y,-c.c[1])
 const n=v().subVectors(root,plano).normalize()
 const ancla=r.mano.getWorldPosition(v())
 const d1=v().subVectors(ancla,plano).dot(n)
 const local=p=>o.worldToLocal(p)
 const a=r.brazo,b=r.bajo
 const q=local(plano.clone())
 const u=local(ancla),z=local(b.getWorldPosition(v()))
 const info=['tic '+(i+1),'pared '+redondear(q),'palma '+redondear(u),'codo '+redondear(z),'margen '+d1.toFixed(3)]
 if(process.env.TICS&&r.forma){
  info.push('puntos '+r.forma.map(pt=>redondear(local(pt.clone())).join(',')).join(' / '))
 }
 console.log(info.join(' · '))
}
