import {parts,roads,main,ejePaso,access,hill,dist,height,places} from './geo.js'
import {photo} from './paisaje.js'
import {names} from './escena.js'
const region=parts.map(([n,r],id)=>({n,r,id,x:Math.min(...r[0].map(p=>p[0])),X:Math.max(...r[0].map(p=>p[0])),y:Math.min(...r[0].map(p=>p[1])),Y:Math.max(...r[0].map(p=>p[1]))}))
export function chart(canvas,w,large=false,ortho=false){
 const c=canvas.getContext('2d'),size=canvas.width,half=size/2,{p,yaw,m}=w.data
 const origin=large&&dist(p,[3,21])<100?[3,21]:p,span=large?180:48,scale=size/span
 const xy=([x,y])=>[half+(x-origin[0])*scale,half-(y-origin[1])*scale]
 const line=(list,style,width,fill)=>{
   c.beginPath()
   for(const a of list)c.lineTo(...xy(a))
   if(fill){c.closePath();c.fillStyle=fill;c.fill()}
   if(width){c.strokeStyle=style;c.lineWidth=width;c.stroke()}
 }
 const dot=(q,size,color,stroke='#142d30')=>{
  c.beginPath();c.arc(...xy(q),size,0,Math.PI*2);c.fillStyle=color;c.fill();c.strokeStyle=stroke;c.lineWidth=2;c.stroke()
 }
 c.save();c.clearRect(0,0,size,size);c.lineJoin='round'
 if(!large){
  c.beginPath();c.arc(half,half,half-12,0,Math.PI*2);c.clip()
 }
 c.fillStyle=large?'#efe5cf':'#112829df';c.fillRect(0,0,size,size)
 if(ortho&&photo.image)c.drawImage(photo.image,...xy([-225,225]),450*scale,450*scale)
 const [x,y]=origin,h=span/2
 for(const a of region){
   if(a.x>x+h||a.X<x-h||a.y>y+h||a.Y<y-h)continue
   for(const poly of a.r)line(poly,ortho?'#f7dd90':'#887c66',large?1.45:1,ortho?null:large?'#c5b798':'#526562')
 }
 if(large)for(const [,type,q,b,t] of roads)if(!b&&!t)line(q,type==='steps'?'#ad4930':'#468786',2)
 for(const [l,col] of [[main,large&&!ortho?'#114844':'#ffe6b4'],[access,large&&!ortho?'#387c77':'#a2dcd5'],[hill,large?'#c04624':'#ef9b63']])line(l.points,col,large?5:3)
 if(w.data.lab)line(ejePaso.points,large&&!ortho?'#ac5125':'#e98c35',large?3:2)
 const refs={ines:[-20,-24],martin:[-18,30],sol:[26,30],yusuf:[-5,-30],lope:[-40,34],domingo:[-31,-26],cuenta:[55,0],sancha:[12,-26],corral:[53,-10],mula:[0,34],grano:[-43,34],huellas:[-56,0]}
 const text=(q,str,delta,color,font)=>{
   let [x,y]=xy(q);x+=delta[0];y+=delta[1]
   c.font=font||'bold 19px system-ui';c.textAlign='center';c.textBaseline='middle'
   c.lineWidth=6;c.strokeStyle=ortho?'#142d30':'#efe5cf';c.strokeText(str,x,y);c.fillStyle=ortho?'white':color;c.fillText(str,x,y)
 }
 if(large){
  for(const [pos,str] of [[[2,-58],'Plaza del Trigo'],[[60,-37],'Plaza de España'],[[51,25],'Barbacana'],[[-27,46],'Subida El Salvador'],[[-23,69],'Azogue'],[[-40,-15],'Conde de Sepúlveda']])text(pos,str,[0,0],'#61402f','italic 23px Georgia')
  c.fillStyle=ortho?'#16302eeb':'#143632';c.fillRect(21,size-58,154,40)
  c.strokeStyle='#ffe5a7';c.lineWidth=3;c.beginPath();c.moveTo(34,size-39);c.lineTo(34+10*scale,size-39);c.stroke()
  c.font='18px system-ui';c.fillStyle='#ffe5a7';c.textAlign='left';c.fillText('10 m',47+10*scale,size-38)
 }
 for(const k of w.active){
  const pt=w.pos[k],color=k.startsWith('oveja')?'#fff':k==='mula'?'#f3a75d':k in names?'#ffe199':'#fff'
  dot(pt,large?7:8,color)
  if(large&&refs[k])text(pt,names[k],refs[k],'#123937')
 }
 c.save();c.translate(...xy(p));c.rotate(yaw)
 c.fillStyle='#e27440';c.strokeStyle='#fff9dc';c.lineWidth=3;c.beginPath();c.moveTo(0,-20);c.lineTo(12,13);c.lineTo(0,8);c.lineTo(-12,13);c.closePath();c.fill();c.stroke();c.restore()
 c.restore()
 if(!large){
  for(let n of [10,17]){
   c.beginPath();c.arc(half,half,half-n,0,Math.PI*2);c.strokeStyle=n===10?'#f7d58c':'#aea58d';c.lineWidth=n===10?3:1.5;c.stroke()
  }
 }
 c.textAlign='center';c.font=large?'bold 24px Georgia':'bold 27px Georgia';c.fillStyle='#122d30';c.beginPath();c.arc(large?size-41:half,large?42:25,22,0,Math.PI*2);c.fill()
 c.fillStyle='#f8e3ae';c.fillText('N',large?size-41:half,large?50:34)
 return (u,v)=>[origin[0]+(u-.5)*span,origin[1]-(v-.5)*span]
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
