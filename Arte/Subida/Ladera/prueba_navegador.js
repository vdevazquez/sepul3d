banco=>{
 const g=game,salida=[]
 const eq=(nombre,a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(nombre+' '+JSON.stringify([a,b]).slice(0,320))}
 const punto=(nombre,a,b)=>{if(Math.hypot(a[0]-b[0],a[1]-b[1])>1e-6)throw Error(nombre+' '+JSON.stringify([a,b]))}
 for(const [id,{entrada,tras}]of Object.entries(banco.guardas)){
  const inicio=performance.now()
  g.resume({...entrada,lab:false})
  eq(id,g.w.data.plano,10)
  eq(id,g.w.data.s,entrada.s)
  eq(id,g.w.data.p,entrada.p);eq(id,g.w.data.m,entrada.m)
  eq(id,g.w.ajustePlano,false)
  g.close();g.press('map')
  const boton=[...document.querySelectorAll('button[data-n]')].find(o=>o.textContent.includes('Probar el paso del Azogue y los frentes en estudio'))
  if(!boton)throw Error('Activación desde mapa no disponible en '+id)
  boton.click()
  const activa=g.w.data.lab
  eq(id,activa,!tras.ajuste)
  const t=performance.now()
  g.resume(entrada)
  const ms=performance.now()-t
  eq(id,g.w.ajustePlano,tras.ajuste)
  const d=g.w.data
  eq(id,d.plano,10);eq(id,d.s,entrada.s)
  punto(id,d.p,tras.p);punto(id,d.m,tras.m)
  if(Math.abs(d.ma-tras.ma)>1e-6)throw Error('rumbo '+id)
  if(!g.save('manual'))throw Error('Fallo al guardar '+id)
  const manual=g.read('manual')
  eq(id,manual,d)
  g.resume(manual)
  eq(id,g.w.data,d)
  eq(id,g.w.ajustePlano,false)
  if(!g.save())throw Error('Fallo al almacenar '+id)
  eq(id,g.read('auto'),manual)
  salida.push({id,activa,ajuste:tras.ajuste,plano:d.plano,segundaCorreccion:g.w.ajustePlano,ms,tiempo:performance.now()-inicio})
 }
 return salida
}
