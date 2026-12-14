// Medir los triángulos y palmas del porte ya dibujado en el navegador.
// Los cinco rayos van al centro y cuatro laterales del volumen del saco.
(ampliar=false) => {
  const {cam,nodes,porte,pasoPorte}=game.stage
  const {actor,saco,objetivos,cerrar}=porte.inspeccion
  const v=(x=0,y=0,z=0)=>cam.position.clone().set(x,y,z)
  const dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z)
  const red=x=>Math.round(x*10000)/10000
  const mallas=(raiz,nombre)=>{
    const salida=[]
    raiz.updateWorldMatrix(true,true)
    raiz.traverseVisible(o=>{
      if(!o.isMesh||!o.geometry?.attributes?.position||o.material?.visible===false)return
      if(o.isSkinnedMesh||o.isInstancedMesh)throw Error('Falta transformar una malla de '+o.name)
      const g=o.geometry,atrib=g.attributes.position
      const puntos=[],min=v(Infinity,Infinity,Infinity),max=v(-Infinity,-Infinity,-Infinity)
      for(let i=0;i<atrib.count;i++){
        const p=v().fromBufferAttribute(atrib,i).applyMatrix4(o.matrixWorld)
        min.min(p);max.max(p);puntos.push(p)
      }
      salida.push({min,max,nombre,pieza:o.name,p:g.index?Array.from(g.index.array,i=>puntos[i]):puntos})
    })
    return salida
  }
  const d=v(),e=v(),f=v(),h=v(),s=v(),q=v()
  const evita=(a,b,m)=>(a.x<m.min.x&&b.x<m.min.x)||(a.y<m.min.y&&b.y<m.min.y)||(a.z<m.min.z&&b.z<m.min.z)||
    (a.x>m.max.x&&b.x>m.max.x)||(a.y>m.max.y&&b.y>m.max.y)||(a.z>m.max.z&&b.z>m.max.z)
  // Intersección segmento-triángulo de Möller y Trumbore, por ambas caras.
  function primera(a,b,lista){
    d.subVectors(b,a)
    let limite=1,objeto=''
    for(const m of lista){
      if(evita(a,b,m))continue
      const p=m.p
      for(let i=0;i<p.length;i+=3){
        const o=p[i]
        e.subVectors(p[i+1],o);f.subVectors(p[i+2],o);h.crossVectors(d,f)
        const det=e.dot(h)
        if(Math.abs(det)<1e-12)continue
        s.subVectors(a,o)
        const u=s.dot(h)/det
        if(u<0||u>1)continue
        q.crossVectors(s,e)
        const w=d.dot(q)/det
        if(w<0||u+w>1)continue
        const t=f.dot(q)/det
        if(t>1e-7&&t<limite-1e-7){limite=t;objeto=m.nombre}
      }
    }
    return {limite,objeto}
  }
  // Las tablillas y el armazón del carro comparten malla. Acotar grupos
  // de caras evita comparar un dedo con la madera del extremo opuesto.
  const lotes=m=>{
    if(m.lotes)return m.lotes
    const r=m.lotes=[]
    for(let i=0;i<m.p.length;i+=48){
      const p=m.p.slice(i,i+48)
      const min=p[0].clone(),max=p[0].clone()
      for(const punto of p){min.min(punto);max.max(punto)}
      r.push({p,min,max,nombre:m.nombre})
    }
    return r
  }
  const caras=(a,b)=>{
    for(const l of lotes(a)){
      if(evita(l.min,l.max,b))continue
      const p=l.p,lista=lotes(b).filter(z=>!evita(l.min,l.max,z))
      if(!lista.length)continue
      for(let i=0;i<p.length;i+=3){
        if(primera(p[i],p[i+1],lista).objeto||primera(p[i+1],p[i+2],lista).objeto||primera(p[i+2],p[i],lista).objeto)return true
      }
    }
    return false
  }
  const cruces=[]
  const elvira=mallas(actor,'Elvira'),grano=mallas(saco,'saco')
  const fila=[]
  let cerca=Infinity
  for(let i=0;i<game.w.state.cola;i++){
    const o=nodes['fila'+i]
    if(!o?.visible)continue
    cerca=Math.min(cerca,dist(o.position,actor.position))
    fila.push(...mallas(o,'fila'+i))
  }
  for(const a of elvira.concat(grano))for(const b of fila){
    if(evita(a.min,a.max,b))continue
    if(caras(a,b)||caras(b,a))cruces.push([a.nombre,a.pieza,b.nombre,b.pieza])
  }
  const resto=[]
  for(const k of ['ines','mula','puesto','corral'])if(nodes[k]?.visible)resto.push(...mallas(nodes[k],k))
  const ocupantes=elvira.concat(fila,resto)
  let otras={}
  if(ampliar===true){
    // Los apoyos contra albarda, suelo del carro o mesa también cuentan.
    // Se clasifican después por pieza, origen y fase de la maniobra.
    const entorno=[]
    for(const a of elvira.concat(grano))for(const b of resto){
      if(evita(a.min,a.max,b))continue
      if(caras(a,b)||caras(b,a))entorno.push([a.nombre,a.pieza,b.nombre,b.pieza])
    }
    const cabeza=actor.getObjectByName('Cabeza y tocado')
    const frente=elvira.filter(m=>m.pieza===cabeza.name),fondo=fila.concat(resto,grano)
    const cara=[]
    for(const [x,y] of [[0,0],[-.045,.025],[.045,.025],[0,.055],[0,-.04]]){
      const punto=cabeza.localToWorld(v(x,y,-.089))
      const piel=primera(cam.position,punto,frente),otro=primera(cam.position,punto,fondo)
      cara.push(otro.objeto&&otro.limite<piel.limite?otro.objeto:'libre')
    }
    otras={entorno,cara}
  }
  const rayos=[]
  for(const [x,y] of [[0,.24],[-.095,.24],[.095,.24],[0,.11],[0,.39]]){
    const centro=saco.localToWorld(v(x,y,0))
    const tejido=primera(cam.position,centro,grano)
    const impacto=primera(cam.position,centro,ocupantes)
    const tapa=(tejido.limite-impacto.limite)*cam.position.distanceTo(centro)>.003
    rayos.push(!tejido.objeto?'sin dato':tapa?impacto.objeto:'saco')
  }
  const palmas=actor.userData.palmas.map((palma,i)=>red(palma.getWorldPosition(v()).distanceTo(objetivos[i])))
  return {t:red(pasoPorte),cerrar:red(cerrar),palmas,rayos,cruces,distancia_a_fila:Number.isFinite(cerca)?red(cerca):null,...otras}
}
