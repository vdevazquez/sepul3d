// Ensayo limitado a pendientes rectas y avance longitudinal continuo. La raíz pertenece a la simulación.
export function superficie(m,t){
 const h=m.contrahuella,z=m.z_inferior,d=m.huella,t0=m.s_inferior,t1=m.s_superior
 if(t<=t0-.138)return z+(t-t0+.138)*(z-105.128)/(t0-.138-87.52)
 if(t>t1+.192)return m.z_superior+(t-t1-.192)*(107.375-m.z_superior)/(92.12-t1-.192)
 if(t<t0)return z
 const j=Math.min(m.n-1,Math.floor((t-t0)/d)),a=t-t0-j*d
 const curva=a<.002?.011-a*3.5:a<.009?.004-(a-.002)*(.004/.007):0.
 return z+h*(j+1)-curva
}
const sat=u=>Math.min(1,Math.max(0,u))
const ease=u=>{const a=sat(u);return a*a*(3-2*a)}
export function compas(m,r,dir,objetivos,t){
 const d=m.huella
 // Mantener la bota en horizontal y su punta fuera de la piedra del escalón siguiente.
 const origen=m.s_inferior+.5*d+Math.min(m.n===9&&dir>0?-.012:-.002,d*.5-.146)
 const progreso=dir*(t-origen)/d
 const alto=j=>m.z_inferior+m.contrahuella*Math.min(m.n,Math.max(0,j+1))
 for(const q of objetivos){
    const pie=q.p.s>0?1:0
    const a=2*Math.floor((progreso-pie+.48)/2)+pie
    const fase=sat((progreso-a-.52)/1.)
    const asc=dir>0?fase:1-fase
    const b=dir>0?a:-a-2
    const destino=b+2*ease((asc-.28)/.61)
    const alza=alto(b)+(alto(b+1)-alto(b))*ease(asc/.305)+(alto(b+2)-alto(b+1))*ease((asc-.225)/.331)
    const referencia=origen+d*destino-dir*.046
    q.z=dir*(t-referencia)+m.k*q.x
    q.yaw=0
    q.vuelo=.055*Math.sin(Math.PI*fase)**2
    q.recta=()=>alza-r.position.y
 }
}
export function sustituirAnclajes(fuente){
 const clave='if(coordinado)ordenarApoyos(padre,tiempo,vel,objetivos);'
 const aplicar='soporte(padre,q.p.pie,tiempo,vel,suelo,q.x,q.z,q.vuelo,q.yaw,ancho,alto,coordinado?q:undefined,manual);'
 if(!fuente.includes(clave)||!fuente.includes(aplicar))throw Error('Revisar el contrato de soporte antes de ensayar')
 return fuente.replace(clave,'if(coordinado&&padre.userData.lecturaRecta)padre.userData.lecturaRecta(padre,objetivos);else '+clave)
 .replace(aplicar,'soporte(padre,q.p.pie,tiempo,vel,q.recta??suelo,q.x,q.z,q.vuelo,q.yaw,ancho,alto,q.recta?undefined:coordinado?q:undefined,q.recta?true:manual);')
}

