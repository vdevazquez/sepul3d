// Plano y radar métricos. Las filas del MDT05 corren hacia el sur.
// Las anchuras de los símbolos son cartográficas, no anchos de calzada.
import {parts,roads,dem,clamp,dist,path} from './geo.js'
import {trazos,signo} from './instrumentos.js'
import {sitios,terreno} from './territorio.js'
import cauces from '../Arte/Calles/Cauces_OSM.json' with {type:'json'}
const PI=Math.PI,TAU=PI*2
const servicios={
 parking:['aparcar','Aparcamiento'],theatre:['museo','Teatro'],viewpoint:['alto','Mirador'],
 drinking_water:['agua','Fuente'],museum:['museo','Museo'],information:['info','Información'],
 charging_station:['rayo','Recarga'],bus_stop:['bus','Parada de autobús'],bus_station:['bus','Estación de autobuses'],
 clinic:['salud','Centro de salud'],townhall:['puerta','Ayuntamiento'],taxi:['taxi','Taxi'],post_office:['carta','Correos']
}
const publicos=cauces.servicios.map(s=>{
 const [fig,titulo]=servicios[s.tipo]
 const nombre=({bus_stop:'Parada de autobús',post_office:'Correos'})[s.tipo]||s.nombre||titulo
 return {fig,p:s.p,nombre,sub:titulo,fuente:s.osm+'/'+s.clave}
}).filter(o=>!sitios.some(([n,p])=>o.nombre.toLowerCase()===n.toLowerCase()||dist(p,o.p)<2))
export const hitos=sitios.map(([nombre,p],i)=>({nombre,p,i,fig:signo[i]??'pin'})).slice(2)
export const lugares=[...hitos,...publicos]
const clave={secondary:0,secondary_link:0,tertiary:0,residential:1,living_street:1,unclassified:1,pedestrian:2,service:2,steps:3,footway:4,path:4,track:4}
let fondo=null
const limites=r=>{const x=r.map(a=>a[0]),y=r.map(a=>a[1]);return[Math.min(...x),Math.min(...y),Math.max(...x),Math.max(...y)]}
const trazar=(tr,pts)=>{tr.moveTo(...pts[0]);for(let i=1;i<pts.length;i++)tr.lineTo(...pts[i])}
function recursos(){
 if(fondo)return fondo
 const casas=parts.map(([,r],id)=>{
  const tr=new Path2D()
  for(const a of r){trazar(tr,a);tr.closePath()}
  return {tr,id,lim:limites(r[0])}
 })
 const calles=roads.filter(v=>v[2].length>1).map(([nombre,tipo,p,puente,tunel])=>{
  const tr=new Path2D()
  trazar(tr,p)
  return {nombre,tr,lim:limites(p),l:path(p),clase:clave[tipo]??4,puente,tunel}
 }).sort((a,b)=>a.clase-b.clase||b.l.length-a.l.length)
 const agua=cauces.cauces.map(({tipo,nombre,nodos})=>{
  const tr=new Path2D();trazar(tr,nodos)
  return {nombre,tr,l:path(nodos),lim:limites(nodos),arroyo:tipo==='stream'}
 })
 const simbolos=Object.fromEntries(Object.entries(trazos).map(([k,v])=>[k,new Path2D(v)]))
 return fondo={casas,calles,agua,simbolos}
}
let topografia=null
// Triángulos con vértice virtual en el centro para resolver las celdas de collado.
// Las curvas de nivel de 10 m se usan solo en el mapa, nunca en colisiones.
function relieve(){
 if(topografia)return topografia
 const curvas=[new Path2D(),new Path2D()]
 const lienzo=document.createElement('canvas')
 lienzo.width=lienzo.height=300
 const c=lienzo.getContext('2d'),img=c.createImageData(300,300),data=img.data
 for(let y=0;y<300;y++)for(let x=0;x<300;x++){
  const i=4*(300*y+x),v=dem[y][x]
  const z=clamp((v-910)/125,0,1)
  const l=clamp(((dem[Math.min(299,y+1)][x]-dem[Math.max(0,y-1)][x])*.37+(dem[y][Math.min(299,x+1)]-dem[y][Math.max(0,x-1)])*.58)*1.3,-9,12)
  data[i]=19+z*13+l;data[i+1]=24+z*2+l;data[i+2]=36+z*15+l;data[i+3]=255
  if(x===299||y===299)continue
  const p=[v,dem[y][x+1],dem[y+1][x+1],dem[y+1][x]],m=(p[0]+p[1]+p[2]+p[3])*.25
  const lo=Math.min(...p),hi=Math.max(...p)
  const E=x*5-747.5,N=747.5-y*5
  for(let h=Math.ceil(lo/10)*10;h<hi;h+=10){
    const tr=curvas[+(h%50===0)]
    const a=[[E,N,p[0]],[E+5,N,p[1]],[E+5,N-5,p[2]],[E,N-5,p[3]],[E+2.5,N-2.5,m]]
    for(let n=0;n<4;n++){
     let f=0
     for(const [u,w]of[[n,(n+1)%4],[(n+1)%4,4],[4,n]]){
      const [x0,y0,h0]=a[u],[x1,y1,h1]=a[w]
      if((h0>h)===(h1>h))continue
      const t=(h-h0)/(h1-h0),x=x0+(x1-x0)*t,y=y0+(y1-y0)*t
      if(f++)tr.lineTo(x,y);else tr.moveTo(x,y)
     }
    }
  }
 }
 c.putImageData(img,0,0)
 topografia={curvas,lienzo}
 return topografia
}
export function camaraPlano(o,w,h,k,rumbo=0,cx=w/2,cy=h/2){
 const a=Math.sin(rumbo),b=Math.cos(rumbo),[x,y]=o
 const xy=([u,v])=>[cx+((u-x)*b-(v-y)*a)*k,cy-((u-x)*a+(v-y)*b)*k]
 const en=(u,v)=>[x+((u-cx)*b-(v-cy)*a)/k,y-((u-cx)*a+(v-cy)*b)/k]
 const s=Math.max(cx,w-cx),t=Math.max(cy,h-cy),dx=(s*Math.abs(b)+t*Math.abs(a)+65)/k,dy=(s*Math.abs(a)+t*Math.abs(b)+65)/k
 const visible=({lim:[i,j,m,n]})=>i<x+dx&&m>x-dx&&j<y+dy&&n>y-dy
 const transformar=c=>{c.translate(cx,cy);c.transform(b*k,-a*k,-a*k,-b*k,0,0);c.translate(-x,-y)}
 return {o,w,h,k,rumbo,cx,cy,xy,en,visible,transformar}
}
const linea=(c,p,tinta,ancho)=>{c.strokeStyle=tinta;c.lineWidth=ancho;c.stroke(p)}
const disco=(c,x,y,r,tinta,borde,ancho=1.5)=>{
 c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle=tinta;c.fill()
 if(borde){c.lineWidth=ancho;c.strokeStyle=borde;c.stroke()}
}
const texto=(c,s,x,y,tinta,tam=12,espesor=750)=>{
 c.font=espesor+' '+tam+'px Manrope,system-ui,sans-serif'
 c.textAlign='center';c.textBaseline='middle'
 c.lineWidth=3.5;c.strokeStyle='#110e20fa';c.strokeText(s,x,y)
 c.fillStyle=tinta;c.fillText(s,x,y)
}
function emblema(c,fig,x,y,r,color='#171628',tinta='white',borde='white'){
 disco(c,x,y,r+1.6,'#110e219e')
 disco(c,x,y,r,color,borde,r>9?1.5:1)
 c.save();c.translate(x,y);c.scale(r/16,r/16);c.translate(-12,-12)
 linea(c,recursos().simbolos[fig]??recursos().simbolos.pin,tinta,r<11?3:2.4);c.restore()
}
function base(c,m,{mini=false,foto=null,seleccion=null}={}){
 const {w,h,k,transformar,visible}=m
 const {casas,calles,agua}=recursos()
 c.save()
 c.lineJoin=c.lineCap='round'
 c.fillStyle='#0e101c';c.fillRect(0,0,w,h)
 transformar(c)
 c.beginPath();c.rect(-750,-750,1500,1500);c.clip()
 c.fillStyle=mini?'#171a25':'#242032';c.fillRect(-750,-750,1500,1500)
 if(!mini){
  const {curvas,lienzo}=relieve()
  c.save();c.scale(1,-1);c.drawImage(lienzo,-750,-750,1500,1500);c.restore()
  linea(c,curvas[0],'#aaa4d21f',.75/k)
  linea(c,curvas[1],'#ada6d13a',.91/k)
 }
 if(foto){c.save();c.scale(1,-1);c.globalAlpha=.74;c.drawImage(foto,-225,-225,450,450);c.restore()}
 for(const a of agua){
  const ancho=a.arroyo?1.45:5
  linea(c,a.tr,'#345466',ancho+3/k);linea(c,a.tr,'#529eae',ancho+.75/k)
 }
 const manchas=casas.filter(visible)
 for(const a of manchas){
  c.fillStyle=foto?'#15162512':mini?'#555361':'#514c64'
  c.fill(a.tr,'evenodd')
  linea(c,a.tr,foto?'#fffffcc9':mini?'#252535':'#2d283f',mini?.65/k:.85/k)
 }
 const vias=calles.filter(visible)
 // Se conservan los ejes de puente y túnel como símbolos en el plano.
 for(let borde=1;borde>=0;borde--){
  for(const l of vias){
   const t=l.clase,dashed=t===4||l.tunel
   let ancho=clamp([5.7,3.8,2.7,1.8,1.1][t]*k,[3.2,2.3,1.5,1.2,.9][t],mini?15:33)
   if(borde)ancho+=l.puente?4:mini?1.65:2.25
   const color=borde?'#181623':foto?(t===3?'#ffc676':'#f1f3ff70'):['#e1e1ea','#c2bfd1','#9592a8','#ffc57e','#858299'][t]
   if(dashed)c.setLineDash([3.6/k,4/k])
   linea(c,l.tr,color,ancho/k)
   if(dashed)c.setLineDash([])
   if(!borde&&t===3&&k>1.45){
    c.save();c.lineCap='butt';c.setLineDash([1.2/k,2.4/k])
    linea(c,l.tr,'#493951',ancho/k);c.restore()
   }
  }
 }
 if(seleccion!=null&&casas[seleccion]){
  const a=casas[seleccion]
  c.fillStyle='#ff61879c';c.fill(a.tr,'evenodd');linea(c,a.tr,'#ffa8ab',1.8/k)
 }
 c.restore()
 return {vias,agua}
}
function flecha(c,x,y,a,mini){
 c.save();c.translate(x,y);c.rotate(a)
 const r=mini?34:49
 const grad=c.createRadialGradient(0,0,2,0,0,r)
 grad.addColorStop(0,'#72fff395');grad.addColorStop(1,'#72fff300')
 c.fillStyle=grad;c.beginPath();c.moveTo(0,0);c.arc(0,0,r,-PI*.72,-PI*.28);c.fill()
 c.lineJoin='round'
 const t=mini?.92:1.26;c.scale(t,t);c.translate(-12,-12)
 const tr=recursos().simbolos.direccion
 linea(c,tr,'#0b111c',5.2);c.fillStyle='#4bfde1';c.fill(tr);linea(c,tr,'#fcfff9',1.4)
 c.restore()
}
function punto(c,m,destino,mini){
 const [x,y]=m.xy(destino.p),{w,h,cx,cy}=m
 const q=Math.max(1,(cx-x)/(cx-13),(x-cx)/(w-cx-13),(cy-y)/(cy-13),(y-cy)/(h-cy-13))
 const X=cx+(x-cx)/q,Y=cy+(y-cy)/q
 const r=mini?9:15
 if(!mini||q===1)disco(c,X,Y,r+5,'#ff679a4f')
 emblema(c,'destino',X,Y,r,'#ff699f','#190f28',q>1?'#241123':'#fff4f8')
}
export function radar(canvas,p,rumbo,destino=null,adicional=null){
 const {width:w,height:h}=canvas.getBoundingClientRect()
 if(w<2||h<2)return
 const res=clamp(window.devicePixelRatio||1,1.5,2)
 const W=Math.round(w*res),H=Math.round(h*res)
 if(canvas.width!==W||canvas.height!==H){canvas.width=W;canvas.height=H}
 const c=canvas.getContext('2d'),m=camaraPlano(p,w,h,w/111,rumbo,w*.5,h*.6)
 c.setTransform(W/w,0,0,H/h,0,0);c.lineJoin=c.lineCap='round'
 base(c,m,{mini:true})
 const {xy,cx,cy}=m
 let ocupados=[[cx,cy]]
 for(const s of lugares){
  const [x,y]=xy(s.p)
  if(x<8||y<8||x>w-8||y>h-8||ocupados.some(([a,b])=>Math.hypot(a-x,b-y)<21))continue
  ocupados.push([x,y]);emblema(c,s.fig,x,y,s.i>=2?8.5:7.5,s.i>=2?'white':'#222135',s.i>=2?'#211732':'white','#151525')
 }
 adicional?.(c,m)
 if(destino)punto(c,m,destino,true)
 flecha(c,cx,cy,0,true)
 const X=-Math.sin(rumbo),Y=-Math.cos(rumbo),t=Math.min((cx-13)/Math.abs(X),(Y<0?cy-13:h-cy-13)/Math.abs(Y))
 const x=cx+X*t,y=cy+Y*t
 disco(c,x,y,8.5,'#101120e0','#ffffff78',.7)
 texto(c,'N',x,y+.6,'white',10,800)
}

// Composición a pantalla completa. El encuadre se define en metros, sin modificar la cámara 3D.
export function dibujarPlano(canvas,m,{p,rumbo=0,seleccion=null,destino=null,servicio=true,etiquetas=true,foto=null,adicional=null,cubrir=true}){
 const {w,h,k,xy}=m,escala=clamp(window.devicePixelRatio||1,1,2)
 const W=Math.round(w*escala),H=Math.round(h*escala)
 if(canvas.width!==W||canvas.height!==H){canvas.width=W;canvas.height=H}
 const c=canvas.getContext('2d')
 c.setTransform(W/w,0,0,H/h,0,0);c.lineJoin=c.lineCap='round'
 const {vias,agua}=base(c,m,{foto,seleccion:seleccion?.id})
 const visibles=[],ocupados=[]
 const estrecho=w<735||h<490
 function colocar(x,y,a,b){
  if(x-a<1||y-b<1||x+a>w-1||y+b>h-1||ocupados.some(([u,v,f,g])=>Math.abs(u-x)<a+f&&Math.abs(v-y)<b+g))return false
  ocupados.push([x,y,a,b]);return true
 }
 const margen=estrecho?62:95
 if(cubrir)ocupados.push([0,0,estrecho?120:228,margen+10],[w,0,estrecho?206:565,margen],[w,0,estrecho?54:91,estrecho?245:345],[w,h,estrecho?112:197,estrecho?64:94],[0,h,estrecho?195:367,estrecho?76:124])
 const [px,py]=xy(p)
 colocar(px,py,22,22)
 if(seleccion)colocar(...xy(seleccion.p),20,22)
 if(destino)colocar(...xy(destino.p),25,25)
 const marcadores=servicio?lugares:hitos
 if(etiquetas)for(const l of marcadores){
   const [x,y]=xy(l.p),principal=l.i!=null,r=principal?estrecho?11:13:10
   if(!principal&&k<.42||!colocar(x,y,r+3,r+3))continue
   visibles.push({x,y,l,r,principal})
 }
 // Se reservan primero los iconos y luego el texto. Las etiquetas se pueden pulsar.
 for(const b of visibles){
  const {x,y,l,r,principal}=b
  const rosa=principal&&(l.i===8||l.i===10||l.i===6||l.i===5||l.i===9)
  if(principal)emblema(c,l.fig,x,y,r,rosa?'#ffa77e':'#f8f6ff','#1b1529','#20162b')
  else emblema(c,l.fig,x,y,r,'#252432','#eeeaff','#adaabe')
  if((principal&&k>=.58)||(!principal&&k>3.1)){
   const txt=l.nombre,tam=principal?estrecho?11:13:11
   c.font='800 '+tam+'px Manrope,system-ui,sans-serif'
   const a=c.measureText(txt).width*.5+3
   for(const dy of [-1,1]){
    const z=y+dy*(r+15)
    if(!colocar(x,z,a,10))continue
    texto(c,txt,x,z,principal?'white':'#d6d2e7',tam,800);b.etiqueta={z,a}
    break
   }
  }
 }
 if(etiquetas){
  const usados=new Set()
  for(const l of [...agua,...vias]){
   if(!l.nombre||usados.has(l.nombre)||l.clase===4||l.clase>=1&&k<1.6)continue
   const curso=l.arroyo!=null
   let txt=l.nombre.replace(/^Calle (?:de (?:la )?)?/,'C. ').replace(/^Carretera de /,'Ctra. ')
   const tam=curso?13:11.5
   c.font='730 '+tam+'px Manrope,system-ui,sans-serif'
   const a=c.measureText(txt).width*.5+4,R=a/k
   if(l.l.length<R*2.15)continue
   const longitud=l.l.length,medio=l.l.near(m.o).m
   for(const pos of [longitud*.5,medio,longitud*.28,longitud*.72,medio-R*1.6,medio+R*1.6]){
    const t=clamp(pos,R,longitud-R),u=l.l.at(t-R),v=l.l.at(t+R),q=l.l.at(t)
    const [x,y]=xy(q)
    if(x<a*.25||x>w-a*.25||y<8||y>h-8||!terreno(u)||!terreno(v)||!terreno(q)||dist(u,v)<1.76*R)continue
    let ang=Math.atan2(u[1]-v[1],v[0]-u[0])
    if(ang>PI/2)ang-=PI
    if(ang< -PI/2)ang+=PI
    const A=Math.abs(Math.cos(ang)),B=Math.abs(Math.sin(ang))
    if(!colocar(x,y,A*a+B*9+5,B*a+A*9+4))continue
    c.save();c.translate(x,y);c.rotate(ang);texto(c,txt,0,0,curso?'#81dacf':'#e2dfed',tam,730);c.restore()
    usados.add(l.nombre);break
   }
  }
 }
 adicional?.(c,m)
 if(destino)punto(c,m,destino,false)
 if(seleccion){
  const [x,y]=xy(seleccion.p)
  if(!destino||dist(seleccion.p,destino.p)*k>4)emblema(c,seleccion.fig||'pin',x,y,15,'#fe729e','#220f29')
  disco(c,x,y,21,'#0000','#ff98be',1.8)
 }
 flecha(c,px,py,rumbo,false)
 return {visibles,hit(x,y){
  for(const o of visibles){
   const t=o.etiqueta
   if(Math.hypot(x-o.x,y-o.y)<o.r+6||t&&Math.abs(x-o.x)<t.a&&Math.abs(y-t.z)<11)return o.l
  }
  return null
 }}
}
