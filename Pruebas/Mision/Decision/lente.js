// Cota conservadora para el plano de recorte cercano de la cámara. Se miden
// las posiciones de los vértices que acaba de usar el dibujo de Elvira.
(cam,actor)=>{
 if(!actor.visible)return null
 let radio=0
 const punto=cam.position.clone()
 for(const x of [-1,1])for(const y of [-1,1])
   radio=Math.max(radio,punto.set(x,y,-1).applyMatrix4(cam.projectionMatrixInverse).length())
 const m=cam.matrixWorldInverse.clone()
 let profundidad=Infinity,minimo=Infinity,pieza='',caras=0
 // Distancia del origen a la caja de un triángulo en coordenadas de cámara.
 // La superficie siempre está dentro de la caja. Un margen positivo entre
 // esa caja y la esfera del plano cercano excluye cualquier intersección.
 const cerca=(a,b,c)=>Math.max(0,Math.min(a,b,c),-Math.max(a,b,c))
 actor.traverseVisible(o=>{
   if(!o.isMesh||o.material?.visible===false)return
   if(o.isSkinnedMesh||o.isInstancedMesh||o.morphTargetInfluences?.some(x=>x!==0))
     throw Error('Se requiere calcular la deformación de '+o.name)
   const g=o.geometry,vert=g.attributes.position
   const vertices=new Float64Array(3*vert.count)
   m.multiplyMatrices(cam.matrixWorldInverse,o.matrixWorld)
   for(let i=0;i<vert.count;i++){
     punto.fromBufferAttribute(vert,i).applyMatrix4(m)
     profundidad=Math.min(profundidad,-punto.z)
     punto.toArray(vertices,3*i)
   }
   const paso=i=>3*(g.index?g.index.getX(i):i)
   const n=g.index?.count??vert.count
   if(n%3)throw Error('Malla sin triangular')
   caras+=n/3
   for(let i=0;i<n;i+=3){
     const a=paso(i),b=paso(i+1),c=paso(i+2)
     const x=cerca(vertices[a],vertices[b],vertices[c])
     const y=cerca(vertices[a+1],vertices[b+1],vertices[c+1])
     const z=cerca(vertices[a+2],vertices[b+2],vertices[c+2])
     const r=x*x+y*y+z*z
     if(r<minimo){minimo=r;pieza=o.name}
   }
 })
 if(!caras||!Number.isFinite(radio+profundidad+minimo))throw Error('Falta geometría de Elvira')
 const milimetros=x=>Math.floor(x*1000)
 return {caras,pieza,radio_mm:Math.ceil(radio*1000),
   margen_esfera_mm:milimetros(Math.sqrt(minimo)-radio),
   margen_frontal_mm:milimetros(profundidad-cam.near)}
}
