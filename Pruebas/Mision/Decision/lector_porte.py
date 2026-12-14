"""Observaciones in situ sobre las mallas del traslado, después de dibujar cada pose."""
from control import D,sha

def opciones_sonda(p):
    p.add_argument('--entorno',action='store_true',help='Examinar también cabeza, soportes, Inés y mula.')
    p.add_argument('--siluetas',action='store_true',help='Medir la superficie proyectada de saco, manos y rostro frente a las demás figuras.')

class Sonda:
    def __init__(self,q):
        self.q=q
        self.contactos=(D/'contactos.js').read_text(encoding='utf8')
        q.d['controles'].update({'contactos.js':sha(D/'contactos.js'),'lector_porte.py':sha(__file__)})
        q.d['entorno']=q.op.entorno
        if q.op.entorno:
            q.d['controles']['cascos.js']=sha(D/'cascos.js')
            self.cascos=(D/'cascos.js').read_text(encoding='utf8')
        if q.op.siluetas:
            q.d['controles']['siluetas.js']=sha(D/'siluetas.js')
            q.d['siluetas']=[q.op.ancho,q.op.alto]
            self.raster=(D/'siluetas.js').read_text(encoding='utf8')

    def preparar(self):
        # El controlador de Playwright conserva el lector en la página, sin
        # añadir variables a window. Una recarga exige crear otro contexto.
        if hasattr(self,'lector'):self.lector.dispose()
        src='([ancho,alto,mas])=>{const contactos=('+self.contactos+'\n)\n'
        if self.q.op.entorno:src+='const cascos=('+self.cascos+'\n)\n'
        src+='const medir=('+self.raster+'\n)(ancho,alto)\n' if self.q.op.siluetas else ''
        src+='return ()=>{ const m=contactos(mas)\n'
        if self.q.op.entorno:src+='m.cascos=cascos(game.stage)\n'
        if self.q.op.siluetas:src+='m.siluetas=medir(game.stage)\n'
        src+='return m }}'
        self.lector=self.q.p.evaluate_handle(src,[self.q.op.ancho,self.q.op.alto,self.q.op.entorno])

    def leer(self):
        return self.q.js('(medir)=>medir()',self.lector)

    def rostro(self,id):
        archivo=D/'dialogo.js'
        self.q.d['controles'][archivo.name]=sha(archivo)
        operacion=archivo.read_text(encoding='utf8')
        # La página puede haberse vuelto a cargar entre la firma y la vuelta a Sol.
        src='persona=>{ const proyectar=('+self.raster+'\n)(innerWidth,innerHeight)\n'
        src+='return ('+operacion+'\n)(proyectar,persona) }'
        return self.q.js(src,id)

INVENTARIO="""()=>{
  const {nodes,scene}=game.stage
  const sacos={},pan=[],fila=[]
  for(const id of ['corral','mula','puesto']){
    const o=nodes[id]
    if(!o.visible)continue
    sacos[id]=[]
    o.traverseVisible(p=>{
      if(p.name.startsWith('Saco '))sacos[id].push('S'+p.name.slice(5))
      if(p.name.startsWith('Hogaza '))pan.push(Number(p.name.slice(7)))
    })
  }
  for(let i=0;i<7;i++)if(nodes['fila'+i]?.visible)fila.push(i)
  const extras=scene.children.filter(o=>o.name.startsWith('Traslado · ')||o.name==='Elvira · porte')
  return {sacos,pan,fila,extras:extras.length}
}"""

def inventario(q):
    q.js('cada=>toma.dibujar({cada,ocultar:true})',q.cada)
    return q.js(INVENTARIO)
