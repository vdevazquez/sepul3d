// Superficies locales en la villa. Se comparten los triángulos entre dibujo y paso.
// La partición en celdas limita las consultas a las caras cercanas a la pisada.
import castron from '../Arte/Villa/Castron/Accesos.json' with {type:'json'}
import picota from '../Arte/Villa/SanBartolome/Picota.json' with {type:'json'}
import campo from '../Arte/Villa/LaPena/Accesos.json' with {type:'json'}
export const parches=[picota,...campo.suelos,...castron.suelos]
export const pasoRetranqueado=campo.anillo
// Promediar la altura sólo para los ojos al pisar los peldaños.
// Ruedas, selección y cota en el mapa siguen consultando la superficie geométrica.
function enEscalera(p){
 const residencial=p[0]>-95&&p[0]<-71&&p[1]>542&&p[1]<568
 if(!residencial&&(p[0]<-93||p[0]>-68||p[1]<496||p[1]>508))return
 for(const tramo of residencial?castron.tramos:campo.tramos){
    const {origen:o,ejes:[u,v],normal,caja:[a,b,c,d]}=tramo
    const x=p[0]-o[0],y=p[1]-o[1],s=x*u[0]+y*u[1],t=x*v[0]+y*v[1]
    const orilla=Math.min(s-a,t-b,c-s,d-t)
    if(orilla<=0)continue
    return {n:normal[0]?u:v,orilla,tramo}
 }
}
// Los accesos con peldaños permiten salvar una sola contrahuella en cada subpaso.
// Un muro, un obstáculo y cualquier desnivel exterior siguen teniendo los límites originales.
export function peldaño(origen,fin,dz){
 if(dz>.191)return false
 const a=enEscalera(origen)
 return !!a&&a.tramo===enEscalera(fin)?.tramo
}
export function miradaEscalera(p,altura){
 const z=altura(p),tramo=enEscalera(p)
 if(tramo){
    const {n,orilla}=tramo
    let h=0,peso=0
    for(let i=-6;i<=6;i++){
      const w=1-.734*(i*i/36)
      h+=w*altura([p[0]+i*.034*n[0],p[1]+i*.034*n[1]])
      peso+=w
    }
    return z+(h/peso-z)*Math.min(1,orilla*5)
 }
 return z
}
export const dentroDelParche=(o,x,y)=>x>=o.x0&&x<=o.x1&&y>=o.y0&&y<=o.y1
const celdas=new Map()
const clave=(x,y)=>Math.floor(x)*2048+Math.floor(y)
export const triangulosParche=[]
for(const o of parches){
 for(const f of o.tri){
   const t=f.map(i=>o.puntos[i]),[a,b,c]=t
   triangulosParche.push(t)
   const x0=Math.floor(Math.min(a[0],b[0],c[0])),x1=Math.floor(Math.max(a[0],b[0],c[0]))
   const y0=Math.floor(Math.min(a[1],b[1],c[1])),y1=Math.floor(Math.max(a[1],b[1],c[1]))
   const det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
   if(det<=0)throw Error('Superficie local invertida')
   const e=[a,(c[1]-a[1])/det,(a[0]-c[0])/det,(a[1]-b[1])/det,(b[0]-a[0])/det,b[2]-a[2],c[2]-a[2]]
   for(let i=x0;i<=x1;i++)for(let j=y0;j<=y1;j++){
     const q=clave(i,j)
     if(!celdas.has(q))celdas.set(q,[])
     celdas.get(q).push(e)
   }
 }
}
export function local(x,y){
 const c=celdas.get(clave(x,y))
 if(!c)return
 for(const [a,i,j,k,l,m,n]of c){
   const dx=x-a[0],dy=y-a[1],u=i*dx+j*dy,v=k*dx+l*dy
   if(u>=-1e-8&&v>=-1e-8&&u+v<=1.00000001)return a[2]+m*u+n*v
 }
}
