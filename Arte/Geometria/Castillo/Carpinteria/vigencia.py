"""Verificación local de lectura de la portada y de la variante opcional de tendidos."""
from pathlib import Path
import tempfile,sys,hashlib,os,json,re
sys.dont_write_bytecode=True
from comparar import D,G,T,leer,sha,fichas,construir

def comprobar():
    comprobados=set()
    def verificar(path,firma):
        assert sha(path)==firma,path
        comprobados.add(path.resolve())
    for carpeta,nombre in [(D,'Portada'),(T,'Tendido')]:
        info=leer(carpeta/(nombre+'.json'))
        for suf in ('blend','glb'):verificar(carpeta/(nombre+'.'+suf),info['sha256_'+suf])
        control=leer(carpeta/'Malla.json')
        assert info['sha256_glb']==control['modelo']
        assert info['antecedente']==control['antecedente']
        verificar(carpeta/('control.py'if carpeta==D else'validar.py'),control['script'])
        for k,firma in info.get('fuentes',{}).items():verificar(carpeta/k,firma)
        for k,firma in control.get('fuentes',{}).items():verificar(carpeta/k,firma)
        for doc in carpeta.glob('LEEME.md'):
            for url in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf8')):
                if url.startswith('https://'):continue
                ruta=doc.parent/url.split('?')[0]
                assert ruta.is_file(),ruta
    portada=leer(D/'Portada.json')
    verificar(D.parent/'Materiales/Fabrica.glb',portada['antecedente'])
    verificar(D/'Portada.glb',leer(T/'Tendido.json')['antecedente'])
    v=leer(D/'Vistas.json')
    verificar(D/'vistas.py',v['sha256']['vistas.py'])
    for k,path in [('A',D.parent/'Materiales/Fabrica.blend'),('B',D/'Portada.blend')]:
        verificar(path,v['lotes'][k]['modelo'])
        for q in v['lotes'][k]['vistas'].values():verificar(D/'Vistas'/q['captura'],q['sha256'])
    for k,h in leer(D/'Zocalo.json')['fuentes'].items():verificar(G.parent/k,h)
    medida=leer(D/'Medidas.json')
    verificar(D/'medir.py',medida['script'])
    verificar(D.parent/'Portal1/Lectura.json',medida['lectura_sha256'])
    for k in ('A','B'):assert medida['lecturas'][k]['sha256']==v['lotes'][k]['vistas']['Baja']['sha256']
    reserva=leer(D/'Reserva.json')
    verificar(D/'reserva.py',reserva['script'])
    verificar(D.parent/'Mirada/Proyeccion.json',reserva['optica'])
    verificar(D/'Zocalo.json',reserva['Zocalo.json'])
    for i in [0,1]:
        paso=medida['resumen']['paso_estimado_m']
        assert paso['B'][i]<paso['A'][i]
        madera=reserva['madera']
        d=madera['2016']['paso_est_m'][i]
        assert abs(madera['B']['paso_est_m'][i]-d)<abs(madera['A']['paso_est_m'][i]-d)
    e=leer(T/'Encuentros.json')
    verificar(T/'encuentros.py',e['script'])
    verificar(T/'Tendido.glb',e['lote'])
    n=leer(T/'Nube.json')
    verificar(T/'nube.py',n['prueba'])
    verificar(G/'Portales/campanas.py',n['campanas'])
    verificar(T/'Tendido.json',n['tendido'])
    assert len(n['coberturas'])==2
    for k,firma in leer(T/'Lectura.json')['firmas'].items():verificar((G if k=='Opticas.json'else T)/k,firma)
    faroles=leer(T/'Faroles.json')
    for k,firma in faroles['fuentes'].items():
        ruta={'Esquina25_ensayo.glb':G.parent/'Referencias'/k,'Norte_ensayo.glb':G/k}.get(k,T/k)
        verificar(ruta,firma)
    assert min(q['holgura_inferior_m']for q in faroles['medidas'].values())>.35
    assert len(fichas)==5
    with tempfile.TemporaryDirectory()as tmp:
        informe=leer(D/'Prueba_lector.json')
        for k,firma in informe['sha256'].items():verificar(D/k,firma)
        assert not informe['fallos']and not informe['peticiones_externas']
        assert len(informe['interfaz'])==4 and all([t[0]for t in fichas]==r['pares']for r in informe['interfaz'])
        assert construir(Path(tmp)/'Portada.html')==informe['autonomo']['sha256']
    print(len(comprobados),'archivos contrastados. Cinco pares, dos tamaños de pantalla y dos formas de apertura.')
if __name__=='__main__':comprobar()
