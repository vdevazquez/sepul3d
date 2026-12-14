"""Variante de apoyo para el hueco derecho, sin cambios en la huella de colisión."""
from pathlib import Path
import json
def reja_al_pie(f,x,X,z,Z,frame,iron):
    p=json.loads((Path(__file__).parent/'Reja.json').read_text(encoding='utf-8'))
    assert abs((X-x)-p['ancho_m'])<1e-7 and z==p['z_cierre_actual'] and Z==p['z_dintel']
    h=p['nivel_m'];d=p['saliente_max_m']
    B=f.M.box
    # Bajo el alcance del hierro. Los laterales quedan entre las jambas existentes.
    # El labio y el travesaño inferior son de aspecto. No tienen colisión nueva.
    B(x+.0007,X-.0007,.066,d-.001,h-.087,h,frame)
    for j in range(1,10):
        u=x+(X-x)*j/10
        B(u-.014,u+.014,d-.032,d,h-.002,Z,iron,'Metal')
    # El travesaño inferior se apoya en el labio. La banda media y la alta
    # mantienen sus alturas. El canto del hierro llega al marco en los extremos.
    for c in [(z+Z)*.5,h+.012,Z-.15]:
        B(x-.003,X+.003,.096,d-.002,c-.014,c+.013,iron,'Metal')
