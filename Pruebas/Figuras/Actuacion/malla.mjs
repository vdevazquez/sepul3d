/** Intersección de las aristas con las caras de otra pieza, en ambas
 * direcciones. La rejilla no decide el contacto. Sirve para descartar pares
 * lejanos. Un segmento coplanario o contenido en otro sólido sin atravesar
 * el borde no produce por sí solo un positivo. Las coordenadas son metros.
 */
import {createRequire} from 'node:module'
const T=createRequire(new URL('../../../PrototipoWeb/package.json',import.meta.url))('three')
export {T,caras,indice,cruces}
const v=()=>new T.Vector3(),{min,max,floor}=Math

function caras(o,matriz,desde=0,hasta=o.geometry.index.count,contra){
    const g=o.geometry,idx=g.index.array
    const puntos=new Array(g.attributes.position.count)
    function leer(i){
        if(puntos[i])return puntos[i]
        const p=puntos[i]=v().fromBufferAttribute(g.attributes.position,i)
        if(matriz)p.applyMatrix4(matriz)
        if(contra){
            const r=contra.caja
            p.region=(p.x<r.x?1:p.x>r.X?2:0)|(p.y<r.y?4:p.y>r.Y?8:0)|(p.z<r.z?16:p.z>r.Z?32:0)
        }
        return p
    }
    const caras=[]
    for(let i=desde;i<hasta;i+=3){
        const a=leer(idx[i]),b=leer(idx[i+1]),c=leer(idx[i+2])
        if(contra&&(a.region&b.region&c.region))continue
        caras.push({p:[a,b,c],i:i/3,x:min(a.x,b.x,c.x),y:min(a.y,b.y,c.y),z:min(a.z,b.z,c.z),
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
    const c=rejilla.caja={x:Infinity,X:-Infinity,y:Infinity,Y:-Infinity,z:Infinity,Z:-Infinity}
    for(const a of lista){
        c.x=min(c.x,a.x);c.y=min(c.y,a.y);c.z=min(c.z,a.z)
        c.X=max(c.X,a.X);c.Y=max(c.Y,a.Y);c.Z=max(c.Z,a.Z)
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
let turno=0
function cruces(g,lista){
    let n=0,testigo
    for(const a of lista){
        const id=++turno
        const visto=visitar(a,k=>{
            const vecinos=g.get(k)
            if(!vecinos)return false
            for(const b of vecinos){
                if(b.ultima===id)continue
                b.ultima=id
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
