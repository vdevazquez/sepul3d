// Inserción de ensayo para medir el mismo motor antes y después del cambio en memoria.
export function orientada(s){
 if(s.includes('resguardo.proximidad'))return s
 const inicio=`import {resguardo} from '../Arte/Subida/Ladera/camara.js'
`
 function r(a,b){
   if(!s.includes(a))throw Error("Marca motor ausente "+a)
   s=s.replace(a,b)
 }
 const za="const center=offset(d.p,d.yaw,-length*Math.cos(pitch))"
 r(za,`// Tras el último codo de El Salvador, ajustar la lente al murete y las copas.
  const ladera=first||!usarNube||!d.lab||d.s.ramal||this.camLead>.05?0:resguardo.proximidad(d.p)
  const ramaje=ladera&&(this.layers&1)
  if(ramaje)pitch=resguardo.inclinar(d.p,eye,d.yaw,pitch)
  ${za}`)
 const arm='this.arm=Math.min(fraction,this.arm+'
 r(arm,`if(ladera)fraction=resguardo.retirar(d.p,eye,target,endY,fraction,ramaje,pitch)
  ${arm}`)
 const k=`let position=shoulder&&!cerca?d.p:lerp(d.p,target,this.arm)
  let z=shoulder&&!cerca?height(d.p)+C.ojo:eye+(endY-eye)*this.arm+.27*(1-factor)**2`
 const v=`const enlace=shoulder&&!cerca?ladera*alisar((this.arm*length-.18)/.99):1
  let position=enlace?lerp(d.p,target,this.arm*enlace):d.p
  let z=shoulder&&!cerca?height(d.p)+C.ojo+enlace*((endY-eye)*this.arm+1.38-C.ojo):eye+(endY-eye)*this.arm+.27*(1-factor)**2`
 r(k,v)
 r('const camYaw=shoulder?d.yaw:d.yaw+this.pan-Math.atan2(this.side*.68,Math.max(1,length*Math.cos(pitch)))','const camYaw=shoulder?d.yaw+ladera*enlace*(this.pan-Math.atan2(this.side*.68,Math.max(1,length*Math.cos(pitch)))):d.yaw+this.pan-Math.atan2(this.side*.68,Math.max(1,length*Math.cos(pitch)))')
 r('shoulder&&!cerca?Math.min(pitch,.12):inclinacion','shoulder&&!cerca?Math.min(pitch,.12)*(1-enlace)+inclinacion*enlace:inclinacion')
 return inicio+s
}
