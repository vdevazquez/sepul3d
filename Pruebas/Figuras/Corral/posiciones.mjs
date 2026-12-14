/** Aísla las exclusiones antes del porte, incluida la migración del guardado.
 * Los filtros son los del barrido en ../variantesPorte.mjs. Sin distinguir
 * cuándo se coloca la mula se comparan ráfagas con orígenes diferentes. */
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {registerHooks} from 'node:module'

const ruta=s=>new URL(s,import.meta.url)
const web=s=>ruta('../../../PrototipoWeb/'+s)
const leer=f=>JSON.parse(readFileSync(f))
const firma=f=>createHash('sha256').update(readFileSync(f)).digest('hex')
const origenes=['05_Camino_del_Trigo','06_Ultima_entrega'].map(f=>ruta('../../Mision/Partidas/'+f+'.json'))
const tipos=['sinObras','desdeGuardado','directa']
const clave=c=>[c.accion,c.r,c.az].join('/')
async function lote(modo){
    assert(tipos.includes(modo))
    if(modo==='sinObras'){
        // Separar el grafo de módulos de control mediante la consulta de URL.
        // El resto de escenarios carga las fuentes del proyecto sin cambios.
        const url=web('contornos.json')
        const datos=leer(url).filter(q=>!['Margen','Curva','Peana'].includes(q.id))
        registerHooks({resolve(id,ctx,next){
            const r=next(id,ctx)
            if(!ctx.parentURL?.endsWith('?control9')||!r.url.startsWith(ruta('../../../').href))return r
            if(r.url.includes('/node_modules/')||r.url.includes('?'))return r
            return {...r,url:r.url+'?control9'}
        },load(id,ctx,next){
            if(id===url.href+'?control9')return {format:'json',source:JSON.stringify(datos),shortCircuit:true}
            return next(id,ctx)
        }})
    }
    const cargar=url=>import(url.href+(modo==='sinObras'?'?control9':''))
    const {World,offset,bearing}=await cargar(web('motor.js'))
    const {places,dist,wall,nearObstacle,lerp,clear}=await cargar(web('geo.js'))
    const {PLANO}=await cargar(web('continuidad.js'))
    const {lotesMuretes,conflicto}=await cargar(ruta('../../../Arte/Subida/Ladera/salvar.js'))
    const casos=[]
    for(const carga of [true,false]){
        const origen=leer(origenes[carga?0:1])
        // La serie histórica partía de dos guardados 9. Mantener esta entrada
        // aunque los guiones se vuelvan a registrar bajo un plano posterior.
        origen.plano=9
        if(modo==='directa'){
            new World(origen)
            assert.equal(origen.plano,PLANO)
        }
        for(const lado of [1,2])for(const r of [1.73,2.4,3.8,5.3])for(let az=0;az<360;az+=30){
            const d=structuredClone(origen)
            const k='S'+lado,destino=carga?'corral':'ines',accion=(carga?'cargar':'descargar')+k
            d.s.sacos[k]=d.s.sacos[lado===1?'S2':'S1']=carga?'corral':'mula'
            d.s.auxilio=r>4.4
            d.s.ramal=false
            d.m=offset(places[destino],Math.PI*az/180,r)
            d.ma=bearing(d.m,d.p)
            const a={accion,r,az,m:d.m.slice(),ma:d.ma,p:d.p.slice(),plano:d.plano}
            const lotes=lotesMuretes().map(l=>({id:l.id,afecta:conflicto(l,d)})).filter(l=>l.afecta)
            if(lotes.length)a.conflictos=lotes
            const w=new World(d)
            const delta=dist(d.m,a.m),otro=dist(d.p,a.p)
            if(w.ajustePlano||delta>1e-8||otro>1e-8){
                a.adaptacion={m:d.m.slice(),ma:d.ma,p:d.p.slice(),delta,otro}
            }
            const cierre=wall(d.m,.57,d.lab)
            const v=dist(d.p,d.m),ind=w.solid.findIndex(o=>nearObstacle(d.m,o,.57))
            if(cierre){
                a.fallo='muro'
                a.detalle=cierre
            }else if(v<.79){
                a.fallo='Elvira'
                a.detalle={distancia:v}
            }else if(ind>=0){
                a.fallo='ocupado'
                const o=w.solid[ind]
                const nombre=Object.keys(w.pos).find(k=>w.pos[k]&&dist(o[0],w.pos[k])<1e-6)
                a.detalle={nombre:nombre??'otro',indice:ind,pos:o[0],radio:o[1],distancia:dist(d.m,o[0])}
            }else{
                const partida=new World(structuredClone(d))
                const {m,lab}=partida.data,objetivo=partida.pos[destino]
                const ctx=partida.context(destino)
                const r2=partida.act(destino,accion)
                if(!r2.ok){
                    const radio=d.s.auxilio ? .24 : .09
                    const n=Math.ceil(dist(m,objetivo)/Math.min(.18,radio))
                    let barrera
                    for(let i=1;i<=n;i++){
                        const punto=lerp(m,objetivo,i/n),corte=wall(punto,radio,lab)
                        if(corte){
                            barrera={radio,punto,paso:i,total:n,...corte}
                            break
                        }
                    }
                    assert.equal(!barrera,clear(m,objetivo,radio,lab))
                    a.fallo='accion'
                    a.detalle={texto:r2.texto,id:barrera?.id,barrera,auxilio:d.s.auxilio,
                        distanciaMula:ctx.distanciaMula,pasoMula:ctx.pasoMula,mulaCerca:ctx.mulaCerca}
                }
            }
            casos.push(a)
        }
    }
    return casos
}
{
    const fuentes=[...['motor.js','geo.js','contornos.json','continuidad.js','mision.js','contactoMula.js'].map(web),
        ...origenes,ruta('posiciones.mjs'),ruta('../variantesPorte.mjs'),ruta('Aceptadas9.json'),ruta('../../../Arte/Subida/Ladera/salvar.js')]
    const hashes=()=>Object.fromEntries(fuentes.map(f=>[f.pathname.split('/').at(-1),firma(f)]))
    const firmas=hashes()
    const base=leer(ruta('Aceptadas9.json'))
    const aceptadas=new Set()
    for(const [accion,rangos] of Object.entries(base.combinaciones)){
        for(const [r,azimuts] of Object.entries(rangos))for(const az of azimuts)aceptadas.add(clave({accion,r,az}))
    }
    assert.equal(aceptadas.size,168)
    const resumen={},lineas={}
    let orden
    for(const tipo of tipos){
        const casos=await lote(tipo)
        if(!orden)orden=casos.map(clave)
        assert.deepEqual(casos.map(clave),orden)
        const q={candidatas:casos.length,admitidas:0,rectificadas:0,exclusiones:{},perdidas:[],ganadas:[]}
        assert.equal(q.candidatas,192)
        for(const c of casos){
            const id=clave(c)
            if(c.fallo){
                const razon=c.fallo+' · '+(c.detalle.id??c.detalle.nombre??c.detalle.texto??'cercanía')
                q.exclusiones[razon]=(q.exclusiones[razon]||0)+1
                if(aceptadas.has(id))q.perdidas.push(id)
            }else{
                q.admitidas++
                if(!aceptadas.has(id))q.ganadas.push(id)
            }
            if(c.adaptacion)q.rectificadas++
            if(!c.fallo&&!c.adaptacion&&!c.conflictos&&aceptadas.has(id))continue
            const {m,p,ma,fallo,detalle,conflictos,adaptacion}=c
            const fila=lineas[id]??={m,p,ma,admitidaAntes:aceptadas.has(id)}
            fila[tipo]={fallo,detalle,conflictos,adaptacion}
        }
        resumen[tipo]=q
        console.log(tipo,JSON.stringify(q))
    }
    assert.deepEqual(firmas,hashes())
    const informe={firmas,node:process.version,resumen,lineas}
    if(process.argv.includes('--guardar'))writeFileSync(ruta('Posiciones.json'),JSON.stringify(informe,
        (k,v)=>typeof v==='number'?+v.toFixed(7):v,2)+'\n')
}
