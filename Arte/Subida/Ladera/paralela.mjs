// Repetición del apoyo de Planeamiento/marcha_perfil que queda bajo la nueva huella.
// El banco original invoca spawn() en plano actual, una carga real viene del plano anterior.
import {G,F,M,antes,leer,dir,guardar,sumas} from './banco.mjs'
import {strict as assert} from 'node:assert'
const {radioElvira:rp,simulacionHz:hz}=M.C
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=leer(dir('../medicion_desembarco.json'))
const pos=(s,m)=>o.map((q,i)=>q+(s-L)*u[i]+m*v[i])
const pk=p=>L+p.reduce((t,y,i)=>t+(y-o[i])*u[i],0)
const lado=p=>p.reduce((t,y,i)=>t+(y-o[i])*v[i],0)
const casos=[]
let origen=null,corregido=null
for(const ojo of [false,true])for(const suave of [false,true])for(const carrera of [false,true]){
 const st=M.spawn()
 st.plano=9;st.lab=true;st.entry=-1;st.p=pos(77.25,-1);st.yaw=st.a=M.bearing(st.p,pos(88.1,-1))
 assert(!antes.wall(st.p,rp,true)&&G.wall(st.p,rp,true)&&F.afectaMuretes(st))
 const w=new M.World(structuredClone(st))
 assert(w.ajustePlano&&w.configure(false,true));w.updateNPCs()
 assert.deepEqual(w.data.s,st.s)
 origen??=st.p
 corregido??=w.data.p
 assert.deepEqual(corregido,w.data.p)
 const prueba=new M.World(structuredClone(w.data));assert(!prueba.ajustePlano)
 assert.deepEqual(prueba.data,w.data)
 const a={ojo,suave,carrera,pasos:0,contactos:0,camaraBaja:0}
 for(let i=0;i<8000;i++){
   w.step(1/hz,{y:1,run:carrera})
   const p=w.data.p,c=w.camera(1/hz,ojo,suave)
   a.pasos++
   if(G.wall(p,rp-.0005,true)||G.wall(c.position,.12,true,c.z))a.contactos++
   if(c.z<G.height(c.position)+.12)a.camaraBaja++
   if(pk(p)>=88.1)break
 }
 a.final=w.data.p;a.s=pk(a.final);a.e=lado(a.final)
 casos.push(a)
}
const paso={s:pk(corregido),e:lado(corregido),distancia:G.dist(origen,corregido)}
console.log({origen,corregido,paso,casos})
const control=leer(dir('Marcha.json'))
for(const key of ['primera','tercera']){
 const ant=control.pruebas[key].ensayo.grupos
 assert.equal(ant.paralela.sin_acabar,4);assert.equal(ant.paralela.contactos,84)
}
assert(casos.every(a=>a.s>=88.1&&!a.contactos&&!a.camaraBaja))
guardar('Paralela.json',{hz,origen,corregido,paso,casos,sumas})
