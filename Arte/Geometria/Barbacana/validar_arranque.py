"""Repite los controles de superficie de Arte/Precision/Barbacana sobre la hipótesis de pie."""
import numpy as np,json,hashlib,sys
from pathlib import Path
pa=Path(__file__).parent.resolve()
pr=pa.parents[1]/'Precision'/'Barbacana'
sys.path.insert(0,str(pr))
import comprobar_borde as cb
from contraste import O,T,N
cb.BPATH=pa/'Borde_ensayo.json'
cb.B=cb.leer(cb.BPATH)
cb.V=np.asarray(cb.B['vertices'])
cb.I=np.asarray(cb.B['triangulos'])
cb.P=cb.V[cb.I[:,:3]]
cb.UV=np.stack(((cb.V[:,:2]-O)@T,(cb.V[:,:2]-O)@N,cb.V[:,2]),axis=1)
cb.R=np.cross(cb.P[:,1]-cb.P[:,0],cb.P[:,2]-cb.P[:,0])
cb.ANGULOS=np.degrees(np.arccos(cb.R[:,2]/np.linalg.norm(cb.R,axis=1)))
out=dict(sha256_suelo2025=cb.sha,sha256_borde=hashlib.sha256(cb.BPATH.read_bytes()).hexdigest(),
         topologia=cb.topologia(),interior=cb.barrido(.5,21.5),
         extremo_sur=cb.barrido(-.35,.45),extremo_norte=cb.barrido(21.55,22.30))
assert out['interior']['malla_integrada']['perfiles_con_descenso_sobre_015']==0
out['comparacion_3d']=cb.comparar()
(pa/'validacion_arranque.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(out['interior']['malla_integrada'],out['comparacion_3d']['contacto_inferior_clases_1_y_2'])
