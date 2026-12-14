/** Trabajo conjunto con el banco de marcha. Cada postura toma sus pies del
 * controlador. El vestuario se coloca para medir y se vuelve a retirar. */
import assert from 'node:assert/strict'
import {fuentes,guardar} from './registro.mjs'
import {pruebas} from '../Movimiento/series.mjs'
import {medir} from '../Movimiento/medir.mjs'
import {persona} from '../../../PrototipoWeb/figuras.js'
import {caras,indice,cruces,T} from './malla.mjs'
import {prepararActores,liberarActores} from '../../../PrototipoWeb/actuacion.js'
const {max}=Math
const n=x=>Math.round(x*1e7)/1e7
const v=(...p)=>new T.Vector3(...p)
const casos=(process.env.CASOS||'andar,correr,gh,planta,ramal,giro,marcha,arranque,parado,subida,bajada').split(',')
const detalle=!!process.env.DETALLE
const ficheros=[import.meta.url,...['./malla.mjs','../Movimiento/series.mjs','../Movimiento/medir.mjs'].map(k=>new URL(k,import.meta.url))]
const registro={firmas:fuentes(ficheros),hz:60,series:{}}
for(const caso of casos){
    const actor=persona('elvira'),paso=medir(actor)
    const w={data:{p:[0,0],s:{ramal:false}}},st={nodes:{elvira:actor}}
    const m=actor.getObjectByName('Jubón, manto y cinto')
    const h=actor.getObjectByName('Cabeza y tocado')
    const falda=actor.getObjectByName('Saya y bajos')
    const piernas=falda.parent.children.filter(o=>o.name==='Pierna y caña')
    const brazos=m.children.filter(o=>o.name==='Manga').map(A=>[A,A.getObjectByName('Antebrazo y mano')])
    const q=registro.series[caso]={muestras:0,vPaso:0,conRamal:0,palmaMaxima_m:0,cortes:{},bajo_mm:1e6,esquina_mm:0,saltoMano_mm:0,manoEnElCuerpo_mm:0,saltoCuerpo_mm:0,saltoCabeza_mm:0}
    const reportar=(id,i,x,extra)=>{
        if(!x)return
        const c=q.cortes[id]??={n:0,desde:i,hasta:i,max:0}
        c.n++
        c.hasta=i
        if(x>c.max){c.max=x;c.i=i;c.testigo=extra}
        if(detalle)console.log(caso,i,id,x,JSON.stringify(extra))
    }
    const palma=b=>b.localToWorld(v(0,-.287,-.008))
    let anterior,manto
    for(const [i,d] of pruebas[caso]().entries()){
        const pose=paso(d),pleno=actor.userData.movimiento?.impulso>=.99999
        const {x,y,a,suelo,t,ramal}=d
        const base=actor.position.y
        const pies=actor.userData.apoyos.map(o=>o.matrixWorld.clone())
        st.sueloElvira=(u,z)=>suelo(x+Math.cos(a)*u-Math.sin(a)*z,y-Math.sin(a)*u-Math.cos(a)*z)-base
        w.data.p=[x,y];w.speed=d.v;w.data.s.ramal=!!ramal;w.data.t=t
        const antes=brazos.map(([A,B])=>palma(B))
        const f0=actor.userData.agarre.getWorldPosition(v())
        const restaurar=prepararActores(st,w,{reloj:t})
        actor.updateMatrixWorld(true)
        q.muestras++
        if(pleno)q.vPaso++
        if(ramal)q.conRamal++
        const marco=actor.matrixWorld.clone().invert()
        const actual={manos:brazos.map(([A,B])=>palma(B)),cabeza:h.getWorldPosition(v()),cuerpo:m.getWorldPosition(v())}
        actual.locales=actual.manos.map(o=>o.clone().applyMatrix4(marco))
        if(anterior){
            for(const [id,p] of [['Cuerpo','cuerpo'],['Cabeza','cabeza']]){
                const r=actual[p].distanceTo(anterior[p])*1000
                if(r>q['salto'+id+'_mm']){q['salto'+id+'_mm']=r;q['i'+id]=i}
            }
            for(let k=0;k<2;k++){
                const r=actual.manos[k].distanceTo(anterior.manos[k])*1000
                const relativo=actual.locales[k].distanceTo(anterior.locales[k])*1000
                if(relativo>q.manoEnElCuerpo_mm){q.manoEnElCuerpo_mm=relativo;q.iLocal=i;q.ladoLocal=k}
                if(r>q.saltoMano_mm){q.saltoMano_mm=r;q.iMano=i;q.lado=k}
            }
        }
        anterior=actual
        for(let k=0;k<2;k++){
            assert(pies[k].equals(actor.userData.apoyos[k].matrixWorld),'Varió el pie de apoyo')
            if(pleno)q.palmaMaxima_m=max(q.palmaMaxima_m,actual.manos[k].distanceTo(antes[k]))
        }
        if(ramal)assert(f0.distanceTo(actor.userData.agarre.getWorldPosition(v()))<1e-8,'Varió el ancla')
        const l=falda.geometry.attributes.position
        const P=j=>v().fromBufferAttribute(l,(j+32)%32).applyMatrix4(falda.matrixWorld)
        let peorSuelo=0
        for(let j=0;j<32;j++){
            const p=P(j),z=suelo(p.x,-p.z)
            const c=1000*(p.y-z)
            if(c<q.bajo_mm){
                q.bajo_mm=c;q.iBajo=i
                q.testigoBajo={p:p.toArray(),j,x,y,a,base}
            }
            if(c<0) peorSuelo=max(peorSuelo,-c)
            const arco=P(j-1).lerp(P(j+1),.5).distanceTo(p)*1000
            if(arco>q.esquina_mm){q.esquina_mm=arco;q.iEsquina=i}
        }
        reportar('bajo↔suelo',i,peorSuelo,q.testigoBajo)
        const {desde,hasta}=m.geometry.userData.capa
        manto??=indice(caras(m,null,desde,hasta))
        const saya=indice(caras(falda,null,0,8*32*6))
        for(const [k,[A,B]] of brazos.entries()){
            const lado=k?'D':'I'
            for(const [id,pieza,obj,mat] of [
                ['manga↔manto',manto,A,A.matrix],['puño↔manto',manto,B,A.matrix.clone().multiply(B.matrix)],
                ['bota↔saya',saya,actor.userData.apoyos[k],actor.userData.apoyos[k].matrix],
                ['caña↔saya',saya,piernas[k],piernas[k].matrix]]){
                const {n,testigo}=cruces(pieza,caras(obj,mat,0,undefined,pieza))
                reportar(id+lado,i,n,testigo)
            }
        }
        restaurar()
        for(const [k,[A,B]] of brazos.entries())assert(palma(B).distanceTo(antes[k])<1e-8)
    }
    liberarActores(st)
    console.log(caso,q.muestras,'en paso',q.vPaso,'palma',n(q.palmaMaxima_m),'bajo',n(q.bajo_mm),'esquina',n(q.esquina_mm),'salto',n(q.saltoMano_mm),q.iMano,JSON.stringify(Object.fromEntries(Object.entries(q.cortes).map(([k,a])=>[k,[a.n,a.max,a.i]]))))
}
guardar('prenda',registro,ficheros)
