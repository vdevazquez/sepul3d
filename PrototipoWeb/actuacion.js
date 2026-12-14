/** Intención, mirada y vestuario de las figuras.
 * Preparar tras actualizarRamal y antes de actualizar la maniobra de carga.
 * El invocador recupera la pose de simulación en el finally del dibujo.
 * reloj es el tiempo visual continuo. segundos parte de cero con cada réplica.
 */
import {vestuario} from './vestuario.js'
import {intencion,vigilia} from './espera.js'

const {sin,cos,min,max,hypot,atan2,asin}=Math
const limitar=(v,a=0,b=1)=>max(a,min(v,b))
function fase(x,a,b){
    const t=limitar((x-a)/(b-a))
    return t*t*(3-2*t)
}
const pulso=(x,a,b,c,d)=>fase(x,a,b)*(1-fase(x,c,d))
const historial=new WeakMap()
const vestidas=new Set(['elvira','sol','ines'])
const personas=['elvira','sol','ines','domingo','sancha','lope','martin','yusuf',
    'fila0','fila1','fila2','fila3','fila4','fila5','fila6','paso0','paso1']

function papel(actor,id){
    const nombre=id.startsWith('fila')?+id.slice(-1):id.startsWith('paso')?
        id==='paso0'?'vecino':'vecina':id
    const estudio=vestidas.has(id)?vestuario(actor,{papel:id}):vigilia(actor,nombre)
    if(id==='fila0'){
        const gesto=estudio,paño=vestuario(actor,{papel:id})
        const envoltura={
            presentar(t,opciones){
                gesto.presentar(t,opciones)
                paño.presentar({t,pregunta:opciones.turno,escucha:opciones.habla})
            },
            restaurar(){paño.restaurar();gesto.restaurar()},
            liberar(){paño.liberar();gesto.liberar()}
        }
        return {actor,id,estudio:envoltura,cabeza:actor.getObjectByName('Cabeza y tocado')}
    }
    return {actor,id,estudio,cabeza:actor.getObjectByName('Cabeza y tocado')}
}

function mirar(a,b,grado,asentir,ojos){
    if(grado<=0||!a||(!b&&!ojos))return
    const c=a.cabeza
    const q=ojos?.clone()??b.cabeza.localToWorld(c.position.clone().set(0,b.id==='elvira'?.015:.020,-.087))
    const d=c.parent.worldToLocal(q).sub(c.position).normalize()
    const yaw=atan2(-d.x,-d.z)
    // Girar cara y cuello dentro de su arco incluso cuando se empieza la
    // conversación dando la espalda. Los pies y el ramal conservan sus ejes.
    const orientacion=limitar(yaw,-.84,.84)
    const pendiente=limitar(asin(limitar(d.y,-1,1))+asentir,-.27,.30)
    const giro=c.rotation.clone().set(pendiente,orientacion,c.rotation.z,'YXZ')
    c.quaternion.slerp(c.quaternion.clone().setFromEuler(giro),grado)
    c.updateWorldMatrix(true,false)
}

function presencia(stage,w){
    let h=historial.get(stage)
    if(!h){
        h={elenco:new Map()}
        historial.set(stage,h)
    }
    h.restaurar?.()
    if(h.mundo!==w){
        h.dialogo=null
        h.otros=new Map()
        h.cambio=h.voz=h.giro=null
        for(const a of h.elenco.values())a.relojBrazo=undefined
        h.mundo=w
    }
    return h
}

// En la charla la arriera pregunta primero. Sol responde tras tomar aire,
// e Inés se vuelve desde el trabajo al oír la pregunta. Una réplica que se
// deja abierta conserva la atención sin repetir el gesto de los brazos.
function despedir(q,reloj){
    if(!q||reloj<q.inicio)return
    const f=1-fase(reloj-q.inicio,0,.29)
    if(!f)return
    const postura={}
    for(const k in q.postura)postura[k]=f*q.postura[k]
    return postura
}
function parlamento(h,id,t,reloj){
    if(id&&personas.includes(id)&&id!=='elvira'){
        const antes=h.dialogo
        const misma=antes&&antes.id===id&&reloj>=antes.reloj
        const cambia=misma&&(t+.000001<antes.t||antes.salida!==undefined)
        // Al pasar directamente de un testimonio a otro, la persona
        // anterior acaba de bajar la mano y Elvira traslada su atención.
        if(antes&&!misma&&reloj>=antes.reloj){
            h.otros.set(antes.id,{inicio:reloj,postura:antes.postura})
            h.cambio={inicio:reloj,voz:h.voz,giro:h.giro,lugar:h.lugar}
        }
        const retomar=despedir(h.otros.get(id),reloj)
        h.otros.delete(id)
        const enlace=cambia||retomar?{inicio:reloj,postura:retomar??antes.postura}:misma?antes.enlace:null
        h.dialogo={id,t,reloj,enlace,entrada:misma?antes.entrada:reloj-t,intensidad:1}
    }else if(h.dialogo){
        const q=h.dialogo
        if(q.salida===undefined){
            q.salida=reloj
            q.vuelta={voz:h.voz,lugar:h.lugar,giro:h.giro}
            h.cambio=null
        }
        const u=limitar((reloj-q.salida)/.25),r=.137
        // En una vuelta muy breve al reposo el tramo central a velocidad
        // constante reduce el pico de giro de la cabeza al cerrar el panel.
        q.intensidad=1-(u<r?.5*u*u/r:u>1-r?1-r-.5*(1-u)**2/r:u-r*.5)/(1-r)
        if(q.intensidad<=0||reloj<q.salida)h.dialogo=null
    }
    const q=h.dialogo
    if(!q){
        h.otros.clear()
        h.cambio=h.voz=h.giro=null
        return
    }
    const u=q.t,f=q.intensidad
    const cerca=f*fase(reloj-q.entrada,0,.28)
    const pregunta=f*pulso(u,.12,.66,1.027,1.51)
    const escuchaSol=f*pulso(u,0,.33,1.15,1.59)
    const respuesta=f*pulso(u,1.59,2.214,3.012,3.79)
    const escuchaElvira=f*pulso(u,1.29,1.74,3.53,4.26)
    const pausa=f*fase(u,4.26,4.78)
    const cavilacion=pulso((u-4.26)%7.24,2.84,3.11,3.26,3.73)*pausa
    const valores={pregunta,escuchaSol,respuesta,escuchaElvira,cerca,
        tonoA:-.039*f*pulso(u,2.78,2.94,3.01,3.21)+.018*pregunta-.035*cavilacion,
        tonoB:-.048*f*pulso(u,1.04,1.22,1.26,1.53)+.019*respuesta-.021*cavilacion}
    // Una nueva línea dirigida a la misma persona conserva el contacto
    // visual. Las manos terminan el movimiento anterior sin saltar al origen.
    if(q.enlace){
        const a=fase(reloj-q.enlace.inicio,0,.24)
        if(a>=1)q.enlace=null
        else for(const k in valores)valores[k]+=(q.enlace.postura[k]*f-valores[k])*(1-a)
    }
    q.postura=valores
    const voz=h.voz={...valores}
    if(h.cambio){
        const x=fase(reloj-h.cambio.inicio,0,.31)
        if(x>=1||reloj<h.cambio.inicio)h.cambio=null
        else{
            h.cambio.resto=1-x
            for(const k in voz)voz[k]+=(h.cambio.voz[k]-voz[k])*(1-x)
        }
    }
    if(q.vuelta)for(const k in voz)voz[k]=q.vuelta.voz[k]*f
    const otros=new Map()
    for(const [id,d] of h.otros){
        const s=despedir(d,reloj)
        if(s)otros.set(id,s)
        else h.otros.delete(id)
    }
    return {id:q.id,...valores,voz,otros,vuelta:q.vuelta,salida:q.intensidad}
}
function anudar(stage,h,deshacer){
    const actor=stage.porte?.inspeccion.actor
    if(h.porte&&h.porte.actor!==actor){
        h.porte.estudio.liberar()
        h.porte=null
    }
    if(!actor)return false
    const {estudio}=h.porte??=papel(actor,'elvira')
    const original=actor.userData.porte
    // El trazado de cada pase de ajuste debe ver ya la palma de la prenda.
    actor.userData.porte=o=>{
        estudio.restaurar()
        original(o)
        estudio.presentar({ramal:true,porte:o,t:o.tiempo,velocidad:0,suelo:o.suelo})
    }
    deshacer.push(()=>{
        actor.userData.porte=original
        estudio.restaurar()
    })
    return true
}

// El paso se acelera en los pies antes de que la mano suelte la correa.
// Al frenar, el hombro termina de recoger el brazo sin brusquedad.
function soltarCorrea(a,objetivo,reloj){
    const dt=reloj-a.relojBrazo
    a.relojBrazo=reloj
    if(!(dt>=0&&dt<.32))return a.impulso=objetivo
    const anterior=a.impulso
    return a.impulso=limitar(objetivo,anterior-1.94*dt,anterior+2.85*dt)
}
export function prepararActores(stage,w,config=stage.actuacion){
    const h=presencia(stage,w)
    const deshacer=[]
    const restaurar=()=>{
        for(let i=deshacer.length-1;i>=0;i--)deshacer[i]()
        deshacer.length=0
        h.restaurar=null
    }
    h.restaurar=restaurar
    try{
        const {nodes}=stage,d=w.data
        const suave=stage.opt?.gentle?.43:1
        const reloj=config?.reloj??d.t
        const charla=parlamento(h,config?.dialogo,config?.segundos??0,reloj)
        if(anudar(stage,h,deshacer))return restaurar
        const mano=stage.gestoRamal
        const retenida=!!d.s.ramal||mano?.abrir!==undefined&&d.t-mano.abrir<.36
        const soltar=retenida?1:1-fase(d.t-Math.max(mano?.cambio??-1e5,(mano?.abrir??-1e5)+.36),.03,.31)
        // Al entrar al alcance de la mula, soltar la correa del hombro.
        // La mano del juego queda libre antes de que R pueda iniciar la toma.
        const cercaMula=mano&&d.m?1-fase(hypot(d.p[0]-d.m[0],d.p[1]-d.m[1]),3.23,4.71):0
        const b=charla&&nodes[charla.id]
        const espacio=o=>o?fase(hypot(o.position.x-d.p[0],o.position.z+d.p[1]),.92,1.33):1
        const destino=charla?.vuelta?.lugar??espacio(b)
        const cerca=h.lugar=h.cambio?destino+(h.cambio.lugar-destino)*h.cambio.resto:destino
        const entradas=new Map()
        for(const id of personas){
            const actor=nodes[id]
            if(!actor||!actor.visible)continue
            if(id!=='elvira'&&hypot(actor.position.x-d.p[0],actor.position.z+d.p[1])>18)continue
            const elvira=id==='elvira',otra=charla?.id===id
            const vel=elvira?w.speed:id==='lope'?w.vecinos?.lope?.v??0:
                id.startsWith('paso')?w.vecinos?.gente?.[+id.slice(-1)]?.v??0:0
            let a=h.elenco.get(id)
            if(!a||a.actor!==actor){
                a?.estudio.liberar()
                h.elenco.set(id,a=papel(actor,id))
            }
            entradas.set(id,a)
            deshacer.push(a.estudio.restaurar)
            const accion=limitar(actor.userData.movimiento?.impulso??Math.abs(vel)/.63)
            const objetivo=elvira&&charla&&Math.abs(vel)<.03?0:accion
            const marcha=elvira?soltarCorrea(a,objetivo,reloj):objetivo
            const frase=elvira?charla?.voz:otra?charla:charla?.otros.get(id)
            const turno=elvira?frase?.pregunta??0:frase?.respuesta??0
            const habla=frase?.cerca??0
            if(vestidas.has(id)){
                const o=intencion(id,reloj)
                o.pensar*=1-habla
                o.atencion*=suave*(1-habla)
                o.peso*=1-habla
                const lugar=elvira?cerca:espacio(actor)
                // Recoger el codo hacia el cuerpo mientras el pie busca el
                // hueco junto a la pared. Los planos pertenecen al mismo paso.
                const planos=elvira?actor.userData.movimiento?.costados:null
                const dist=planos?.length?planos.reduce((d,n)=>min(d,n.d),1):1
                const cercaMuro=1-fase(dist,.367,.706)
                o.pregunta=o.pregunta*(1-habla)+turno*(.39+.61*lugar)
                const escucha=elvira?frase?.escuchaElvira:frase?.escuchaSol
                a.estudio.presentar({...o,velocidad:vel,marcha,aproximar:elvira&&!retenida?max(soltar,cercaMula,cercaMuro):0,
                    espacio:lugar,escucha:escucha??0,ramal:elvira&&retenida,
                    suelo:elvira?stage.sueloElvira:null})
            }else{
                a.estudio.presentar(reloj,{velocidad:vel,marcha,turno,habla,suave})
            }
        }
        if(charla){
            const a=entradas.get('elvira'),b=entradas.get(charla.id)
            // Segunda lectura tras desplazar los ojos por la orientación de la
            // interlocutora. Conservar la velocidad angular de la transición.
            const f=1-Math.sqrt(1-charla.cerca)
            for(let i=0;i<2;i++){
                if(!charla.vuelta?.giro)mirar(a,b,f,charla.voz.tonoA)
                const ojos=stage.opt?.eye?stage.cam.position:null
                mirar(b,a,f,charla.tonoB,ojos)
                for(const [id,d] of charla.otros){
                    mirar(entradas.get(id),a,1-Math.sqrt(1-d.cerca),d.tonoB,ojos)
                }
            }
            if(a){
                if(charla.vuelta?.giro){
                    a.cabeza.quaternion.slerp(charla.vuelta.giro,charla.salida)
                    a.cabeza.updateWorldMatrix(true,false)
                }else if(h.cambio?.giro){
                    a.cabeza.quaternion.slerp(h.cambio.giro,h.cambio.resto)
                    a.cabeza.updateWorldMatrix(true,false)
                }
                h.giro=a.cabeza.quaternion.clone()
            }
        }
        return restaurar
    }catch(error){
        restaurar()
        throw error
    }
}

export function liberarActores(stage){
    const h=historial.get(stage)
    if(!h)return
    h.restaurar?.()
    h.porte?.estudio.liberar()
    for(const a of h.elenco.values())a.estudio.liberar()
    historial.delete(stage)
}
