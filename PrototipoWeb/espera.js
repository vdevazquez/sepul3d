/** Pausas de acción. Los instantes son locales al gesto.
 * La mirada llega antes que el giro del pecho. Las manos de la fila conservan
 * el objeto que ya trae cada figura. Al devolver la pose se recuperan también
 * sus ángulos originales. */
export function intencion(actor,t) {
    const {sin,cos,min,max}=Math
    const fase=(x,a,b)=>{
        const u=max(0,min(1,(x-a)/(b-a)))
        return u*u*(3-2*u)
    }
    const pulso=(x,a,b,c,d)=>fase(x,a,b)*(1-fase(x,c,d))
    const id=typeof actor==='number'?actor:actor==='ines'?9:actor==='sol'?4:actor==='elvira'?0:
        Array.from(actor).reduce((a,c)=>a+c.charCodeAt(0),0)%13
    const indice=typeof actor==='number'
    const reloj=indice?t+3.465*id:t+1.878*(actor==='ines'||actor==='elvira'?0:id)
    const s=reloj%(16.24+.32*id)
    const p=(reloj+1.57)%(10.43+.389*id)
    const peso=2*pulso(p,.24,1.9,5.424,6.998)-1
    const duda=pulso(s,.54,1.55,3.54,4.522)
    const vistazo=pulso(s,.23,.69,3.25,4.297)
    const frente=pulso(s,4.232,4.783,6.12,6.659)
    const lado=pulso(s,6.40,6.935,8.398,8.926)
    const atencion=actor==='ines'?-.51*vistazo+.872*lado:
        (id%2?1:-1)*(.68*vistazo-.91*lado+.31*frente)
    const pensar=duda
    const pregunta=actor==='ines'?pulso(s,4.83,5.399,6.08,6.992):0
    const descanso=sin(reloj*1.611)+.251*sin(reloj*2.88)
    const pausa=pulso(s,10.64,11.356,12.213,12.984)
    return {t,pensar,peso,atencion,pregunta,descanso,pausa,frente,vistazo}
}

export function vigilia(actor,id) {
    const t=actor.getObjectByName('Jubón, manto y cinto')
    const h=actor.getObjectByName('Cabeza y tocado')
    const brazos=t.children.filter(o=>o.name==='Manga').map(o=>[o,o.getObjectByName('Antebrazo y mano')])
    const bolsa=actor.getObjectByName('Puesto · bolsa')
    const elementos=[t,h,...brazos.flat()]
    const fila=typeof id==='number'
    const {sin,cos,min,max,sqrt,PI}=Math
    const V=(...q)=>new t.position.constructor(...q)
    const Q=()=>new t.quaternion.constructor()
    const base=V(0,-1,0),palma=V(0,-.287,-.008),largo=palma.length(),eje=palma.normalize()
    let guardado
    function alcanzar(i,x,y,z,u,fuera=.42,fondo=.47){
        if(!u)return
        const [A,B]=brazos[i],s=i?1:-1
        const objetivo=V(0,-.287,-.008).applyQuaternion(B.quaternion).add(B.position).applyQuaternion(A.quaternion)
        objetivo.add(A.position).lerp(V(x,y,z),u).sub(A.position)
        const d=max(.04,min(.285+largo-.0007,objetivo.length()))
        const normal=objetivo.normalize()
        const h=(.285**2-largo**2+d*d)/(2*d)
        const r=sqrt(max(0,.285**2-h*h))
        const codo=V(s*fuera,-1,fondo)
        codo.addScaledVector(normal,-normal.dot(codo)).normalize().multiplyScalar(r).addScaledVector(normal,h)
        const q=Q().setFromUnitVectors(base,codo.clone().normalize())
        A.quaternion.slerp(q,min(1,5*u))
        const ultimo=Q().setFromUnitVectors(eje,normal.multiplyScalar(d).sub(codo).normalize())
        B.quaternion.slerp(q.clone().invert().multiply(ultimo),min(1,5*u))
    }
    function presentar(segundos,{velocidad=0,turno=0,suave=1,marcha=0,habla=0}={}){
        restaurar()
        guardado=elementos.map(o=>[o,o.position.clone(),o.quaternion.clone()])
        const a=intencion(id,segundos)
        const f=max(0,min(1,1-marcha,1-Math.abs(velocidad)/.47))
        if(f===0)return
        const {pensar,peso,atencion,descanso,pausa,frente,vistazo}=a
        t.position.x+=.018*peso*f
        t.position.z-=.008*pensar*f
        t.rotation.z+=.032*peso*f
        t.rotation.y+=(.091*atencion+.006*descanso)*f
        t.rotation.x+=(-.047*pensar+.009*descanso-.033*pausa)*f
        h.position.y-=.008*f
        h.rotation.x+=(-.104*vistazo+.042*frente-.026*descanso-.092*pausa)*f
        h.rotation.z+=(-.051*peso+.017*descanso)*f
        h.rotation.y+=(.184*atencion+.041*descanso)*f*suave
        if(bolsa){
            const q=bolsa.position
            const u=f*max(pensar,.31*turno+.68*habla)
            alcanzar(1,q.x+.085+.007*sin(segundos*4.565),q.y+.053+.006*cos(segundos*5.34),q.z-.008,u,.41,.42)
        }else if(!fila&&id!=='sancha'){
            const derecho=id==='domingo'||id==='martin'||id==='vecina'
            const mano=derecho?1:0,s=derecho?1:-1
            const manoLibre=max(pensar,turno)
            alcanzar(mano,s*(.184-.051*manoLibre),.023+.133*manoLibre+.035*turno,-.168-.061*manoLibre-.065*turno,.90*f)
            alcanzar(1-mano,-s*.245,-.118+.02*peso,-.105-.026*descanso,.72*f)
        }
        actor.updateWorldMatrix(true,true)
        return a
    }
    function restaurar(){
        if(!guardado)return
        for(const [o,p,q] of guardado){o.position.copy(p);o.quaternion.copy(q)}
        actor.updateWorldMatrix(true,true)
        guardado=null
    }
    return {presentar,restaurar,liberar:restaurar}
}
