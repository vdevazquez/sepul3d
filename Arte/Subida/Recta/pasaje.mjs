// Enlace de ensayo entre el controlador general y la sección recta de diez módulos.
// Las raíces, colisiones y estados de misión permanecen en la rasante continua.
import {planCentral} from './enlace.mjs'
import {superficie} from './compas.mjs'
const sat=u=>Math.min(1,Math.max(0,u))
const suave=u=>{const t=sat(u);return t*t*(3-2*t)}
const mezcla=(a,b,u)=>a+(b-a)*u
const distancia=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z)
const menos=(p,q)=>Math.atan2(Math.sin(p-q),Math.cos(p-q))
const dosPI=2*Math.PI
function objetivo(m,t,dir){
 const inicio=m.s_inferior+.5*m.huella+Math.min(-.002,m.huella*.5-.146)
 const fase=dir>0?.862:.48
 const progreso=dir*(t-inicio)/m.huella+fase
 return {inicio,fase,progreso}
}
const inv=(b,t,e)=>{
 const det=b.tx*b.ez-b.tz*b.ex
 return {x:(t*b.ez-e*b.tz)/det,z:(e*b.tx-t*b.ex)/det}
}
function anclar(e,q){
 const X=e.X+q.x*e.co+q.z*e.si,Z=e.Z+q.z*e.co-q.x*e.si
 Object.assign(q.ancla,{X,Z,a:e.a+q.yaw})
 Object.assign(q.antes,q.ancla)
 q.enAire=false;q.cruzando=false;q.llega=false;q.asienta=false;q.origen=false
 q.talon=0;q.anclado=false
}
function calcular(b,q,dir){
 const dt=q.x*b.tx+q.z*b.tz,de=q.x*b.ex+q.z*b.ez
 return {t:b.t+dt,e:b.e+de,yaw:q.yaw,vuelo:q.vuelo,talon:q.talon}
}
function entrada(e,pies,b,dir,paso,primera){
 // Conservar la planta que ya recibe el peso y acomodar el pie libre primero.
 const izquierda=pies[0].s
 const suelto=pies[0].vuelo>pies[1].vuelo?izquierda:pies[0].vuelo<pies[1].vuelo?-izquierda:
    pies[0].z>pies[1].z?izquierda:-izquierda
 return {dir,desde:paso.progreso,primera,suelto,paridad:((primera%2+2)%2)===(suelto>0?1:0)?1:-1,
         pies:pies.map(q=>calcular(b,q,dir))}
}
function ajustar(e,raiz,pies,opt){
 const b=e.suelo.recta,{t,m}=b
 const dir=-Math.sign(b.tz)
 const {s_inferior:t0,s_superior:t1,huella:h}=m
 // En el corte sincronizado se recoge el primer pie 0,94 m antes de la arista
 // de abajo. En descenso se prepara la planta a 1,48 m de la superior.
 const {entraBaja=.94,entraAlta=1.48,finBaja=3,finAlta=11}=opt
 const paso=objetivo(m,t,dir)
 const p=paso.progreso
 const enZona=t>t0-entraBaja&&t<t1+entraAlta&&b.e>b.emin+.22&&b.e<b.emax-.22
 const marcha=dir!==0&&Math.abs(b.ez)<=.12&&e.frontal>.03
 if(!e.continua||e.tramoAlto?.dir!==dir)e.tramoAlto=null
 if(!enZona||!marcha){e.tramoAlto=null;return}
 // El avance se mide en huellas, la altura local sigue los contactos reales.
 const salir=dir>0?finAlta:finBaja
 const primero=dir>0?-2:-11
 if(!e.tramoAlto){
   if(p>=salir-.25)return
   const nuevo=p<primero-.29?primero:null
   e.tramoAlto=entrada(e,pies,b,dir,paso,nuevo)
 }
 const activo=e.tramoAlto
 const sol=planCentral({...e,suelo:{recta:{...b,tmin:-Infinity,tmax:Infinity}}},raiz,pies,{margen:-3})
 if(!sol)return
 const siguiente=activo.primera
 const arranque=siguiente!==null&&p<siguiente+1
 const fase=(p+(activo.paridad<0?1:0))*.5
 e.fase=fase-Math.floor(fase)
 const suaveY=.858-.091*Math.abs(e.pendiente)
 if(dir<0){
   // La pierna que baja no puede alargarse una contrahuella al final del vuelo.
   // Preparar el descenso de la pelvis antes de que el talón alcance la arista.
   const {pelvis=.811,comienzo=.21,llegada=.889}=opt
   const j=Math.floor(p)
   const z=i=>m.z_inferior+m.contrahuella*Math.min(m.n,Math.max(0,1-i))
   const referencia=mezcla(z(j),z(j+1),suave((p-j-comienzo)/(llegada-comienzo)))
   const peso=Math.min(suave((t-t0+.58)/.46),suave((t1+.85-t)/.52))
   e.alturaRecta=mezcla(suaveY,referencia+pelvis-b.raizZ,peso)
 }else if(sol.alturaRecta!==undefined){
   const f=Math.min(suave((t-t0+.34)/.32),suave((t1+.38-t)/.32))
   e.alturaRecta=mezcla(suaveY,sol.alturaRecta,f)
 }
 for(const [j,q]of pies.entries()){
    const n=sol.pies.find(a=>a.s===q.s*activo.paridad)
    const ajuste=-dir*(q.s-n.s)*.096
    const corregir=inv(b,0,ajuste)
    const x=n.x+corregir.x,z=n.z+corregir.z
    const base=(u,v)=>n.recta(u-corregir.x,v-corregir.z)
    const numero=q.s===activo.suelto?0:1
    let giroInicio=0
    if(arranque&&p<siguiente+numero){
      const inicio=numero===0?activo.desde:siguiente
      const u=sat((p-inicio)/(siguiente+numero-inicio))
      const a=activo.pies[j]
      const ancla=inv(b,a.t-t,a.e-b.e)
      const destino=paso.inicio+dir*(siguiente+numero)*h-dir*.046
      const donde=inv(b,destino-t,-dir*q.s*.096)
      const f=suave(u)
      q.x=mezcla(ancla.x,donde.x,f)
      q.z=mezcla(ancla.z,donde.z,f)
      q.yaw=a.yaw+menos(n.yaw,a.yaw)*f
      q.vuelo=a.vuelo*(1-f)+Math.min(.068,.032+.048*distancia(ancla,donde))*Math.sin(Math.PI*u)**2
      // Conservar la rodadura que estaba terminando sobre el firme continuo.
      // Forzar el talón al plano en una sola muestra extendía la rodilla.
      giroInicio=a.talon*(1-suave(u/(opt.transferir??.91)))
      q.recta=Math.abs(giroInicio)>.00001?null:e.suelo.acceso
    }else{
      q.x=x;q.z=z;q.yaw=n.yaw;q.vuelo=n.vuelo
      const centro=t+x*b.tx+z*b.tz
      if(centro<t0-.035||centro>t1+.035){
        const plano=centro<t0?m.z_inferior:m.z_superior
        q.recta=(u,v)=>base(u,v)+(e.suelo.acceso(u,v)+b.raizZ-plano)
      }else q.recta=base
    }
    anclar(e,q)
    q.talon=giroInicio
 }
 if(p>=salir){
    e.fase=(salir+(activo.paridad<0?1:0))%2*.5
    e.tramoAlto=null
 }
 return {dir,arranque,p,fin:p>=salir}
}
export function aproximar(tramo,p,yaw,z,anterior,opt={}){
 const b=tramo.apoyoLocal(p,yaw,z,anterior).recta
 const {m,t,e,emin,emax,tmin,tmax,tx,tz,ex,ez}=b
 const {s_inferior:t0,s_superior:t1}=m
 const {pie=.138,cabeza=.192}=opt
 // Fundir solo en los dos encuentros. Ninguna contrahuella se interpola.
 function local(x,u,exterior){
   const a=t+x*tx+u*tz,r=e+x*ex+u*ez
   if(a<tmin||a>tmax||r<emin||r>emax)return anterior(x,u)
   if(a<t0)return mezcla(anterior(x,u),m.z_inferior-z,suave((a-tmin)/(t0-pie-tmin)))
   if(a>t1)return mezcla(anterior(x,u),m.z_superior-z,suave((tmax-a)/(tmax-t1-cabeza)))
   if(exterior)return (a<.5*(t0+t1)?m.z_inferior:m.z_superior)-z
   return superficie(m,a)-z
 }
 const suelo=(x,u)=>local(x,u,false)
 suelo.acceso=(x,u)=>local(x,u,true)
 suelo.recta=b
 suelo.escalera=(e,r,q)=>{suelo.estudio=ajustar(e,r,q,opt)}
 return suelo
}
