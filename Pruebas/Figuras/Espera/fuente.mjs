import{createRequire}from'node:module'
import{readFileSync}from'node:fs'
export const calle=new URL('../../../PrototipoWeb/',import.meta.url)
export const f=x=>new URL(x,calle),tmp=s=>new URL(s,import.meta.url)
export const T=createRequire(f('package.json'))('three')
export const {World}=await import(f('motor.js'))
export const {personaFila,rumboFila,sueloVisual,persona,objeto}=await import(f('figuras.js'))
export const {situar}=await import(f('pisadas.js'))
export const {places,dist}=await import(f('geo.js'))
export const estado=n=>JSON.parse(readFileSync(f('../Pruebas/Mision/'+(n===10?'Jugador/Alba_reparada.json':
 'Partidas/'+({7:'07_Alba_publica',8:'08_Alba_privada',9:'09_Alba_silencio'})[n]+'.json'))))
export function partida(n=9){
 const d=estado(n)
 const w=new World(d);w.configure(false,true);w.updateNPCs()
 return w
}
export function formar(p,i,w,nuevo=true){
 const pt=w.pos['fila'+i],pref=w.pos[i?'fila'+(i-1):'ines']
 const yaw=nuevo?rumboFila(i,pt,pref):1.18
 const suelo=situar(p,pt,yaw)
 return (t=w.data.t)=>{
  p.userData.animate(t,0,0,false,suelo)
  p.updateMatrixWorld(true)
 }
}
