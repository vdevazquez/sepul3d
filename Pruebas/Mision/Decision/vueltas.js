// El cambio de sentido en la primera partida. M es marcha y C es carrera.
// En quieto, tocar y frente el sufijo 5 deja el ratón centrado. Los sufijos
// 0, 4, 6 y 10 apartan el rumbo −5, −1, +1 y +5 píxeles, respectivamente.
()=>{
 const pruebas={}
 for(const s of ['','+']){
  const n=s?'C':'M'
  for(const [a,b] of [['w','s'],['d','a'],['a','d'],['s','w']])for(const espera of [0,5,45]){
    const pref=n+a+b+espera
    pruebas[pref]=[[78,a+s],...(espera?[[espera]]:[]),[96,b+s],[60]]
  }
  for(const dx of [-5,-1,0,1,5]){
    pruebas[n+'quieto'+(5+dx)]=[[1,'',dx],[108,'s'+s],[60]]
    pruebas[n+'tocar'+(5+dx)]=[[1,'',dx],[8,'s'+s],[60]]
    pruebas[n+'frente'+(5+dx)]=[[78,'w'+s],[1,'s'+s,dx],[95,'s'+s],[60]]
  }
  pruebas[n+'zigzag']=[[78,'w'+s],...Array.from({length:4},()=>[[18,'s'+s],[18,'w'+s]]).flat(),[60]]
  pruebas[n+'cuadro']=[...['w','d','s','a','w'].map(k=>[48,k+s]),[60]]
 }
 return pruebas
}
