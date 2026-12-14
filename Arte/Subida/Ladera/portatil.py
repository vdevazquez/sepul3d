"""Guardar junto a una entrega una versión de la comparación que no necesite carpetas anexas."""
from pathlib import Path
import base64,hashlib,json,re,sys
D=Path(__file__).resolve().parent
def incorporar(p,tipo):
    return 'data:'+tipo+';base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
def generar(destino):
    texto=(D/'Comparar.html').read_text('utf8')
    fotos={p.stem:incorporar(p,'image/png')for p in sorted((D/'Capturas').glob('P*.png'))}
    assert len(fotos)==5
    texto=re.sub(' src="Capturas/[^"]+"','',texto)
    texto=texto.replace('<script>', '<script>\nconst fotos='+json.dumps(fotos,separators=(',',':'))+';')
    texto=texto.replace('"Capturas/"+p+"_Original.png"','fotos[p+"_Original"]').replace('"Capturas/"+p+"_"+capa+".png"','fotos[p+"_"+capa]')
    texto=texto.replace('href="Plano_camara.pdf"','download="Plano_camara.pdf" href="'+incorporar(D/'Plano_camara.pdf','application/pdf')+'"')
    assert 'Capturas/'not in texto and texto.count('data:image/png;base64,')==5
    destino.write_text(texto,'utf8')
    print(destino.name,destino.stat().st_size,hashlib.sha256(destino.read_bytes()).hexdigest())
if __name__=='__main__':generar(Path(sys.argv[1]))
