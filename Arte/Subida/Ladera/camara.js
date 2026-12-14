import prismas from './prismas_ladera.json' with {type:'json'}
// Los planos del follaje ceden sitio a la cámara sin intervenir en la marcha.
import techo from "./Techo.json" with {type:"json"}
function prepararSombra(paso=techo.paso){
 const C=techo.c,m=C.length,n=C[0].length
 const [x0,y0,z0]=techo.origen,rr=1/paso
 const xs=x0+m*paso,ys=y0+n*paso
 // Las celdas vacías conservan el paso sin proyectar nada.
 const c=Float64Array.from(C.flat(),z=>z<0?Infinity:z*.01+z0)
 function rango(x,y){
  const d=Math.min(x-x0,y-y0,xs-x,ys-y)
  const h=Math.min(1,Math.max(0,(8+d)/1.6))
  return h*h*(3-2*h)
 }
 function distancia(x,y,z,lim){
  if(z+lim<z0||x<x0-lim||x>xs+lim||y<y0-lim||y>ys+lim)return lim
  x-=x0;y-=y0
  let r2=lim*lim
  const i0=Math.max(0,Math.floor((x-lim)*rr)),i1=Math.min(m-1,Math.floor((x+lim)*rr))
  const j0=Math.max(0,Math.floor((y-lim)*rr)),j1=Math.min(n-1,Math.floor((y+lim)*rr))
  for(let i=i0;i<=i1;i++){
   const e=Math.max(0,Math.abs((i+.5)*paso-x)-paso*.5),q=e*e
   if(q>=r2)continue
   for(let j=j0,o=i*n+j0;j<=j1;j++,o++){
    const h=c[o]-z
    if(h>lim)continue
    const d=Math.max(0,Math.abs((j+.5)*paso-y)-paso*.5)
    const r=q+d*d+(h>0?h*h:0)
    if(r<r2)r2=r
   }
  }
  return Math.sqrt(r2)
 }
 return {rango,distancia}
}

// Ajuste local del ángulo bajo una copa baja. La banda exterior amortigua
// la entrada al girar y la salida al alejar la cámara del talud.
function orientar(p,eye,yaw,deseo,radio,separacion,canto,rampa){
 if(deseo<.01)return deseo
 const [x0,y0,z0]=techo.origen,dx=techo.paso
 const x=p[0]-x0,y=p[1]-y0
 const i0=Math.max(0,Math.floor((x-radio-canto-rampa)/dx)),j0=Math.max(0,Math.floor((y-radio-canto-rampa)/dx))
 const i1=Math.min(techo.c.length-1,Math.floor((x+radio+canto+rampa)/dx)),j1=Math.min(techo.c[0].length-1,Math.floor((y+radio+canto+rampa)/dx))
 if(i0>i1||j0>j1)return deseo
 const sdx=-Math.sin(yaw),sdy=-Math.cos(yaw)
 const max=eye+radio*Math.sin(deseo)+separacion
 let limite=deseo
 for(let i=i0;i<=i1;i++){
  const ex=(i+.5)*dx-x
  for(let j=j0;j<=j1;j++){
   const h=techo.c[i][j];if(h<0||h*.01+z0>=max)continue
   const ny=(j+.5)*dx-y
   const z=h*.01+z0-eye-separacion
   const a=Math.max(0,Math.min(radio,sdx*ex+sdy*ny))
   const d=(ex-a*sdx)**2+(ny-a*sdy)**2
   if(d>=(canto+rampa)**2)continue
   const k=Math.max(0,(Math.sqrt(d)-canto)/rampa)
   const q=Math.asin(Math.max(0,Math.min(1,z/radio)))
   limite=Math.min(limite,q+(deseo-q)*k*k*(3-2*k))
  }
 }
 return limite
}

// Cada tramo del muro se proyecta en una envolvente circular conservadora.
// La distancia a la coronación incluye la subida real de la rasante.
function prepararLadera(prismas,opt){
 const sombra=prepararSombra()
 const apoyos=prismas.map(({puntos:p,Zsuperior:z})=>{
   const x=p.reduce((a,b)=>a+b[0],0)*.25,y=p.reduce((a,b)=>a+b[1],0)*.25
   const r=Math.max(...p.map(([u,v])=>Math.hypot(u-x,v-y)))
   return {x,y,z,r}
 })
 const xs=apoyos.map(a=>a.x),ys=apoyos.map(a=>a.y)
 const xmin=Math.min(...xs)-1.4,xmax=Math.max(...xs)+1.4,ymin=Math.min(...ys)-1.4,ymax=Math.max(...ys)+1.4
 function proximidad(p){
   const [x,y]=p
   return sombra.rango(x,y)
 }
 function inclinar(p,eye,yaw,pitch){
   return orientar(p,eye,yaw,pitch,opt.radio,opt.separacion,opt.canto,opt.rampa)
 }
 function suelo(x,y,z,lim){
   if(x<xmin-lim||x>xmax+lim||y<ymin-lim||y>ymax+lim)return lim
   let d2=lim*lim
   for(const h of apoyos){
      const dx=x-h.x,dy=y-h.y,dz=Math.max(0,z-h.z-.025)
      if(Math.abs(dx)>lim+h.r||Math.abs(dy)>lim+h.r||dz>lim)continue
      const plana=Math.max(0,Math.sqrt(dx*dx+dy*dy)-h.r)
      const q=plana*plana+dz*dz
      if(q<d2)d2=q
   }
   return Math.sqrt(d2)
 }
 function retirar(p,eye,target,endY,fraccion,ramaje,pitch){
   const [x,y]=p,[u,v]=target
   const a=u-x,b=v-y,c=endY-eye
   const L=Math.hypot(a,b,c),f=Math.ceil(L*6),h=1/f
   let hasta=fraccion
   const fac=Math.max(0,Math.min(1,(.22-pitch)/.32)),toca=fac*fac*(3-2*fac)
   for(let j=1;j<=f*hasta+1e-8;j++){
    const t=j*h,q=Math.max(.018,(j-.65)*h),X=x+a*t,Y=y+b*t,Z=eye+c*t
    const base=(1-q)*(t*L+.33),rel=(t*L+.33)
    if(toca){
      const radio=.253+base/opt.muro
      const d=suelo(X,Y,Z,radio)
      if(d<radio){const r=q+Math.max(0,d-.253)*opt.muro/rel;hasta=Math.min(hasta,1-toca*(1-r))}
    }
    if(ramaje){
      const radio=.155+base/opt.copa
      const d=sombra.distancia(X,Y,Z+.06,radio)
      if(d<radio)hasta=Math.min(hasta,q+Math.max(0,d-.155)*opt.copa/rel)
    }
   }
   return hasta
 }
 return {proximidad,inclinar,retirar}
}

export const resguardo=prepararLadera(prismas,{muro:1.04,copa:1.23,radio:1.45,separacion:.30,canto:.32,rampa:2.08})
