"""Contraste con la nube de septiembre de 2025 y con la altura aparente en la foto de octubre.
Las zonas buscan grupos de ecos, no identifican por sí solas el objeto alcanzado.
Uso python alturas.py tesela4374573.laz tesela4374572.laz
"""
import sys
sys.dont_write_bytecode=True
from poses import *
from pathlib import Path
import numpy as np
def leer_tesela(path):
    if path.suffix=='.npz':
        return np.load(path)['p'][:,:3]
    import laspy
    partes=[]
    with laspy.open(path)as fuente:
        for trozo in fuente.chunk_iterator(600000):
            x=np.asarray(trozo.x)-437250
            y=np.asarray(trozo.y)-4572050
            k=(x>24)&(x<45)&(y>-54)&(y<-37)
            partes.append(np.c_[x[k],y[k],np.asarray(trozo.z)[k]-900])
    return np.vstack(partes)
def perfil(x):
    return {'n':len(x),'p10_q1_mediana_q3_p90_m':dec(np.percentile(x,[10,25,50,75,90]),5)} if len(x)else {'n':0}
def ejecutar(paths):
    xyz_nube=np.unique(np.vstack([leer_tesela(p)for p in paths]).round(3),axis=0)
    # Redondeo al milímetro de la fuente para no distinguir ecos idénticos al unir teselas.
    q=sdz(xyz_nube)
    a,d,z=q.T
    ancho=(a>0)&(a<W)
    interior=(a>.46)&(a<W-.46)
    bajo=(z>78.41)&(z<80.67)
    alto=(z>81.32)&(z<83.73)
    def zona(n,banda=.065,dist=.25):
        f=interior&(d>-.80)&(d<dist)&(alto if n else bajo)
        for centro,w in zip(P.ejes,P.anchos[n]):
            f&=abs(a-centro)>w/2+banda
        return f
    planos={}
    for n in [0,1]:
        k=zona(n)
        planos['alto' if n else 'bajo']=dict(perfil_d=perfil(d[k]),
            sectores_tercios=[perfil(d[k&(abs(a-(i+.5)*W/3)<W/6)])for i in range(3)],
            sensibilidad_d_mediana={str(banda):round(np.median(d[zona(n,banda)]),4)for banda in [0,.03,.10,.15]})
    cara=zona(0)|zona(1)
    dc=np.median(d[cara])
    frente=dict(ventana='0,46 < s < W−0,46, −0,80 < d < 0,25. Bajo 78,41 < Z < 80,67. Alto 81,32 < Z < 83,73. Se excluye cada hueco más 6,5 cm a cada lado.',
        **planos,conjunto=perfil(d[cara]),
        cautela='Distancia respecto a la huella de Catastro. La incidencia, la clasificación, las molduras y la penetración en los huecos pueden sesgar la muestra. No trasladar el inmueble por este cálculo.')
    # Cota y ocupación en planta de los grupos que sobresalen. Z es la cota ortométrica menos 900 m.
    def grupo(mask):
        return dict(s=perfil(a[mask]),d=perfil(d[mask]),Z=perfil(z[mask]))
    eaves=ancho&(d>.12)&(d<.51)&(z>84.52)&(z<85.12)
    paso=(a>5.85)&(a<8.85)&(z>80.8)&(z<81.1)
    borde=paso&(d>.01)&(d<.96)
    herrajes=(a>5.85)&(a<8.85)&(d>.3)&(d<1.6)&(z>81.5)&(z<84.31)
    lamparas=((abs(a-3.217)<.46)|(abs(a-11.484)<.46))&(d>.1)&(d<1.2)&(z>80.32)&(z<81.58)
    grupos=dict(alero=grupo(eaves),balcon=grupo(borde),vuelo_alto=grupo(herrajes),faroles=grupo(lamparas))
    ap=leer(ref/'Trigo7/Apoyos_551.json')['anclajes']
    for i,(centro,j) in enumerate([(3.237,0),(11.474,3),(5.319,6),(9.287,7)]):
        es_banco=i<2
        k=(abs(a-centro)<.72)&(d>-.21)&(d<1.32)&(z>77.48)&(z<77.80)
        item=dict(**grupo(k),cota_malla_m=round(ap[j]['punto_xyz_m'][2]+(.492 if es_banco else .573),4))
        if not es_banco:item['retornos_altos']=grupo((abs(a-centro)<.72)&(d>.02)&(d<1.42)&(z>78.1)&(z<78.71))
        grupos[['banco_I','banco_D','jardinera_I','jardinera_D'][i]]=item
    grupos['balcon']['sensibilidad']=dict((str(v),perfil(z[paso&(d>v)&(d<.96)]))for v in [-.15,0,.1,.25,.4])
    grupos['balcon']['cota_malla_m']=81.038
    grupoz=np.median(z[borde])
    grupos['balcon']['diferencia_cota_mm']=round((grupoz-81.038)*1000,1)
    # Comprobar si un único ángulo de vista admite distinguir el canalón del plano de cubierta.
    camaras=leer(aqui/'Consenso.json')['variantes']
    canales={}
    U=mini(P.canalon)
    faldon=leer(ref/'Control_trigo.json')['Trigo']['plaza']['reajuste_centro']['coeficientes']
    for nombre in ['nominal','conjunto','focal_095','focal_105']:
        p=np.r_[camaras[nombre]['pose'],camaras[nombre]['focal_px']]
        resultados={}
        for desfase in [0.,dc]:
            p1=p.copy()
            p1[:2]+=N*desfase
            grupos_canal=[]
            for distancia in [.23,.37,.45,.58]:
                qq=inversa(p1,U,np.full(len(U),distancia))
                residuo=qq[:,2]-(faldon[0]*qq[:,0]-faldon[1]*qq[:,1]+faldon[2])
                grupos_canal.append(dict(d_m=distancia,centro_canal_extremos_s_m=dec(qq[[0,-1],0]),
                    altura_aparente=perfil(qq[:,2]),residuo_al_plano_del_faldon=perfil(residuo)))
            resultados[str(round(desfase,4))]=grupos_canal
        canales[nombre]=resultados
    # Cruce angular alero-faldón. Una profundidad constante no es identificable en una vista rasante.
    pose=np.r_[p0,f0]
    u0=inversa(pose,U,np.zeros(len(U)))
    u1=inversa(pose,U,np.ones(len(U)))
    alpha=(u1-u0)[:,2]-faldon[0]*(u1-u0)[:,0]+faldon[1]
    techo=dict(puntos_canalon_4000=P.canalon,coeficientes_s_menos_d_faldon=faldon,
        fuente_coeficientes='../Control_trigo.json, ajuste del paño 0551 con retornos de clase edificio',
        derivada_residuo_vertical_por_metro_de_d=dec(np.percentile(alpha,[0,50,100]),5),
        escenarios=canales,lectura='Cámara nominal y ensayos con traslación normal común al muro y a la cámara. Variar d modifica poco la distancia vertical entre el rayo y la pendiente. El centro del canalón no es el plano de teja.')
    # Distancia en imagen del grupo de ecos de remates respecto a los paños de mástil.
    ext=(a>5.85)&(a<8.85)&(d>.3)&(d<1.6)&(z>81.5)&(z<84.31)
    ensenas=[]
    for desplazamiento in [0.,dc]:
        p1=pose.copy()
        p1[:2]+=N*desplazamiento
        proy=uv(p1,xyz_nube[ext])
        ensenas.append(dict(desfase_m=round(desplazamiento,4),retornos=len(proy),uv_1280=dec(proy[np.argsort(proy[:,0])],2)))
    info=dict(fuente='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © DGC, producto derivado sin carácter oficial.',
        teselas_sha256=[digest(path) for path in paths],dia='13/09/2025 según el tiempo GPS del vuelo',
        foto='Rastrojo, 11/10/2025, Casa consistorial de Sepúlveda. Wikimedia Commons, CC BY-SA 4.0.',
        nota='Las coordenadas s y d se refieren a la parte 0551. Z local equivale a la cota ortométrica menos 900 m. Se incluyen retornos de todas las clases. El nombre del grupo identifica el área inspeccionada y no certifica el objeto.',
        marco=dict(origen=dec(A),t=dec(T,7),n=dec(N,7)),frente=frente,grupos=grupos,canalon=techo,proyecciones_banda_astas=ensenas)
    guardar('Alturas.json',info)
    print('retornos y cotas',[(k,v['Z'])for k,v in grupos.items()])
    print('paramento',frente)
    print('canalon',techo['derivada_residuo_vertical_por_metro_de_d'])
    print('altos',ensenas)
if __name__=='__main__':ejecutar([Path(p)for p in sys.argv[1:]])
