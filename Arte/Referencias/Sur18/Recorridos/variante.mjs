// Variante de comparación. Se ejecuta únicamente en el proceso de prueba de mandos.
import assert from 'node:assert/strict'
export function sinAmortiguacionInterior(t){
 const condicion="  const ordinaria=!this.follow&&!first&&!zona&&!ladera\n  if(ordinaria&&galeria<1){"
 const soltar=`  }else if(dt>0){
   this.reserva=null;this.giroLente=null;this.ritmoLente=0;this.ritmoBrazo=0
   // La mirada sigue amortiguada dentro del soportal, aunque el brazo lo limite la viga.
   if(!ordinaria)this.inclinacionSuave=null
  }`
 const mirar="  const inclinacion=ordinaria?d.pitch+cabeceo(this,dt,libremente-d.pitch,lowMotion):libremente"
 for(const sello of [condicion,soltar,mirar])assert.equal(t.split(sello).length,2,'Revisar el montaje del ensayo')
 return t.replace(condicion,"  const ordinaria=!this.follow&&!first&&galeria<1&&!zona&&!ladera\n  if(ordinaria){")
   .replace(soltar,"  }else if(dt>0){this.reserva=null;this.giroLente=null;this.ritmoLente=0;this.ritmoBrazo=0;this.inclinacionSuave=null}")
   .replace(mirar,mirar.replace('const inclinacion','const exterior')+"\n  const inclinacion=exterior+galeria*(libremente-exterior)")
}
