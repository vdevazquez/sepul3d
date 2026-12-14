 // Al retirar la sección de la mano, conservar los dos extremos y suprimir
 // el nudo intermedio que menos altera la longitud de la curva ya dibujada.
 let eliminar=1,merma=Infinity
 if(r.anclado){
  const p=r.forma
  for(let i=1;i<p.length-1;i++){
   const perdida=p[i-1].distanceTo(p[i])+p[i].distanceTo(p[i+1])-p[i-1].distanceTo(p[i+1])
   if(perdida<merma){merma=perdida;eliminar=i}
  }
 }
