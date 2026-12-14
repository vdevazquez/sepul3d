/** Compara las cotas antiguas (retícula de 50 cm) con el terreno definitivo
 * del ensayo bajo la posición corregida. Se cuentan pares de figuras. */
import {G,leer,guardar,fuentes}from'./banco.mjs'
const ajustes=leer('Casos.json').filter(c=>c.tras.ajuste)
const grupos={},todos={n:0}
for(const c of ajustes){
 const grupo=grupos[c.grupo]??={n:0}
 const d=[G.dist(c.p,c.tras.p),G.dist(c.m,c.tras.m)],z=[Math.abs(c.z[0]-G.height(c.tras.p)),Math.abs(c.z[1]-G.height(c.tras.m))]
 for(const q of [grupo,todos]){
  q.n++
  q.ramal=(q.ramal??0)+Number(c.ramal)
  q.cambioPlanoMismoLugarSobreDosMetros=(q.cambioPlanoMismoLugarSobreDosMetros??0)+Number(Math.max(Math.abs(c.z[0]-G.height(c.p)),Math.abs(c.z[1]-G.height(c.m)))>2)
  q.sobreDosMetrosZ=(q.sobreDosMetrosZ??0)+Number(Math.max(...z)>2)
  q.sobreDosMetrosZAmbos=(q.sobreDosMetrosZAmbos??0)+Number(Math.min(...z)>2)
  q.afectaElvira=(q.afectaElvira??0)+Number(z[0]>2)
  q.afectaMula=(q.afectaMula??0)+Number(z[1]>2)
  for(const [i,k]of ['Elvira','Mula'].entries())for(const [l,x]of [['planta',d],['cota',z]]){
   const m=l+k
   if(!q[m]||x[i]>q[m].maximo)q[m]={maximo:x[i],grupo:c.grupo,k:c.k}
  }
 }
}
guardar({fuentes,todos,grupos},'Alturas')
console.log(todos)
