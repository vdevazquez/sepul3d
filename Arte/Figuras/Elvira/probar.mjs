/** Prueba numérica del estudio, fuera de la partida. Una muestra por tic de 60 Hz. */
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {performance} from 'node:perf_hooks'
import {persona} from '../../../PrototipoWeb/figuras.js'
import {World} from '../../../PrototipoWeb/motor.js'
import {situar} from '../../../PrototipoWeb/pisadas.js'
import {vestuario} from './vestuario.mjs'

const ruta=s=>new URL(s,import.meta.url)
const datos=s=>readFileSync(ruta(s))
const hash=s=>createHash('sha256').update(datos(s)).digest('hex')
const r=n=>+n.toFixed(5)
const {min,max,sin,cos,atan2,PI,hypot}=Math
const nulo=()=>({min:Infinity,max:-Infinity,n:0})
function agregar(a,x){
    assert(Number.isFinite(x))
    a.min=r(min(a.min,x))
    a.max=r(max(a.max,x))
    a.n++
}
const curva=x=>{x=max(0,min(1,x));return x*x*(3-2*x)}
const nombres=['base','postura','viaje']
const pruebas=[
    {nombre:'quieta',ticks:180},
    {nombre:'aPie',ticks:180,andar:'recto'},
    {nombre:'escuchar',ticks:180,estado:'02_Antes_del_pacto',andar:'sol'},
    {nombre:'ramal',ticks:120,estado:'05_Camino_del_Trigo'}
]
const reporte={frecuencia_Hz:60,figuras:hash('../../../PrototipoWeb/figuras.js'),
    vestuario:hash('vestuario.mjs'),motor:hash('../../../PrototipoWeb/motor.js'),ensayo:hash('probar.mjs'),series:{}}
for(const {nombre,ticks,estado,andar} of pruebas){
    const w=estado?new World(JSON.parse(datos('../../../Pruebas/Mision/Partidas/'+estado+'.json'))):new World()
    w.data.lab=true
    w.configure(false,true)
    const a=persona('elvira'),estudio=vestuario(a)
    const v=(x=0,y=0,z=0)=>a.position.clone().set(x,y,z)
    const cabeza=a.getObjectByName('Cabeza y tocado'),t=a.getObjectByName('Jubón, manto y cinto')
    const brazos=t.children.filter(o=>o.name==='Manga').map(o=>[o,o.getObjectByName('Antebrazo y mano')])
    const saya=a.getObjectByName('Saya y bajos')
    const estadoPre=()=>{
        const datos=[]
        a.traverse(o=>datos.push(o.geometry?.uuid,...o.matrixWorld.elements))
        return datos
    }
    const punto=(o,x=0,y=0,z=0)=>v(x,y,z).applyMatrix4(o.matrixWorld)
    const p0=a.userData.agarre
    const anterior={},siguiente=Object.fromEntries(nombres.map(k=>[k,{
        triangulos:0,mallas:0,cabeza_m:nulo(),alturaOjos_m:nulo(),hombros_mm:nulo(),
        manoAlPecho_mm:nulo(),codoIzq_grados:nulo(),codoDer_grados:nulo(),
        holguraBajo_mm:nulo(),derivaBota_mm:0,derivaAgarre_mm:0,picoMano_mps:0,
        duraciones:[]
    }]))
    const entrada=andar?w.pos[andar]:null
    for(let i=0;i<ticks;i++){
        const [x,y]=w.data.p
        const g=entrada?atan2(entrada[0]-x,entrada[1]-y)-w.data.yaw:0
        const u=andar==='recto'?{y:1}:entrada&&i<21?{x:sin(g)*.47,y:cos(g)*.47}:{}
        w.step(1/60,u)
        const {p,a:rumbo,t:tiempo,s}=w.data
        const terreno=situar(a,p,rumbo)
        a.userData.animate(tiempo,w.speed,0,s.ramal,terreno)
        a.updateMatrixWorld(true)
        const antes=estadoPre(),huellas=a.userData.apoyos.map(o=>o.matrixWorld.clone()),agarre=punto(p0)
        const escucha=entrada?curva((i-24)/14)*(1-curva((i-73)/25)):0
        const pregunta=entrada?curva((i-75)/35)*(1-curva((i-136)/32)):0
        const cam=entrada?a.worldToLocal(v(entrada[0],0,-entrada[1])):v(0,0,-1)
        const mirada=atan2(-cam.x,-cam.z)*.72
        for(const forma of nombres){
            const q=siguiente[forma],comienzo=performance.now()
            estudio.presentar({forma,pregunta,escucha,velocidad:w.speed,t:tiempo,ramal:s.ramal,mirada})
            q.duraciones.push(performance.now()-comienzo)
            if(!i)a.traverseVisible(o=>{
                if(!o.isMesh)return
                const g=o.geometry
                assert(g.index.array.every(k=>k>=0&&k<g.attributes.position.count))
                for(const attr of Object.values(g.attributes))assert(attr.array.every(Number.isFinite))
                q.triangulos+=g.index.count/3
                q.mallas++
            })
            assert.equal(q.mallas,siguiente.base.mallas)
            const cc=cabeza.geometry.attributes
            let ojos=0,altura=0
            for(let j=0;j<cc.position.count;j++){
                if(Math.floor(cc.hilo.getW(j))%32!==8)continue
                ojos++
                altura+=v().fromBufferAttribute(cc.position,j).applyMatrix4(cabeza.matrixWorld).y
            }
            agregar(q.alturaOjos_m,altura/ojos-a.position.y)
            agregar(q.cabeza_m,punto(cabeza).y-a.position.y)
            const brazosM=brazos.map(([alto,bajo])=>[punto(alto),punto(bajo),punto(bajo,0,-.287,-.008)])
            const [[l,,izq],[r0,,der]]=brazosM
            agregar(q.hombros_mm,(l.y-r0.y)*1000)
            agregar(q.manoAlPecho_mm,punto(t,-.041,.285,-.162).distanceTo(izq)*1000)
            for(const [j,[A,B,C]] of brazosM.entries()){
                const ang=A.clone().sub(B).angleTo(C.clone().sub(B))
                agregar(j?q.codoDer_grados:q.codoIzq_grados,ang*180/PI)
            }
            let minimo=Infinity
            const base=saya.geometry.attributes.position
            for(let j=0;j<32;j++){
                const v1=a.worldToLocal(v().fromBufferAttribute(base,j).applyMatrix4(saya.matrixWorld))
                minimo=min(minimo,v1.y-terreno(v1.x,v1.z))
            }
            agregar(q.holguraBajo_mm,minimo*1000)
            for(let j=0;j<2;j++){
                const o=a.userData.apoyos[j]
                assert(o.matrixWorld.equals(huellas[j]))
                q.derivaBota_mm=max(q.derivaBota_mm,punto(o).distanceTo(v().setFromMatrixPosition(huellas[j]))*1000)
            }
            if(s.ramal){
                q.derivaAgarre_mm=max(q.derivaAgarre_mm,punto(p0).distanceTo(agarre)*1000)
                assert(q.derivaAgarre_mm<1e-6)
            }
            const pares=[izq,der]
            if(i)q.picoMano_mps=r(max(q.picoMano_mps,...pares.map((p,j)=>p.distanceTo(anterior[forma][j])*60)))
            anterior[forma]=pares
            estudio.restaurar()
            const despues=estadoPre()
            assert.equal(antes.length,despues.length)
            for(let k=0;k<antes.length;k++)assert(antes[k]===despues[k]||Math.abs(antes[k]-despues[k])<1e-12)
        }
    }
    estudio.liberar()
    const {p,s,plano}=w.data
    reporte.series[nombre]={ticks,ramal:s.ramal,plano,p:p.map(r),cerca:w.nearby(),formas:siguiente}
    for(const k of nombres){
        const q=siguiente[k],d=q.duraciones.sort((a,b)=>a-b)
        delete q.duraciones
        q.milisegundosPresentar={mediana:r(d[Math.floor(d.length*.5)]),p95:r(d[Math.floor(d.length*.95)])}
        console.log(nombre,k,q.triangulos,q.holguraBajo_mm.min,q.picoMano_mps,q.codoDer_grados.max,q.alturaOjos_m.min,q.manoAlPecho_mm.max)
    }
    console.log(w.data.p,w.pos.sol,w.nearby())
}
if(process.argv.includes('--guardar'))writeFileSync(ruta('medidas.json'),JSON.stringify(reporte,null,2)+'\n')
