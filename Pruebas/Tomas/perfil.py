"""Cinco imágenes de control con la opción de sombras desactivada. Sin producir película."""
import sys, tempfile, time, argparse, json, os, shutil, base64
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from toma import BASE, DEST, HZ, audio, abrir, sha, texto, sync_playwright
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--juego',type=Path,default=BASE.parent/'PrototipoWeb'/'Jugar.html')
    p=parser.parse_args()
    os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[-2:])
    with tempfile.TemporaryDirectory(prefix='sepulveda_perfil_') as s, sync_playwright() as pw:
        copia=Path(s)/'Jugar.html'
        shutil.copyfile(p.juego,copia)
        t0=time.monotonic()
        b,a=abrir(pw,960,540,game=copia)
        try:
            a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=90000)
            a.evaluate(texto(BASE/'reproducir.js'),dict(kind='ruta',debug=False,scale=1,sombras=False))
            a.evaluate(texto(BASE/'AudioToma.js'),dict(segundos=5,hz=HZ))
            informe=dict(sha256_juego=sha(copia),navegador=b.version,vista=[960,540],sombras=False,
                metodo='Cinco JPEG del juego a tiempos de simulación separados por 1,25 s. Los tiempos de proceso incluyen el dibujo, la lectura del lienzo y la transferencia. La carga simultánea de otros procesos afecta al resultado.',
                carga_s=round(time.monotonic()-t0,3),muestras=[])
            assert not a.evaluate('game.opt.light')
            for i in [0,75,150,225,300]:
                t=time.monotonic()
                r=a.evaluate('i=>advance(i,true)',i)
                coste=time.monotonic()-t
                assert r['i']==i and not r['done']
                jpeg=base64.b64decode(r['img'],validate=True)
                fotograma=Path(s)/f'Ligera_{i:03}.jpg'
                fotograma.write_bytes(jpeg)
                informe['muestras'].append(dict(t_simulado_s=i/60,coste_s=round(coste,3),
                    bytes=len(jpeg),sha256_jpeg=sha(fotograma)))
                print(i,coste,len(jpeg),flush=True)
            informe['audio']=audio(a,5*HZ,Path(s)/'prueba.f32le')
            informe['eventos']=a.evaluate('record')
            assert informe['eventos'][0][1]
            print(informe,flush=True)
            (DEST/'Ligera.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            shutil.copyfile(Path(s)/'Ligera_150.jpg',DEST/'Ligera_150.jpg')
        finally:
            b.close()
if __name__=='__main__':main()
