// Resuelve la línea a la altura de los brazos, la albarda y la pechera.
// Las guías heredan la posición de las articulaciones, sin animarlas.
function repeler(c,p,q,fijoA,fijoB){
 const dx=q.x-p.x,dz=q.z-p.z
 const t=max(fijoA ? .33 : 0,min(fijoB ? .67 : 1,((c.x-p.x)*dx+(c.z-p.z)*dz)/(dx*dx+dz*dz||1)))
 const x=p.x+t*dx-c.x,z=p.z+t*dz-c.z,h=x*x+z*z
 if(h>=c.radio*c.radio)return
 const u=p.y+(q.y-p.y)*t-c.y
 if(u<c.inf||u>c.sup)return
 const d=Math.sqrt(h)||.000001
 const a=fijoA?0:1-t,b=fijoB?0:t
 const k=min(.088,(c.radio-d)/(a*a+b*b||1))/d
 p.x+=a*k*x;p.z+=a*k*z;q.x+=b*k*x;q.z+=b*k*z
}
function guias(r,w) {
 r.bajo.updateWorldMatrix(true,false)
 const cuerpo=r.cabeza.parent
 const otro=r.otro??=r.tronco.children.find(x=>x.name==='Manga'&&x!==r.brazo)?.children[0]
 if(otro)otro.updateWorldMatrix(true,false)
 const g=r.guias??=Array.from({length:16},()=>r.a.clone())
 let i=0
 const guia=(o,x,y,z,radio,inf,sup)=>{
  const c=g[i++].set(x,y,z).applyMatrix4(o.matrixWorld)
  c.radio=radio;c.inf=inf;c.sup=sup
 }
 guia(r.tronco,0,0,0,.284,-.88,.7)
 guia(r.tronco,.206,.122,0,.143,-.33,.34)
 guia(r.bajo,0,-.095,0,.106,-.139,.306)
 guia(r.bajo,0,-.221,0,.095,-.096,.194)
 if(otro){
  guia(otro,0,-.062,0,.113,-.133,.256)
  guia(otro,0,-.2,0,.087,-.137,.101)
  guia(otro,0,-.291,0,.071,-.08,.122)
 }
 guia(cuerpo,0,1.03,-.465,.345,-.98,.395)
 guia(cuerpo,0,1.03,.459,.363,-1.01,.39)
 guia(cuerpo,0,1.03,0,.412,-.855,.52)
 guia(cuerpo,0,1.14,-.696,.21,-.342,.475)
 for(const k of [-1,1])if(w.data.s.sacos[k<0?'S1':'S2']==='mula')guia(cuerpo,k*.355,1.06,.024,.306,-.39,.415)
 const delanteras=r.delanteras??=cuerpo.parent.children.filter(o=>o.name==='Brazuelo')
 for(const o of delanteras){
  o.updateWorldMatrix(false,false)
  guia(o,0,-.187,0,.169,-.268,.26)
 }
 r.cantidad=i
}
function apoyar(r,pts,piso,atada,comprobar=true){
 for(let i=0;i+1<pts.length;i++){
  for(let j=0;j<r.cantidad;j++)repeler(r.guias[j],pts[i],pts[i+1],atada&&i===0,i+2===pts.length)
 }
 for(let i=atada?1:0;i+1<pts.length;i++){
  const p=pts[i]
  if(r.pared)arrimar(r.pared,p)
  if(r.muro)arrimar(r.muro,p)
  if(comprobar&&piso){
   r.xy[0]=p.x;r.xy[1]=-p.z
   p.y=max(p.y,piso(r.xy)+.025)
  }
 }
}
function forma(r,piso,dt,flecha){
 const pts=r.nudos??=Array.from({length:r.actual.length+1},()=>r.a.clone())
 const n=pts.length-1
 if(!r.anclado||dt>0){
  const libre=!r.anclado,origen=r.a,fin=r.b
  const base=r.base??=pts.map(x=>x.clone())
  pts[0].copy(origen);pts[n].copy(fin)
  for(let j=1;j<n;j++){
   const t=j/n,p=pts[j]
   if(libre)arco(p,origen,fin,t,flecha)
   else {
    p.addScaledVector(r.delta.subVectors(origen,r.hasta),1-t)
    p.addScaledVector(r.delta.subVectors(fin,r.boca),t)
    base[j].copy(p)
    p.lerp(arco(r.q,origen,fin,t,flecha),1-exp(-1.75*dt))
   }
  }
  const palma=r.p.set(-.112,-.336,-.042).applyMatrix4(r.bajo.matrixWorld)
  for(let h=0;h<7;h++){
   for(let i=1;i<n;i++){
    const p=pts[i],t=i/n
    r.q.lerpVectors(pts[i-1],pts[i+1],.5)
    r.q.y-=sin(t*PI)*flecha*(1-Math.cos(PI/n))
    p.lerp(r.q,.68)
    if(i===1)p.lerp(palma,.77)
   }
   apoyar(r,pts,piso,true,h===3||h===6)
   if(!libre)for(let i=1;i<n;i++){
    const alcance=dt*2.56,d=base[i].distanceTo(pts[i])
    if(d>alcance)pts[i].lerp(base[i],1-alcance/d)
   }
  }
  // Aproxima el arco en los diez cilindros existentes. La guía conserva
  // la holgura de contacto y no desplaza los extremos de mano y anilla.
  const curva=r.forma??=pts.map(p=>p.clone())
  curva[0].copy(origen);curva[n].copy(fin)
  const distancia=origen.distanceTo(fin)
  const tensa=suave((distancia-1.31)/.66)
  for(let i=2;i<n;i++){
   const p=pts[i],q=r.q.lerpVectors(pts[i-1],pts[i+1],.5)
   curva[i].copy(p).lerp(q,min(i<=3 ? .09*tensa : .64,.033/(p.distanceTo(q)||1)))
  }
  // Salida baja del cabo. Se reparte la caída entre los cuatro primeros
  // tramos, para que el cambio de dirección no dibuje un nudo en el aire.
  curva[1].lerpVectors(origen,curva[2],.48).lerp(pts[1],.073*(1-tensa))
  curva[1].y=min(curva[1].y-.023,origen.y-.042+.013*tensa)
  for(let i=2;i<5;i++)curva[i].y-=(.005+.013*tensa)*(5-i)
  // Con el animal lejos, la pendiente de cada tramo depende de la longitud
  // recogida desde la mano. Así el cabo no se dobla al tensarse.
  const larga=suave((distancia-2.07)/.82)
  if(larga>0){
   const tabla=r.tabla??=new Float64Array(n+1)
   for(let i=1;i<=n;i++)tabla[i]=tabla[i-1]+curva[i].distanceTo(curva[i-1])
   for(let i=1;i<n;i++){
    const f=tabla[i]/tabla[n]
    curva[i].y=mezclar(curva[i].y,mezclar(origen.y,fin.y,f)-.262*sin(f*PI),larga)
   }
  }
 }
 return r.forma
}
