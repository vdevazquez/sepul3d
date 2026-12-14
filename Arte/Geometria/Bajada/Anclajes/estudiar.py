"""Variación independiente de los apoyos de los balcones de la Bajada de San Esteban 4."""
from pathlib import Path
import sys,hashlib,json
P=Path(__file__).resolve().parent;G=P.parents[1]
sys.path.insert(0,str(G))
import taller
f=G/'modelo_bajada.py'
antes=(P/'previo.py.txt').read_text() if (P/'previo.py.txt').exists() else f.read_text()
assert antes.count('for u,h in [(.571,82.314)')==1
mod=antes[:antes.index('for u,h in [(.571,82.314)')]+'''# Tres barras vistas en 2015. Se apoyan en el pasamanos del vuelo, no se prolongan al muro.
for u,v,z0,vol in [(.314,.674,81.171,.462),(3.235,.674,81.171,.572),(1.11,.457,78.61,.466)]:
    z=z0+.918
    M.cyl((u,v-.01,z),(u,v+vol,z+.006),.013,rail,res=8)
# Cuerpo de un pequeño aplique entre ambas balconeras. No se enciende.
B(2.505,2.652,.027,.118,83.033,83.213,rail,'Metal')
M.cyl((2.579,.125,82.991),(2.579,.125,83.158),.055,col('b39b6c'),'Cristal',res=8,r2=.089)
M.cyl((2.579,.125,83.146),(2.579,.125,83.202),.108,rail,'Metal',res=8,r2=.064)
'''+antes[antes.index('f.wire(80.969'):]
mod=mod.replace('Farol observado, reservado','Tres barras en pasamanos y aplique entre balconeras. Farol bajo observado, reservado')
q=mod.replace("Model('Bajada_ensayo',","Model('Herrajes_B',").replace("'mobiliario_bajada.json'","'../../mobiliario_bajada.json'")
q=q.replace('write(s,M,info)','import taller\ntaller.root=Path('+repr(str(P))+')\nwrite(s,M,info)')
exec(compile(q,str(f),'exec'),{'__file__':str(f),'__name__':'__main__'})
