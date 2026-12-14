/** Prueba en la página empaquetada. Llamar después de reproducir.js.
 * Se conserva la animación real incluso si el grupo de la mula está oculto.
 * El ráster auxiliar solo enfrenta a Elvira y a la mula con su carga. No
 * dibuja la arquitectura ni el resto de vecinos. Sirve de cota potencial.
 */
({divisor=2,fotos=[]})=>{
 const g=game,s=g.stage,c=s.cam,m=s.nodes.mula,e=s.nodes.elvira
 const W=1280/divisor,H=720/divisor,Z=c.near,marcas=new Set(fotos)
 const {min,max,ceil,floor,abs,hypot}=Math
 const z=new Float32Array(W*H),tag=new Uint8Array(W*H)
 const acumulados=new Map()
 const matriz=c.projectionMatrix.clone(),v=c.position.clone(),proy=c.projectionMatrix.clone()
 const cabeza=s.cabeza||m.getObjectByName('Testera y cabezada')
 let av=0
 function pintar(ax,ay,a,bx,by,b,cx,cy,h,tipo){
  const A=1/a,B=1/b,C=1/h
  ax=(ax*A+1)*W*.5;ay=(1-ay*A)*H*.5
  bx=(bx*B+1)*W*.5;by=(1-by*B)*H*.5
  cx=(cx*C+1)*W*.5;cy=(1-cy*C)*H*.5
  const x0=max(0,ceil(min(ax,bx,cx)-.5)),x1=min(W-1,floor(max(ax,bx,cx)-.5))
  if(x0>x1)return
  const y0=max(0,ceil(min(ay,by,cy)-.5)),y1=min(H-1,floor(max(ay,by,cy)-.5))
  if(y0>y1)return
  const ux=bx-ax,uy=by-ay,vx=cx-ax,vy=cy-ay
  const d=ux*vy-uy*vx
  if(abs(d)<1e-10)return
  const du=vy/d,dv=-uy/d
  for(let y=y0;y<=y1;y++){
   let u=((x0+.5-ax)*vy-(y+.5-ay)*vx)/d
   let f=(ux*(y+.5-ay)-uy*(x0+.5-ax))/d
   for(let x=x0,i=y*W+x;x<=x1;x++,i++,u+=du,f+=dv){
    if(u<0||f<0||u+f>1)continue
    const p=A+u*(B-A)+f*(C-A)
    if(p>z[i]){z[i]=p;tag[i]=tipo}
   }
  }
 }
 function borde(q,a,b,k,tipo){
  // Recorte homogéneo de una cara que cruza el plano próximo.
  const pol=[]
  let ant=k
  for(const j of [a,b,k]){
   const uno=q[ant+2],dos=q[j+2]
   if((uno>=Z)!==(dos>=Z)){
    const u=(Z-uno)/(dos-uno)
    pol.push([q[ant]+(q[j]-q[ant])*u,q[ant+1]+(q[j+1]-q[ant+1])*u,Z])
   }
   if(dos>=Z)pol.push([q[j],q[j+1],dos])
   ant=j
  }
  for(let k=2;k<pol.length;k++)pintar(...pol[0],...pol[k-1],...pol[k],tipo)
 }
 function pieza(o,tipo){
  const x=o.geometry.attributes.position,indices=o.geometry.index?.array
  const M=matriz.multiplyMatrices(proy,o.matrixWorld).elements
  let q=acumulados.get(o)
  if(!q||q.length<3*x.count){q=new Float64Array(x.count*3);acumulados.set(o,q)}
  const p=x.array
  for(let j=0;j<x.count*3;j+=3){
   const a=p[j],b=p[j+1],d=p[j+2]
   q[j]=a*M[0]+b*M[4]+d*M[8]+M[12]
   q[j+1]=a*M[1]+b*M[5]+d*M[9]+M[13]
   q[j+2]=a*M[3]+b*M[7]+d*M[11]+M[15]
  }
  const n=indices?indices.length:x.count
  for(let j=0;j<n;j+=3){
   const i=3*(indices?indices[j]:j),u=3*(indices?indices[j+1]:j+1),f=3*(indices?indices[j+2]:j+2)
   const a=q[i+2],b=q[u+2],d=q[f+2]
   if(a<Z&&b<Z&&d<Z)continue
   if(q[i]<-a&&q[u]<-b&&q[f]<-d||q[i]>a&&q[u]>b&&q[f]>d)continue
   if(q[i+1]<-a&&q[u+1]<-b&&q[f+1]<-d||q[i+1]>a&&q[u+1]>b&&q[f+1]>d)continue
   if(a<Z||b<Z||d<Z)borde(q,i,u,f,tipo)
   else pintar(q[i],q[i+1],a,q[u],q[u+1],b,q[f],q[f+1],d,tipo)
  }
 }
 function actor(o,tipo){
  if(tipo<=2&&o.name==='Cabeza y tocado')tipo=2
  if(tipo>=3){
   if(o===cabeza||/Oreja|Testera|Morro/.test(o.name))tipo=4
   else if(/Saco/.test(o.name))tipo=5
  }
  if(o.isMesh&&o.material.visible)pieza(o,tipo)
  for(const n of o.children)if(n.visible)actor(n,tipo)
 }
 const redondear=x=>Math.round(x*1e5)/1e5
 const unidad=100/(W*H)
 function cubierto(){
  proy.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse)
  z.fill(0);tag.fill(0)
  if(e.visible)actor(e,1)
  let rostro=0,figura=0
  for(let i=0;i<tag.length;i++)if(tag[i]){figura++;if(tag[i]===2)rostro++}
  actor(m,3)
  let total=0,sacos=0,frente=0,solapa=0,cuerpo=0
  let xmin=W,xmax=-1,ymin=H,ymax=-1
  for(let i=0;i<tag.length;i++){
   const k=tag[i]
   if(k<3){if(k)cuerpo++;if(k===2)solapa++;continue}
   total++;if(k===4)frente++;if(k===5)sacos++
   const x=i%W,y=(i-x)/W
   if(x<xmin)xmin=x;if(x>xmax)xmax=x
   if(y<ymin)ymin=y;if(y>ymax)ymax=y
  }
  return [redondear(total*unidad),redondear(frente*unidad),redondear(sacos*unidad),
   redondear(rostro?100*(1-solapa/rostro):0),redondear(figura?100*(1-cuerpo/figura):0),
   total?[xmin*divisor,ymin*divisor,(xmax+1)*divisor,(ymax+1)*divisor]:null]
 }
 let n=0,ultimo=null,fin=false
 window.campos=['n','visible','sombra','cuerda','tomada','distancia','elevacion','distanciaCabeza','brazo','saltoCamara',
  'potencial','testera','carga','contraRostro','contraElvira','caja','hombro','alpha']
 window.controlContinuidad=()=>{
  const filas=[],fotos=[]
  for(let k=0;k<120&&!fin;k++){
   window.real=marcas.has(n)
   const t=advance(n*2,window.real)
   fin=t.done
   if(fin)break
   const d=g.w.data
   c.updateMatrixWorld(true);m.updateMatrixWorld(true);e.updateMatrixWorld(true)
   const oculta=!m.visible
   const dist=hypot(m.position.x-c.position.x,m.position.z-c.position.z)
   const ele=c.position.y-m.position.y
   const dc=cabeza.getWorldPosition(v).distanceTo(c.position)
   const salto=ultimo?ultimo.distanceTo(c.position):0
   if(!ultimo)ultimo=c.position.clone()
   ultimo.copy(c.position)
   const interesa=n<=88||n>=1365&&n<=1530||dist<1.6
   const r=interesa?cubierto():[null,null,null,null,null,null]
   const op=cabeza.material?.opacity??1
   filas.push([n,+m.visible,+s.shadows.mula.visible,+s.cord[0].visible,+d.s.ramal,redondear(dist),redondear(ele),
    redondear(dc),redondear(s.view.arm),redondear(salto),...r,+s.view.shoulder,op])
   if(window.real)fotos.push({n,datos:t.img})
   n++
  }
  return {fin,filas,fotos}
 }
}
