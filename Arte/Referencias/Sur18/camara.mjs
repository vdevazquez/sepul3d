// Variante aislada del último control geométrico de cámara. No se escribe ningún archivo del prototipo.
import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
const motor=new URL('../../../PrototipoWeb/motor.js',import.meta.url)
function preparar(usar){
 const fuente=readFileSync(motor,'utf8')
 const previo=fuente.includes('limitarTechoSur')
 if(previo===usar)return fuente
 const importacion="import {limitarTechoSur,enGaleria,anticiparPilares} from '../Arte/Referencias/Sur18/techo.js'\n"
 const antes='  const endY=eye+length*Math.sin(pitch)'
 const despues=antes.replace('const endY','let endY')
 const destino='  this.arm=Math.min(fraction,this.arm+'
 const hombro='const cerca=shoulder&&!first&&(this.follow?.line===access||wall(d.p,2,d.lab)?.id===\'Pretil\')'
 const hombro18=hombro.replace('&&(this.follow','&&(galeria||this.follow')
 const rango='  const rango=guiado?1.65*dt:10'
 const rango18='  const galeria=usarNube&&d.lab&&!first?enGaleria(d.p):0\n  const rango=guiado?1.65*dt:galeria?(1.38+9*(1-galeria))*dt:10'
 const ceder='  if(fraction<.87){'
 const ceder18='  if(fraction<.87&&!galeria){'
 const liberar='dt*(lowMotion?3.6:6)'
 const liberar18='dt*(lowMotion?3.6:6-2.15*galeria)'
 const giro='const camYaw=shoulder?d.yaw+ladera*enlace*'
 const giro18='const camYaw=shoulder?d.yaw+(galeria?galeria*factor:ladera*enlace)*'
 const texto='  if(usarNube&&d.lab&&!first){\n'+
'    const bajo=limitarTechoSur(d.p,eye,target,endY,1)\n'+
'    if(bajo){\n'+
'      endY=bajo.altura;pitch+=bajo.giro\n'+
'      fraction=Math.min(fraction,cameraRay(d.p,eye,target,endY,true,this.fixed,true))\n'+
'    }\n'+
'    if(galeria)fraction=Math.min(fraction,1-galeria*(1-anticiparPilares(d.p,target)))\n'+
'  }\n'
 const bloque=fuente.includes('bajo.tope??1,cameraRay')?texto.replace('fraction,cameraRay','fraction,bajo.tope??1,cameraRay'):texto
 let source=usar?importacion+fuente.replace(antes,despues).replace(rango,rango18).replace(ceder,ceder18).replace(liberar,liberar18).replace(giro,giro18).replace(destino,bloque+destino).replace(hombro,hombro18):
    fuente.replace(importacion,'').replace(rango18,rango).replace(ceder18,ceder).replace(liberar18,liberar).replace(giro18,giro).replace(despues,antes).replace(bloque,'').replace(hombro18,hombro)
 // Con teclado temporal se sigue leyendo la marca al controlar el giro y la recuperación.
 if(!usar&&source.includes('galeria')){
  source=source.replace('const galeria=usarNube&&d.lab&&!first?enGaleria(d.p):0','const galeria=0')
  if(!source.includes('const galeria='))source=source.replace(rango,'  const galeria=0\n'+rango)
 }
 if(!source.includes(usar?bloque:antes)||(!usar&&source.includes('limitarTechoSur')))throw Error('Revisar el montaje de la prueba de cámara')
 return source
}
function montar(ruta,source){
 return registerHooks({load(url,ctx,next){
  if(url===ruta.href)return {format:'module',source,shortCircuit:true}
  return next(url,ctx)
 }})
}
export function ajustarCamara(usar){
 const source=preparar(usar)
 montar(motor,source)
 return source
}
export async function camaraDePrueba(usar){
 const ruta=new URL(motor)
 ruta.searchParams.set('cubierta18',String(usar))
 const h=montar(ruta,preparar(usar))
 try{return await import(ruta.href)}finally{h.deregister()}
}
