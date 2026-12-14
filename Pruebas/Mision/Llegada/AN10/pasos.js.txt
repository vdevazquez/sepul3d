// Adaptador para el HTML local en modo de prueba. No escribe en game.w.data.
()=>{
 const dt=1/60
 const dist=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1])
 const red=x=>+x.toFixed(4)
 function local(puntos){
  const pasos=[0]
  for(let i=1;i<puntos.length;i++)pasos.push(pasos.at(-1)+dist(puntos[i-1],puntos[i]))
  const length=pasos.at(-1)
  const interp=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t)
  function at(m){
   if(m<=0)return puntos[0].slice()
   if(m>=length)return puntos.at(-1).slice()
   const i=pasos.findIndex(s=>s>=m)
   return interp(puntos[i-1],puntos[i],(m-pasos[i-1])/(pasos[i]-pasos[i-1]))
  }
  function near(p){
   let m=0,d=Infinity,q
   for(let i=1;i<puntos.length;i++){
    const a=puntos[i-1],b=puntos[i]
    const t=Math.max(0,Math.min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/dist(a,b)**2))
    const r=interp(a,b,t),k=dist(p,r)
    if(k<d){m=pasos[i-1]+dist(a,r);q=r;d=k}
   }
   return {m,d,q}
  }
  return {length,at,near}
 }
 window.tramo=({via,fin,puntos,espera,persona})=>{
  if(game.menu||game.stage.porte||game.w.data.s.escena!=='calle')throw Error('Diálogo pendiente')
  const {w,main}=game
  const inicio=w.data.p.slice(),m=w.data.m.slice()
  const linea=puntos?local([inicio,...puntos.map(p=>Array.isArray(p)?p:main.at(p))]):game[via]
  if(linea){if(puntos)fin=linea.length;w.startWalk(linea,Math.sign(fin-linea.near(inicio).m),1.65,fin)}
  let pasos=0,metros=0,mula=0,carga=0,maximo=0
  const sigue=()=>linea?w.follow:pasos<espera&&(!persona||!w.nearby().includes(persona))
  while(sigue()&&pasos<36000){
   const {p,m}=w.data
   game.tick(dt,{})
   w.camera(dt,false,false)
   const d=dist(p,w.data.p)
   metros+=d
   mula+=dist(m,w.data.m)
   if(w.state.carga)carga+=d
   maximo=Math.max(maximo,d)
   pasos++
  }
  game.hud(true)
  return {via:via||(linea?'aproximación':'espera'),persona,inicio,m,inicioT:red(w.data.t-pasos*dt),finT:red(w.data.t),
   p:w.data.p,animal:w.data.m,objetivo:linea?.at(fin),pasos,distancia:red(metros),mula:red(mula),carga:red(carga),
   salto:red(maximo),error:linea?red(dist(w.data.p,linea.at(fin))):0,aviso:w.info,cerca:w.nearby(),hilo:w.data.trail.length}
 }
 window.panel=()=>({
  titulo:document.querySelector('#sheet[hidden]')?'':document.querySelector('#sheet h1')?.textContent,
  opciones:[...document.querySelectorAll('#sheet:not([hidden]) button[data-n]')].map(e=>e.querySelector('span').textContent),
  detalle:document.querySelector('#sheet:not([hidden])')?.innerText||'',
  mensaje:document.querySelector('#message:not([hidden])')?.innerText||'',
  aviso:document.querySelector('#prompt:not([hidden])')?.innerText||''
 })
 window.leer=({duracion})=>{
   if(!game.menu)throw Error('No hay un panel abierto')
   const data=JSON.stringify(game.w.data)
   for(let i=0;i<duracion;i++)game.tick(dt,{})
   if(JSON.stringify(game.w.data)!==data)throw Error('El tiempo avanzó dentro del menú')
 }
}
