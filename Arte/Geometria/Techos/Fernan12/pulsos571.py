"""Comprueba el orden de los retornos excluidos. Requiere los dos ficheros LAZ de control.
No guarda coordenadas de puntos, trazas GPS ni la nube original."""
from lectura571 import *
import laspy
from collections import defaultdict
def retorno(path):
    grupos=[]
    with laspy.open(path,laz_backend=laspy.LazBackend.Lazrs)as las:
        if not (np.all(las.header.mins[:2]<[437209.,4572125.]) and np.all(las.header.maxs[:2]>[437224.,4572140.])):
            return None
        for pack in las.chunk_iterator(215000):
            x=np.asarray(pack.x)-437250
            y=np.asarray(pack.y)-4572050
            m=(x>-46)&(x<-21)&(y>70)&(y<94)&~np.asarray(pack.withheld,dtype=bool)
            if not np.any(m):continue
            z=np.asarray(pack.z)-900
            grupos.append(np.c_[x[m],y[m],z[m],np.asarray(pack.classification)[m],
                                 np.asarray(pack.return_number)[m],np.asarray(pack.number_of_returns)[m],
                                 np.asarray(pack.gps_time)[m],np.asarray(pack.point_source_id)[m]])
    if not grupos:return None
    return np.concatenate(grupos)
def perfil(p):
    ok,menos,dentro=seleccionar(p)
    grupos=defaultdict(list)
    for row in p:
        grupos[(int(row[7]),row[6])].append(row)
    bajos=[]
    for xyz in menos:
        g=grupos[(int(xyz[7]),xyz[6])]
        first=[r for r in g if r[4]==1 and r[4]<xyz[4]]
        altos=[r for r in first if elev_inf<r[2]<elev_sup]
        z_prev=float(max((v[2]for v in first),default=-1))
        bajos.append(dict(z_m=round(float(xyz[2]),4),clase=int(xyz[3]),orden=int(xyz[4]),n=int(xyz[5]),
                       primer_eco_z_m=round(z_prev,4)if z_prev>=0 else None,
                       primer_eco_en_cubierta=bool(altos)))
    por_pasada={}
    for ps in np.unique(dentro[:,7]):
        grupo=dentro[dentro[:,7]==ps];m=(grupo[:,2]>elev_inf)&(grupo[:,2]<elev_sup)
        por_pasada[str(int(ps))]=dict(n=len(grupo),n_en_banda=int(m.sum()),
                         cota_q5=q(grupo[:,2]),retornos_primeros_en_banda=int(((grupo[:,4]==1)&m).sum()))
    return dict(n=len(dentro),admitidos=len(ok),por_pasada=por_pasada,excluidos=bajos,
                excluidos_de_orden_posterior=sum(k['orden']>1 for k in bajos),
                excluidos_con_primero_en_banda=sum(k['primer_eco_en_cubierta']for k in bajos),
                n_excluidos_sin_primero=int(sum(k['orden']>1 and k['primer_eco_z_m']is None for k in bajos)))
def ejecutar():
    out={}
    candidatos={str(ano):[archivo(ano)]for ano in (2018,2025)}
    for tag,paths in candidatos.items():
        for path in paths:
            if not path.is_file():continue
            serie=retorno(path)
            if serie is None:continue
            registro=perfil(serie)
            registro.update(sha256=hash_fichero(path),control_asociado='Se agrupan puntos con el mismo tiempo en el mismo identificador de línea. No corrige ni reemplaza la clasificación oficial.')
            out[tag]=registro
            print(tag,{k:v for k,v in registro.items()if k!='excluidos'})
            break
    assert set(out)=={'2018','2025'}
    out['advertencia']='El orden de retorno aporta una vía de contraste. Un eco bajo puede proceder de una abertura, vegetación, una superficie real más baja o un borde de la construcción. Se conserva el recuento del desacuerdo.'
    guardar('Pulsos571.json',out)
if __name__=='__main__':ejecutar()

