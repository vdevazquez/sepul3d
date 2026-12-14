// Desde la maniobra deriva, repetir el contacto con el muro 0543. En el
// primer paso tras llegar se rectifica el rumbo un número entero de píxeles.
()=>{
 const pruebas={}
 for(const dx of [0,-1,1,-5,5,-12,12,-36,36,-60,60,-90,90,-135,135,-180,180]){
   const nombre='roce'+(dx<0?'I':'D')+Math.abs(dx)
   pruebas[nombre]=[[120,'w+'],[120,'w+',786],[48],[60,'w',-393],[1,'w+',dx],[150,'w+']]
 }
 return pruebas
}
