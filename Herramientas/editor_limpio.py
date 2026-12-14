"""Genera y verifica una distribución de fuentes UE en una carpeta temporal vacía.
La única compilación de este ensayo corresponde al núcleo portátil de C++.
"""
from pathlib import Path
import tempfile,hashlib,zipfile,sys,json,subprocess
from reunir import reunir,digest
B=Path(__file__).resolve().parents[1]
src=B/'Unreal'
def correr(*cmd):subprocess.run(cmd,cwd=B,check=True)
if '--comprobar' not in sys.argv:
    correr(sys.executable,'Herramientas/proyecto_ue.py')
    correr(sys.executable,'Herramientas/dividir.py','Unreal/Sepulveda_UE5.zip')
with tempfile.TemporaryDirectory() as d:
    dest=Path(d)/'Prueba de extracción'
    m=json.loads((src/'huellas.json').read_text(encoding='utf-8'))
    archivo=reunir(src/'Sepulveda_UE5.zip.json',dest)
    assert digest(archivo)==m['sha256']
    with zipfile.ZipFile(archivo) as paquete:
        assert all(q.startswith('Sepulveda/') and '..' not in Path(q).parts for q in paquete.namelist())
        paquete.extractall(dest)
    raiz=dest/'Sepulveda'
    for k,h in m['huellas_sha256'].items():assert digest(raiz/k)==h,k
    informe=f"Proyecto para UE5, solo fuentes. SHA256 {m['sha256']}\nCotejados {len(m['huellas_sha256'])} archivos reunidos en un directorio temporal vacío. Prueba en Linux sin Unreal Engine.\n"
    for tarea in ['Herramientas/portatil.sh','Pruebas/UE/portatil_extendido.sh']:
        texto=subprocess.run(['bash',tarea],cwd=raiz,capture_output=True,encoding='utf-8')
        if texto.returncode:
            print(texto.stdout,texto.stderr)
            texto.check_returncode()
        informe+='\nbash '+tarea+'\n'+texto.stdout
    print(informe)
    if '--comprobar' not in sys.argv:(src/'Prueba_extraida.txt').write_text(informe,encoding='utf-8')
