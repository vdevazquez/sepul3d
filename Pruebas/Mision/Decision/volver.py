"""Verificar las cuatro copias de la conversación en un segundo perfil de Chromium."""
from pathlib import Path
import argparse,hashlib,json,sys,zipfile
from types import SimpleNamespace
sys.dont_write_bytecode=True
from control import PARTIDAS,Control,limitar,guardar,sync_playwright,sha
from lector_porte import inventario

def leer(f):
    return json.loads(f.read_text(encoding='utf8'))

def armar(plan,archivos,carpeta):
    titulo='Los dos sacos · Cuatro instantes en la Plaza del Trigo'
    texto=f"""{titulo}

Partidas reales de la prueba con Beltrán. Necesitas Jugar.html de la versión compatible.
Guarda lo que estés jugando antes de importar. Abre Ajustes con H y elige Exportar JSON para conservar tu propia partida.
Al importar se reemplaza el guardado automático. Puedes volver a tu partida cargando el archivo que hayas exportado.

Descomprime este paquete. En el juego pulsa H y elige Importar JSON. Selecciona solo uno de los cuatro archivos numerados.
Las opciones de cámara son tuyas. V alterna la vista en tercera persona y la vista a 1,65 m.

01 · Tres caminos
Antes de decidir. Consulta J y la pestaña Falta. Desde T puedes callar hasta mañana.
También puedes ir a ver a Lope o a Sol y tomar otra decisión.

02 · Menos pan
Elvira ha callado. Es la mañana siguiente en la misma plaza.
Cuenta cuántas personas esperan y pregunta a Inés qué ha pasado con el adelanto.

03 · La bolsa del cantero
Mira con V desde los ojos de Elvira. Pulsa E, elige Hablar con la gente de la fila y pregunta a Beltrán.
Después de leer su respuesta abre J y la pestaña Oído. Pulsa V de nuevo para volver a ver a Elvira.

04 · La palabra de Beltrán
Después de guardar y recuperar la copia. Busca en J lo que te ha dicho.
La deuda sigue en pie. Puedes ir a ver a Martín para intentar repararla.

Los personajes y la disputa son ficticios. El puesto móvil forma parte del relato.
Los frentes y el pavimento se están contrastando con fuentes actuales.

SHA-256 del HTML utilizado en la prueba
{plan['html']}
"""
    if plan.get('origen_html'):
        texto+=f"""
Las cuatro partidas se jugaron en el plano {plan['plano_origen']}. Después se importaron, exportaron y volvieron a abrir en el plano {plan['plano_destino']}.
Las posiciones, la hora, el historial y el resto de los datos de cada partida se conservan.
SHA-256 del HTML de la partida original
{plan['origen_html']}
"""
    datos={'LEEME.txt':texto.encode('utf-8')}
    for p in archivos:datos[p.name]=p.read_bytes()
    lineas=[hashlib.sha256(v).hexdigest()+'  '+k for k,v in datos.items()]
    datos['CONTENIDO.sha256']=('\n'.join(lineas)+'\n').encode()
    paquete=carpeta/'El_trigo_y_el_pan.zip'
    with zipfile.ZipFile(paquete,'w') as z:
        for nombre,v in datos.items():
            f=zipfile.ZipInfo(nombre,date_time=(2026,1,1,0,0,0))
            f.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(f,v,compresslevel=9)
    with zipfile.ZipFile(paquete) as z:
        assert not z.testzip() and sorted(z.namelist())==sorted(datos)
        for nombre,v in datos.items():assert z.read(nombre)==v
    return dict(archivo=paquete.name,sha256=sha(paquete),bytes=paquete.stat().st_size)

def exportar(q,salida):
    q.tecla('h')
    with q.p.expect_download() as descarga:q.clic('Exportar JSON')
    salida.parent.mkdir(exist_ok=True)
    descarga.value.save_as(salida)
    q.cerrar()
    assert salida.read_bytes()==q.js('JSON.stringify(game.w.data)').encode('utf-8')
    return salida

def comprobar(q,f,n,compatibilidad):
    q.json=f
    q.importar()
    q.js('game.hud(true)')
    estado=leer(f)
    actual=q.js('game.w.data')
    assert actual==q.js('game.read("auto")')
    assert actual==dict(estado,plano=actual['plano']) and actual['plano']>=estado['plano']
    salida=exportar(q,q.raiz/'Exportadas'/f.name)
    if compatibilidad:
        # La lectura de la copia exportada también pasa por H. Si la nueva
        # geometría desplaza a alguien, esta prueba exige revisar la partida.
        q.json=salida
        q.importar()
        assert actual==q.js('game.w.data')==q.js('game.read("auto")')
        segunda=exportar(q,q.raiz/'Reabiertas'/f.name)
        assert segunda.read_bytes()==salida.read_bytes()
    else:
        assert actual==estado and salida.read_bytes()==f.read_bytes()
    a=q.leer()
    assert a['dia']==(1 if n==1 else 2) and a['estado']==('abierta' if n==1 else 'silencio')
    assert (a['pan'],a['cola'])==((5,3) if n==1 else (3,7))
    assert a['sacos']==dict(S1='corral',S2='corral')
    escena=inventario(q)
    assert escena['pan']==list(range(1,a['pan']+1))
    assert escena['fila']==list(range(a['cola']))
    assert escena['sacos']['puesto']==[] and not escena['extras']
    if n==1:
        q.tecla('j');q.libro('falta')
        for s in ('Lope escucha','Puedo ofrecer un viaje','También puedo callar'):assert s in q.leer()['panel']
        q.cerrar()
        q.tecla('t');q.clic('Callar hasta mañana')
        assert q.leer()['estado']=='silencio'
    elif n==2:
        q.tecla('j');q.libro('falta')
        assert 'Escuchar a los vecinos del Trigo.' in q.leer()['panel']
        q.cerrar();q.abrir('ines')
        assert 'Me guardo el adelanto' in q.leer()['panel']
        q.cerrar()
    elif n==3:
        q.tecla('v')
        assert q.js('game.opt.eye')
        q.tecla('e')
        q.clic('Hablar con la gente de la fila')
        if q.js("game.menu==='pick'"):q.clic('Beltrán · la bolsa de cuero')
        q.clic('¿Qué te pasa, Beltrán?')
        assert 'Tres hogazas para siete.' in q.leer()['panel']
        q.cerrar();q.tecla('v')
        assert not q.js('game.opt.eye')
    if n>=3:
        q.tecla('j');q.libro('dicho')
        assert q.leer()['panel'].count('Beltrán · «Tres hogazas para siete.')==1
        q.cerrar()
    assert q.js('game.read("auto").s')==q.js('game.w.data.s')
    return dict(archivo=f.name,sha256=sha(salida),sha256_origen=sha(f),exportacion_identica=True,revision=a['revision'],
                plano_origen=estado['plano'],plano_destino=actual['plano'],reabierta=compatibilidad,
                dia=a['dia'],estado=a['estado'],pan=a['pan'],fila=a['cola'],p=a['p'],escena=escena,
                tras_probar=q.js('game.w.data.s.revision'))

def ejecutar(pw,op):
    plan=leer(op.plan)
    html=sha(op.juego)
    assert plan['apta'] and plan['beltran']
    if not op.compatibilidad:assert plan['html']==html
    assert list(plan['copias'])==list(PARTIDAS)
    fuentes=[]
    for evento,nombre in PARTIDAS.items():
        f=op.plan.parent/'Partidas'/(nombre+'.json')
        registro=plan['copias'][evento]
        assert f.name==registro['archivo'] and sha(f)==registro['sha256']
        e=next(v for v in plan['eventos'] if v['nombre']==evento)
        assert e['revision']==registro['revision']==leer(f)['s']['revision']
        assert e['cuadro']==registro['cuadro']
        fuentes.append(f)
    ajustes=SimpleNamespace(via='silencio',juego=op.juego,destino=op.destino,partida=fuentes[0],reiniciar=False,
        fuera=False,fotos=[],fps=plan['fps_salida'],ancho=plan['ancho'],alto=plan['alto'],sin_msaa=not plan['ajustes']['msaa'])
    q=Control(pw,ajustes)
    try:
        lista=[]
        for i,f in enumerate(fuentes,1):
            lista.append(comprobar(q,f,i,op.compatibilidad))
            if i==1:assert q.js('game.w.data.s')==leer(fuentes[1])['s']
            if i==3:assert q.js('game.w.data.s.historial')==leer(fuentes[3])['s']['historial']
            print(f.name,'· ida y vuelta correcta',flush=True)
        q.recargar('fin')
        assert not q.d['errores']
        cabecera={'html':html}
        if op.compatibilidad:
            fuentes=[q.raiz/'Exportadas'/f.name for f in fuentes]
            planos={(e['plano_origen'],e['plano_destino']) for e in lista}
            assert len(planos)==1
            a,b=planos.pop()
            cabecera.update(origen_html=plan['html'],plano_origen=a,plano_destino=b)
        paquete=armar(cabecera,fuentes,q.raiz)
        informe=dict(**cabecera,plan=sha(op.plan),navegador=q.d['navegador'],
            fuentes={n:sha(Path(__file__).with_name(n)) for n in ('volver.py','lector_porte.py','control.py','guion.js')},
            ajustes=q.d['ajustes'],comprobaciones=lista,recarga=q.d['recargas'][-1],paquete=paquete)
        guardar(q.raiz/'Copias.json',informe)
        print(paquete,flush=True)
    finally:q.b.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('juego',type=Path)
    p.add_argument('plan',type=Path)
    p.add_argument('destino',type=Path)
    p.add_argument('--compatibilidad',action='store_true',help='Probar otra compilación. Admitir exclusivamente un cambio en el número de plano y reabrir cada JSON exportado.')
    op=p.parse_args()
    limitar()
    with sync_playwright() as pw:ejecutar(pw,op)
