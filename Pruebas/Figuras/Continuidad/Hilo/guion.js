/** Llegada libre, muestreo del encuadre y de los granos en vuelo y en el suelo. */
({modo,caso,hasta=720,divisor=2,lectura=false,fotos=[]})=>{
 // RASTER
 const d=g.w.data,dt=1/60
 const opt=g.opt
 opt.eye=modo.startsWith('primera')
 opt.gentle=modo.toLowerCase().includes('suave')
 opt.names=true
 const mano=e.userData.agarre,anilla=m.userData.agarre
 const cuerpo=m.getObjectByName('Lomo, cinchas, aparejo y esquila')
 const semillas=s.scene.getObjectByName('Trigo que cae del remiendo')
 const caja={geometry:semillas.geometry,matrixWorld:semillas.matrixWorld.clone()}
 const base=semillas.matrixWorld.clone()
 const punto=()=>c.position.clone(),anterior={mano:punto(),boca:punto(),camara:punto(),costura:punto()}
 const medidas={modo,caso,tics:hasta,acciones:[],muestras:[],columnas:[
  'tic','visible','hombro','atada','carga','grupos','vuelo','ojoMula','ojoCabeza','eleva','dCamara','dBoca','dMano','dCostura',
  'mula','testera','saco','elviraCabeza','elvira','caja','mulaTapada','testeraTapada','tramo','anclajeMano','anclajeBoca','hilo','piso','lote','distancia','manoBoca','sale','altura','pk']}
 let i=0,anteriorValido=false
 const avanzar=fin=>{
  for(;i<fin&&i<hasta;i++){
   if(caso==='ramal'&&(i===480||i===612)){
    const accion=i===480?'tomar':'soltar',t=g.w.act('mula',accion)
    medidas.acciones.push([i,accion,t.ok,t.texto])
   }
   const y=caso==='ramal'&&i>=510&&i<570?.7:((caso==='andar'||caso==='correr')&&i<132)?1:0
   g.tick(dt,{y,run:caso==='correr'})
   g.w.camera(dt,opt.eye,opt.gentle)
  }
 }
 const evaluar=(fin,leer=false)=>{
  const ini=i
  avanzar(fin)
  g.draw(i?(i-ini)*dt:dt,i>0)
  c.updateMatrixWorld(true);m.updateMatrixWorld(true);e.updateMatrixWorld(true)
  const dist=hypot(m.position.x-c.position.x,m.position.z-c.position.z)
  const cabezaMula=cabeza.getWorldPosition(v).distanceTo(c.position)
  const altura=c.position.y-m.position.y
  const costura=cuerpo.localToWorld(punto().set(.353,1.13,.255))
  const boca=anilla.getWorldPosition(punto()),palma=mano.getWorldPosition(punto())
  const salto=(nombre,p)=>{const a=anterior[nombre],f=anteriorValido?a.distanceTo(p):0;a.copy(p);return f}
  const camara=salto('camara',c.position),cambioBoca=salto('boca',boca),cambioMano=salto('mano',palma),cambioCostura=salto('costura',costura)
  anteriorValido=true
  const cuerda=s.cord[0].visible,anclaje=(o,h,p)=>punto().set(0,h*(.5-.0015/o.scale.y),0).applyMatrix4(o.matrixWorld).distanceTo(p)
  const ap=cuerda?anclaje(s.cord[0],-1,palma):0,ab=s.cord.at(-1).visible?anclaje(s.cord.at(-1),1,boca):0
  let ocupacion=cubierto(),toda=0,frente=0,hilo=null,piso=null,lote=null,origen=null
  if(e.visible&&ocupacion[0]>0){
   z.fill(0);tag.fill(0);actor(m,3)
   for(let j=0;j<tag.length;j++){
    if(tag[j])toda++
    if(tag[j]===4)frente++
   }
  }
  const tapada=(proy,n)=>n?redondear(max(0,min(100,100-proy/(n*unidad)*100))):0
  const tapados=[tapada(ocupacion[0],toda),tapada(ocupacion[1],frente)]
  if(lectura&&leer){
   z.fill(0);tag.fill(0)
   if(m.visible)actor(m,3)
   if(e.visible)actor(e,1)
   for(const [k,o]of Object.entries(s.nodes))if((k==='grano'||k.startsWith('rastro'))&&o.visible){
    o.updateMatrixWorld(true)
    actor(o,k==='grano'?7:8)
   }
   if(semillas.visible){
    semillas.updateMatrixWorld(true)
    for(let u=0;u<semillas.count;u++){
     semillas.getMatrixAt(u,base)
     caja.matrixWorld.multiplyMatrices(semillas.matrixWorld,base)
     pieza(caja,6)
    }
   }
   hilo=piso=lote=0
   for(let j=0;j<tag.length;j++){
    if(tag[j]===6)hilo+=divisor**2
    if(tag[j]===7||tag[j]===8)piso+=divisor**2
    if(tag[j]===7)lote+=divisor**2
   }
  }
  if(semillas.visible&&d.hilo.vuelo&&d.t===d.hilo.vuelo.t){
   semillas.getMatrixAt(0,base)
   origen=punto().setFromMatrixPosition(base).distanceTo(costura)
  }
  const fila=[i,+m.visible,+s.view.shoulder,+d.s.ramal,g.w.state.carga,d.trail.length,+semillas.visible,dist,cabezaMula,altura,
   camara,cambioBoca,cambioMano,cambioCostura,...ocupacion,...tapados,+cuerda,ap,ab,hilo,piso,lote,
   hypot(d.m[0]-d.p[0],d.m[1]-d.p[1]),palma.distanceTo(boca),origen,d.hilo.vuelo?d.t-d.hilo.vuelo.t:null,d.entry-d.hilo.resta]
  medidas.muestras.push(fila.map(x=>typeof x==='number'?+x.toFixed(8):x))
  return {i,d:{p:d.p,m:d.m,yaw:d.yaw,pitch:d.pitch,t:d.t,zoom:d.zoom},fila:medidas.muestras.at(-1)}
 }
 return {medidas,evaluar}
}
