"""Exportación separada de la hipótesis de portal. Mantiene el GLB principal intacto."""
from pathlib import Path
import sys
aqui=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(aqui))
from modelo import Model,portal,setup,json
s,c,l=setup('Hipótesis de entrada de Trigo 7')
Q=Model('Portal_Trigo7',(41,-33,80),'Solo control, sin autorización para asumir ancho, hojas ni subida. DGC 40227, PNOA y B. Núñez González 02/07/2016 CC BY-SA 4.0. Ver LEEME.md.')
portal(Q);Q.finish(c)
d=dict(malla=Q.export(),uso='Solo lectura aproximada y control de proyecciones. Incluido ya en la colección 03 del .blend. Sin colisión.')
(aqui/'Portal_Trigo7.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
