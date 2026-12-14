// Desde la primera partida, alcanzar la mula y tomar el ramal con R.
// La cámara gira un cuarto de vuelta hacia la pared o hacia la plaza.
// Se intercambian las teclas para conservar la dirección de la marcha.
()=>{
 const pruebas={}
 for(const t of [145,157])for(const lado of [-1,1]){
    const iz=lado<0
    const nombre='ramal'+(iz?'I':'D')+t
    pruebas[nombre]=[[t,'w+'],[12],[1,'r'],[45,'',393*lado,16,240],
        [192,iz?'a':'d'],[75,iz?'w':'s'],[140,iz?'d':'a'],[42],[1,'r'],[36]]
 }
 return pruebas
}
