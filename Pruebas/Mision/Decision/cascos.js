// Contrastar la pose dibujada con las cuatro marcas enviadas al sombreador.
// La sombra de contacto está centrada 21 mm por delante del pivote del casco.
(stage) => {
  const o=stage.nodes.mula,sh=stage.shadows.mula
  const pies=o.userData.apoyos,marcas=sh.material.uniforms.pies.value
  if(pies.length!==4||marcas.length!==4)throw Error('Faltan apoyos de la mula')
  const red=x=>Math.round(x*1e6)/1e6
  const error_mm=pies.map((pie,i)=>{
    const m=marcas[i],a=pie.rotation.y,p=pie.position
    const esperado=pie.parent.localToWorld(p.clone().set(p.x-.021*Math.sin(a),p.y,p.z-.021*Math.cos(a)))
    const mostrado=sh.localToWorld(p.clone().set(m.x,0,m.y))
    return red(1000*Math.hypot(mostrado.x-esperado.x,mostrado.z-esperado.z))
  })
  return {error_mm,sombra:sh.visible,mula:o.visible,peso:marcas.map(m=>red(m.z))}
}
