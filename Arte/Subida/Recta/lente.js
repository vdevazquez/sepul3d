// Cámara exterior en los últimos metros de la Subida. La rasante y el pretil
// proceden del juego. Un cambio en las hipótesis de la escalera no altera la lente.
import techo from '../Ladera/Techo.json' with {type:'json'}
import izquierda from '../mobiliario_pretil.json' with {type:'json'}
import eje from '../medicion_desembarco.json' with {type:'json'}
const {extremo:[x0,y0],longitud_eje_m:L,direccion_ascendente:[a,b],normal_positiva:[c,d]}=eje
const [xg,yg,zg]=techo.origen,dx=techo.paso
const rango=1.55,ancho=1.15,piso=.082,amort=.255,altura=1.86,guarda=.365,transicion=.72,paso=.13,desde=85.6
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
    const h=techo.c[i][j]
    if(h<0)continue
    const x=xg+(i+.5)*dx,y=yg+(j+.5)*dx
    const m=L+(x-x0)*a+(y-y0)*b,e=(x-x0)*c+(y-y0)*d
    if(m<desde||m>91.5||e< -3.2||e>-.5)continue
    const vano=zg+h*.01-cota([x,y])
    if(vano>altura)continue
    puntos.push({m,e})
  }
}
export function reservarLente(p,eye,target,endY,fraction,ramaje,cota,T,arm,length,primera){
  const x=p[0],y=p[1],s=L+(x-x0)*a+(y-y0)*b,e=(x-x0)*c+(y-y0)*d
  if(s<80||s>97||e>4.5||e< -5.7)return fraction
  let f=fraction
  const u=target[0]-x,v=target[1]-y,dz=endY-eye,axial=u*a+v*b
  // Antes de llegar a una rama baja, estrechar progresivamente el encuadre.
  // Esta reserva sólo entra en la banda derecha cuando se muestran las copas.
  if(ramaje&&e<-.18){
    if(!puntos)preparar(cota)
    const luz=Math.max(0,Math.min(1,(-e-.18)*1.43))
    for(const q of puntos){
       const lateral=(e-q.e)/ancho
       if(Math.abs(lateral)>1.4)continue
       const avance=(s-q.m)/rango
       const limite=piso+Math.max(0,Math.sqrt(avance*avance+lateral*lateral)-amort)
       if(limite<f)f=f+Math.min(0,1-luz*(1-limite)-f)
    }
  }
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
  // Una panorámica con la rueda hacia atrás también puede llevar la lente
  // a ras de suelo si apunta por debajo de la horizontal de los ojos.
  const aproximacion=Math.max(axial*.6,-dz*2.1)
  if(aproximacion>0){
    const n=Math.ceil(Math.hypot(u,v)/paso)
    const peso=Math.min(1,Math.max(0,Math.min((s-82)*.5,(97-s)*.5,(4.5-e)*.5,(5.7+e)*.5,aproximacion)))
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
  // El cierre preventivo deja 1,20 m de brazo siempre que quepan.
  // Las colisiones ya comprobadas en el motor siguen teniendo prioridad.
  const limite=1.2,retoma=6,cierre=6.5
  const minimo=primera?0:arm-cierre*T/length
  f=Math.min(fraction,Math.max(f,limite/length,minimo))
  // El segundo dibujo con dt cero conserva el brazo calculado en el paso.
  return Math.min(f,arm+retoma*T/length)
}
