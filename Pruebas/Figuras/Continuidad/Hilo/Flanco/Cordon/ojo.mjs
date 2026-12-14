/** Poses de comparación para estudiar la silueta de fondo en AP2. */
import {banco,T}from '../../../../Apoyo/Ramal/banco.mjs'
import {abrir,ejecutar}from '../guiones.mjs'
import {paso}from '../encerrar.mjs'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const url=p=>new URL(p,import.meta.url)
const fotos=JSON.parse(fs.readFileSync(url('P/Poses05.json'))).series.s2.tomas
const s=banco(),w=abrir('s2'),acciones=[]
const lista=[]
s.draw(w,paso,false,false)
for(let i=0;i<338;i++){
 ejecutar(w,'s2',i,acciones);s.pisadas.avanzar(w);w.camera(paso,false,false)
 if(i%2===0)continue
 s.draw(w,paso*2,false,true)
 const f=fotos.find(q=>q.tic===i+1)
 if(!f)continue
 const {cam:c}=s,a=c.position.toArray()
 const q=c.getWorldDirection(new T.Vector3()).toArray()
 const horizontal=v=>[v[0],-v[2],v[1]]
 const ojo=horizontal(a),eje=horizontal(q)
 assert(Math.max(...a.map((v,k)=>Math.abs(v-f.ojo[k])))<.000001)
 lista.push({tic:i+1,segundos:(i+1)/60,vista:s.view,
  ojoENU:ojo,rayoENU:eje,posicion25830:ojo.map((v,k)=>v+[437250,4572050,900][k]),
  three:{ojo:a,rayo:q,cuaternion:c.quaternion.toArray(),arriba:c.up.toArray(),fov:c.fov,aspect:c.aspect,cerca:c.near,lejos:c.far,
  matrizMundo:c.matrixWorld.elements,matrizProyeccion:c.projectionMatrix.elements}})
}
const r={origen:[437250,4572050,900],resolucion:[1280,720],camara:'Tercera persona. La partida 05 de plano 8 lleva S2. w.startWalk(main,-1,C.andar,21). Un paso y una cámara por tic de 1/60 s. Dibujo a 30 Hz con cameraReady=true.',tomas:lista}
fs.writeFileSync(url('Encuadres.json'),JSON.stringify(r,null,2)+'\n')
for(const t of lista)if([66,176].includes(t.tic))console.log(t.tic,t.ojoENU,t.rayoENU,t.three.fov,t.vista.yaw,t.vista.pitch)
