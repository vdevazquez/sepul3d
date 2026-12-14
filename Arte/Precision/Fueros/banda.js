// Curvas métricas de las bandas de firme en planta local E,N. Eje abierto y orientado.
// La sección transversal interpola las normales de las dos estaciones que rodean un punto.
// Permite compartir el origen de las juntas entre paños consecutivos.
export function proyectorBanda(eje) {
 const p=eje.map(([x,y])=>[x,y])
 const n=p.length,u=[0],v=[],normales=[]
 if(n<2)throw Error('Una banda necesita al menos dos puntos de eje.')
 for(let i=0;i<n-1;i++){
  const a=p[i],b=p[i+1],x=b[0]-a[0],y=b[1]-a[1],l=Math.hypot(x,y)
  if(!(l>1e-5))throw Error('Tramo de banda nulo.')
  v.push([x/l,y/l]);u.push(u.at(-1)+l)
 }
 for(let i=0;i<n;i++){
  const a=v[Math.max(0,i-1)],b=v[Math.min(n-2,i)]
  const x=-(a[1]+b[1]),y=a[0]+b[0],m=Math.hypot(x,y)
  if(!(m>1e-4))throw Error('Inversión del eje de banda.')
  normales.push([x/m,y/m])
 }
 const limite=(i,x,y)=>(x-p[i][0])*normales[i][1]-(y-p[i][1])*normales[i][0]
 return function enBanda(x,y) {
  let minimo=Infinity,abscisa=0,separacion=0,fuera=Infinity
  for(let i=0;i<n-1;i++){
   const a=p[i],l=u[i+1]-u[i],dx=x-a[0],dy=y-a[1]
   const w=Math.max(i===0?0:-limite(i,x,y),i===n-2?0:limite(i+1,x,y),0)
   if(w>fuera+1e-7)continue
   const T=v[i],m=normales[i],h=normales[i+1],sx=h[0]-m[0],sy=h[1]-m[1]
   let t=(dx*T[0]+dy*T[1])/l
   for(let j=0;j<4;j++){
    const rx=dx-l*t*T[0],ry=dy-l*t*T[1],nx=m[0]+t*sx,ny=m[1]+t*sy
    const d=l*(T[0]*ny-T[1]*nx)-rx*sy+ry*sx
    if(Math.abs(d)<1e-8)break
    t+=(rx*ny-ry*nx)/d
   }
   const qx=dx-l*t*T[0],qy=dy-l*t*T[1],s=Math.hypot(qx,qy)
   if(w<fuera-1e-7||s<minimo){
    minimo=s;fuera=w;abscisa=u[i]+t*l
    separacion=s*Math.sign(T[0]*qy-T[1]*qx)
   }
  }
  return [abscisa,separacion]
 }
}
// El origen se suma en metros. Primer eje UV longitudinal. Segundo eje a la derecha.
export function uvBanda(geo,eje,periodo=3.25,origen=[0,0]){
 const punto=proyectorBanda(eje)
 const {position:p,uv}=geo.attributes
 if(!(periodo>0))throw Error('El periodo debe ser positivo.')
 for(let i=0;i<p.count;i++){
  const [s,d]=punto(p.getX(i),-p.getZ(i))
  uv.setXY(i,(s+origen[0])/periodo,(-d+origen[1])/periodo)
 }
 uv.needsUpdate=true
 return geo
}
