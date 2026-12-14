// Carrera manual en la franja alta identificada en El Salvador. Distancia en metros.
// La rasante procede de height. No depende del número de contrahuellas del estudio.
const suave=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
export function carreraAlta(eje,altura,p,dir,v,normal,maxima,op={}){
 const {subir=1.15,bajar=1.36}=op
 if(v<=Math.min(subir,bajar)||p[0]<-64||p[0]>-49||p[1]<31||p[1]>45)return v
 const {extremo:[x,y],longitud_eje_m:L,direccion_ascendente:[a,b],normal_positiva:[c,d]}=eje
 const k=.12913951,u=p[0]-x,w=p[1]-y
 const e=u*c+w*d,s=L+u*a+w*b,t=s-k*e
 if(t<84.66||t>94.68||e< -5.38||e>6.04)return v
 const dx=Math.sin(dir),dy=Math.cos(dir)
 const de=dx*c+dy*d,dt=dx*a+dy*b-k*de
 const {frenada=3.45,primero=.235,segundo=.435,guarda=.53}=op
 let limite=v
 // Secciones fijas. El intervalo de 40 cm se proyecta en el sentido del apoyo
 // pedido. Las mismas cotas se consultan antes y después de pasar por él.
 const longitudinal=Math.abs(dt)>=Math.abs(de)
 const base=longitudinal?87.92:-2.325
 const fin=longitudinal?91.44:3.026
 const partes=longitudinal?18:26
 for(let i=0;i<=partes;i++){
   const fija=base+(fin-base)*i/partes
   const h=longitudinal?(fija-t)/dt:(fija-e)/de
   const T=t+dt*h,E=e+de*h
   if(T<87.91999||T>91.44001||E< -2.32501||E>3.02601)continue
   const distancia=Math.max(0,Math.abs(h)-guarda)
   const espacio=distancia<.16?distancia*distancia/.32:distancia-.08
   if(Math.min(subir,bajar)**2+2*frenada*espacio>=limite*limite)continue
   const A=altura([p[0]+(h-.20)*dx,p[1]+(h-.20)*dy])
   const B=altura([p[0]+(h+.20)*dx,p[1]+(h+.20)*dy])
   const pendiente=Math.abs(B-A)/.40
   const umbral=Math.min(normal,B>=A?subir:bajar)
   const local=maxima-(maxima-umbral)*suave((pendiente-primero)/(segundo-primero))
   limite=Math.min(limite,Math.sqrt(local*local+2*frenada*espacio))
 }
 // La ayuda preexistente en el lateral izquierdo termina en S 87,85.
 // En bajada, evitar un breve impulso entre el fin del quiebro y esa ayuda.
 if(s>87.10&&s<89.15&&e>1.12&&e<2.20&&dt<-.60){
   const previo=Math.abs(altura([p[0]-dx*.68,p[1]-dy*.68])-altura([p[0]-dx*1.6,p[1]-dy*1.6]))/.92
   const peso=suave(Math.min((89.15-s)/.58,(s-87.10)/.24,(2.20-e)/.35,(-dt-.60)/.30,(previo-.18)/.21))
   limite=Math.min(limite,maxima-(maxima-normal)*peso)
 }
 return limite
}
