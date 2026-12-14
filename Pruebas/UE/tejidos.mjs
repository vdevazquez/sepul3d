/** Exportación local de la trama de prueba y de las coordenadas del paño.
 * Conserva el orden de vértices de FIG1. Regenerar si se retoca una prenda.
 */
import {persona,mula,objeto,personaFila} from '../../PrototipoWeb/figuras.js'
import {situar} from '../../PrototipoWeb/pisadas.js'
import {createRequire} from 'node:module'
import {writeFileSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const web=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url))
const T=web('three')
const nombres=['ines','domingo','sancha','martin','yusuf','lope','sol','mula',null,null,null,'oveja1','oveja2','oveja3',null,'elvira','vecino','vecina',null,null,'saco1','saco2',null,null,null,...Array.from({length:7},(_,i)=>'fila'+i)]
const fila=JSON.parse(readFileSync(new URL('../Figuras/Espera/GLB/Fila.json',import.meta.url)))
const huella=d=>createHash('sha256').update(d).digest('hex')
const entero=n=>{const b=Buffer.alloc(4);b.writeUInt32LE(n);return b}
const guardar=(ruta,datos)=>{
    const dst=new URL(ruta,import.meta.url)
    if(process.argv.includes('--comprobar'))assert.ok(readFileSync(dst).equals(datos),ruta)
    else writeFileSync(dst,datos)
}
const banco=[Buffer.from('HIL1'),entero(nombres.filter(Boolean).length)]
const modelos=[]
let mascara=null,total=0
for(const [modelo,id] of nombres.entries()){
    if(!id)continue
    const espera=modelo>=25
    const raiz=espera?personaFila(modelo-25):id==='mula'?mula():id.startsWith('oveja')||id.startsWith('saco')?objeto(id):persona(id)
    if(espera){
        const ficha=fila.integrantes[modelo-25]
        assert.equal(id,ficha.id)
        const apoyo=situar(raiz,[ficha.este,ficha.norte],ficha.rumbo*Math.PI/180)
        raiz.userData.animate(fila.tiempo,0,0,false,apoyo)
        raiz.position.set(0,0,0)
        raiz.rotation.set(0,0,0)
    }
    const glb=readFileSync(new URL('../Figuras/'+(espera?'Espera/':'')+'GLB/'+id+'.glb',import.meta.url))
    const n=glb.readUInt32LE(12),doc=JSON.parse(glb.toString('utf8',20,n+20))
    const primitiva=doc.meshes[0].primitives[0],pos=doc.accessors[primitiva.attributes.POSITION]
    const base=28+n+doc.bufferViews[pos.bufferView].byteOffset
    const hilos=[],cuenta={}
    let indice=0
    raiz.updateMatrixWorld(true)
    // En Blender la rotura se añadió al final del flujo para preservar
    // la numeración de las 17 piezas anteriores, aunque cuelga del lomo.
    const mallas=[]
    raiz.traverseVisible(o=>{if(o.isMesh)mallas.push(o)})
    const costura='Rotura y cabos del remiendo'
    if(id==='mula')mallas.sort((a,b)=>Number(a.name===costura)-Number(b.name===costura))
    for(const o of mallas){
        const {position}=o.geometry.attributes
        let hilo=o.geometry.attributes.hilo
        if(!hilo){
            // La costura abierta lleva pigmento propio, sin trama. La clase
            // cero conserva su color y el orden de la extensión de FIG1.
            if(espera)assert.ok(o.name.startsWith('Puesto'),o.name)
            else{
                assert.equal(id,'mula')
                assert.equal(o.name,'Rotura y cabos del remiendo')
                assert.equal(position.count,118)
                assert.equal(indice,4479)
            }
            hilo=new T.BufferAttribute(new Float32Array(4*position.count),4)
        }
        if(mascara===null){
            const prueba={uniforms:{},vertexShader:'',fragmentShader:''}
            o.material.onBeforeCompile(prueba)
            mascara=prueba.uniforms.tramas.value.image
        }
        assert.equal(hilo.count,position.count)
        const v=new T.Vector3()
        for(let i=0;i<position.count;i++,indice++){
            v.fromBufferAttribute(position,i).applyMatrix4(o.matrixWorld)
            for(let k=0;k<3;k++)assert.equal(Math.fround(v.getComponent(k)),glb.readFloatLE(base+12*indice+4*k))
            const clase=hilo.getW(i)
            assert.ok(Number.isInteger(clase)&&clase>=0&&clase<=148)
            cuenta[clase]=(cuenta[clase]||0)+1
        }
        for(const valor of hilo.array)assert.ok(Number.isFinite(valor))
        hilos.push(Buffer.from(hilo.array.buffer,hilo.array.byteOffset,hilo.array.byteLength))
    }
    assert.equal(indice,pos.count)
    const datos=Buffer.concat(hilos)
    assert.equal(datos.length,16*indice)
    total+=indice
    banco.push(entero(modelo),entero(indice),datos)
    modelos.push({id,modelo,vertices:indice,clases:cuenta,sha256_glb:huella(glb),sha256_hilo:huella(datos)})
}
// Trama de datos lineal sin perfil de color. Targa BGRA 32 bits con origen NO.
// Se conserva el mismo orden vertical de la DataTexture que alimenta el banco.
const {width,height,data}=mascara
assert.equal(width,256);assert.equal(height,256)
const tga=Buffer.alloc(18+width*height*4)
tga[2]=2;tga.writeUInt16LE(width,12);tga.writeUInt16LE(height,14);tga[16]=32;tga[17]=40
for(let i=0;i<data.length;i+=4){
    tga[18+i]=data[i+2];tga[19+i]=data[i+1];tga[20+i]=data[i];tga[21+i]=data[i+3]
}
const binario=Buffer.concat(banco)
const ficha={version:'HIL1',procedencia:'PrototipoWeb/figuras.js',semilla:1300,total,
    canales:['sarga','pelo','vellón','poro'],sha256_rgba:huella(data),sha256_tga:huella(tga),
    sha256_spl:huella(binario),modelos}
guardar('../../Content/Datos/Hilos.spl',binario)
guardar('Tramas.tga',tga)
guardar('Tejidos.json',Buffer.from(JSON.stringify(ficha,null,2)+'\n'))
console.log('HIL1 ·',modelos.length,'figuras,',total,'vértices compatibles con el orden exacto del GLB. Trama RGBA 256 × 256.')
