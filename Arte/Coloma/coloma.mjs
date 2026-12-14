// Módulo de lectura aislado. Recibe reglas de Los dos sacos sin depender de un DOM ni del reloj.
const CAMPOS=['resolucion','dia','testigo','martin','cliente','deudora','adelanto','trabajo','tardia','devueltos','diaDevolucion','pan','cola']
const tardanza=s=>!s.tardia||s.resolucion==='silencio'
function admisible(c){
 if(!c||Object.keys(c).length!==CAMPOS.length||!CAMPOS.every(k=>Object.hasOwn(c,k)))return false
 if(!['publica','privada','silencio'].includes(c.resolucion)||!tardanza(c))return false
 if(!Number.isSafeInteger(c.dia)||c.dia<2||![0,1,2].includes(c.devueltos))return false
 if(![c.testigo,c.martin,c.cliente,c.deudora,c.tardia].every(k=>typeof k==='boolean'))return false
 if(c.trabajo!==null&&!((c.resolucion==='publica'&&c.trabajo==='Porte de Inés con adelanto cobrado')||
    (c.resolucion==='privada'&&c.trabajo==='Viaje de Sol confirmado · pendiente')))return false
 if(c.resolucion==='publica'&&!!c.trabajo!==(c.adelanto==='cobrado'))return false
 if(c.martin!==(c.resolucion!=='publica')||c.cliente!==!(c.resolucion==='publica'&&c.testigo))return false
 if(c.deudora!==(c.tardia||c.resolucion==='privada'))return false
 if(c.diaDevolucion!==null&&!(c.tardia&&c.devueltos===2&&Number.isSafeInteger(c.diaDevolucion)&&c.diaDevolucion>=2&&c.diaDevolucion<=c.dia))return false
 // Fuera de horario se conservan ceros de visibilidad en mundo(). Una copia nunca permite cambiar la oferta.
 const reparto={publica:[14,1],privada:[12,2],silencio:c.diaDevolucion!==null&&c.dia>c.diaDevolucion?[8,4]:[3,7]}
 const [pan,cola]=reparto[c.resolucion]
 if(!(c.pan===0&&c.cola===0)&&!(c.pan===pan&&c.cola===cola))return false
 if(c.resolucion==='silencio')return c.adelanto==='cancelado'&&(c.tardia||c.devueltos===0)
 return c.devueltos===2&&(c.resolucion==='publica'?['disponible','cobrado'].includes(c.adelanto):c.adelanto==='porte perdido')
}
export function heredar(s,reglas){
 if(!reglas.validar(s)||s.resolucion==='abierta')return null
 const v=reglas.mundo(s)
 const c={resolucion:s.resolucion,dia:s.dia,testigo:s.hechos.Testigo,martin:v.trabajoMartin,cliente:v.clienteSancha,deudora:!!s.deuda.elvira,adelanto:s.adelanto,trabajo:s.trabajo,tardia:s.reparacionTardia,devueltos:v.entregados,diaDevolucion:s.diaDevolucionTardia??null,pan:v.pan,cola:v.cola}
 if(!admisible(c))throw Error('Revisar el contrato del capítulo anterior.')
 return c
}
export function iniciar(c){
 if(!admisible(c))throw Error('Falta el desenlace de Los dos sacos.')
 return {version:1,origen:{...c},pasos:[]}
}
export function memoria(c){
 if(!admisible(c))throw Error('Origen incompleto.')
 const notas=[]
 if(c.resolucion==='publica'){
  notas.push('Lope recuperó ambos sacos. Martín ha perdido la recua para este encargo.')
  if(!c.cliente)notas.push('Sancha declaró y perdió un cliente. Antes de pedirle ayuda, ofrécete a buscarle otro.')
  else notas.push('Sancha conserva a su cliente. La queja se sostuvo con la confesión de Martín.')
 }else if(c.resolucion==='privada')notas.push('Martín conserva el porte. Elegiste el pacto y perdiste el encargo mejor pagado.')
 else{
  notas.push('Callaste. Inés retiró el adelanto.')
  if(c.tardia){
   if(c.devueltos<2)notas.push('Prometiste reparar la falta. Todavía quedan sacos por entregar.')
   else if(c.diaDevolucion==null)notas.push('Se devolvieron los sacos, pero falta la fecha de entrega.')
   else notas.push(c.diaDevolucion<c.dia?'La hornada se ha recuperado en parte.':'Los sacos llegaron tarde para la hornada de hoy.')
  }else notas.push('Los dos sacos siguen en el corral.')
 }
 notas.push(c.deudora?'Debes a Sol un viaje. Leer el papel deja esa deuda pendiente.':'Martín sigue debiendo el porte a Sol.')
 if(c.trabajo)notas.push(c.trabajo+'.')
 return notas
}
const quienes={martin:'Martín',sancha:'Sancha',sola:'Elvira sola'}
function ofrecer(v){
 const o=[],c=v.origen
 const opcion=(id,t,fn)=>o.push({id,t,fn})
 const error=(id,t,explicacion)=>{
  if(!v.rectificaciones.includes(id))opcion(id,t,()=>{v.rectificaciones.push(id);v.diario.preguntas.push(explicacion);v.respuesta=explicacion})
 }
 const turno=(etapa,titulo,escena)=>Object.assign(v,{etapa,titulo,escena})
 const paso=(id,t,seccion,frase,guardar)=>opcion(id,t,()=>{guardar();v.diario[seccion].push(frase);v.respuesta=frase})
 if(!v.destino){
  turno('copia','Una hoja sin comienzo','Mencía, escribiente de la recua, entrega un dibujo cortado. Dice que una familia puede cobrar por la ribera. Nuño ofrece comprar el papel.')
  paso('guardar','Guardar la hoja para cotejarla','visto','Conservo la hoja que entregó Mencía.',()=>v.destino='elvira')
  paso('vender','Venderla y pedir recibo','visto','El recibo dice que Nuño pagó por el croquis. Mencía entregó la copia incompleta.',()=>{v.destino='nuno';v.comprador='nuno'})
 }else if(!v.acompanante){
  turno('compania','A quién pedir compañía',c.martin?'Martín conoce a los arrieros. Sancha sabe distinguir un nombre de lugar de una linde.':'Martín busca trabajo fuera. Elvira puede hacer la consulta sola o pedir ayuda a Sancha.')
  if(c.martin)paso('martin','Pedir a Martín que acompañe a Elvira','dicho','Martín recuerda que Mencía traía el papel doblado.',()=>v.acompanante='martin')
  if(c.cliente||v.favor)paso('sancha','Consultar el dibujo con Sancha','dicho','Sancha advierte que un paraje puede tener más de una era.',()=>v.acompanante='sancha')
  else paso('ofrecer','Prometer a Sancha ayuda para buscar cliente','visto','Debo acompañar a Sancha a buscar otro comprador para su ganado.',()=>v.favor=true)
  paso('sola','Seguir sola con el recibo o la hoja','visto','Asumo la lectura sin acompañante.',()=>v.acompanante='sola')
 }else if(v.destino==='nuno'&&!v.prestamo){
  turno('comprador','Quién puede mostrar el croquis','Conservas el recibo del comprador. La persona que entregó el dibujo y quien lo compró son dos personas distintas.')
  error('buscar-mencia','Pedir a Mencía que devuelva la hoja','Mencía entregó la copia. Busca el nombre del comprador en el recibo.')
  paso('buscar-nuno','Localizar a Nuño por el recibo y pedir la hoja prestada','dicho','Nuño presta la hoja para el cotejo. El recibo acredita la compra del papel.',()=>v.prestamo=true)
 }else if(!v.lectura){
  turno('rubrica','La primera línea que falta','La copia empieza en mitad de una frase. En la hoja entera se conserva el título. ¿Cómo quieres comprobarlo?')
  paso('leer','Consultar la rúbrica en la hoja entera','visto','La rúbrica trata de quien matare palomas.',()=>v.lectura='elvira')
  paso('oir','Pedir a Lope que lea el comienzo','dicho','Lope lee la rúbrica sobre quien matare palomas.',()=>v.lectura='lope')
  error('fiar','Dar por bueno el dibujo con la firma de Mencía','La firma identifica a quien entregó la copia. Sigue faltando el comienzo.')
 }else if(!v.era){
  turno('era','Qué se lee en la hoja','El croquis rotula las Eras de la Picota. ¿Qué permite afirmar el texto del folio?')
  error('calle','Señala la calle actual de Subida a La Picota.','La calle actual conserva un nombre. La copia no fija su eje ni sus portales.')
  paso('entre','Sitúa una era entre dos caminos.','visto','El texto sitúa una era entre las carreras de la Sierra y Ortoya. El nombre Picota procede del estudio de 1953.',()=>v.era=true)
  error('picazos','Identifica el Picozo con el puente de Picazos.','El parecido entre nombres no permite identificar un promontorio con un puente.')
 }else if(!v.aguas){
  turno('aguas','La unión de las aguas','Compara el croquis con la cartografía actual. ¿Qué se puede colocar sobre el mapa con la información disponible?')
  error('molinos','Una rueda de molino en la unión de los ríos.','El nodo moderno indica dónde se encuentran los cauces. No aporta una planta histórica del molino.')
  error('propiedad','El contorno de la posesión de una familia.','La mención de los cursos de agua no da los límites de una finca.')
  paso('union','La unión actual del Caslilla y el Duratón.','visto','Los cauces actuales comparten un nodo. La localización del molino queda abierta.',()=>v.aguas=true)
 }else if(!v.sentido){
  turno('verbo','Una palabra, dos sentidos','Mencía propone leer «tiene» como posesión. En la frase que describe hasta dónde llega el paraje, ¿qué quiere decir?')
  paso('extension','Se extiende hasta la era.','deducido','La forma tiene expresa extensión en este pasaje. La lectura de posesión cambia el sentido.',()=>v.sentido=true)
  error('posee','La familia posee las dos riberas.','Alvar distingue extenderse en §49 de poseer en §204. El dibujo mezcla ambos sentidos.')
 }else if(!v.conclusion){
  turno('dictamen','Qué sostendrás ante los demás','La cabecera, el nombre de la era y el curso de las aguas están cotejados. Decide qué acredita la hoja.')
  error('cobro','Reconocer el derecho de la familia a cobrar el paso.','El pasaje no aporta autorización para cobrar. Todavía haría falta una prueba distinta.')
  error('todos','Declarar que la ribera pertenece a todos.','La falta de prueba de un dominio privado tampoco acredita uno colectivo.')
  paso('reserva','Explicar que la norma protege palomas y dejar abierta la titularidad.','deducido','El límite protege palomas. Este pasaje deja sin demostrar quién posee la ribera.',()=>v.conclusion=true)
 }else if(!v.aviso){
  turno('destino','Quién conocerá tu lectura',v.comprador?'Hay que devolver el dibujo a Nuño. Conserva quién lo pagó y quién lo entregó.':'El dibujo sigue contigo. Conserva el nombre de quien lo entregó.')
  paso('lope','Dejar una advertencia a Lope','visto','Lope recibe el reparo sobre el dibujo. La titularidad queda pendiente de prueba.',()=>v.aviso='lope')
  paso('sol','Advertir a Sol antes del siguiente porte','visto','Sol recibe la advertencia. La deuda del primer capítulo conserva a su responsable.',()=>v.aviso='sol')
  if(v.comprador)paso('nuno','Entregar el reparo al comprador','visto','Nuño conserva el reparo junto al croquis que pagó.',()=>v.aviso='nuno')
 }else{
  const destino={lope:'Lope',sol:'Sol',nuno:'Nuño'}[v.aviso]
  turno('fin','Cotejo terminado',destino+' conoce tu lectura. '+(v.comprador?'El dibujo vuelve a Nuño.':'Elvira guarda el dibujo.')+' El titular de la ribera sigue sin determinarse.')
 }
 return o
}
export function vista(s){
 if(!s||s.version!==1||!admisible(s.origen)||!Array.isArray(s.pasos)||s.pasos.length>24||Object.keys(s).length!==3)throw Error('Registro de cotejo incompatible.')
 const v={origen:{...s.origen},entrego:'mencia',comprador:null,destino:null,acompanante:null,favor:false,prestamo:false,lectura:null,era:false,aguas:false,sentido:false,conclusion:false,aviso:null,respuesta:'',rectificaciones:[],diario:{visto:['El papel está cortado por arriba.'],dicho:['Mencía afirma que una familia puede cobrar junto al río.'],deducido:[],preguntas:[]}}
 for(const id of s.pasos){
  const paso=ofrecer(v).find(p=>p.id===id)
  if(!paso)throw Error('Acción sin antecedente.')
  paso.fn()
 }
 v.opciones=ofrecer(v).map(({id,t})=>({id,texto:t}))
 v.revision=s.pasos.length
 v.compania=quienes[v.acompanante]||'Por decidir'
 v.custodia=v.comprador?(v.prestamo&&!v.aviso?'Elvira · préstamo':'Nuño'):(v.destino?'Elvira':'Mencía')
 return v
}
export function avanzar(s,id,revision){
 const v=vista(s)
 if(v.revision!==revision||!v.opciones.some(p=>p.id===id))return null
 const siguiente={version:1,origen:{...s.origen},pasos:[...s.pasos,id]}
 vista(siguiente)
 return siguiente
}
export function restaurar(obj,origen){
 const v=vista(obj)
 if(!admisible(origen)||!CAMPOS.every(k=>v.origen[k]===origen[k]))throw Error('El desenlace anterior no coincide.')
 return {...iniciar(origen),pasos:[...obj.pasos]}
}
