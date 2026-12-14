import {limitar,cerca,partes} from './tramos.js'
export function planta(lienzo,ortos,seleccion){
 const c=lienzo.getContext('2d',{alpha:false}),f=()=>lienzo.getBoundingClientRect()
 const capas=Object.entries(ortos).map(([nombre,fuente])=>{
  const im=new Image()
  im.onload=pedir;im.src=fuente
  return {nombre,im}
 })
 const areas=partes.map(([,aros])=>{
  const x=aros[0].map(p=>p[0]),y=aros[0].map(p=>p[1])
  return [Math.min(...x),Math.max(...x),Math.min(...y),Math.max(...y),aros]
 })
 let O=[3,21],jugador=null,tramos=[],actual=null,esc=7,w=0,h=0,solicitud=null,capa=-1
 const base=p=>[w/2+(p[0]-O[0])*esc,h/2-(p[1]-O[1])*esc]
 const inv=([x,y])=>[O[0]+(x-w/2)/esc,O[1]-(y-h/2)/esc]
 function pedir(){
  if(!solicitud)solicitud=requestAnimationFrame(pintar)
 }
 function pintar(){
  solicitud=null
  const area=f()
  if(!area.width||!area.height)return
  w=area.width;h=area.height
  const px=Math.min(2,devicePixelRatio||1)
  if(lienzo.width!==Math.round(px*w))lienzo.width=Math.round(px*w)
  if(lienzo.height!==Math.round(px*h))lienzo.height=Math.round(px*h)
  c.setTransform(px,0,0,px,0,0);c.fillStyle='#efe6d3';c.fillRect(0,0,w,h)
  const [x,y]=inv([-20,h+20]),[X,Y]=inv([w+20,-20])
  const m=esc>9?10:esc>3?25:esc>1.6?50:esc>.7?100:200
  c.lineCap='round';c.lineJoin='round';c.strokeStyle='#d9cdb5';c.lineWidth=.85
  c.beginPath()
  for(let i=Math.ceil(x/m)*m;i<=X;i+=m){const s=base([i,0])[0];c.moveTo(s,0);c.lineTo(s,h)}
  for(let i=Math.ceil(y/m)*m;i<=Y;i+=m){const s=base([0,i])[1];c.moveTo(0,s);c.lineTo(w,s)}
  c.stroke()
  const im=capas[capa]?.im,pnoa=im&&im.naturalWidth
  if(pnoa){
   c.fillStyle='#153735';c.fillRect(...base([-225,225]),450*esc,450*esc)
   c.globalAlpha=.87;c.drawImage(im,...base([-225,225]),450*esc,450*esc);c.globalAlpha=1
  }
  for(const [x0,x1,y0,y1,aros] of areas){
   if(x1<x||x0>X||y1<y||y0>Y)continue
   c.beginPath()
   for(const pol of aros){
    c.moveTo(...base(pol[0]))
    for(let i=1;i<pol.length;i++)c.lineTo(...base(pol[i]))
    c.closePath()
   }
   c.fillStyle=pnoa?'#17342e11':'#d6c6ab';c.fill('evenodd')
   c.lineWidth=.85;c.strokeStyle=pnoa?'#efe5c297':'#968970';c.stroke()
  }
  if(actual){
   const pts=partes[actual.parte][1]
   c.beginPath()
   for(const pol of pts){
    c.moveTo(...base(pol[0]));for(const q of pol.slice(1))c.lineTo(...base(q));c.closePath()
   }
   c.fillStyle=pnoa?'#fabe6640':'#e0ad68';c.fill('evenodd')
  }
  for(let known of [false,true]){
   c.lineWidth=known?3:1.55
   c.strokeStyle=known?(pnoa?'#6aefcc':'#12665c'):(pnoa?'#fff5dc':'#6e7466')
   c.beginPath()
   for(const d of tramos)if(!!d.estado===known&&
     !(Math.max(d.A[0],d.B[0])<x||Math.min(d.A[0],d.B[0])>X||
       Math.max(d.A[1],d.B[1])<y||Math.min(d.A[1],d.B[1])>Y)){
     c.moveTo(...base(d.A));c.lineTo(...base(d.B))
   }
   c.stroke()
  }
  const circulo=(a,b,r,col,ribete='#fff3d4',g=1.5)=>{
   c.beginPath();c.arc(a,b,r,0,2*Math.PI)
   c.fillStyle=col;c.fill();if(g){c.strokeStyle=ribete;c.lineWidth=g;c.stroke()}
  }
  const placa=(t,a,b,estilo='#193734')=>{
   c.font='600 12px system-ui';c.textAlign='center';c.textBaseline='middle'
   const l=c.measureText(t).width+18
   c.fillStyle=estilo;c.beginPath();c.roundRect(a-l/2,b-12,l,24,3);c.fill()
   c.fillStyle='#fff9e6';c.fillText(t,a,b)
  }
  if(actual){
   const {A,B,p,toma}=actual
   const [u,v]=base(p)
   if(toma){
    const t=base(toma.p)
    c.beginPath();c.moveTo(...t);c.lineTo(u,v);c.setLineDash([4,4])
    c.strokeStyle='#183d39';c.lineWidth=1.6;c.stroke();c.setLineDash([])
    circulo(...t,6,'#faf1d5','#193635',2)
    if(Math.hypot(u-t[0],v-t[1])>45&&h>255)placa('Toma',t[0],t[1]+24)
   }
   c.beginPath();c.moveTo(...base(A));c.lineTo(...base(B))
   c.strokeStyle='#fff5d9';c.lineWidth=8;c.stroke()
   c.strokeStyle='#b84120';c.lineWidth=5;c.stroke()
   for(const q of [A,B])circulo(...base(q),4.4,'#a7371a')
   const pos=toma&&base(toma.p)[1]<v?1:-1
   placa(actual.id,u,v+pos*26,'#87361f')
  }
  if(jugador){
   const [a,b]=base(jugador)
   circulo(a,b,7,'#fff6df','#173d39',1.8);circulo(a,b,4,'#276693','#fff',0)
   if(!actual||Math.abs(a-base(actual.p)[0])>105||Math.abs(b-base(actual.p)[1])>98)placa('Elvira',a,b-23,'#244a65')
  }
  const saltos=[.25,.5,1,2,5,10,20,25,50,100,200,500]
  const dist=saltos.filter(i=>i*esc<Math.min(126,w*.27)).at(-1)||.25
  const lado=dist*esc,dy=h-(h<236?25:82)
  c.beginPath();c.moveTo(20,dy-5);c.lineTo(20,dy);c.lineTo(20+lado,dy);c.lineTo(20+lado,dy-5)
  c.lineWidth=4;c.strokeStyle='#fff8e4';c.stroke();c.lineWidth=2;c.strokeStyle='#173935';c.stroke()
  placa((dist+'').replace('.',',')+' m',Math.max(41,20+lado/2),dy-20)
  circulo(w-31,31,20,'#133b36e8','#ece3c8',1)
  c.fillStyle='#fff4d5';c.textBaseline='middle';c.textAlign='center';c.font='bold 11px system-ui';c.fillText('N',w-31,39)
  c.beginPath();c.moveTo(w-31,14);c.lineTo(w-25,33);c.lineTo(w-31,30);c.lineTo(w-37,33);c.closePath();c.fill()
  if(pnoa){
   let e=capas[capa].nombre
   if(O[0]<-225||O[0]>225||O[1]<-225||O[1]>225)e+=' · fuera de cobertura'
   if(h>=260)placa(e,w/2,24+Math.min(44,h*.14))
  }
 }
 function mover(p){
  O=p.map(q=>limitar(q,-750,750));pedir()
 }
 function zoom(z,q=[w/2,h/2],anterior=q){
  const pt=inv(anterior)
  esc=limitar(esc*z,Math.max(.22,Math.min(w,h)/1540),95)
  const b=inv(q);mover(O.map((x,i)=>x+pt[i]-b[i]))
 }
 const punto=e=>{const r=f();return [e.clientX-r.left,e.clientY-r.top]}
 const toques=new Map()
 let inicio
 function gesto(){
  let [p,q]=toques.values()
  return q?[(p[0]+q[0])/2,(p[1]+q[1])/2,Math.max(2,Math.hypot(q[0]-p[0],q[1]-p[1]))]:[p[0],p[1],1]
 }
 lienzo.onwheel=e=>{e.preventDefault();zoom(Math.exp(limitar(-e.deltaY*.0017,-1,1)),punto(e))}
 lienzo.onpointerdown=e=>{
  if(e.button!==0)return
  lienzo.setPointerCapture(e.pointerId)
  toques.set(e.pointerId,punto(e))
  inicio=toques.size>1?null:punto(e)
 }
 lienzo.onpointermove=e=>{
  if(!toques.has(e.pointerId))return
  const ant=gesto(),q=punto(e)
  toques.set(e.pointerId,q)
  if(inicio&&Math.hypot(q[0]-inicio[0],q[1]-inicio[1])>5)inicio=null
  if(!inicio){const act=gesto();zoom(act[2]/ant[2],act,ant)}
 }
 lienzo.onpointerup=e=>{
  if(!toques.has(e.pointerId))return
  if(inicio){
   const pt=inv(punto(e)),d=cerca(pt,tramos,Math.max(1.2,18/esc))
   seleccion(d,pt)
  }
  inicio=null;toques.delete(e.pointerId)
 }
 lienzo.onlostpointercapture=lienzo.onpointercancel=e=>{inicio=null;toques.delete(e.pointerId)}
 lienzo.onkeydown=e=>{
  const dir={ArrowUp:[0,1],ArrowDown:[0,-1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[e.code]
  if(dir){e.preventDefault();mover(O.map((x,i)=>x+dir[i]*56/esc))}
  if(e.key==='+'||e.key==='-'){e.preventDefault();zoom(e.key==='+'?1.5:1/1.5)}
 }
 new ResizeObserver(pedir).observe(lienzo)
 function centrar(p,span){
  const r=f()
  esc=limitar(Math.min(r.width,r.height)/(span||60),.25,85);mover(p)
 }
 return {get capanombre(){return capas[capa+1]?.nombre||'Volver al plano'},zoom,centrar,pedir,
  comparar(){if(++capa===capas.length)capa=-1;pedir()},
  mostrar(d,lista,posicion){actual=d;tramos=lista;jugador=posicion;pedir()},
  get vista(){return {O:[...O],esc,w,h,capa}}
 }
}
