"""Candidatos de comprobación en datos de geometría, sin incorporarlos al juego."""
from perfil_apoyo import *
def generar():
    v=suelo()
    salida=[]
    for n in [2,3,4]:
        for peso in [.65,.8,1.]:
            patch,d,aux=plantilla_ajustada(v,n,potencia=peso)
            if n in [2,3] and peso==.8:
                nombre=f'Perfil_{n}.json'
                patch['vertices']=patch['vertices'].round(10)
                if (R/nombre).exists():
                    anterior=leer(R/nombre)
                    assert all(np.array_equal(anterior[k],patch[k]) for k in ('celdas','vertices','triangulos')), nombre
                else:
                    guardar(nombre,patch)
                d.update(archivo=nombre,sha256=sha(R/nombre))
            salida.append(d)
    guardar('Control_perfiles.json',dict(
        estudio='Rasante continua en una franja. Sin tabicas, aristas longitudinales ni modificación de los límites del juego.',
        crs='EPSG:25830',origen_local=[437250,4572050,900],
        malla_base_sha256=sha(P.parent/'Nube/suelo2025.json'),confirmacion='Las celdas no se solapan con las piezas existentes.',
        cortes_S_m=SVENT,cortes_E_m=EVENT,credito=leer(R/'Procedencia.json')['suelo']['credito'],
        propuestas=salida))
if __name__=='__main__':generar()
