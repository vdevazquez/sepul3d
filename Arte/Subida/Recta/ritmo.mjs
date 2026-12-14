// Experimento en métricas del eje de El Salvador. Solo sobre una copia del motor.
export function ritmoDeLlegada(eje,segmento,opciones={}){
 const {extremo:[x0,y0],longitud_eje_m:L,direccion_ascendente:[a,b],normal_positiva:[c,d]}=eje
 const {k,inferior,superior,izquierda,derecha}=segmento
 const tx=a-k*c,ty=b-k*d
 const {normal=.35,rapida=.65,frenada=3.0,guarda=.14,rampa=.19,ala=.14}=opciones
 function cuadro(p){
    const x=p[0]-x0,y=p[1]-y0
    return {t:L+x*tx+y*ty,e:x*c+y*d}
 }
 function limitar(p,dir,v,correr){
   if(v<=normal||Math.abs(p[0]-x0)>13||Math.abs(p[1]-y0)>11)return v
   const {t,e}=cuadro(p)
   const z=Math.max(0,inferior-t,t-superior)-guarda
   if(z>3.4)return v
   const avance=Math.sin(dir),fondo=Math.cos(dir)
   const u=tx*avance+ty*fondo,w=c*avance+d*fondo
   const longitudinal=Math.abs(u),lateral=Math.abs(w)
   // Si se aproxima de lado, empezar a frenar antes de poner un pie en la banda.
   // Al transitar en paralelo y fuera de ella se deja libre el paso.
   const lado=Math.max(0,e-izquierda,derecha-e)
   const distanciaLateral=lado>ala?(lado-ala)/Math.max(lateral,.018):0
   const delante=Math.max(0,z)/Math.max(.09,longitudinal)
   const distancia=Math.max(delante,distanciaLateral)
   if(distancia>3.4)return v
   const suavizada=distancia<rampa?distancia*distancia/(2*rampa):distancia-.5*rampa
   const objetivo=correr?rapida:normal
   return Math.min(v,Math.sqrt(objetivo*objetivo+2*frenada*suavizada))
 }
 return Object.freeze({limitar,cuadro})
}

