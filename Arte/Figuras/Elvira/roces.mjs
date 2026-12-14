/** Cortes entre las caras exteriores del manto y la parte superior de cada manga.
 * La tapa interior de la prenda no forma parte del contorno visible.
 * También se comprueba la caña de cada bota frente a las caras de la saya. */
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {createRequire} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {persona} from '../../../PrototipoWeb/figuras.js'
import {World} from '../../../PrototipoWeb/motor.js'
import {arranqueSubida,hill} from '../../../PrototipoWeb/geo.js'
import {situar} from '../../../PrototipoWeb/pisadas.js'
const archivo=k=>new URL(k,import.meta.url)
const T=createRequire(archivo('../../../PrototipoWeb/package.json'))('three')
const modulo=archivo(process.env.ESTUDIO||'vestuario.mjs')
const {vestuario}=await import(modulo)
const firma=u=>createHash('sha256').update(readFileSync(u)).digest('hex')
const v=()=>new T.Vector3(),{min,max,sin,cos,atan2,floor}=Math

function caras(o,matriz,desde=0,hasta=o.geometry.index.count){
    const g=o.geometry,idx=g.index.array
    const puntos=Array.from({length:g.attributes.position.count},(_,i)=>{
        const p=v().fromBufferAttribute(g.attributes.position,i)
        return matriz?p.applyMatrix4(matriz):p
    })
    const caras=[]
    for(let i=desde;i<hasta;i+=3){
        const p=[puntos[idx[i]],puntos[idx[i+1]],puntos[idx[i+2]]]
        const [a,b,c]=p
        caras.push({p,i:i/3,x:min(a.x,b.x,c.x),y:min(a.y,b.y,c.y),z:min(a.z,b.z,c.z),
            X:max(a.x,b.x,c.x),Y:max(a.y,b.y,c.y),Z:max(a.z,b.z,c.z)})
    }
    return caras
}
// Rejilla en el sistema local de la prenda, con cajas de 4 cm.
function visitar(a,fn){
    const m=floor(25*a.X),n=floor(25*a.Y),r=floor(25*a.Z)
    for(let i=floor(25*a.x);i<=m;i++)for(let j=floor(25*a.y);j<=n;j++)
        for(let k=floor(25*a.z);k<=r;k++)if(fn((i*128+j)*128+k))return true
    return false
}
function indice(lista){
    const rejilla=new Map()
    for(const a of lista){
        visitar(a,k=>{
            if(!rejilla.has(k))rejilla.set(k,[])
            rejilla.get(k).push(a)
        })
    }
    return rejilla
}
const rayo=new T.Ray(),hit=v()
function entra(a,b){
    for(let i=0;i<3;i++){
        const ini=a.p[i],fin=a.p[(i+1)%3]
        rayo.origin.copy(ini)
        rayo.direction.subVectors(fin,ini)
        const largo=rayo.direction.length()
        if(largo<1e-10)continue
        rayo.direction.divideScalar(largo)
        if(rayo.intersectTriangle(...b.p,false,hit)&&hit.distanceTo(ini)<largo-1e-8)return true
    }
    return false
}
function cruces(g,lista){
    let n=0,testigo
    for(const a of lista){
        const visto=visitar(a,k=>{
            const vecinos=g.get(k)
            if(!vecinos)return false
            for(const b of vecinos){
                if(b.ultima===a)continue
                b.ultima=a
                if(a.x>b.X||a.X<b.x||a.y>b.Y||a.Y<b.y||a.z>b.Z||a.Z<b.z)continue
                if(entra(a,b)||entra(b,a)){
                    if(!testigo)testigo={triangulo:a.i,prenda:b.i,p:hit.toArray()}
                    return true
                }
            }
        })
        if(visto)n++
    }
    return {n,testigo}
}

const firmas={vestuario:firma(modulo),prueba:firma(archivo('roces.mjs'))}
for(const k of ['figuras','motor','pisadas','geo'])firmas[k]=firma(archivo('../../../PrototipoWeb/'+k+'.js'))
const control={firmas,hz:60,series:{}}
const malla=o=>caras(o,o.matrix)
const curva=t=>{t=min(1,max(0,t));return t*t*(3-2*t)}
for(const [nombre,ticks,accion] of [['reposo',60,''],['marcha',180,'recto'],['pregunta',151,'sol'],['subida',7200,'subida'],['ramal',121,'ramal']]){
    const a=persona('elvira')
    const partida=accion==='sol'?'02_Antes_del_pacto':accion==='ramal'?'05_Camino_del_Trigo':''
    const w=partida?new World(JSON.parse(readFileSync(archivo('../../../Pruebas/Mision/Partidas/'+partida+'.json')))):new World()
    if(partida)firmas[partida]=firma(archivo('../../../Pruebas/Mision/Partidas/'+partida+'.json'))
    if(accion==='subida')Object.assign(w.data,{entry:-1,p:arranqueSubida.slice(),a:-1.145,yaw:-1.145})
    w.data.lab=true
    w.configure(false,true)
    if(accion==='subida')w.startWalk(hill)
    const b=accion==='sol'?w.pos.sol:null,estudio=vestuario(a)
    const tronco=a.getObjectByName('Jubón, manto y cinto'),falda=a.getObjectByName('Saya y bajos')
    const mangas=tronco.children.filter(o=>o.name==='Manga')
    const botas=falda.parent.children.filter(o=>o.name==='Pierna y caña')
    const medidas={inicio:w.data.p.slice(),conRamal:0,bajoMinimo_mm:1e6,muestras:0}
    let capa
    for(let i=0;i<ticks;i++){
        const [x,y]=w.data.p
        const g=b?atan2(b[0]-x,b[1]-y)-w.data.yaw:0
        w.step(1/60,accion==='recto'||accion==='ramal'?{y:1}:b&&i<21?{x:sin(g)*.47,y:cos(g)*.47}:{})
        const {p,a:rumbo,t,s}=w.data
        if(s.ramal)medidas.conRamal++
        const suelo=situar(a,p,rumbo)
        a.userData.animate(t,w.speed,0,s.ramal,suelo)
        const objetivo=b?a.worldToLocal(v().set(b[0],0,-b[1])):v().set(0,0,-1)
        const pregunta=b?curva((i-60)/33)*(1-curva((i-123)/23)):0
        const escucha=b?curva((i-24)/14)*(1-curva((i-58)/22)):0
        estudio.presentar({t,velocidad:w.speed,mirada:atan2(-objetivo.x,-objetivo.z)*.72,pregunta,escucha,ramal:s.ramal})
        if(!capa){
            const {desde,hasta}=tronco.geometry.userData.capa
            capa=indice(caras(tronco,null,desde,hasta))
        }
        const lado=falda.geometry.attributes.position
        const local=a.matrixWorld.clone().invert().multiply(falda.matrixWorld)
        medidas.muestras++
        for(let j=0;j<32;j++){
            const l=v().fromBufferAttribute(lado,j).applyMatrix4(local)
            const c=1000*(l.y-suelo(l.x,l.z))
            if(c<medidas.bajoMinimo_mm){
                medidas.bajoMinimo_mm=c
                medidas.bajoTic=i+1
                if(accion==='subida')medidas.bajoMetro=hill.near(p).m
            }
        }
        const saya=indice(caras(falda,null,0,8*32*6))
        for(let j=0;j<2;j++){
            for(const [pieza,objeto,prenda] of [['manga',mangas[j],capa],['caña',botas[j],saya]]){
                const k=pieza+(j?'Der':'Izq')
                const q=medidas[k]??={muestras:0,conCruce:0,carasMaximas:0}
                const {n,testigo}=cruces(prenda,malla(objeto))
                q.muestras++
                if(n){
                    q.conCruce++
                    if(n>q.carasMaximas){q.carasMaximas=n;q.peor={tic:i+1,...testigo}}
                    if(process.env.DETALLE)console.log(nombre,k,i+1,n,testigo.p)
                }
            }
        }
        estudio.restaurar()
        if(accion==='subida'&&!w.follow)break
    }
    estudio.liberar()
    medidas.fin=w.data.p.slice()
    if(accion==='subida'){
        medidas.eje_m=hill.length
        medidas.avance_m=hill.near(w.data.p).m
        assert(medidas.avance_m>hill.length-.25)
    }
    control.series[nombre]=medidas
    console.log(nombre,JSON.stringify(Object.fromEntries(Object.entries(medidas).filter(([,q])=>q.muestras).map(([k,q])=>[k,[q.conCruce,q.carasMaximas]]))))
}
if(process.argv.includes('--guardar')){
    assert(!process.env.ESTUDIO)
    writeFileSync(archivo('roces.json'),JSON.stringify(control,(k,v)=>typeof v==='number'?+v.toFixed(7):v,2)+'\n')
}
