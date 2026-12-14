import datos from './vistasFoto.json' with {type:'json'}
import castillo from '../Arte/Referencias/Fotografias/castillo.jpg'
import norte from '../Arte/Referencias/Fotografias/norte.jpg'
import carcel from '../Arte/Referencias/Fotografias/carcel.jpg'
import azogue2025 from '../Arte/Referencias/Fotografias/azogue2025.jpg'
import casa from '../Arte/Referencias/Fotografias/casa.jpg'
// Miniaturas completas, independientes del modelo. No se proyectan sobre la malla.
const urls={castillo,norte,carcel,azogue2025,casa}
export const fotos=datos.map(v=>({...v,fuente:urls[v.archivo]}))
export function orientar(cam,v){
 const [a,r,b]=v.orden_yzx
 cam.position.set(v.p[0],v.z,-v.p[1])
 cam.rotation.set(b,a,r,'YZX')
 cam.aspect=v.W/v.H
 cam.fov=360/Math.PI*Math.atan(v.H/(2*v.focal_px))
 cam.updateProjectionMatrix()
 // El ajuste de verticales del Azogue tiene centro principal desplazado.
 cam.projectionMatrix.elements[9]=v.cy*2/v.H-1
 cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
 cam.updateMatrixWorld()
}
export function nombreFoto(v){
 return v.autor+' · '+v.fecha.split('-').reverse().join('/')+' · '+v.licencia
}
