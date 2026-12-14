// Recibir desde el ensayo de ruta normal. Tres pasadas sobre el mismo
// cuadro, sin avanzar el reloj ni recolocar la cámara ni los personajes.
// A utiliza el orden de transparentes por distancia al centro de cada malla.
// B sitúa el adoquín antes de dibujar la oclusión breve bajo los pies.
()=>{
 const {stage,w}=game
 const {scene,cam,shadows,nodes,renderer}=stage
 const normal=stage.renderizar
 const capas=[]
 scene.traverse(m=>{
   if(['Firme_BA01','Firme_BA02','Firme_LF02'].includes(m.name))capas.push(m)
 })
 if(capas.length!==3||!capas.every(o=>o.material.transparent&&!o.material.depthWrite))
    throw Error('Se requieren los tres firmes de transición')
 const originales=capas.map(m=>m.renderOrder),foto=()=>renderer.domElement.toDataURL('image/png').split(',')[1]
 const r=renderer.domElement
 function pixel(x){
    const v=x.clone().project(cam)
    return [(v.x+1)*r.width*.5,(1-v.y)*r.height*.5,v.z]
 }
 const red=a=>a.map(c=>+c.toFixed(5))
 window.leerSombras=(pasos)=>{
  const fila={pasos,originales,actores:{},ancho:r.width,alto:r.height,orden:{},png:{}}
  stage.renderizar=(...args)=>{
    const quien=Object.entries(shadows).filter(([k,s])=>s.visible&&nodes[k].userData.apoyos)
    const grupos=[...capas,...quien.map(([k,o])=>o)]
    const visibles=grupos.map(o=>o.visible)
    const funciones=grupos.map(o=>o.onBeforeRender)
    let modo='A'
    try{
      grupos.forEach((o,j)=>{
        o.onBeforeRender=function(...a){
          fila.orden[modo].push(j<3?o.name:quien[j-3][0])
          funciones[j].apply(this,a)
        }
      })
      for(modo of ['A','B','sinContacto']){
        fila.orden[modo]=[]
        capas.forEach(o=>o.renderOrder=modo==='A'?0:-2)
        for(const [k,s] of quien)s.visible=modo!=='sinContacto'
        normal(...args)
        fila.png[modo]=foto()
      }
      for(const [k,sh] of quien){
         const o=nodes[k],p=red(pixel(o.position))
         if(p[0]<0||p[0]>=r.width||p[1]<0||p[1]>=r.height||p[2]<0||p[2]>1)continue
         const pies=o.userData.apoyos.map(u=>{
           const v=u.getWorldPosition(o.position.clone())
           return {proyeccion:red(pixel(v)),despeje:u.userData.despeje??null}
         })
         fila.actores[k]={centro:p,pies,contacto:sh.material.uniforms.pies.value.map(p=>red(p.toArray()))}
      }
    }finally{
      grupos.forEach((o,j)=>{o.onBeforeRender=funciones[j];o.visible=visibles[j]})
      capas.forEach((o,j)=>o.renderOrder=originales[j])
    }
  }
  try{
    const v=window.advance(pasos)
    if(v.i!==pasos)throw Error('Ruta terminada antes de '+pasos)
    fila.p=w.data.p.slice();fila.m=w.data.m.slice()
    fila.rumbo=w.data.yaw;fila.reloj=w.data.t
    fila.s=game.main.near(w.data.p).m
    if(!fila.actores.elvira)throw Error('Elvira fuera del encuadre')
  }finally{stage.renderizar=normal}
  return fila
 }
 return {capas:capas.map((m,i)=>[m.name,originales[i]]),tamano:[r.width,r.height]}
}
