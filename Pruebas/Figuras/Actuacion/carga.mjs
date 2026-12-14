/** Contactos interiores del traslado. La mesa de Pruebas/Porte comprueba el
 * entorno y la cámara. Aquí se contrasta el cuerpo con la carga y consigo
 * mismo. Los dedos cierran sobre la tela y las palmas admiten compresión.
 */
import {montar,caso,V} from '../../Porte/mesa.mjs'
import {caras,indice,cruces,T} from './malla.mjs'
import {fuentes,guardar} from './registro.mjs'
import assert from 'node:assert/strict'
const {min,max,ceil,abs,PI}=Math
const hz=+(process.env.HZ||60)
const tramos=(process.env.CASOS||'1,2,-1,-2').split(',').map(Number)
const ficheros=[import.meta.url,...[
    './malla.mjs','../../Porte/mesa.mjs','../../../PrototipoWeb/porte.js',
    ...['cargarS1','cargarS2','descargarS1','descargarS2'].map(k=>'../../Porte/Maniobras/'+k+'.json')
].map(k=>new URL(k,import.meta.url))]
const informe={firmas:fuentes(ficheros),hz,tramos:[]}
for(const j of tramos){
    const c=caso(abs(j),j>0),m=montar(c),p=m.p,{actor,saco}=m
    const capa=actor.getObjectByName('Jubón, manto y cinto')
    const falda=actor.getObjectByName('Saya y bajos')
    const piernas=falda.parent.children.filter(o=>o.name==='Pierna y caña')
    const brazos=actor.userData.palmas.map(o=>[o.parent.parent,o.parent,o])
    const original=actor.userData.porte
    let gesto
    actor.userData.porte=o=>{gesto=o;original(o)}
    const estad={caso:c.tipo,duracion:p.duracion,cortes:{},lecturas:0,bajoMinimo_mm:Infinity}
    const reportar=(id,t,n,extra)=>{
        if(n===0)return
        const a=estad.cortes[id]??={n:0,desde:t,hasta:t,peor:0}
        a.n++
        a.hasta=t
        if(n>a.peor){a.peor=n;a.instante=t;a.testigo=extra}
        if(process.env.DETALLE)console.log(id,t,n,extra)
    }
    const linea=new T.Raycaster(),ant=[null,null]
    const historial=estad.palma={min_mm:Infinity,max_mm:-Infinity,cantidad:0,perdidas:0,max_hombro_grados_s:0}
    let tejido
    for(let i=0;i<=ceil(hz*p.duracion);i++){
        const t=min(i/hz,p.duracion)
        m.operar(t)
        estad.lecturas++
        assert(capa.geometry.userData.capa,'La mesa de porte debe medir la ropa de pantalla')
        const {desde,hasta}=capa.geometry.userData.capa
        tejido??=indice(caras(capa,null,desde,hasta))
        const tela=caras(falda,null,0,8*32*6)
        const saya=indice(tela)
        const local=actor.matrixWorld.clone().invert().multiply(falda.matrixWorld)
        const lado=falda.geometry.attributes.position
        let contactoSuelo=0,vertice
        for(let z=0;z<32;z++){
            const l=V().fromBufferAttribute(lado,z).applyMatrix4(local)
            const c=1000*(l.y-gesto.suelo(l.x,l.z))
            if(c<estad.bajoMinimo_mm){estad.bajoMinimo_mm=c;estad.peorBajo=t}
            if(-c>contactoSuelo){contactoSuelo=-c;vertice=z}
        }
        reportar('bajo↔suelo',t,contactoSuelo,vertice)
        const inv=capa.matrixWorld.clone().invert()
        const carga=indice(caras(saco,inv.clone().multiply(saco.matrixWorld)))
        const contar=(id,prenda,o,mat,desde=0,hasta=undefined)=>{
            const {n,testigo}=cruces(prenda,caras(o,mat,desde,hasta,prenda))
            reportar(id,t,n,testigo)
        }
        contar('tronco y manto↔saco',carga,capa,null)
        const cabeza=actor.getObjectByName('Cabeza y tocado')
        contar('cabeza↔saco',carga,cabeza,cabeza.matrix)
        contar('saya↔saco',carga,falda,inv.multiply(falda.matrixWorld))
        for(const [k,[A,B,C]] of brazos.entries()){
            const s=k?' D':' I'
            contar('manga↔manto'+s,tejido,A,A.matrix)
            contar('caña↔saya'+s,saya,piernas[k],piernas[k].matrix)
            const pie=actor.userData.apoyos[k]
            contar('bota↔saya'+s,saya,pie,pie.matrix)
            const ante=A.matrix.clone().multiply(B.matrix)
            contar('manga↔saco'+s,carga,A,A.matrix)
            const Q=A.getWorldQuaternion(A.quaternion.clone())
            if(ant[k]){
                const a=ant[k].Q.angleTo(Q)*180/PI/(t-ant[k].t)
                historial.max_hombro_grados_s=max(historial.max_hombro_grados_s,a)
            }
            ant[k]={Q,t}
            if(gesto.cerrar===1){
                const punto=C.getWorldPosition(V()),eje=V(k?-1:1,0,0).applyQuaternion(actor.quaternion)
                linea.set(punto,eje)
                const tela=linea.intersectObject(saco,false)[0]
                linea.set(punto.clone().addScaledVector(eje,.082),eje.negate())
                const piel=linea.intersectObject(B,false)[0]
                if(!piel||!tela)historial.perdidas++
                else{
                    const mm=1000*(tela.distance+piel.distance-.082)
                    historial.cantidad++
                    historial.min_mm=min(historial.min_mm,mm)
                    historial.max_mm=max(historial.max_mm,mm)
                }
            }
            const indicePuño=B.geometry.userData.manga??8*16*6
            contar('puño↔saco'+s,carga,B,ante,0,indicePuño)
            contar('antebrazo y mano↔manto'+s,tejido,B,ante)
        }
    }
    informe.tramos.push(estad)
    const resumen=Object.fromEntries(Object.entries(estad.cortes).map(([k,v])=>[k,[v.n,v.peor,v.instante]]))
    console.log(c.tipo,estad.lecturas,'posturas',historial.cantidad,'palmas',historial.perdidas,'sin apoyo',JSON.stringify(resumen))
    m.terminar()
    actor.userData.porte=original
}
guardar('carga',informe,ficheros)
for(const q of informe.tramos){
    assert.equal(Object.keys(q.cortes).length,0,q.caso)
    assert(q.palma.cantidad>0&&q.palma.perdidas===0,q.caso+' sin contacto de palma')
    assert(q.palma.min_mm>=-2.25&&q.palma.max_mm<=0,q.caso+' con menos de cero o más de 2,25 mm de compresión')
}
