/** Movimiento aislado de la mula. En cada cuadro la raíz ya se encuentra
 * en la fracción recibida por caminarBestia. Mantener el rumbo y el reloj
 * fijos fuerza a resolver los cuatro apoyos por posición, no por el tiempo.
 */
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {createRequire} from 'node:module'
import {mula,sueloVisual} from '../../../PrototipoWeb/figuras.js'
import {places} from '../../../PrototipoWeb/geo.js'
import {situar} from '../../../PrototipoWeb/pisadas.js'
import {volumen} from '../Continuidad/Carpo/volumen.mjs'

const archivo=k=>new URL(k,import.meta.url)
const T=createRequire(archivo('../../../PrototipoWeb/package.json'))('three')
const firma=k=>createHash('sha256').update(readFileSync(archivo(k))).digest('hex')
const fuentes=['apoyos.mjs','../Continuidad/Carpo/volumen.mjs',
    ...['figuras','pisadas','geo','borde'].map(k=>'../../../PrototipoWeb/'+k+'.js')]
const firmas=Object.fromEntries(fuentes.map(k=>[k,firma(k)]))
const {abs,sin,cos,min,max,ceil,PI}=Math
const V=(...q)=>new T.Vector3(...q)
const animal=mula(),referencia=mula(),comprobar=volumen(animal)
const pies=animal.userData.apoyos
const patas=pies.map(p=>{
    const h=animal.children.indexOf(p)
    const cana=animal.children[h-1],alto=animal.children[h-2]
    assert.equal(cana.name,'Caña y menudillo')
    return [alto,cana,p]
})
const huellas=pies.map(p=>{
    const a=p.geometry.attributes.position
    return Array.from({length:a.count},(_,i)=>V().fromBufferAttribute(a,i)).filter(q=>abs(q.y)<1e-6)
})
function mallas(o){
    const lista=[]
    o.traverse(k=>{if(k.isMesh)lista.push(k)})
    return lista
}
const malla=mallas(animal),reposo=mallas(referencia)
const matrices=()=>malla.map(k=>k.matrixWorld.clone())
function diferencia(antes){
    let m=0
    for(let i=0;i<antes.length;i++){
        const a=antes[i].elements,b=malla[i].matrixWorld.elements
        for(let j=0;j<16;j++)m=max(m,abs(a[j]-b[j]))
    }
    return m
}

const origen=[places.corral[0]+1.5,places.corral[1]-1.1],rumbo=PI*.806
const c=cos(rumbo),s=sin(rumbo),reloj=9,frecuencia=120
const distancias=[.14,.42,.71,1.14,1.65]
const pendientes=[null,[.30,0],[0,.30],[0,-.30],[-.20,.20]]
const resultados=[]
const residuos={variaciones_m:[-1e-14,1e-14],poses:0,maxErrorMatriz:0}
function realizar(distancia,direccion,inclinacion,carga){
    const x=distancia*sin(PI*direccion/4),z=distancia*cos(PI*direccion/4)
    const paso={x:abs(x)<1e-8?0:x,z:abs(z)<1e-8?0:z,u:0}
    const trancos=ceil(distancia/.42-1e-8),duracion=.87*trancos
    const pesos=[Number(carga>0),Number(carga===2)]
    const ubicacion={S1:pesos[0]?'mula':'corral',S2:pesos[1]?'mula':'corral'}
    const salida={distancia,direccion,inclinacion,carga,trancos,cuadros:0,contrastes:0,cruces:0,
        apoyos:4,cascos:1,canas:1,distintos:1,deriva:0,derivaAngular:0,contacto:0,contorno:0,
        penetra:0,extremo:0,repeticion:0,velocidad:0,angular:0,alzada:0,anclaje:0}
    const anterior=[],plantados=[],centros=[],guardadas=[]
    function dibujar(o,u,mover){
        const p=[origen[0]+(x*c-z*s)*u,origen[1]-(x*s+z*c)*u]
        let suelo
        if(inclinacion){
            const [dx,dz]=inclinacion
            o.position.set(p[0],(x*dx+z*dz)*u,-p[1])
            o.rotation.y=-rumbo
            suelo=(a,b)=>a*dx+b*dz
        }else suelo=situar(o,p,rumbo)
        paso.u=u
        o.userData.animate(reloj,0,carga,true,suelo,ubicacion,pesos,mover?paso:undefined)
        o.updateMatrixWorld(true)
        return suelo
    }
    let tiempo
    const ultimo=ceil(duracion*frecuencia)
    for(let j=0;j<=ultimo;j++){
        const t=min(j/frecuencia,duracion),r=t/duracion,u=r*r*(3-2*r)
        const suelo=dibujar(animal,u,true)
        salida.cuadros++
        if(!j||j===ultimo){
            dibujar(referencia,u,false)
            salida.extremo=max(salida.extremo,diferencia(reposo.map(k=>k.matrixWorld)))
        }
        if(j%43===0)guardadas.push([u,matrices()])
        const fijos=pies.map(p=>p.userData.plantado)
        salida.apoyos=min(salida.apoyos,fijos.filter(Boolean).length)
        for(const [a,b] of [[0,1],[2,3],[0,2],[1,3]])assert(fijos[a]||fijos[b])
        const delta=t-tiempo
        for(let i=0;i<4;i++){
            const [,cana,pie]=patas[i],d=pie.userData,centro=pie.getWorldPosition(V())
            const nudillo=cana.localToWorld(V(0,-.434,0))
            salida.anclaje=max(salida.anclaje,nudillo.distanceTo(centro.clone().add(V(0,.104,0))))
            if(centros[i])salida.velocidad=max(salida.velocidad,centro.distanceTo(centros[i])/delta)
            centros[i]=centro
            let distanciaSuelo=Infinity
            for(const v of huellas[i]){
                const q=v.clone().applyQuaternion(pie.quaternion).add(pie.position)
                distanciaSuelo=min(distanciaSuelo,q.y-suelo(q.x,q.z))
            }
            if(d.plantado)salida.contorno=max(salida.contorno,distanciaSuelo)
            // Una arista de la malla de calle también puede servir de apoyo
            // en un punto interior de la huella o entre vértices del casco.
            if(d.testigoMundo&&!inclinacion){
                const [a,h,b]=d.testigoMundo
                distanciaSuelo=min(distanciaSuelo,h-sueloVisual([a,-b]))
            }
            salida.penetra=max(salida.penetra,-distanciaSuelo)
            if(d.plantado){
                const huella=plantados[i]
                if(huella){
                    salida.deriva=max(salida.deriva,centro.distanceTo(huella.p))
                    salida.derivaAngular=max(salida.derivaAngular,pie.quaternion.angleTo(huella.q))
                }else plantados[i]={p:centro,q:pie.quaternion.clone()}
                salida.contacto=max(salida.contacto,distanciaSuelo)
            }else plantados[i]=null
            salida.alzada=max(salida.alzada,d.vuelo)
        }
        for(let i=0;i<4;i++)for(let k=0;k<3;k++){
            const h=i*3+k,q=patas[i][k].quaternion
            if(anterior[h])salida.angular=max(salida.angular,anterior[h].angleTo(q)/delta*180/PI)
            anterior[h]=q.clone()
        }
        comprobar(salida,j,(k,q)=>salida[k]=min(salida[k],q))
        tiempo=t
    }
    for(const [u,objetivo] of guardadas.reverse()){
        dibujar(animal,u,true)
        salida.repeticion=max(salida.repeticion,diferencia(objetivo))
        // La conversión de partida a ejes de la mula puede dejar una componente
        // residual. No debe invertir la pata que abre el costado.
        const eje=paso.x===0?'x':paso.z===0?'z':null
        if(eje)for(const e of residuos.variaciones_m){
            paso[eje]=e
            dibujar(animal,u,true)
            residuos.maxErrorMatriz=max(residuos.maxErrorMatriz,diferencia(objetivo))
            residuos.poses++
            paso[eje]=0
        }
    }
    salida.repetidas=guardadas.length
    resultados.push(salida)
}
for(const d of distancias)for(const plano of pendientes)for(let j=0;j<8;j++){
    realizar(d,j,plano,resultados.length%3)
}

function resumen(lista){
    const total=k=>lista.reduce((s,v)=>s+v[k],0)
    const pico=k=>max(...lista.map(q=>q[k]))
    const inferior=k=>min(...lista.map(q=>q[k]))
    const mm=k=>pico(k)*1000
    return {
        casos:lista.length,cuadros:total('cuadros'),repetidos:total('repetidas'),
        contrastes:total('contrastes'),cruces:total('cruces'),minimoApoyos:inferior('apoyos'),
        cotaInferior_mm:{cascoCasco:inferior('cascos')*1000,canaCana:inferior('canas')*1000,
            cascoOtraCana:inferior('distintos')*1000},
        errorMatrizExtremos:pico('extremo'),errorMatrizAlRetroceder:pico('repeticion'),
        movimientoApoyo_mm:mm('deriva'),giroApoyo_grados:pico('derivaAngular')*180/PI,
        penetracion_mm:mm('penetra'),separacionApoyo_mm:mm('contacto'),soloVertices_mm:mm('contorno'),
        errorArticulacion_mm:mm('anclaje'),alzada_mm:mm('alzada'),velocidadCasco_m_s:pico('velocidad'),
        giroSegmento_grados_s:pico('angular')
    }
}
const totales=resumen(resultados)
const informe={firmas,node:process.version,origen,rumbo,frecuencia,distancias,segundosPorTranco:.87,
    totales,residuos,porPendiente:pendientes.map(p=>({pendienteLocal:p,...resumen(resultados.filter(r=>r.inclinacion===p))}))}
console.log(totales,residuos)
assert(residuos.poses>0&&residuos.maxErrorMatriz<1e-7)
assert.equal(totales.cruces,0)
assert(totales.minimoApoyos>=2)
for(const k of ['errorMatrizExtremos','errorMatrizAlRetroceder'])assert(totales[k]<1e-7,k)
for(const k of ['movimientoApoyo_mm','penetracion_mm','separacionApoyo_mm','errorArticulacion_mm'])assert(totales[k]<.01,k)
if(process.argv.includes('--guardar'))writeFileSync(archivo('Apoyos.json'),JSON.stringify(informe,
    (k,v)=>typeof v==='number'?(abs(v)<1e-9?+v.toPrecision(5):+v.toFixed(9)):v,2)+'\n')
