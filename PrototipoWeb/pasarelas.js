// Las tres rasantes de Ortigales tienen las mismas coordenadas si se
// cruzan en planta. La cota anterior distingue el paso elevado del inferior.
import pares from '../Arte/Villa/Pares/Paso.json' with {type:'json'}
import remates from '../Arte/Villa/Ortigales/Remates.json' with {type:'json'}
import estudio from '../Arte/Villa/Ortigales/Accesos.json' with {type:'json'}
import ejes from '../Arte/Villa/Ortigales/Topografia.json' with {type:'json'}
import {ortigales} from './borde.js'
const [A,U,V]=ejes.ejes_uv
export const planta=([u,v])=>[A[0]+u*U[0]+v*V[0],A[1]+u*U[1]+v*V[1]]
export function local([x,y]){
 const a=x-A[0],b=y-A[1]
 return [a*U[0]+b*U[1],a*V[0]+b*V[1]]
}
export const dentro=([x,y])=>ortigales&&x>6&&x<112&&y>12&&y<119
export const tableros=ortigales?estudio.pasos:[]
export const perfiles=ortigales?estudio.muros:[]
export const nave=pares
export const umbral=pares.escalera
export function bordes(agregar){
 if(ortigales){
    for(const {nombre,puntos,z}of pares.cierres)agregar(puntos,'Alfonso_'+nombre,z)
    // El patio queda por debajo de la escalera. Cerrar el canto del muro
    // solo hasta el intradós, sin impedir la entrada a cota de calle.
    agregar([planta([37.35,-25.34]),planta([39.07,-25.34])],'AV04_apoyo',71.963)
 }
 const borde=(x,y,j,k,id,techo=Infinity,pie=-Infinity)=>agregar([planta([x,y]),planta([j,k])],id,techo,pie)
 if(ortigales)for(const {uvz:[x,y,z],alto} of remates.farolas){
    borde(x-.105,y,x+.105,y,'Ortigales_farola',z+alto,z-.21)
    borde(x,y-.104,x,y+.104,'Ortigales_farola',z+alto,z-.21)
 }
 for(const {tipo,segmentos}of perfiles){
    for(const [x,y,z,t,u,v,h,r]of segmentos){
       // Un tablero pasa por encima de la baranda de la rampa.
       borde(x,y,u,v,'Ortigales_'+tipo,Math.max(t,r,z,h)+.09)
    }
 }
 for(const p of tableros){
    const radio=p.ancho/2,ini=p.v0
    // Bajo los pasos, el corte sigue cerrando el cambio de nivel.
    // Una cápsula que asciende por el tablero sí libra ese cierre.
    const delta=p.arranque==='paso'?.266:.318
    if(p.id==='AV03'){
      borde(p.u-radio,-9,p.u+radio,-9,'AV03_base',73.34)
      borde(75.,-4.91,75.38,-4.91,'AV03_apoyo',73.52)
    }else borde(p.u-radio-.02,ini+delta,p.u+radio+.02,ini+delta,p.id+'_pie',p.rasante[0][1]-.31)
    for(const x of [p.u-radio,p.u+radio]){
      for(let j=1;j<p.rasante.length;j++){
        const [y,z]=p.rasante[j-1],[v,h]=p.rasante[j]
        borde(x,y,x,v,p.id+'_baranda',Math.max(z,h)+1.08,Math.min(z,h)-.24)
      }
    }
 }
}
export function superficiePaso(q,z,base){
 if(!dentro(q))return null
 const [x,y]=local(q)
 if(y< -24.695&&y>=-27.765&&Math.abs(x-umbral.u)<=umbral.ancho*.5){
    const t=umbral.rasante
    let j=1
    while(j<t.length-1&&y<t[j][0])j++
    const [a,h]=t[j-1],[b,k]=t[j]
    const s=h+(k-h)*Math.max(0,Math.min(1,(y-a)/(b-a)))
    const c=y>t[0][0]?base+(s-base)*(1-(y-t[0][0])/.099):s
    return Math.abs(c-z)<.31?{id:umbral.id,z:c}:null
 }
 if(y< -16.57||y> -.37)return null
 for(const p of tableros){
   if(Math.abs(x-p.u)>p.ancho*.5||y<p.v0-.142||y>p.v1+.07)continue
   const f=p.rasante
   let i=1
   while(i<f.length-1&&y>f[i][0])i++
   const [u,a]=f[i-1],[v,b]=f[i]
   const h=a+(b-a)*Math.max(0,Math.min(1,(y-u)/(v-u)))
   // En el arranque se acompasa el pie con la pendiente transversal de la acera.
   const c=y<p.v0?base+(h-base)*(1+(y-p.v0)/.142):h
   return Math.abs(c-z)<.31?{id:p.id,z:c}:null
 }
 return null
}
const xz=(x,z)=>Math.atan2(x,z)
const hacia=(u,v)=>xz(U[0]*u+V[0]*v,U[1]*u+V[1]*v)
const puesto=(t,c,r,d,a,p,h,b)=>[t,planta(c),r,d,hacia(...a)*180/Math.PI,planta(p),hacia(...h),b]
export const puestos=ortigales?[
 puesto('Plaza de Ortigales',[29.3,4],78,50,[.43,-1],[61.28,3.54],[-1,-.024],.085),
 puesto('Alfonso VI · Pasarelas',[38.5,-11.285],54,57,[-.72,1],[68.67561,-18.534],[-.81526,.57875],-.044),
 puesto('Ortigales · Paso inferior',[24.05,-12.49],42,58,[.2,1],[1.5,-12.54],[1,.002],.20),
 puesto('Ortigales · Rampa',[31.1,-14.92],77,45,[.37,1],[4.72,-15.10],[1,.009],.17),
 puesto('Alfonso VI · Acceso 23',[3.415,-13.21],27,58,[-.47,1],[3.415,-16.625],[0,1],.21),
 puesto('Alfonso VI · Acceso 7',[54.29,-13.26],28,62,[-.562,1],[54.29,-14.815],[0,1],.21),
 puesto('Alfonso VI · Acceso 3',[75.28,-6.43],35,54,[-1,.295],[75.16,-14.13],[0,1],.05),
 puesto('El Vado · Testero',[88.28,3.8],50,38,[-1,.1],[103.735,1.198],[-1,.2265],-.092),
 puesto('Alfonso VI 2 · Arcos',[48.4,-27.51],36,47,[-.518,-1],[64.805,-18.796],[-.782,-.623],-.075),
 puesto('Alfonso VI 4 · Escalera',[40.176,-27.69],27,48,[-.24,-1],[44.955,-18.554],[-.319,-.948],.033),
 puesto('Alfonso VI 6 · Taller',[14.155,-28.39],36,41,[.71,-.94],[6.104,-23.752],[.725,-.689],.077),
 puesto('Alfonso VI · Acceso 4',[38.21,-25.53],17,53,[-.56,-1],[38.207,-21.755],[0,-1],.159),
 puesto('Alfonso VI · Portón 6',[12.498,-29.417],17,48,[.655,-.707],[8.65,-25.178],[.66943,-.742875],.065),
 puesto('Alfonso VI 6 · Costado',[9.97,-33.145],24,55,[.221,-.93],[9.551,-26.387],[.036,-1],.005),
 puesto('Alfonso VI 2 · Garaje',[56.433,-28.65],22,51,[-.39,-1],[56.757,-24.355],[-.377,-.927],.043)
]:[]
export function rotulo(p,nivel){
 if(!dentro(p))return
 const [u,v]=local(p)
 if(nivel?.id?.startsWith('AV'))return 'Alfonso VI · Acceso '+Number(nivel.id.slice(2))
 if(u>6&&u<=70.6&&v>=-25.465&&v<-17.24||u>=-5.8&&u<65.6&&v>=-17.24&&v<=-14.04)return 'Calle de Alfonso VI'
 if(u>7.433&&u<12.322&&v<=-30.68&&v> -39.989)return 'Alfonso VI 6 · Costado'
 if(u>6&&u<14.23&&v< -25.465&&v>-30.68)return 'Alfonso VI 6 · Taller'
 if(u>53.13&&u<60.14&&v< -25.465&&v>-34.2)return 'Alfonso VI 2 · Vado'
 if(u>=-5.8&&u<65.6&&v>.04&&v<(u<38.6?6.28:10.4))return 'Plaza de Ortigales'
 if(u>=-5.84&&u<65.57&&v> -14.04&&v< -10.6)return 'Ortigales'
}
