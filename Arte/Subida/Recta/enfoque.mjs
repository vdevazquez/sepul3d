// La referencia de este estudio es la rasante ACTIVA, sin imponer ninguna modulación.
export function reservar(techo,eje,config={},izquierda=[]){
 const {extremo:[x0,y0],longitud_eje_m:L,direccion_ascendente:[a,b],normal_positiva:[c,d]}=eje
 const [xg,yg,zg]=techo.origen,dx=techo.paso
 const {rango=4.05,ancho=1.58,piso=.082,amort=.255,altura=1.86,guarda=.255,transicion=.72,paso=.13,desde=85.6}=config
 // Protección geométrica de la banda izquierda, ya presente en el juego.
 const perfiles=[]
 for(const m of izquierda){
   const f=m.puntos,x=f.reduce((q,v)=>q+v[0],0)/f.length,y=f.reduce((q,v)=>q+v[1],0)/f.length
   if(L+(x-x0)*a+(y-y0)*b>98.)continue
   const radio=Math.max(...f.map(([u,v])=>Math.hypot(u-x,v-y)))
   perfiles.push({x,y,radio,z:m.Zsuperior})
 }
 let puntos
 function preparar(cota){
   puntos=[]
   for(let i=0;i<techo.c.length;i++)for(let j=0;j<techo.c[i].length;j++){
     let h=techo.c[i][j]
     if(h<0)continue
     const x=xg+(i+.5)*dx,y=yg+(j+.5)*dx
     const m=L+(x-x0)*a+(y-y0)*b,e=(x-x0)*c+(y-y0)*d
     if(m<desde||m>91.5||e< -3.2||e>-.5)continue
     const vano=zg+h*.01-cota([x,y])
     if(vano>altura)continue
     puntos.push({m,e,vano})
   }
 }
 function anticipar(p,eye,target,endY,fraction,ramaje,cota,T,estado,resguardo,pitch,arm,length){
   const x=p[0],y=p[1],s=L+(x-x0)*a+(y-y0)*b,e=(x-x0)*c+(y-y0)*d
   if(s<80||s>97||e>4.5||e< -5.7)return fraction
   let f=fraction
   let cerca=false
   // Protección amplia junto a las ramas bajas. Deja 1,20 m de brazo siempre
   // que el límite original lo permita. El umbral del juego está en 1,17 m.
   if(ramaje&&rango>0){
     if(!puntos)preparar(cota)
     for(const q of puntos){
        const lateral=(e-q.e)/ancho
        if(Math.abs(lateral)>1.4)continue
        const avance=(s-q.m)/rango
        const limite=piso+Math.max(0,Math.sqrt(avance*avance+lateral*lateral)-amort)
        const luz=Math.max(0,Math.min(1,(-e-.18)*1.43))
        if(limite<f)f=f+Math.min(0,1-luz*(1-limite)-f)
        const {apertura=1.35,anillo=.45,ritmo=.92,centro=.245}=config
        const lat=Math.max(0,Math.abs(e-q.e)-anillo)
        if(centro+ritmo*Math.sqrt((s-q.m)**2+lat**2*apertura**2)<1.21)cerca=true
     }
   }
   const u=target[0]-x,v=target[1]-y,dz=endY-eye
   if(perfiles.length&&Math.max(e,e+u*c+v*d)>1.65){
     const n=Math.ceil(Math.hypot(u,v)/.13)
     const peso=Math.max(0,Math.min(1,(s-81)*.44,(97-s)*.4,(4.5-e)*.66))
     for(let i=1;i<=n;i++){
        const t=i/n
        if(t>f+.13)break
        const h=eye+dz*t,X=x+t*u,Y=y+t*v
        if(e+(u*c+v*d)*t<1.53)continue
        for(const q of perfiles){
           const rx=X-q.x,ry=Y-q.y
           if(Math.abs(rx)>1.32||Math.abs(ry)>1.32)continue
           const plana=Math.max(0,Math.sqrt(rx*rx+ry*ry)-q.radio)
           const alt=Math.max(0,h-q.z)
           const dis=Math.sqrt(plana*plana+alt*alt)
           if(dis>.88)continue
           const d=Math.min(1,Math.max(0,(dis-.31)/.53))
           f=Math.min(f,1-peso*(1-(i-.65)/n)*(1-d))
        }
     }
   }
   // Al mirar cuesta abajo, reservar la salida de la lente sobre la cresta.
   if(guarda>0&&u*a+v*b>0){
     const n=Math.ceil(Math.hypot(u,v)/paso)
     const peso=Math.min(1,Math.max(0,Math.min((s-82)*.5,(97-s)*.5,(4.5-e)*.5,(5.7+e)*.5,(u*a+v*b)*.6)))
     if(peso>0)for(let i=1;i<=n;i++){
       const t=i/n
       if(t>f+.13)break
       const h=eye+dz*t-cota([x+t*u,y+t*v])
       if(h>guarda+transicion)continue
       const desfase=Math.max(0,(h-guarda)/transicion)
       const limite=Math.max(0,(i-.70)/n)
       f=Math.min(f,1-peso*(1-limite)*(1-desfase))
     }
   }
   const {limite=1.2,retoma=6,umbral=1.04,limites=8,acel=1.2,vel=3.6,tau=.18}=config
   f=Math.min(fraction,Math.max(f,limite/length))
   // Excepcionalmente, antes de entrar en una rama baja, comprobar el mismo
   // rayo en las posiciones previstas durante los próximos 180 ms. La regla
   // obliga a respetar el tope de colisión, también al cambiar de sentido.
   if(estado&&T>0){
     const ds=s-estado.s,de=e-estado.e
     if(ramaje&&Math.abs(ds)+Math.abs(de)<.4&&s>84&&s<93.3&&e< -1.11&&e> -3.2&&cerca){
       const vx=(x-estado.x)/T,vy=(y-estado.y)/T
       const valor=Math.hypot(vx,vy)
       const dv=Math.max(0,Math.min(6.5,(valor-estado.v)/T))
       const peso=Math.max(0,Math.min(1,(valor+.07*dv-umbral)/.67))
       if(peso>0){
         const {extra=.048}=config
         let ray=1.21+extra
         for(let j=1;j<=limites;j++){
           const t=tau*j/limites
           const margen=t*vel
           if(margen>=ray)break
           const r=t*(1+.5*t*acel*dv/valor)
           const pp=[x+r*vx,y+r*vy]
           const ojo=eye+cota(pp)-cota(p)
           const propuesta=resguardo.retirar(pp,ojo,[pp[0]+u,pp[1]+v],ojo+dz,1,true,pitch)*length
           ray=Math.min(ray,propuesta+margen)
         }
         const tope=ray-extra
         if(tope<limite){
           const {cierre=4.1}=config
           const recorte=Math.max(limite+(tope-limite)*peso,arm*length-cierre*T)
           f=Math.min(f,recorte/length)
         }
       }
       estado.v=valor
     }else estado.v=0
     estado.s=s;estado.e=e;estado.x=x;estado.y=y
   }
   // El segundo dibujo con dt cero conserva el brazo calculado en el paso.
   f=Math.min(f,arm+retoma*T/length)
   return f
 }
 return {anticipar,puntos:()=>puntos}
}

