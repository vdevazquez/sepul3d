// Interfaz experimental. Construcción explícita con las medidas y la hipótesis elegidas.
// Sin tocar height(), el avance, la colisión, la red de calles ni las partidas.
import {superficie}from'./compas.mjs'

export function escaleraAlta(eje,m,taller){
 const {extremo:[x0,y0],longitud_eje_m:L,direccion_ascendente:[a,b],normal_positiva:[c,d]}=eje
 const [tmin,tmax]=taller.extremos_t,[emin,emax]=taller.extremos_e
 const {n,k,s_inferior:t0,s_superior:t1,huella:h,contrahuella:r,z_inferior:z0}=m
 if(!Number.isInteger(n)||n<9||n>11||!Number.isFinite(k)||k!==taller.k||
    Math.abs(t0+(n-1)*h-t1)>.00001||Math.abs(z0+n*r-m.z_superior)>.00001||
    Math.abs(a*a+b*b-1)+Math.abs(c*c+d*d-1)+Math.abs(a*c+b*d)>1.e-6){
     throw Error('Revisar el módulo, su proyección y la geometría del tramo recto.')
 }
 const A=a-k*c,B=b-k*d
 const rumbo=Math.atan2(a,b)
 function proyectar(p){
    const x=p[0]-x0,y=p[1]-y0
    const e=x*c+y*d,t=L+x*A+y*B
    const dentro=e>=emin&&e<=emax&&t>=tmin&&t<=tmax
    const regular=dentro&&t>=t0+.22&&t<=t1-.22
    const nivel=t<t0?0:Math.min(n,Math.floor((t-t0)/h)+1)
    const inicio=nivel===0?tmin:t0+(nivel-1)*h
    const final=nivel===n?tmax:t0+nivel*h
    return {s:t+k*e,e,t,dentro,regular,nivel,inicio,final,z:dentro?superficie(m,t):null}
 }
 function mundo(t,e){
    const s=t+k*e-L
    return [x0+s*a+e*c,y0+s*b+e*d]
 }
 function cota(p){
    const x=p[0]-x0,y=p[1]-y0
    const e=x*c+y*d,t=L+x*A+y*B
    return e<emin||e>emax||t<tmin||t>tmax?null:superficie(m,t)
 }
 // El signo de la coordenada z local de un pie es negativo hacia delante.
 // Devuelve una cota relativa al origen de la figura. Fuera del paño usa
 // la función local del juego, que ya proporciona ese mismo convenio.
 function apoyoLocal(p,yaw,raizZ,anterior){
    const cos=Math.cos(yaw),sen=Math.sin(yaw)
    const {t,e}=proyectar(p)
    const tx=A*cos-B*sen,tz=-A*sen-B*cos
    const ex=c*cos-d*sen,ez=-c*sen-d*cos
    const suelo=(x,z)=>{
       const q=t+x*tx+z*tz,banda=e+x*ex+z*ez
       return banda<emin||banda>emax||q<tmin||q>tmax?anterior(x,z):superficie(m,q)-raizZ
    }
    suelo.recta={t,e,tx,tz,ex,ez,m,tmin,tmax,emin,emax,raizZ}
    return suelo
 }
 return Object.freeze({m,rumbo,tmin,tmax,emin,emax,proyectar,mundo,cota,apoyoLocal})
}

