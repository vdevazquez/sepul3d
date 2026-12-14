// En las revisiones con el controlador general de marcha se conserva la animación
// del visor para los ensayos antiguos. La nueva interfaz se prueba por separado.
import {sustituirAnclajes}from'./compas.mjs'
export function adaptarAnclajes(original){
 let codigo=sustituirAnclajes(original)
 const cambia='if(marcha&&suelo!==plano)return marcha('
 if(codigo.includes(cambia))codigo=codigo.replace(cambia,'if(marcha&&suelo!==plano&&!padre.userData.lecturaRecta)return marcha(')
 else if(codigo.includes('locomocion('))throw Error('Examinar la combinación de visores y marcha antes de continuar')
 return codigo
}

