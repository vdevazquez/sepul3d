"""Auditoría geométrica y radiométrica de la cubierta del Ayuntamiento. No altera ortofotos."""
import sys,hashlib
sys.dont_write_bytecode=True
from nube import *
from PIL import Image
def red(v,d=4):return np.round(np.asarray(v,dtype=float),d).tolist()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def orto(path,seed,cut):
    # Se leen números digitales de las celdas públicas de 25 cm. No se modifica ni reexporta la imagen.
    a=np.asarray(Image.open(path))
    assert a.shape==(1800,1800,3)
    u,v=np.meshgrid(np.arange(1007,1097),np.arange(1059,1140))
    q=(np.stack([u+.5,v+.5],axis=-1)*np.array([.25,-.25])+np.array([-225,225])-A)@R.T
    s,t=q.transpose(2,0,1)
    L=a[v,u,:].mean(axis=-1)
    def zona(x,y):
        m=(abs(s-x)<.925)&(abs(t-y)<.78)
        w=np.clip(L[m]-cut,0,None)
        p=np.average(q[m],weights=w,axis=0)
        # Extensión de los centros de celda sobre umbral y una celda de margen total.
        return p,np.ptp(q[m][w>0],axis=0)+.25
    p,med=map(np.array,zip(*[zona(seed[0]+j*2.86,seed[1])for j in range(5)]))
    return dict(umbral=cut,centros_aparentes_sv_m=red(p),paso_m=red((p[-1]-p[0])/4),
                extension_mediana_sv_m=red(np.median(med,axis=0)),desplazamiento_s_m=red(p[:,0]-p[0,0]))
def estudiar(d):
    ort={}
    for year,path,seed in [('2023',base.parent/'IGN/PNOA_2023_07_25cm.jpg',(2.25,5.05)),
                           ('2025',base.parents[1]/'Subida/PNOA_expedita_2025.jpg',(3.07,7.79))]:
        ort[year]=dict(archivo=path.name,sha256=sha(path),lecturas=[orto(path,seed,a)for a in [135,150,165]])
    def paso(ix):
        return np.mean([v['lecturas'][ix]['desplazamiento_s_m']for v in ort.values()],axis=0)
    delta=paso(1)
    s,v,z,c,i,k=d[:,:6].T
    e=z-F(s,v)
    frontal=(s>0)&(s<W)&(v>.1)&(v<ridge(s))
    proximo=frontal&(abs(e)<=.15)
    franja=proximo&(v>1.5)&(v<4.5)
    def ajuste(I=4500,off=delta,omitir=None):
        m=franja&(i<=I)
        x,y=s[m],v[m]
        # Asignación por proximidad al primer centro de tanteo. Se deja libre la traslación.
        h=np.argmin(abs((x-1.65)[:,None]-off),axis=1)
        usar=np.ones(len(h),dtype=bool) if omitir is None else h!=omitir
        act=x[usar]-off[h[usar]]
        origen=np.median(act)
        a,b=[np.median(y[usar&mm]) for mm in [y<3,y>=3]]
        return dict(umbral_intensidad=I,excluido=omitir,apoyos_por_centro=np.bincount(h[usar],minlength=5).tolist(),
                    centros_s_m=red(origen+off),v_m=red(.5*(a+b)),bandas_v_m=red([a,b]),
                    recorrido_s_m=red([act.min()-origen,act.max()-origen]))
    j=ajuste()
    sens=[ajuste(I)for I in [4050,4300,4750,5200]]+[ajuste(off=paso(ix)) for ix in [0,2]]+[ajuste(omitir=k)for k in range(5)]
    U=np.array(j['centros_s_m']).round(2);V=round(j['v_m'],2)
    # Redondeo de trabajo para el material y el tapajuntas. Los vuelos no precisan su canto.
    ancho=1.30;fondo=.88
    du=abs(s[:,None]-U)
    dh=abs(v-V)
    cajas=(du.min(axis=1)<=ancho*.5)&(dh<=fondo*.5)
    cerca=(du.min(axis=1)<=ancho*.5+.12)&(dh<=fondo*.5+.12)
    umbral=franja&(i<=4500)
    interior=cajas&franja
    a=interior
    b=franja&~cerca
    resumen=dict(franja_1_5_a_4_5_m=int(franja.sum()),ecos_intervalo_bajo=int(umbral.sum()),
                 ecos_intervalo_bajo_en_cinco_cajas=int((umbral&cajas).sum()),
                 ecos_intervalo_bajo_en_cinco_cajas_mas_12cm=int((umbral&cerca).sum()),
                 intensidad_mediana_interior_exterior=red([np.median(i[a]),np.median(i[b])]),
                 n_interior_exterior=[int(a.sum()),int(b.sum())],
                 diferencias_interior_z_m=red(np.percentile(e[a],[0,25,50,75,100])),
                 rango_estres_centros_m=red(np.ptp(np.array([u['centros_s_m']+[u['v_m']]for u in [j]+sens]),axis=0)))
    for v1 in ort.values():
        p=np.array(v1['lecturas'][1]['centros_aparentes_sv_m'])
        off=p-np.c_[U,np.full(5,V)]
        v1.update(corrimiento_medio_aparente_sv_m=red(off.mean(axis=0)),
                  residuo_maximo_sin_traslacion_comun_m=red(np.linalg.norm(off-off.mean(axis=0),axis=1).max()))
    # Control de silueta sin condicionar el recuento a la clase de cada retorno.
    from shapely import contains_xy,Polygon
    huella=contains_xy(Polygon(P),s,v)
    mas=huella&(z>87.8)
    al_lado=(s<0)&(s> -2)&(v>5)&(v<7)&(z>87.8)
    cresta=huella&(abs(ridge(s)-v)<.30)&(z>87)
    dc=z-np.minimum(F(s,v),B(s,v))
    maxima=huella&(z>84)
    silo=dict(techo_frontal_hasta_15cm_de_plano=int(proximo.sum()),
              sobrepasan_15cm_en_frontal=int(np.count_nonzero(frontal&(e>.15))),
              max_exceso_frontal_m=red(e[frontal].max()),n_interior_sobre_87_80=int(mas.sum()),
              cota_max_interior_m=red(z[maxima].max()),n_cumbrera_30cm=int(cresta.sum()),
              errores_absolutos_cumbrera_p50_p95_max_m=red(np.percentile(abs(dc[cresta]),[50,95,100])),
              ecos_vecinos_s_negativo_sobre_87_80=int(al_lado.sum()),
              vecino_rango_s_m=red([s[al_lado].min(),s[al_lado].max()]),
              vecino_rango_z_m=red([z[al_lado].min(),z[al_lado].max()]),
              nota='La mediana ajusta la fábrica. Los ecos altos exteriores no se asignan a la parte 0551.')
    propuesta=dict(centros_s_m=U.tolist(),v_m=V,ancho_m=ancho,fondo_horizontal_m=fondo,
                    fondo_sobre_faldon_m=red(fondo*np.hypot(1,.5142)),resalte_max_vertical_m=.069,
                    centros_xyz_m=red([xyz(u,V,F(u,V)+.055)for u in U]),
                    uso='Ensayo exterior. Función, perfil y materiales de los cinco paños pendientes de inspección.')
    return dict(origen_ENH_m=[437250,4572050,900],EPSG=25830,parte=551,origen_frente_XY=red(A),
                t_frente=red(T,8),n_interior=red(N,8),ancho_frente_m=red(W),
                control_modelo_sha256=sha(base/'Anterior/Trigo.glb'),ortofotos=ort,
                lidar='2025-09-13, teselas 437-4573 y 437-4572. Ver Arte/Precision/Teselas_2025.json.',
                ajuste=j,sensibilidad=sens,contraste=resumen,silueta=silo,propuesta=propuesta)
if __name__=='__main__':
    p=Path(sys.argv[1])
    data=nube(p) if p.is_dir() else np.load(p,allow_pickle=False)
    d=estudiar(data)
    (base/'Ajuste.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    print(d['contraste'],d['silueta'],d['propuesta'])
