import {World,main,L,estado,banco,C,T} from '../../Apoyo/Ramal/banco.mjs'
const d0=structuredClone(estado)
d0.lab=true
const w=new World(d0),d=w.data,st=banco(),m=st.nodes.mula
if(!w.configure(false,true))throw Error('inicio')
w.updateNPCs()
if(process.env.CASO!=='reposo')w.startWalk(main,-1,C.andar,21)
const f=x=>Number(x.toFixed(5)),texto=(o)=>JSON.stringify(o,(k,x)=>typeof x==='number'?f(x):x)
const prev=[]
for(let i=0;i<560;i++){
 const accion=process.env.CASO==='reposo'?(i===90?'soltar':''):(i===195?'soltar':i===225?'tomar':'')
 if(accion)w.act('mula',accion)
 w.step(1/60);st.pisadas.avanzar(w)
 m.updateMatrixWorld(true)
 for(const [k,p] of m.userData.apoyos.entries()){
  const ant=prev[k],ref=p.getWorldPosition(new T.Vector3()),u=p.userData
  const mov=ant?ant.ref.distanceTo(ref):0
  const v=u.vuelo
  if(ant&&((process.env.TODO&&i>=+process.env.TODO&&i<=+process.env.TODO+20&&k===+(process.env.PATA||0))||!v&&!ant.v&&mov>.0000001))
    console.log(texto({i,k,mov,ms:w.ms,rumbo:d.ma,t:d.t,p:d.m,pk:L.near(d.m).m,fase:m.userData.ciclo,local:p.position.toArray(),ref:ref.toArray(),v,ant:ant.v,anclado:u.plantado||undefined,parada:u.parada||undefined,enlace:u.enlace||undefined,recoger:u.recoger||undefined,reposo:u.reposo||undefined}))
  prev[k]={v,ref}
 }
}
