"""Partidas puras y posturas independientes justo antes de abrir cada intercambio."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from control import Control,guardar,limitar,sync_playwright,opciones,sha

POSTURA="""cada=>{
  const {w,stage}=game
  toma.dibujar({cada,ocultar:true})
  const matriz=o=>({nombre:o.name,visible:o.visible,p:o.position.toArray(),giro:o.rotation.toArray(),escala:o.scale.toArray(),mundo:o.matrixWorld.toArray()})
  const personajes={}
  for(const id of ['elvira','mula','puesto','corral','ines','lope',...Array.from({length:w.state.cola},(_,i)=>'fila'+i)]){
    const o=stage.nodes[id]
    if(!o)continue
    o.updateWorldMatrix(true,true)
    const piezas=[]
    if(o.visible)o.traverseVisible(obj=>{if(obj!==o&&obj.name)piezas.push(matriz(obj))})
    personajes[id]={...matriz(o),piezas}
  }
  return {p:w.data.p,m:w.data.m,t:w.data.t,horario:w.data.s.minuto,estado:w.state,posiciones:w.pos,
    marcha:{vel:w.vel,speed:w.speed,ms:w.ms,arm:w.arm},camara:matriz(stage.cam),personajes}
}"""

def guardar_antes(q,id,destino):
    if id not in ('ines','corral'):return
    d=q.js('game.w.data')
    s=d['s']
    if s['resolucion']!='abierta' or not s['pacto']:return
    revision=s['revision']
    if revision not in range(8,12):return
    accion=['cargarS1','descargarS1','cargarS2','descargarS2'][revision-8]
    assert (id=='corral')==accion.startswith('cargar')
    if accion in q.d.setdefault('maniobras',{}):return
    assert not q.js('game.menu||game.stage.porte||game.w.follow')
    partida=destino/(accion+'.json')
    gestos=destino/(accion+'_Postura.json')
    destino.mkdir(exist_ok=True,parents=True)
    guardar(partida,d)
    info=q.js(POSTURA,q.cada)
    assert q.js('game.w.data')==d
    guardar(gestos,dict(accion=accion,revision=revision,cuadro=q.n,paso=q.n*q.cada,html=q.d['html'],
                         hz=60,fps_salida=q.fps,partida=sha(partida),**info))
    q.d['maniobras'][accion]=dict(cuadro=q.n,partida=sha(partida),postura=sha(gestos))
    print('Justo antes de E',partida,flush=True)
    q.guardar()

class Maniobras(Control):
    def abrir(self,id):
        guardar_antes(self,id,self.op.maniobras)
        super().abrir(id)
    def recorrido(self):
        self.d['controles']['maniobras.py']=sha(__file__)
        super().recorrido()
        assert list(self.d['maniobras'])==['cargarS1','descargarS1','cargarS2','descargarS2']

if __name__=='__main__':
    p=opciones()
    p.description=__doc__
    p.add_argument('--maniobras',type=Path,required=True)
    op=p.parse_args()
    assert op.via=='pacto'
    limitar()
    with sync_playwright() as pw:Maniobras(pw,op).ejecutar()
