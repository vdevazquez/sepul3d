// Conserva el lado por el que pasa la línea en una vuelta cerrada.
function medirLado(r,pts){
 const c=r.guias[0],u=pts[1],b=r.b
 const x=u.x-c.x,z=u.z-c.z,p=b.x-c.x,q=b.z-c.z
 const inicio=Math.atan2(z,x)
 const principal=Math.atan2(x*q-z*p,x*p+z*q)
 const envuelto=r.angulo!=null&&r.anclado?principal+2*PI*Math.round((r.angulo-principal)/(2*PI)):principal
 r.angulo=envuelto
 const peso=suave((Math.abs(envuelto)-2.18)/.95)
 if(peso<=0)return null
 const d=Math.hypot(x,z),e=Math.hypot(p,q),radio=min(.368,d*.97,e*.97)
 if(radio<.19)return null
 const signo=envuelto<0?-1:1
 const a=Math.acos(radio/d),f=Math.acos(radio/e)
 const theta=Math.abs(envuelto)-a-f
 if(theta<=0)return null
 const arco=radio*theta,ante=Math.sqrt(d*d-radio*radio),tras=Math.sqrt(e*e-radio*radio)
 return {radio,c,a:inicio+signo*a,ante,arco,tras,signo,peso}
}
function rodear(r,pts){
 const l=medirLado(r,pts)
 if(!l)return
 const {radio,c,a,ante,arco,tras,signo,peso}=l
 const u=pts[1],n=pts.length-1
 const total=ante+arco+tras
 for(let i=2;i<n;i++){
  const p=pts[i],s=total*(i-1)/(n-1)
  const t=a+signo*min(arco,max(0,s-ante))/radio
  let x=c.x+radio*Math.cos(t),z=c.z+radio*sin(t)
  if(s<ante){
   x=mezclar(u.x,x,s/ante);z=mezclar(u.z,z,s/ante)
  }else if(s>ante+arco){
   const f=(s-ante-arco)/tras
   x=mezclar(x,r.b.x,f);z=mezclar(z,r.b.z,f)
  }
  const fuerza=.73*peso
  p.x=mezclar(p.x,x,fuerza);p.z=mezclar(p.z,z,fuerza)
 }
}
