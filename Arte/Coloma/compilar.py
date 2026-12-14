"""Publica el cuaderno local. El lector anexo se incluye como recurso sin conexión."""
import base64,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
W=D.parents[1]/'PrototipoWeb'
def fuente(p):return re.sub(r'^export ', '',p.read_text(),flags=re.M)
def guion():
 datos={t:json.loads((D/(t+'.json')).read_text()) for t in ['Hitos','Fuentes','Albas']}
 capas={t:(D/(t+'.json')).read_text() for t in ['Agua_OSM','Relieve_MDT25']}
 mapas='const archivos='+json.dumps(capas,ensure_ascii=False,separators=(',',':'))+'; for(const [k,v] of Object.entries(archivos))modelo[k]=JSON.parse(v);'
 s=fuente(W/'mision.js')
 a="import datos from './mision.json' with {type:'json'};"
 assert s.count(a)==1
 m=s.replace(a,'const datos = '+(W/'mision.json').read_text()+';')
 lector=base64.b64encode((D/'Manuscrito/Lector.html').read_bytes()).decode()
 return '\n'.join(['const modelo='+json.dumps(datos,ensure_ascii=False,separators=(',',':'))+';',mapas,'const textoLector="'+lector+'";', 'const reglas=(()=>{'+m+';return {validar,mundo}})();', 'const ejercicio=(()=>{'+fuente(D/'coloma.mjs')+';return {heredar,iniciar,memoria,vista,avanzar,restaurar}})();',(D/'interfaz.js').read_text()]).replace('</script','<\\/script')
def web():
 p=(D/'Cuaderno.html.in').read_text()
 assert p.count('<!-- GUION -->')==1
 return p.replace('<!-- GUION -->','<script>\n"use strict";\n'+guion()+'\n</script>')
if __name__=='__main__':
 t=web();(D/'Cuaderno.html').write_text(t)
 print(len(t.encode()),'bytes')
