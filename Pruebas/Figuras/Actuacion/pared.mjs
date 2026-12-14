/** Prenda y contacto de la envolvente del cuerpo contra aristas verticales. */
import {readFileSync} from 'node:fs'
import {registerHooks} from 'node:module'
import {caras,indice,cruces,T} from './malla.mjs'
import {grupos} from '../Movimiento/series.mjs'
import {medir} from '../Movimiento/medir.mjs'
import {fuentes,guardar} from './registro.mjs'
import {persona} from '../../../PrototipoWeb/figuras.js'
import {prepararActores,liberarActores} from '../../../PrototipoWeb/actuacion.js'
// Leer los bordes activos de la misma celda sin cambiar el módulo de juego.
const ruta=new URL('../../../PrototipoWeb/geo.js?paredEnPrueba',import.meta.url)
const hooks=registerHooks({load(url,o,next){
    if(url===ruta.href)return {format:'module',shortCircuit:true,source:readFileSync(ruta,'utf8')+'\nexport const carasEn=p=>cells.get(cell(p))||[]\n'}
    return next(url,o)
}})
const {carasEn}=await import(ruta)
hooks.deregister()
const {min,max,abs,hypot}=Math
const n=x=>Math.round(x*1e5)/1e5
const v=(...p)=>new T.Vector3(...p)
const casos=(process.env.CASOS||'giroRapido,doblar,deriva,recorrer').split(',')
const ficheros=[import.meta.url,...['./malla.mjs','../Movimiento/series.mjs','../Movimiento/medir.mjs','../../Mision/Decision/entrada.js'].map(k=>new URL(k,import.meta.url))]
const informe={firmas:fuentes(ficheros),hz:60,series:{}}
function paredes(p,lab,z){
    const salida=[]
    for(const e of carasEn(p)){
        if(e.mode&&(lab?e.mode<0:e.mode>0))continue
        if(z>e.top||z+1.79<e.bottom)continue
        if(e.x0>p[0]+.87||e.x1<p[0]-.87||e.y0>p[1]+.87||e.y1<p[1]-.87)continue
        const x=e.b[0]-e.a[0],y=e.b[1]-e.a[1],l=hypot(x,y)
        if(l<1e-8)continue
        const tx=x/l,ty=y/l,dx=p[0]-e.a[0],dy=p[1]-e.a[1]
        const along=tx*dx+ty*dy,d=-ty*dx+tx*dy
        const fuera=abs(along-max(0,min(along,l)))
        if(hypot(fuera,d)>.79)continue
        const s=d<0?-1:1
        salida.push({id:e.id,nx:-ty*s,ny:tx*s,tx,ty,d:abs(d),inicio:along,l,bajo:e.bottom,alto:e.top})
    }
    return salida
}
const punto=v()
for(const [caso,camino] of grupos.calles()){
    if(!process.env.TODAS&&!casos.includes(caso))continue
    const actor=persona('elvira'),paso=medir(actor)
    const w={data:{p:[0,0],s:{ramal:false}}},st={nodes:{elvira:actor}}
    const m=actor.getObjectByName('Jubón, manto y cinto')
    const falda=actor.getObjectByName('Saya y bajos')
    const brazos=m.children.filter(o=>o.name==='Manga').map(A=>[A,A.getObjectByName('Antebrazo y mano')])
    const piernas=falda.parent.children.filter(o=>o.name==='Pierna y caña')
    const q=informe.series[caso]={n:camino.length,cerca:0,roces:{}}
    const reportar=(id,i,x,extra)=>{
       if(x<=.25)return
       const h=q.roces[id]??={n:0,desde:i,hasta:i,max:0}
       if(h.ultimo!==i)h.n++
       h.ultimo=h.hasta=i
       if(x>h.max){h.max=x;h.i=i;h.testigo=extra}
    }
    let manto
    for(const [i,d] of camino.entries()){
        const pose=paso(d)
        const {x,y,a,t,lab}=d
        const muros=paredes([x,y],lab,actor.position.y)
        if(!muros.length)continue
        q.cerca++
        const suelo=d.suelo,base=actor.position.y
        st.sueloElvira=(u,z)=>suelo(x+Math.cos(a)*u-Math.sin(a)*z,y-Math.sin(a)*u-Math.cos(a)*z)-base
        w.data.p=[x,y];w.speed=d.v;w.data.t=t
        const restaurar=prepararActores(st,w,{reloj:t})
        actor.updateMatrixWorld(true)
        const detalle=(pieza,o)=>{
            const pos=o.geometry.attributes.position
            for(let k=0;k<pos.count;k++){
                const v=punto.fromBufferAttribute(pos,k).applyMatrix4(o.matrixWorld)
                const u=v.x-x,vv=-v.z-y
                for(const m of muros){
                    if(v.y<m.bajo||v.y>m.alto)continue
                    const entra=-(u*m.nx+vv*m.ny)
                    if(entra<=m.d)continue
                    const proy=m.inicio+(u*m.tx+vv*m.ty)*m.d/entra
                    if(proy<0||proy>m.l)continue
                    const id=pieza.startsWith('mano')&&k<64?'puño'+pieza.slice(4):pieza
                    const extra={muro:m.id,vertice:k,local:[pos.getX(k),pos.getY(k),pos.getZ(k)],tejido:o.geometry.attributes.hilo?.getW(k),planos:pose.m.costados?.map(n=>({...n})),xyz:v.toArray(),t,d:m.d,v:d.v,impulso:pose.m.impulso,x,y,a}
                    reportar(id,i,1000*(entra-m.d),extra)
                }
            }
        }
        detalle('ropa',m);detalle('saya',falda)
        {
            for(const [j,lado] of ['I','D'].entries()){
                detalle('pierna'+lado,piernas[j]);detalle('zapato'+lado,actor.userData.apoyos[j])
            }
            const prenda=indice(caras(falda,null,0,8*32*6))
            for(const [j,lado] of ['I','D'].entries())for(const [id,p] of [['caña',piernas[j]],['zapato',actor.userData.apoyos[j]]]){
                const r=cruces(prenda,caras(p,p.matrix))
                reportar(id+'↔saya'+lado,i,r.n,r.testigo)
            }
        }
        const {desde,hasta}=m.geometry.userData.capa
        manto??=indice(caras(m,null,desde,hasta))
        for(const [j,[A,B]] of brazos.entries()){
            const lado=j?'D':'I'
            detalle('manga'+lado,A);detalle('mano'+lado,B)
            const mano=B.localToWorld(v(0,-.287,-.008))
            for(const r of muros){
                const xL=mano.x-x,zL=-mano.z-y
                if(mano.y<r.bajo||mano.y>r.alto)continue
                const entra=-(xL*r.nx+zL*r.ny)
                if(entra<=r.d)continue
                const proy=r.inicio+(xL*r.tx+zL*r.ty)*r.d/entra
                if(proy>=0&&proy<=r.l)reportar('palma'+lado,i,1000*(entra-r.d),{muro:r.id,t,xyz:mano.toArray()})
            }
            for(const [id,pieza,mat] of [['hombro',A,A.matrix],['antebrazo',B,A.matrix.clone().multiply(B.matrix)]]){
                const c=cruces(manto,caras(pieza,mat))
                reportar(id+'↔manto'+lado,i,c.n,c.testigo)
            }
        }
        restaurar()
    }
    liberarActores(st)
    console.log(caso,q.n,q.cerca,JSON.stringify(Object.fromEntries(Object.entries(q.roces).map(([id,k])=>[id,[k.n,n(k.max),k.i,k.testigo.muro]]))))
}
if(!process.env.TODAS&&!casos.every(k=>k in informe.series))throw Error('Falta una de las calles del ensayo')
guardar('pared',informe,ficheros)
