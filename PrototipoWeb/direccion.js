// ETRS89 / UTM 30N → ETRS89 geográfico. Serie inversa Transversa de Mercator
// del USGS Bulletin 1532 (Snyder). Solo para el recorte de Sepúlveda.
const a=6378137,invF=298.257222101,f=1/invF,e=f*(2-f),e2=e*e,e3=e2*e
const q=e/(1-e),r=Math.sqrt(1-e),n=(1-r)/(1+r),n2=n*n,n3=n2*n,n4=n3*n
const m0=a*(1-e/4-3*e2/64-5*e3/256),k=.9996
const deg=180/Math.PI
export function geografica([x,y]){
 const b=(4572050+y)/k/m0
 const t=b+(1.5*n-27*n3/32)*Math.sin(2*b)+(21*n2/16-55*n4/32)*Math.sin(4*b)
           +151*n3/96*Math.sin(6*b)+1097*n4/512*Math.sin(8*b)
 const co=Math.cos(t),ta=Math.tan(t),u=ta*ta,c=q*co*co
 const M=1-e*Math.sin(t)**2,N=a/Math.sqrt(M)
 const d=(437250+x-500000)/k/N,D=d*d
 const B=t-ta*M/(1-e)*D*(.5-D*((5+3*u+10*c-4*c*c-9*q)/24
          -D*(61+90*u+298*c+45*u*u-252*q-3*c*c)/720))
 const L=d/co*(1-D*((1+2*u+c)/6-D*(5-2*c+28*u-3*c*c+8*q+24*u*u)/120))
 return [B*deg,L*deg-3]
}
export function localizacion(p){
 const [lat,lon]=geografica(p)
 return lat.toFixed(7)+'° N · '+Math.abs(lon).toFixed(7)+'° O'
}
export function coordenadas(p){
 return (437250+p[0]).toFixed(2)+' E · '+(4572050+p[1]).toFixed(2)+' N'
}
