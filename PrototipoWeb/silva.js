// Separar los apoyos leídos en fotografías del centro de una copa de vuelo.
// Las posiciones NIR se conservan para medir la cobertura de 2025.
import paso from '../Arte/Villa/Ortigales/Ramaje.json' with {type:'json'}
import jardin from '../Arte/Villa/Castron/Copas.json' with {type:'json'}
import {copas} from './ramas.js'
const ajustes=new Map(jardin.grupos.map(q=>[q.x+' '+q.y,q]))
export function ejemplares(){
 const lista=copas()
 lista.push(jardin.extra)
 return lista.map(o=>{
    // La Peña. El centro estaba a 16 cm del límite de la baranda en su
    // cara sur. La mediana de 22 ecos sobre el parterre a 3,85–5,07 m
    // sobre rasante da U 1,071, V −19,757. Apoyo estimado, no de campo.
    if(o.x===-99.875&&o.y===487.09375)return {...o,pie:[-99.604489,486.352948]}
    if(o.x===paso.costado.x&&o.y===paso.costado.y)return {...o,...paso.costado.envolvente}
    if(o.x>28&&o.x<37&&o.y>77&&o.y<90){
      const g=paso.grupos.find(t=>t.x===o.x&&t.y===o.y)
      if(g)return {...o,...g.envolvente,medicion:[o.x,o.y]}
    }
    const i=o.x>-96&&o.x<-73&&o.y>535&&o.y<569&&ajustes.get(o.x+' '+o.y)
    return i?{...o,pie:i.apoyo,tinte:i.tinte}:{...o,pie:[o.x,o.y]}
 })
}
