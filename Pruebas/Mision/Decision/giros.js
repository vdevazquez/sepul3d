// Aproximaciones desde el inicio de la primera partida. La letra I o D
// indica el sentido del primer arrastre, a izquierda o a derecha.
()=>{
 const pruebas={}
 for(const s of [-1,1]){
  const n=s<0?'I':'D'
  // Mantener el personaje quieto tras retroceder y recorrer un arco de
  // unos 120° de ida y vuelta. El último movimiento acaba mirando al frente.
  for(const t of [148,153,154,156,160,169,180,210]){
   pruebas['hombro'+n+t]=[[t,'s+'],[60],[96,'',s*524,80],[48],[96,'',-s*524,-80],[60]]
  }
  // Correr hacia la esquina y desviarse. Se varían el ángulo y la duración
  // del primer tramo para alcanzar lados distintos del saliente del Trigo.
  for(const x of [-132,-88,-44,0,44,88,132,176]){
   for(const t of [105,144]){
    pruebas['quina'+n+t+'g'+(x+132)]=[[42,'',x],[t,'w+'],[90,'w+',s*393,30],[36],[75,s<0?'a':'d'],[75]]
   }
  }
  // Mirar hacia arriba mientras se gira corriendo y repetir el giro al revés.
  for(const x of [-120,-80,-40,0,40,80,120]){
   pruebas['giro'+n+(x+120)]=[[42,'',x],[109,'w+'],[70,'w+',s*524,-130],[30],[140,'',-s*524,130],[24]]
  }
 }
 return pruebas
}
