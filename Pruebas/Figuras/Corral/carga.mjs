/** El margen entre mallas y el de la cápsula de juego son dos medidas distintas.
 * Sólo el primer ensayo busca intersecciones entre los triángulos. */
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {createRequire} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {mula} from '../../../PrototipoWeb/figuras.js'

const archivo=k=>new URL(k,import.meta.url)
const T=createRequire(archivo('../../../PrototipoWeb/package.json'))('three')
const v=(...args)=>new T.Vector3(...args)
const bolsa=(a,n)=>a.getObjectByName('Saco '+n)
const fuentes=['carga.mjs','../../../PrototipoWeb/figuras.js','../../../PrototipoWeb/contactoMula.js']
const firmas=Object.fromEntries(fuentes.map(f=>[f,createHash('sha256').update(readFileSync(archivo(f))).digest('hex')]))
const {max,sin,atan,hypot,abs}=Math

function caras(obj){
    const {index,attributes}=obj.geometry
    const puntos=Array.from({length:attributes.position.count},(_,i)=>
        v().fromBufferAttribute(attributes.position,i).applyMatrix4(obj.matrixWorld))
    const result=[]
    for(let i=0;i<index.count;i+=3){
        const q=[0,1,2].map(j=>puntos[index.getX(i+j)])
        const caja=new T.Box3().setFromPoints(q)
        const aristas=q.map((a,j)=>{
            const b=q[(j+1)%3]
            return {a,b,l:a.distanceTo(b),rayo:new T.Ray(a,v().subVectors(b,a).normalize())}
        }).filter(z=>z.l>1e-10)
        const tri=new T.Triangle(...q)
        if(tri.getArea()>1e-12)result.push({caja,aristas,tri,i:i/3})
    }
    return result
}

function distancia(obj1,obj2){
    const A=caras(obj1),B=caras(obj2)
    const p=v(),q=v(),caja=new T.Box3()
    let min2=Infinity,lugar,pruebas=0,cortes=0
    function guardar(a,b,pa,pb){
        const d2=pa.distanceToSquared(pb)
        if(d2>=min2)return
        min2=d2
        lugar={primero:a.i,segundo:b.i,p:pa.toArray(),q:pb.toArray()}
    }
    for(const a of A){
        caja.copy(a.caja).expandByScalar(Math.sqrt(min2))
        for(const b of B){
            if(!caja.intersectsBox(b.caja))continue
            pruebas++
            for(const e of a.aristas){
                // Extremos y cara. El segmento finito exige comprobar también
                // los extremos de B y el límite longitudinal de cada arista.
                guardar(a,b,e.a,b.tri.closestPointToPoint(e.a,q))
                if(e.rayo.intersectTriangle(b.tri.a,b.tri.b,b.tri.c,false,p)&&p.distanceTo(e.a)<=e.l){
                    cortes++;guardar(a,b,p,p)
                }
                for(const f of b.aristas){
                    e.rayo.distanceSqToSegment(f.a,f.b,p,q)
                    if(p.distanceTo(e.a)<=e.l+1e-12)guardar(a,b,p,q)
                }
            }
            for(const f of b.aristas){
                guardar(a,b,a.tri.closestPointToPoint(f.a,p),f.a)
                if(f.rayo.intersectTriangle(a.tri.a,a.tri.b,a.tri.c,false,p)&&p.distanceTo(f.a)<=f.l){
                    cortes++;guardar(a,b,p,p)
                }
            }
        }
    }
    return {pieza:obj2.name,pares:pruebas,cortes,separacion_mm:Math.sqrt(min2)*1000,lugar}
}

const animal=mula()
animal.userData.animate(0,0,2,true)
animal.updateMatrixWorld(true)
const carga=[1,2].map(n=>bolsa(animal,n))
const apoyo=['Lomo, cinchas, aparejo y esquila','Rotura y cabos del remiendo'].map(k=>animal.getObjectByName(k))
const original=.91*.935*.91,escala=carga[0].scale
const volumen=escala.x*escala.y*escala.z
const resultado={firmas,node:process.version,escala:escala.toArray(),volumen,original,
    cambioRespectoAlAnterior_pct:100*(volumen/original-1),reposo:{},flanco:[]}
for(const a of carga){
    const medidas=apoyo.map(o=>distancia(a,o))
    for(const q of medidas){
        console.log(a.name,q.pieza,q.cortes,q.separacion_mm)
        assert(q.separacion_mm>0&&q.cortes===0)
    }
    resultado.reposo[a.name]=medidas
}
const contacto=readFileSync(archivo(fuentes[2]),'utf8')
assert(contacto.includes('const flanco=[eje(-.135-1.2*s),.595,1.52,{extremo:eje(.135-1.2*s)}]'))
const pos=v()
let t=0
for(const pesos of [[1,0],[0,1],[1,1]]){
    const ubicacion={S1:pesos[0]?'mula':'corral',S2:pesos[1]?'mula':'corral'}
    const q={pesos,poses:0,vertices:0,fuera:0,radioMaximo_m:0,extremo:null}
    for(let i=-30;i<=30;i++){
        const s=i/100,centro=1.2*sin(atan(s))
        const suelo=(x,z)=>-z*s
        for(let j=0;j<40;j++){
            // Una zancada de 1,60 m a 1,60 m/s, con cuarenta fases de dibujo.
            animal.userData.animate(t,1.60,pesos[0]+pesos[1],true,suelo,ubicacion,pesos)
            animal.updateMatrixWorld(true)
            q.poses++
            for(const [k,saco] of carga.entries()){
                if(!pesos[k])continue
                const a=saco.geometry.attributes.position
                q.vertices+=a.count
                for(let h=0;h<a.count;h++){
                    pos.fromBufferAttribute(a,h).applyMatrix4(saco.matrixWorld)
                    const radio=hypot(pos.x,max(0,abs(pos.z-centro)-.135))
                    if(radio>.595)q.fuera++
                    if(radio>q.radioMaximo_m){
                        q.radioMaximo_m=radio
                        q.extremo={saco:k+1,pendiente:s,fase:j/40,vertice:h,p:pos.toArray()}
                    }
                }
            }
            t+=.025
        }
    }
    q.holgura_mm=(.595-q.radioMaximo_m)*1000
    resultado.flanco.push(q)
    console.log(q.pesos,q.poses,q.vertices,q.fuera,q.holgura_mm)
}
assert(resultado.flanco.every(q=>q.fuera===0))
if(process.argv.includes('--guardar'))writeFileSync(archivo('Carga.json'),JSON.stringify(resultado,
    (k,v)=>typeof v==='number'?+v.toFixed(9):v,2)+'\n')
