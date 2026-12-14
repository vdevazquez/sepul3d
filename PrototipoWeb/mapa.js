import {parts,main,ejePaso,access,hill,dist,height,clamp} from './geo.js'
import {photo} from './paisaje.js'
import {names} from './escena.js'
import {radar,camaraPlano,dibujarPlano} from './carta.js'
import {terreno} from './territorio.js'
const region=parts.map(([n,r],id)=>({n,r,id}))
function recorridos(c,m,w,mini=false){
 const radio=mini?2.3:4.7
 const colores=['#54e2dd','#92cbff','#ff9e7a','#fc488b']
 const guias=w.data.lab?[main,access,hill,ejePaso]:[main,access,hill]
 guias.forEach((g,i)=>{
  c.beginPath()
  for(const a of g.points)c.lineTo(...m.xy(a))
  c.strokeStyle='#162230c5';c.lineWidth=mini?3.9:6;c.stroke()
  c.strokeStyle=colores[i];c.lineWidth=mini?1.7:3.3;c.stroke()
 })
 const ocupados=[]
 for(const k of w.active){
  const [x,y]=m.xy(w.pos[k])
  if(x<0||y<0||x>m.w||y>m.h)continue
  const texto=names[k]||'',animal=k.startsWith('oveja')||k==='mula'
  c.beginPath();c.arc(x,y,radio,0,Math.PI*2);c.fillStyle=animal?'#ffbd68':'#ff699f';c.fill()
  c.strokeStyle='#1f1933';c.lineWidth=1.6;c.stroke()
  if(mini||!texto||k.startsWith('oveja'))continue
  c.font='800 12px Manrope,system-ui';c.textAlign='center';c.textBaseline='middle'
  const a=c.measureText(texto).width*.5+3
  for(const dy of [-16,16,-32,32]){
   const u=clamp(x,a,m.w-a),v=y+dy
   if(v<9||v>m.h-9||ocupados.some(([f,g,r])=>Math.abs(f-u)<a+r&&Math.abs(g-v)<17))continue
   ocupados.push([u,v,a]);c.lineWidth=4;c.strokeStyle='#0a0817';c.strokeText(texto,u,v)
   c.fillStyle=animal?'#ffdfb6':'white';c.fillText(texto,u,v);break
  }
 }
}
export function chart(canvas,w,large=false,ortho=false){
 const {p,yaw}=w.data
 if(!large){radar(canvas,p,yaw,w.marcaMapa,(c,m)=>recorridos(c,m,w,true));return}
 let origin=dist(p,[3,21])<100?[3,21]:p.slice(),span=207,mano=null,eleccion=null
 const situar=()=>{origin=origin.map(v=>clamp(v,-742,742))}
 const plano=()=>{
  const {width:W,height:H}=canvas.getBoundingClientRect()
  if(W*H<10)return null
  return camaraPlano(origin,W,H,Math.min(W,H)/span)
 }
 function pintar(){
  const m=plano()
  if(!m)return
  dibujarPlano(canvas,m,{p,rumbo:yaw,servicio:false,etiquetas:false,seleccion:eleccion&&(!w.marcaMapa||dist(eleccion.p,w.marcaMapa.p)>.001)?eleccion:null,destino:w.marcaMapa,foto:ortho?photo.image:null,
    adicional:(c,m)=>recorridos(c,m,w),cubrir:false})
  const escala=document.getElementById('jEscala')
  if(escala){
    const tramo=[500,250,100,50,25,10,5,2,1].find(a=>a*m.k<Math.min(96,m.w*.28))||1
    escala.style.width=tramo*m.k+'px';escala.textContent=tramo+' m'
  }
 }
 function ubicar(ev){
  const r=canvas.getBoundingClientRect()
  return plano().en(ev.clientX-r.left,ev.clientY-r.top)
 }
 function zoom(f,ev){
  const a=ev&&ubicar(ev)
  span=clamp(span*f,38,1720)
  if(a){
   const b=ubicar(ev)
   origin=[origin[0]+a[0]-b[0],origin[1]+a[1]-b[1]]
  }
  situar();pintar()
 }
 function seleccionar(ev){
  const q=ubicar(ev)
  if(!terreno(q))return
  eleccion={p:q,fig:'pin'};pintar()
  canvas.dispatchEvent(new CustomEvent('lugar',{detail:q}))
 }
 canvas.onwheel=ev=>{ev.preventDefault();zoom(Math.exp(clamp(ev.deltaY*(ev.deltaMode?.043:.00145),-.58,.58)),ev)}
 canvas.oncontextmenu=ev=>ev.preventDefault()
 canvas.onpointerdown=ev=>{
  if(mano)return
  canvas.setPointerCapture(ev.pointerId)
  mano={id:ev.pointerId,x:ev.clientX,y:ev.clientY,n:0}
 }
 canvas.onpointermove=ev=>{
   if(mano?.id!==ev.pointerId)return
   const x=ev.clientX,y=ev.clientY,dx=x-mano.x,dy=y-mano.y,m=plano()
   mano.n+=Math.hypot(dx,dy);mano.x=x;mano.y=y
   if(mano.n>3){origin=[origin[0]-dx/m.k,origin[1]+dy/m.k];situar();pintar()}
 }
 canvas.onpointerup=ev=>{
  if(mano?.id!==ev.pointerId)return
  if(mano.n<=3)seleccionar(ev)
  mano=null
 }
 canvas.onlostpointercapture=canvas.onpointercancel=()=>{mano=null}
 canvas.onclick=ev=>{if(!ev.detail)seleccionar({clientX:canvas.getBoundingClientRect().left+canvas.clientWidth/2,clientY:canvas.getBoundingClientRect().top+canvas.clientHeight/2})}
 document.getElementById('jMenos').onclick=()=>zoom(1.38)
 document.getElementById('jMas').onclick=()=>zoom(1/1.38)
 document.getElementById('jNorte').onclick=()=>{origin=p.slice();span=180;pintar()}
 document.getElementById('jVilla').onclick=()=>{origin=[0,0];span=1625;pintar()}
 const observador=new ResizeObserver(pintar)
 observador.observe(canvas)
 pintar()
 return {pintar,liberar:()=>observador.disconnect()}
}
export function lookup(pt){
 const inside=poly=>{
   let yes=false
   for(let i=0,j=poly.length-1;i<poly.length;j=i++){
    let [x,y]=poly[i],[a,b]=poly[j]
    if((y>pt[1])!==(b>pt[1])&&pt[0]<(a-x)*(pt[1]-y)/(b-y)+x)yes=!yes
   }
   return yes
 }
 const a=region.find(o=>inside(o.r[0])&&!o.r.slice(1).some(inside))
 return (a?'Parte_'+String(a.id).padStart(4,'0')+' · '+a.n+' pl. estimadas · ':'')+coordinates(pt)
}
export function coordinates(p){
 return (437250+p[0]).toFixed(2)+' E · '+(4572050+p[1]).toFixed(2)+' N · '+(height(p)+900).toFixed(2)+' m'
}
