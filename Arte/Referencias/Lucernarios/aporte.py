"""Cinco superficies de cubierta. Los ejes y el mapa se comparten con modelo_trigo.py."""
from pathlib import Path
import json
base=Path(__file__).resolve().parent
def agregar(M,F,col):
    q=json.loads((base/'Ajuste.json').read_text('utf-8'))['propuesta']
    # La altura se expresa sobre la cara superior de cada faldón, en vertical.
    def plano(p):
        s,v,h=p
        return M.map((s,v,F(s,v)+h))
    for s in q['centros_s_m']:
        w=q['ancho_m']*.5
        t=q['fondo_horizontal_m']*.5
        x,X=s-w,s+w
        y,Y=q['v_m']-t,q['v_m']+t
        def chapa(x,X,y,Y,z,Z,c,tag='Metal'):
            M.box(x,X,y,Y,z,Z,col(c),tag,plano)
        # Pie oscuro que absorbe los canales del modelo anterior. Alzado aparente continuo, sin hueco interior.
        chapa(x,X,y,Y,-.004,.045,'4b4744')
        chapa(x+.064,X-.064,y+.055,Y-.055,.044,.055,'acb2ae','Cristal')
        # Tapajuntas y dos laterales. No hay bisagra, junta central ni salientes sin documentar.
        chapa(x+.002,X-.002,y+.002,y+.045,.043,.060,'9e9e96')
        chapa(x+.002,X-.002,Y-.045,Y-.002,.043,q['resalte_max_vertical_m'],'a6a598')
        for a in (x+.002,X-.054):
            chapa(a,a+.052,y+.046,Y-.046,.043,.064,'888b89')
