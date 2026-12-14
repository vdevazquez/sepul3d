({v,p,z})=>{
 // Leer la malla en coordenadas mundiales del visor, con carga de modelos ya completada.
 const marca=(x,y)=>(Math.round(x*1e4)+':'+Math.round(y*1e4))
 const cp=new Set(p.map(([x,y])=>marca(x,y))),nudos=new Map(v.map(([x,y,h],i)=>[marca(x,y),[h,i]]))
 const vistos=new Set(),fallos=[],apoyos=new Set(),cotas=new Set()
 game.stage.scene.traverseVisible(o=>{
  if(!o.isMesh||o.material?.visible===false)return
  const tipo=o.userData?.fija
  if(!['suelo','pared'].includes(tipo))return
  const pos=o.geometry.attributes.position
  const hit=o.position.clone()
  for(let i=0;i<pos.count;i++){
   hit.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld)
   const x=hit.x,y=-hit.z,h=hit.y
   if(x< -5||x>4.5||y<60.7||y>74)continue
   const clave=marca(x,y)
   if(tipo==='pared'&&cp.has(clave)){
    cotas.add(hit.y)
    if(Math.abs(h-z)<1e-5)apoyos.add(clave)
   }
   if(tipo==='suelo'&&nudos.has(clave)){
    const [altura,k]=nudos.get(clave)
    if(Math.abs(h-altura)<1e-5)vistos.add(k)
    else fallos.push({x,y,h,altura})
   }
  }
 })
 return{apoyos:[...apoyos],cotas:[...cotas].sort((a,b)=>a-b),nudos:[...vistos].sort((a,b)=>a-b),fallos:fallos.slice(0,8),nfallos:fallos.length}
}
