"""Prueba los bloques de PowerShell de Reunir.cmd en directorios temporales.
Ejecutar solo en una copia de confianza. No prueba cmd.exe ni la interfaz de Windows.
"""
from pathlib import Path
import sys, re, json, hashlib, subprocess, tempfile, shutil, zipfile, argparse

BASE=Path(__file__).resolve().parents[1]
def sha(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def comprobar(ps,carpeta,zipname,salida):
    raiz=BASE/carpeta
    texto=(raiz/'Reunir.cmd').read_text(encoding='utf-8')
    lista=re.findall(r'^powershell\.exe -NoProfile -Command "([^"\r\n]+)"$',texto,re.M)
    assert len(lista)==1
    m=json.loads((raiz/(zipname+'.json')).read_text(encoding='utf-8'))
    partes=m['partes']
    assert list(partes)==[zipname+('.%03d'%k) for k in range(1,len(partes)+1)]
    with tempfile.TemporaryDirectory() as temp:
        p=Path(temp)/'Sepúlveda con espacios'/carpeta
        p.mkdir(parents=True)
        def prueba(correcta):
            r=subprocess.run([ps,'-NoLogo','-NoProfile','-NonInteractive','-Command',lista[0]],
                             cwd=p,capture_output=True,text=True)
            if (r.returncode==0)!=correcta:
                print(r.stdout,r.stderr)
                raise AssertionError('Salida inesperada de PowerShell')
        shutil.copyfile(raiz/(zipname+'.json'),p/(zipname+'.json'))
        for k in partes:shutil.copyfile(raiz/k,p/k)
        parte=next(iter(partes))
        (p/parte).write_bytes(b'x')
        prueba(False)
        assert not (p/zipname).exists() and not (p/salida).exists()
        shutil.copyfile(raiz/parte,p/parte)
        prueba(True)
        assert sha(p/zipname)==m['sha256']
        with zipfile.ZipFile(p/zipname) as z:
            ficheros=z.namelist()
            for k in ficheros:
                assert sha(p/salida/k)==hashlib.sha256(z.read(k)).hexdigest(),k
        marcado=p/salida/ficheros[0]
        marcado.write_bytes(b'cambio local en copia de ensayo')
        prueba(True)
        assert marcado.read_bytes()==b'cambio local en copia de ensayo'
        (p/zipname).write_bytes(b'zip local')
        prueba(False)
        assert (p/zipname).read_bytes()==b'zip local'
        return {'partes':len(partes),'archivos':len(ficheros),'sha256':m['sha256'],
                'comando_sha256':hashlib.sha256(lista[0].encode('utf-8')).hexdigest(),
                'controles':['Se rechaza la parte truncada antes de montar','Extracción íntegra, ruta acentuada con espacios','Se conserva la edición local','Se avisa de un ZIP local distinto']}
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--powershell',default='pwsh')
    a.add_argument('--guardar',action='store_true')
    cfg=a.parse_args()
    ps=cfg.powershell
    r={'sistema':sys.platform,'interprete':subprocess.check_output([ps,'-NoProfile','-Command','$PSVersionTable.PSVersion.ToString()'],text=True).strip(),
       'alcance':'Cuerpo PowerShell aislado. Quedan pendientes cmd.exe y Windows.'}
    for args in [('Blender','Estudio.zip','Villa'),('Unreal','Sepulveda_UE5.zip','Editor')]:
        r[args[0]]=comprobar(ps,*args)
        print(args[0],r[args[0]]['archivos'],'archivos verificados',flush=True)
    if cfg.guardar:Path(__file__).with_name('Ensamblaje.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
