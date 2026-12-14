"""Añade una cota conservadora para el trazo y el rombo bajo el rótulo."""
def ampliar(texto):
 texto=texto.replace(' const proyectar=',""" const marca=etiquetas=>{
  const m=etiquetas.grano
  if(!m)return null
  const [iz,ar,de,ab]=m,l=s.labels.grano,c=(iz+de)*.5
  const ancho=parseFloat(l.style.getPropertyValue('--ancla'))||0
  const a=c+ancho
  return {x:a,y:ab+2,desplazamiento:ancho,caja:[Math.min(a,c)-4.3,ab-2.3,Math.max(a,c)+4.3,ab+6.3]}
 }
 const proyectar=""")
 texto=texto.replace('const list=Object.values(etiquetas)','const list=Object.values(etiquetas),rotulo=marca(etiquetas);z.linea=0')
 texto=texto.replace('if(list.some','if(rotulo&&dentro(x,y,rotulo.caja))z.linea++\n   if(list.some')
 texto=texto.replace('etiquetas:l,camara','etiquetas:l,rotulo:marca(l),camara')
 return texto
