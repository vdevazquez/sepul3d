// Devuelve el estado compuesto en pantalla junto a los recuentos de la partida.
()=>{
 const {stage:s,w}=game
 const {cam:c,renderer:r}=s
 const px=p=>{
  const q=p.clone().project(c)
  return [(q.x+1)*innerWidth/2,(1-q.y)*innerHeight/2,q.z]
 }
 const raiz=[]
 for(let i=0;i<7;i++){
  const f=s.nodes['fila'+i]
  if(!f.visible)continue
  const h=f.getObjectByName('Cabeza y tocado')
  let llamadas=0,caras=0
  f.traverseVisible(o=>{
   if(!o.isMesh)return
   llamadas++;caras+=o.geometry.index.count/3
  })
  const frente=f.position.clone().set(0,0,-1).transformDirection(h.matrixWorld)
  raiz.push({id:i,p:f.position.toArray(),origen:w.pos['fila'+i],rumbo:-f.rotation.y,
   faz:Math.atan2(frente.x,-frente.z),pie:px(f.position),
   cabeza:px(f.position.clone().setFromMatrixPosition(h.matrixWorld)),llamadas,caras})
 }
 const panes=s.nodes.puesto.children.filter(o=>o.visible&&o.name.startsWith('Hogaza')).length
 const {p,m,t,yaw}=w.data
 const {triangles,calls}=r.info.render
 return {p,m,t,yaw,camara:{ojo:c.position.toArray(),eje:c.getWorldDirection(c.position.clone()).toArray(),fov:c.fov},
  cola:w.state.cola,pan:w.state.pan,panes,raiz,alcance:w.nearby(),triangles,calls}
}
