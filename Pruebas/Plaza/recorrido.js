// Itinerario de un jugador de prueba. Emplea avance, giro y la vista de ojos.
// Nunca escribe las coordenadas del personaje, del animal ni de la cámara.
({vistas,simular,inspeccion})=>{
 const {w,opt}=game,d=w.data
 const dt=1/60,limite=(u,v)=>Math.max(-v,Math.min(v,u))
 const delta=(a,b)=>Math.atan2(Math.sin(a-b),Math.cos(a-b))
 const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
 const rumbo=(p,q)=>Math.atan2(q[0]-p[0],q[1]-p[1])
 const a=[10,20,25,30,35,40,44].map(m=>({p:game.main.at(m)}))
 // Desde el borde de la plaza caminar por el espacio libre. Este trazo
 // no se añade a la red viaria ni se sustituye ninguna posición de juego.
 a.push({p:[50,-23.9]},{p:[61,-23.45]},...['C101','C102','C100'].map(id=>vistas.find(q=>q.id===id)))
 let i=0,m=0,k=0,parado=0,vueltas=0,espera=0,meta,pasarAOjos=false
 const inicio={p:d.p.slice(),t:d.t,lab:d.lab,rumbo:d.yaw}
 const fotos=[]
 const mover=(u,vertical=0)=>{
    const anterior=d.p.slice()
    if(simular)simular(u,vertical)
    else{
      d.pitch+=limite(vertical,dt)
      game.tick(dt,u)
    }
    const vista=w.camera(dt,opt.eye,opt.gentle)
    m+=dist(d.p,anterior)
    i++
    if(inspeccion)inspeccion({i,m,vista,u,vertical,anterior,meta:k})
    if(i>5700)throw Error('Atasco en '+JSON.stringify([k,d.p,w.info,a[k]]))
    return vista
 }
 const siguiente=()=>{
    if(k>=a.length)return null
    meta=a[k]
    let r=dist(d.p,meta.p),g=delta(rumbo(d.p,meta.p),d.yaw)
    if(!meta.id&&r<.37){k++;return siguiente()}
    if(meta.id&&(parado||r<=w.speed*w.speed/(2*8.4)+.0075)){
      if(w.speed>.001){mover({});return}
      if(!parado&&r>.04)throw Error('Desvío '+r+' en '+meta.id)
      if(!parado)parado=i
      const u=meta.objetivo,h=Math.atan2(u[0]-meta.p[0],u[1]-meta.p[1])
      g=delta(h,d.yaw)
      const mirar=.225-Math.atan2(u[2]-meta.z,dist(meta.p,u))
      if(Math.abs(g)>.00001||Math.abs(mirar-d.pitch)>.00001){
        mover({turn:limite(g/dt,1.9),look:true},mirar-d.pitch)
        vueltas++;return
      }
      if(espera++<12){mover({});return}
      const q=meta.id
      if(!opt.eye){
        pasarAOjos=true
        return {id:q+'_Tercera',ojo:false,i,m,p:d.p.slice(),error:r}
      }
      const c=mover({})
      const foto={id:q,i,m,p:d.p.slice(),ojo:true,error:r,vista:c,quieta:i-parado}
      fotos.push(foto)
      k++;espera=0;parado=0
      return foto
    }
    const andar=Math.abs(g)<.28
    mover({y:andar?1:0,turn:limite(g/dt,1.89),look:true},.225-d.pitch)
 }
 return {avanzar(hasta=5701){
   if(pasarAOjos){opt.eye=true;pasarAOjos=false}
   else if(opt.eye&&k<a.length){opt.eye=false;mover({})}
   while(k<a.length&&i<hasta){
     const x=siguiente()
     if(x)return x
   }
   if(k===a.length)return {fin:true,i,m,vueltas,inicio,fotos}
   return {i,m,p:d.p.slice(),paso:true}
 }}
}
