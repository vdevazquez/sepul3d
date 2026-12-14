"""Comprobar una entrega restaurada. No necesita red.
El control básico solo usa Python. --logica requiere Node y las dependencias de PrototipoWeb.
--nativo requiere Linux, GCC y el lote --unreal. --navegador requiere Chromium y Playwright.
"""
from pathlib import Path
import hashlib,zipfile,json,subprocess,sys,argparse,tempfile

B=Path(__file__).resolve().parents[1]
REGLAS=['Mision/comprobar','Mision/secuencias','Mision/recorrer','Mision/contacto',
        'llegada','auxilio','convivencia','capas','plano','recinto','pretil',
        'control','paso','traza','retorno','encuadre','camaras','pisadas','firme','cruces']
def leer(path):
    return json.loads((B/path).read_text(encoding='utf-8'))
def exigir(v,por_que):
    if not v:raise ValueError(por_que)
def firma(f):
    with open(B/f,'rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def verificar(codigo):
    idh=f'H{codigo}'
    dirh=f'Pruebas/Web/Hito{codigo}'
    reg=leer(dirh+'/prueba.json')
    ruta='Jugar/Sepulveda.zip'
    informe={'hito':codigo,'jugable':firma(ruta),'fuente':firma('PrototipoWeb/Jugar.html')}
    exigir(informe['jugable']==reg['sha256'],'El ZIP no es el del registro de pruebas')
    with zipfile.ZipFile(B/ruta) as archivo:
        nombres=archivo.namelist()
        lineas=archivo.read('CONTENIDO.sha256').decode('utf-8').splitlines()
        firmas=dict((k,v) for v,k in (p.split('  ',1) for p in lineas))
        exigir(len(set(nombres))==len(nombres)==len(lineas)+1==len(firmas)+1,'Faltan huellas o se repiten nombres')
        exigir(set(nombres)==set(firmas)|{'CONTENIDO.sha256'},'Inventario incompleto')
        for k,v in firmas.items():
            exigir(hashlib.sha256(archivo.read(k)).hexdigest()==v,k)
        exigir(firmas['Jugar.html']==informe['fuente'],'HTML de desarrollo diferente del ZIP')
        modelos=sorted(v['sha256'] for v in json.loads(archivo.read('geometria.json')))
        exigir(modelos==sorted(reg['sumasGLB'].values()),'Mallas distintas del ensayo de navegador')
        exigir(reg['sumasCapas']=={v['archivo']:v['control']for v in json.loads(archivo.read('capas.json'))},'Matriz de alturas u oclusión')
        partidas=sorted(k for k in nombres if k.startswith('Partidas/') and k.endswith('.json'))
        exigir(len(partidas)==len(reg['partidas'])>=10,'Faltan partidas de prueba')
        for n,p in enumerate(partidas,1):
            d=json.loads(archivo.read(p))
            exigir(p.startswith(f'Partidas/{n:02d}_') and sorted(d['s']['sacos'])==['S1','S2'],p)
            exigir(all(q in ('horno','corral','mula') for q in d['s']['sacos'].values()),p)
        informe.update(modelos=len(modelos),partidas=len(partidas),ficheros=len(nombres))
    exigir(reg['guardado']['ultimo_instante']==reg['guardado']['recargado'],'Cambió el reloj al recargar')
    registros=[('Pruebas/Web/mandos.json','juego_sha256','pruebas'),
      ('Pruebas/Mision/importacion.json','html_sha256','resultados'),
      (f'Pruebas/Web/Diario/{idh}/prueba.json','sha256','casos'),
      (f'Pruebas/Web/Fuero/{idh}/registro.json','juego','casos'),
      (f'Pruebas/Web/Fachadas/{idh}/Juego/control.json','documento_sha256','pruebas'),
      (f'Pruebas/Web/Vistas{idh}/control.json','firma','registros'),
      (f'Pruebas/Web/Fotografias/{idh}/control.json','juego_sha256','tomas'),
      (f'Pruebas/Web/Llegada/{idh}/prueba.json','html','entradas')]
    informe['controles_correspondientes']={}
    for path,campo,indice in registros:
        d=leer(path)
        exigir(d[campo]==informe['fuente'],f'Otra versión del HTML en {path}')
        exigir(not d.get('errores') and len(d[indice])>0,path)
        if '/Llegada/' in path:
            exigir(d.get('apto') and len(d['capturas'])==8 and len(d['recargas'])>=2,'La llegada está pendiente de terminar')
        informe['controles_correspondientes'][path]=len(d[indice])
    par={}
    for k in ('ruta','subida'):
        a,b=[f'Pruebas/Revision/Final_{i}/{k}.json' for i in (1,2)]
        exigir(firma(a)==firma(b),f'La visualización de colisiones altera la {k}')
        t=leer(a)
        exigir(t['eventos']==reg[k] and t['eventos'][-1][-1]=='Fin del recorrido.',f'Incongruencia en los eventos de {k}')
        medir=leer('Pruebas/Web/traza.json')[k]
        exigir(medir['playerHits']==medir['cameraHits']==0 and abs(medir['frames']/60-t['eventos'][-1][0])<1e-7,k)
        par[k]={'sha256':firma(a),'frames':medir['frames'],'muestras':len(t['muestras']),'eventos':len(t['eventos'])}
    informe['control_de_recorridos']=par
    cruces=leer('Pruebas/Web/cruces.json')
    for p,h in cruces['sha256'].items():
        exigir(firma('Pruebas/'+p)==h,f'Otro control de movimiento en {p}')
    for k in ('ruta','subida'):
        a,b=[f'Pruebas/Revision/{s}/{k}.json' for s in ('Cruces','CrucesCol')]
        exigir(firma(a)==firma(b),f'Con el ramal sujeto, discrepancia en {k}')
        dat=leer(a)
        if k=='ruta':
            exigir(dat['eventos']==cruces['eventos'],'Maniobras distintas en Node y en Chromium')
            exigir(dat['cruces']['antes'] and cruces['segundaPersonaAtrasAlSoltar'],'Falta un cruce')
            for ca,cb in zip(dat['cruces']['vecinos'],cruces['cruces'],strict=True):
                for quien in ('elvira','mula'):
                    x,y=ca[quien],cb[quien]
                    exigir(x['ramal'] and y['ramal'] and x['t']==y['t'] and
                           abs(x['distancia']-y['distancia'])<1e-6,'Cambio en las distancias al viandante')
        else:exigir(firma(a)==par[k]['sha256'],'La prueba especial de cruces cambió la Subida')
    informe['desvio_camara_y_ramal']={'sha256':firma('Pruebas/Revision/Cruces/ruta.json'),
                                        'eventos':cruces['eventos'],'cruces':cruces['cruces']}
    otra=leer('Pruebas/Web/balcon.json')
    exigir(otra['eventos']==cruces['eventos'] and otra['cruces']==cruces['cruces'],'El giro cambia las acciones')
    exigir(otra['choquePersona']==otra['choqueCamara']==0 and
           otra['sha256']['balcon.js']==firma('Pruebas/balcon.js'),'Cámara al mirar el balcón')
    marcos={}
    for p in sorted((B/'Pruebas/Rendimiento').glob(f'{idh}_*_ventanas.json')):
        d=leer(p)
        exigir(d['juego_sha256']==informe['fuente'],f'Otra versión en {p.name}')
        exigir(len(d['datos']['times'])==d['resumen']['n'] and len(d['datos']['cortes'])==6,p.name)
        exigir(not d['datos']['perdida'] and d['datos']['errorGL']==0,p.name)
        marcos[p.name]=d['resumen']['n']
    exigir(len(marcos)>=4,'Perfiles incompletos')
    informe['tiempos_de_cuadro']=marcos
    factores=[leer(f'Pruebas/Rendimiento/{idh}_factores{s}.json') for s in ('','_simple')]
    for f,msaa in zip(factores,[True,False]):
        exigir(f['juego_sha256']==informe['fuente'] and f['entrada']['msaa']==msaa,'Prueba de suavizado')
        exigir(len(f['series'])==9 and all(len(s)>=12 for s in f['series'].values()),'Mediciones incompletas')
    for k in ('centro','camara','proyeccion','hora','pasos'):
        exigir(factores[0]['entrada'][k]==factores[1]['entrada'][k],f'Cambio al medir el coste de dibujo en {k}')
    print('Comprobados el ZIP, las partidas, los controles de navegador y la coincidencia de los recorridos.',flush=True)
    return informe

def ejecutar(cmd):
    print(' '.join(map(str,cmd)),flush=True)
    proc=subprocess.run(cmd,cwd=B,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if proc.returncode:
        print(proc.stdout.decode('utf-8',errors='replace')[-2600:])
        proc.check_returncode()
    return {'estado':'correcto','lineas_salida':len(proc.stdout.splitlines())}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--hito',default='05')
    for k in ('logica','nativo','navegador','guardar'):a.add_argument('--'+k,action='store_true')
    cfg=a.parse_args()
    if not cfg.hito.isascii() or not cfg.hito.isdigit() or len(cfg.hito)!=2:a.error('Usa dos cifras para el hito')
    if not __debug__:a.error('Para estas pruebas no se debe usar Python con -O')
    informe=verificar(cfg.hito)
    if cfg.logica:
        informe['node']=subprocess.check_output(['node','--version'],text=True).strip()
        informe['pruebas_node']={p:ejecutar(['node','Pruebas/'+p+'.mjs','--sin-escribir']) for p in REGLAS}
        informe['pruebas_node']['balcon']=ejecutar(['node','Pruebas/cruces.mjs','--balcon'])
    if cfg.nativo:
        informe['C++_sin_motor']={p:ejecutar(['bash',p]) for p in ['Herramientas/portatil.sh','Pruebas/UE/portatil_extendido.sh']}
    if cfg.navegador:
        with tempfile.TemporaryDirectory() as tmp:
            ejecutar([sys.executable,'Pruebas/entrega.py','Jugar/Sepulveda.zip',tmp])
            d=json.loads((Path(tmp)/'prueba.json').read_text(encoding='utf-8'))
            for k,v in leer(f'Pruebas/Web/Hito{cfg.hito}/prueba.json').items():
                if k not in ('navegador','modelos'):exigir(d[k]==v,'Resultado diferente en '+k)
            informe['navegador']={'version':d['navegador'],'pruebas':len(d['controles'])}
    if cfg.guardar:
        p=B/f'Pruebas/Verificacion_{cfg.hito}.json'
        p.write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Verificación terminada. Revisa Docs/Pruebas.md para ver el alcance de los controles.')
if __name__=='__main__':main()
