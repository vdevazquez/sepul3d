// Cruce de la silueta proyectada con los rectángulos de interfaz en píxeles CSS.
(proyectar,persona)=>{
  const {partes,recortadas,clase,capas}=proyectar(game.stage,true,persona)
  const rectangulos={}
  for(const [k,id] of Object.entries({panel:'sheet',aviso:'message',opcion:'prompt',inicio:'intro'})){
    const o=document.getElementById(id)
    if(!o||o.hidden||!o.getClientRects().length||getComputedStyle(o).opacity==='0')continue
    const {left,right,top,bottom}=o.getBoundingClientRect()
    rectangulos[k]=[left,right,top,bottom]
  }
  const vidrios=Object.entries(rectangulos)
  const lectura={}
  for(const k of ['ojos','cara','cabeza']){
    const {aislada,visible,ocultacion}=partes[k]
    lectura[k]={aislada,visible,ocultacion,interfaz:{},despejada:0}
  }
  let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity
  const contar=(k,nombre)=>{
    const l=lectura[k]
    if(nombre)l.interfaz[nombre]=(l.interfaz[nombre]??0)+1
    else l.despejada++
  }
  for(let i=0;i<clase.length;i++){
    if(!(capas[i]&56))continue
    const x=i%innerWidth+.5,y=Math.floor(i/innerWidth)+.5
    x0=Math.min(x0,x);y0=Math.min(y0,y)
    x1=Math.max(x1,x);y1=Math.max(y1,y)
    const tipo=clase[i]
    if(tipo<4||tipo>6)continue
    const obstaculo=vidrios.find(([,r])=>x>=r[0]&&x<r[1]&&y>=r[2]&&y<r[3])?.[0]
    contar('cabeza',obstaculo)
    if(tipo!==6)contar('cara',obstaculo)
    if(tipo===4)contar('ojos',obstaculo)
  }
  for(const l of Object.values(lectura))
    if(l.despejada+Object.values(l.interfaz).reduce((a,b)=>a+b,0)!==l.visible)throw Error('Superficie incoherente.')
  const caja=Number.isFinite(x0)?[x0,x1,y0,y1]:null
  const margen=caja&&rectangulos.panel?rectangulos.panel[0]-x1:null
  return {persona,lectura,caja,margen_izquierdo_del_panel_px:margen,recortadas,rectangulos}
}
