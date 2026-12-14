/** Extrae las nueve señales de la misma síntesis que ejecuta Three.js.
 * El empaquetado temporal permite probar la función privada sin exponerla
 * como parte de la interfaz del juego.
 */
import {createRequire} from 'node:module'
import {readFileSync,writeFileSync,mkdirSync,mkdtempSync,unlinkSync,rmdirSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
const raiz=new URL('../../../PrototipoWeb/',import.meta.url),destino=new URL('./Banco/',import.meta.url)
const req=createRequire(new URL('package.json',raiz))
const fuente=readFileSync(new URL('fauna.js',raiz),'utf8')
const temporal=mkdtempSync(join(tmpdir(),'sepulveda-audio-')),modulo=join(temporal,'muestras.cjs')
const datos=[]
try{
 await req('esbuild').build({bundle:true,format:'cjs',platform:'node',outfile:modulo,
    stdin:{resolveDir:fileURLToPath(raiz),contents:fuente+'\nexport {generar,sr}'}})
 const {generar,sr}=req(modulo)
 mkdirSync(destino,{recursive:true})
 for(const tipo of ['balido','resuello','resoplido'])for(let i=0;i<3;i++){
    const iter=generar(tipo,i)
    let resultado
    do resultado=iter.next();while(!resultado.done)
    const a=resultado.value
    const n=a.length*2,w=Buffer.alloc(44+n)
    w.write('RIFF',0);w.writeUInt32LE(36+n,4);w.write('WAVEfmt ',8)
    w.writeUInt32LE(16,16);w.writeUInt16LE(1,20);w.writeUInt16LE(1,22)
    w.writeUInt32LE(sr,24);w.writeUInt32LE(sr*2,28);w.writeUInt16LE(2,32);w.writeUInt16LE(16,34)
    w.write('data',36);w.writeUInt32LE(n,40)
    for(let j=0;j<a.length;j++){
        if(!Number.isFinite(a[j])||Math.abs(a[j])>1.00001)throw Error('Muestra fuera de rango')
        w.writeInt16LE(Math.round(32767*a[j]),44+j*2)
    }
    const nombre=tipo+i+'.wav'
    writeFileSync(new URL(nombre,destino),w)
    datos.push({nombre,canales:1,hz:sr,bits:16,muestras:a.length,segundos:a.length/sr,sha256:createHash('sha256').update(w).digest('hex')})
 }
}finally{
 try{unlinkSync(modulo)}catch{}
 rmdirSync(temporal)
}
writeFileSync(new URL('./banco.json',import.meta.url),JSON.stringify(datos,null,2)+'\n')
console.log(datos.length,'WAV mono generados')
