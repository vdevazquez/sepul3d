/**
 * Control externo. Repite las ecuaciones de articulada() exclusivamente
 * entre el brazuelo y la caña. Ningún casco recibe una transformación.
 */
export function medirCarpo(o){
 const pares=[]
 for(let i=0;i<o.children.length;i++){
  const a=o.children[i]
  if(a.name!=='Brazuelo')continue
  const b=o.children[i+1],p=o.children[i+2]
  if(b.name!=='Caña y menudillo'||p.name!=='Casco')throw Error('Revisar el orden de los segmentos')
  pares.push({a,b,p})
 }
 if(pares.length!==2)throw Error('Faltan manos de la mula')
 return pares
}
export function contrasteCarpo(o,carga,modo,pares=medirCarpo(o)){
 if(modo==='A')return
 const c=o.getObjectByName('Lomo, cinchas, aparejo y esquila')
 const {sin,cos,hypot,atan2,acos,min,max,sqrt}=Math
 const peso=max(0,min(1,carga*.5))
 const perfil=modo==='B'?[.968,.033,.0048]:modo==='C'?[.949,.024,.011]:modo==='E'?[.968,.033,.0048]:modo==='F'?[.964,.029,.0059]:[.984,.036,.002]
 for(const {a,b,p} of pares){
  const x=a.position.x,z=a.position.z,L=.434
  const dx=p.position.x-x,dz=p.position.z-z
  const alto=p.position.y+.104
  const limite=alto+sqrt(max(.05,(2*L)**2-dx*dx-dz*dz))
  const u=min(1,max(0,(p.userData.vuelo||0)/.119))
  const vuelo=modo==='F'?u*u*(3-2*u):modo==='E'?u:0
  const reserva=perfil[2]+(modo==='E'?.056:.041)*vuelo*vuelo
  const y=min(limite-reserva,perfil[0]+perfil[1]*peso-(modo==='E'?.038:.021)*vuelo+c.position.y-z*sin(c.rotation.x))
  const dy=y-alto,yz=hypot(dx,dy),dir=atan2(-dz,yz),lado=atan2(dx,dy)
  const arco=acos(min(1,hypot(yz,dz)/(2*L)))
  a.position.y=y
  a.rotation.set(dir+arco,0,lado,'ZXY')
  b.position.set(x+L*cos(dir+arco)*sin(lado),y-L*cos(dir+arco)*cos(lado),z-L*sin(dir+arco))
  b.rotation.set(dir-arco,0,lado,'ZXY')
 }
}
