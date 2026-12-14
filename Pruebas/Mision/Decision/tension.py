"""Cancelar cada porte en cinco instantes y recargar en mitad de la segunda entrega."""
from math import ceil,dist
from pathlib import Path
from time import perf_counter
import sys
sys.dont_write_bytecode=True
from control import Control,limitar,sync_playwright,opciones,sha,firma,D
from maniobras import guardar_antes
from lector_porte import Sonda,opciones_sonda,inventario

OBJETOS="""n=>{
  const {nodes,scene}=game.stage
  let aqui=[]
  for(const id of ['corral','mula','puesto']){
    const o=nodes[id].getObjectByName('Saco '+n)
    if(nodes[id].visible&&o?.visible)aqui.push(id)
  }
  const extra=scene.children.filter(o=>o.name==='Traslado · S'+n)
  for(const o of extra)if(o.visible)aqui.push('traslado')
  return {visible:aqui,traslados:extra.length,actrices:scene.children.filter(o=>o.name==='Elvira · porte').length}
}"""

CUENTAS={
    'Viaje_1_cargar_fin':({'corral':['S2'],'mula':['S1']},0,0),
    'Viaje_1_entregar_fin':({'mula':[],'puesto':['S1']},5,3),
    '07_Primera_entrega_recuperada':({'mula':[],'puesto':['S1']},5,3),
    'Viaje_2_cargar_fin':({'corral':[],'mula':['S2']},0,0),
    'Viaje_2_entregar_fin':({'mula':[],'puesto':[]},12,2),
    '09_Alba':({'mula':[],'puesto':[]},12,2),
}
ROSTROS={
    '02_Oferta':'sol','03_Deuda':'sol',
    'Viaje_1_entregar_oferta':'ines','Viaje_1_entregar_fin':'ines',
    'Viaje_2_entregar_oferta':'ines','09_Alba':'ines','10_Ines':'ines',
    '13_Turno':'sol','14_Confirmado':'sol'
}

# El juego atiende keydown en window durante la propagación normal. El primer
# testigo se instala en captura y el segundo después del controlador del juego.
RELOJ="""()=>{
    const r={}
    addEventListener('keydown',e=>{
        r.tecla=e.code
        r.antes=!!game.stage.porte
        r.inicio=performance.now()
    },{capture:true,once:true})
    addEventListener('keydown',e=>{
        r.fin=performance.now()
        r.despues=!!game.stage.porte
        r.cancelacion_ms=r.fin-r.inicio
    },{once:true})
    return r
}"""

class Interrumpir(Control):
    def abrir(self,id):
        if self.op.maniobras:guardar_antes(self,id,self.op.maniobras)
        super().abrir(id)

    def recorrido(self):
        self.d['controles']['tension.py']=sha(__file__)
        if self.op.maniobras:self.d['controles']['maniobras.py']=sha(D/'maniobras.py')
        self.sonda=Sonda(self)
        self.d['interrupciones']=[]
        self.d['representaciones']={}
        if self.op.siluetas:self.d['rostros']={}
        self.d['contactos']={}
        self.d['hz_geometria']=self.op.hz_geometria
        super().recorrido()
        assert len(self.d['interrupciones'])==21
        assert self.d['representaciones'].keys()==CUENTAS.keys()
        if self.op.siluetas:assert self.d['rostros'].keys()==ROSTROS.keys()
        assert len(self.d['contadores']['cambios'])==4
        assert len(self.d['cambios'])==7

    def objetos(self,n):
        self.js('toma.dibujar({cada:1,ocultar:true})')
        return self.js(OBJETOS,n)

    def marca(self,nombre):
        estado=super().marca(nombre)
        if self.op.siluetas and nombre in ROSTROS:
            if nombre not in self.fotos and '*' not in self.fotos:
                self.js('toma.dibujar({cada:1,ocultar:true})')
            self.d['rostros'][nombre]=self.sonda.rostro(ROSTROS[nombre])
            self.guardar()
        if nombre not in CUENTAS:return estado
        # Comprobar las figuras de escena por separado de la contabilidad
        # interna, incluidos el retorno de la copia y el cambio de jornada.
        actual=inventario(self)
        self.d['representaciones'][nombre]=actual
        self.guardar()
        sacos,pan,fila=CUENTAS[nombre]
        esperado=dict(sacos=sacos,pan=list(range(1,pan+1)),fila=list(range(fila)),extras=0)
        assert actual==esperado,(nombre,actual,esperado)
        if 'puesto' in sacos:assert (estado['pan'],estado['cola'])==(pan,fila)
        return estado

    def lugar_cliente(self):
        return self.js("""()=>{
          const o=game.stage.nodes.fila0
          return o.visible?[o.position.x,-o.position.z]:null
        }""")

    def decidir(self,id,k,texto,porte=False,marca=None):
        if not porte:return super().decidir(id,k,texto)
        self.sonda.preparar()
        n=k[-1]
        fases=['inicio','toma','camino','apoyado','ultimo']
        if k=='descargarS2':fases.append('recargar')
        for fase in fases:
            datos=self.js('game.w.data')
            sacos=datos['s']['sacos']
            lugar=sacos['S'+n]
            esperado=dict(visible=[lugar],traslados=0,actrices=0)
            antes=self.objetos(n)
            cliente=self.lugar_cliente()
            assert antes==esperado,(k,fase,esperado,antes)
            manual=self.js('game.read("manual")')
            auto=self.js('game.read("auto")')
            self.clic(texto)
            h=self.js('game.stage.porte.inspeccion.marcas')
            ult=ceil(self.leer()['porte']*60)-1
            pasos={'inicio':1,'toma':ceil(h['toma']*60)+1,'camino':round((h['salida']+h['llegada'])*30),
                'apoyado':ceil(h['deja']*60)+2,'ultimo':ult,'recargar':ceil(h['deja']*60)+2}[fase]
            # Pulsar las acciones que deben permanecer bloqueadas durante un porte.
            self.tecla('w','down')
            for tecla in ('h','t','j','m','r'):self.tecla(tecla)
            if fase=='ultimo':
                lista=self.d['contactos'][k]=[]
                faltan=pasos
                while faltan:
                    bloque=min(60//self.op.hz_geometria,faltan)
                    self.avanzar(bloque)
                    self.objetos(n)
                    lista.append(self.sonda.leer())
                    faltan-=bloque
            else:self.avanzar(pasos)
            self.tecla('w','up')
            situacion=self.leer()
            assert situacion['porte'] and not situacion['menu'] and situacion['revision']==datos['s']['revision']
            durante=self.objetos(n)
            assert durante==dict(visible=['traslado'],traslados=1,actrices=1),durante
            geometria=self.sonda.leer()
            apartado=self.lugar_cliente()
            assert self.js('game.w.data')==datos
            assert self.js('game.read("auto")')==auto
            if fase=='recargar':
                reloj=perf_counter()
                self.recargar('Entrega_interrumpida')
                tiempos=dict(recarga_con_controles_ms=(perf_counter()-reloj)*1000)
                assert self.js('game.read("auto")')==datos
            else:
                monitor=self.p.evaluate_handle(RELOJ)
                reloj=perf_counter()
                self.tecla('Escape')
                envio=(perf_counter()-reloj)*1000
                tiempos=self.js('o=>o',monitor)
                monitor.dispose()
                assert tiempos['tecla']=='Escape' and tiempos['antes'] and not tiempos['despues'],tiempos
                assert tiempos['cancelacion_ms']>=0
                tiempos['envio_playwright_ms']=envio
                assert 'Traslado cancelado' in self.leer()['mensaje']
                assert self.js('game.read("auto")')==auto
            assert not self.js('game.stage.porte')
            assert self.js('game.read("manual")')==manual
            despues=self.objetos(n)
            assert despues==antes,(k,fase,antes,despues)
            vuelta_cliente=self.lugar_cliente()
            if cliente is None:assert vuelta_cliente is None
            else:assert dist(vuelta_cliente,cliente)<.001,(k,fase,cliente,vuelta_cliente)
            vuelta=self.js('game.w.data')
            assert vuelta==datos,(k,fase,[u for u,v in datos.items() if v!=vuelta.get(u)])
            registro=dict(accion=k,fase=fase,cuadro=self.n,instante_s=pasos/60,fraccion=situacion['fraccion'],
                duracion_porte_s=situacion['porte'],tiempos=tiempos,
                revision=datos['s']['revision'],sacos=sacos,antes=antes,durante=durante,despues=despues,geometria=geometria,
                cliente=dict(antes=cliente,durante=apartado,despues=vuelta_cliente),
                estado_antes=firma(datos),estado_despues=firma(vuelta),manual_igual=True)
            self.d['interrupciones'].append(registro)
            self.guardar()
            print(k,fase,round(100*situacion['fraccion'],1),'%',sacos,flush=True)
            self.abrir(id)
            assert self.boton(texto).is_visible()
        # Dejar terminar la animación por completo. Comprobar que no se repite la opción.
        super().decidir(id,k,texto,porte,marca)
        assert self.p.locator('#sheet:not([hidden]) button[data-n]').filter(has_text=texto).count()==0

if __name__=='__main__':
    p=opciones()
    p.description=__doc__
    p.set_defaults(fps=60,reiniciar=True)
    p.add_argument('--maniobras',type=Path)
    p.add_argument('--hz-geometria',type=int,default=5,choices=[5,10,15,20,30,60])
    opciones_sonda(p)
    args=p.parse_args()
    assert args.via=='pacto' and args.fps==60
    limitar()
    with sync_playwright() as pw:Interrumpir(pw,args).ejecutar()
