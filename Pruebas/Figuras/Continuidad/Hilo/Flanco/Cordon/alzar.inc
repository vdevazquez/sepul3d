// En una media vuelta, alzar el cabo con el brazo en vez de envolver la saya.
function alzar(r,s,activa,t,dt){
 const {brazo,bajo,mano}=r,o=s.nodes.elvira.position
 if(activa&&r.recogida<.12){
  const a=mano.getWorldPosition(r.a),b=r.anilla.getWorldPosition(r.b)
  const x=a.x-o.x,z=a.z-o.z,p=b.x-o.x,q=b.z-o.z
  const principal=Math.atan2(x*q-z*p,x*p+z*q)
  const theta=r.vuelta==null?principal:principal+2*PI*Math.round((r.vuelta-principal)/(2*PI))
  if(r.vuelta!=null&&r.alta==null&&Math.abs(theta)>3.58&&Math.abs(theta)>Math.abs(r.vuelta)+.009){
   r.alta=t;r.cruzar=true
  }
  r.vuelta=theta
 }else r.vuelta=null
 if(r.alta==null){r.elevada=0;return}
 const fase=t-r.alta
 const factor=suave(min(fase/.45,(1.05-fase)/.48))
 r.elevada=factor
 if(fase>.475&&r.cruzar){
  r.cruzar=false
  if(r.vuelta!=null)r.vuelta-=Math.sign(r.vuelta)*2*PI
 }
 if(fase>1.05)r.alta=null
 brazo.rotation.x=mezclar(brazo.rotation.x,2.985,factor)
 brazo.rotation.z=mezclar(brazo.rotation.z,-.27,factor)
 bajo.rotation.x=mezclar(bajo.rotation.x,.228,factor)
}
