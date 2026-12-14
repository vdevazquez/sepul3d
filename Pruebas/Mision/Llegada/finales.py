"""Ver el final público, el silencio y las opciones de navegación del cuaderno."""
import sys
sys.dont_write_bytecode=True
from jugada import Juego,abrir,sync_playwright,sha,os,D,Path
def navegar(q):
    q.tecla('j')
    estado=q.s()
    panel=q.panel()
    filas=[]
    def medir(entrada):
        q.p.wait_for_timeout(360)
        datos=q.js("""()=>{const sheet=document.getElementById('sheet'),b=sheet.getBoundingClientRect()
        const lineas=[...sheet.querySelectorAll('li,button[data-n]')].map(e=>({r:e.getBoundingClientRect(),texto:e.innerText}))
        return {inicio:sheet.scrollTop,alto:sheet.clientHeight,contenido:sheet.scrollHeight,
            visible:lineas.filter(z=>z.r.top>=b.top&&z.r.bottom<=b.bottom).map(z=>z.texto),
            foco:document.activeElement?.id||document.activeElement?.tagName,
            centro:[b.x+b.width/2,b.y+b.height/2]}}""")
        filas.append({'entrada':entrada,**datos})
        return datos
    inicio=medir('J')
    for k in ['PageDown','ArrowDown','PageDown','PageUp','Home']:
        q.tecla(k);medir(k)
    q.cerrar();q.tecla('j');medir('J')
    q.p.mouse.move(*inicio['centro'])
    for i in range(8):
        q.p.mouse.wheel(0,232)
        r=medir('rueda')
        if any('Lope escucha' in x for x in r['visible']):
            q.foto('14_Tres_opciones')
            break
    assert q.s()==estado
    q.cerrar()
    q.informe['navegacion']={'panel':panel,'pasos':filas}
    print('Desplazamiento',[(v['entrada'],v['inicio'])for v in filas],flush=True)
def final(q):
    q.caso='Publicar'
    q.importar(D/'Estados/ramal_15.json')
    navegar(q)
    q.marcha(160);q.espera(2400,'lope')
    q.elegir_accion('lope','queja')
    q.foto('15_Restitucion')
    q.marcha(21);q.ir([27,-38.5])
    q.abrir('ines')
    publico=q.panel()
    q.foto('16_Adelanto')
    q.cerrar()
    q.elegir_accion('ines','aceptar','Aceptar el porte y cobrar el adelanto')
    q.copia('Adelanto cobrado')
    r=q.resumen()
    assert (r['pan'],r['cola'],r['adelanto'])==(14,1,'cobrado')
    q.caso='Guardar silencio'
    q.importar(D/'Estados/libre_25.json')
    q.elegir_accion('descanso','callar')
    q.foto('17_Silencio')
    q.marcha(21);q.ir([27,-38.5]);q.abrir('ines')
    callar=q.panel()
    q.foto('18_Cola')
    q.cerrar();q.copia('Adelanto perdido')
    c=q.resumen()
    assert (c['pan'],c['cola'],c['adelanto'])==(3,7,'cancelado')
    q.ir(21);q.marcha(53.8);q.ir([54.5,-18.5])
    q.abrir('martin');reparar=q.panel()
    assert any('porte tardío' in p for p in reparar['opciones'])
    q.foto('19_Otra_oportunidad')
    q.cerrar()
    q.informe.update(alba_publica=r,alba_silencio=c,puesto_publica=publico,puesto_silencio=callar,reparar=reparar)
    a,b=q.informe['saltos']
    assert 'Lope ordenó devolver' in a['mensaje'] and 'Callaste.' in b['mensaje']
    q.terminar('Pantallas.json')
def ejecutar(html):
    os.environ['MESA']='1';os.environ['LP_NUM_THREADS']='1'
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    with sync_playwright()as pw:
        b,p=abrir(pw,960,540,qs='?qa=1&inicio=1',game=html.resolve())
        q=Juego(p,D)
        try:
            q.inicializar(html,'finales')
            q.informe['archivos']['finales.py']=sha(D/'finales.py')
            final(q)
        finally:b.close()
if __name__=='__main__':ejecutar(Path(sys.argv[1]).resolve())
