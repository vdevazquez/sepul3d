"""Contraste independiente de la maqueta con PNOA-LiDAR de tercera cobertura.
Uso: python medir_lidar.py directorio_de_laz
Python 3.12, laspy[lazrs], shapely 2, numpy, scipy y gdal_translate.
Solo lee datos locales. No modifica la maqueta ni el juego.
"""
from pathlib import Path
import argparse, csv, hashlib, json, subprocess, tempfile
from datetime import datetime, timedelta, timezone
import laspy
import numpy as np
from scipy.spatial import cKDTree
import shapely as sh

DESTINO = Path(__file__).resolve().parent
BASE = DESTINO.parents[1] / "BaseOriginal" / "Base_Sepulveda"
GEOM = DESTINO.parent / "Geometria"
WCS = DESTINO / 'IGN_WCS'
ORIGEN = (437250, 4572050, 900)
R = 3000
SIN = -9999
RAIZ = "https://ftp.itacyl.es/cartografia/02_Altimetria/023_LIDAR/2025/H50_0431/"
CREDITO = ("Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. "
           "IGN y © Junta de Castilla y León · ITACyL. Cartografía gratuita en www.jcyl.es")
def guardar(nombre, valor):
    (DESTINO/nombre).write_text(json.dumps(valor,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def leer(p):
    return json.loads(p.read_text(encoding='utf-8'))
def escribir_csv(nombre,campos,filas):
    with (DESTINO/nombre).open('w',encoding='utf-8-sig',newline='') as f:
        salida=csv.writer(f,delimiter=';')
        salida.writerow(campos.split())
        salida.writerows(filas)
def serie(valores):
    q=np.quantile(valores,[.05,.5,.95,1])
    return [round(float(z),3) for z in q]
def utc(seg):
    # LAS 1.4 global encoding bit 0 = 1. GPS estándar ajustado en -10^9 s,
    # desfase GPS menos UTC de 18 s válido para estas pasadas de 2025.
    return (datetime(1980,1,6,tzinfo=timezone.utc)+timedelta(seconds=float(seg)+1e9-18)).isoformat()
def leer_laz(carpeta):
    nombres=[(x,y) for x in [437,436] for y in [4573,4572]]
    partes=[]
    resumen=[]
    for E,N in nombres:
        nombre=f"PNOA-LIDAR-2025-CyL_H05-0431_3-2_{E}-{N}_NPC01.laz"
        ruta=carpeta/nombre
        if not ruta.exists(): ruta=carpeta/f"PNOA_2025_{E}_{N}.laz"
        with ruta.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
        nube=laspy.read(ruta)
        h=nube.header
        assert h.global_encoding.value&1 and h.point_format.id==8
        geo=h.vlrs.get('GeoKeyDirectoryVlr')[0].geo_keys
        assert any(k.id==3072 and k.value_offset==25830 for k in geo)
        assert np.allclose(h.scales,[.001,.001,.001])
        x=np.asarray(nube.x)-ORIGEN[0]
        y=np.asarray(nube.y)-ORIGEN[1]
        z=np.asarray(nube.z)
        c=np.asarray(nube.classification)
        # Convención de píxeles [oeste,este) y (sur,norte] para el ráster.
        # Las teselas LAS se distribuyen en [E0,E1) y [N0,N1).
        dentro=(x>=-750)&(x<750)&(y>-750)&(y<=750)
        dentro&=(x>=E*1000-ORIGEN[0])&(x<(E+1)*1000-ORIGEN[0])
        dentro&=(y>=(N-1)*1000-ORIGEN[1])&(y<N*1000-ORIGEN[1])
        dentro&=~np.asarray(nube.withheld,dtype=bool)
        clase=np.bincount(c,minlength=8)
        fecha=[utc(nube.gps_time.min()),utc(nube.gps_time.max())]
        print(nombre,h.point_count,fecha,flush=True)
        resumen.append(dict(nombre=nombre,url=RAIZ+nombre,bytes=ruta.stat().st_size,sha256=digest,
            registros=h.point_count,fechas_utc=fecha,creacion_las=str(h.creation_date),
            min_ENZ=h.mins.tolist(),max_ENZ=h.maxs.tolist(),clases=clase.tolist(),
            recorte=int(dentro.sum()),fuente_id=h.file_source_id,solape=int(np.asarray(nube.overlap).sum()),
            retirados=int(np.asarray(nube.withheld).sum())))
        partes.append(np.column_stack([x[dentro],y[dentro],z[dentro],c[dentro]]).astype('f4'))
        del nube,x,y,z,c
    guardar('Teselas_2025.json',resumen)
    return np.concatenate(partes)
def geo_tiff(nombre,datos,descripcion):
    with tempfile.TemporaryDirectory() as d:
        raw=Path(d)/'datos.bin'
        datos.astype('<f4',copy=False).tofile(raw)
        raw.with_suffix('.hdr').write_text(f"ENVI\nsamples = {R}\nlines = {R}\nbands = 1\nheader offset = 0\nfile type = ENVI Standard\ndata type = 4\ninterleave = bsq\nbyte order = 0\n",encoding='ascii')
        cmd=['gdal_translate','-q','-of','GTiff','-a_srs','EPSG:25830','-a_ullr','436500','4572800','438000','4571300',
            '-a_nodata',str(SIN),'-co','COMPRESS=DEFLATE','-co','PREDICTOR=3','-co','TILED=YES',
            '-mo','TIFFTAG_COPYRIGHT='+CREDITO,'-mo','TIFFTAG_IMAGEDESCRIPTION='+descripcion,str(raw),str(DESTINO/nombre)]
        subprocess.run(cmd,check=True)
def raster(datos):
    x,y,z,c=datos.T
    i=(np.floor((750-y.astype('f8'))*2)*R+np.floor((x.astype('f8')+750)*2)).astype('i4')
    assert i.min()>=0 and i.max()<R*R
    suelo=c==2
    n=np.bincount(i[suelo],minlength=R*R)
    h=np.bincount(i[suelo],weights=z[suelo],minlength=R*R)
    h[n>0]/=n[n>0]
    h[n==0]=SIN
    geo_tiff('Suelo_observado_050.tif',h,'Media de retornos clase 2 por celda de 0,50 m, cota ortométrica en metros, sin relleno. No es el MDT oficial.')
    resumen={'celdas_totales':R*R,'con_suelo':int((n>0).sum()),'con_2_o_mas_de_suelo':int((n>=2).sum())}
    del h,n
    valido=(c!=7)&(c!=12)
    sup=np.full(R*R,SIN,dtype='f4')
    np.maximum.at(sup,i[valido],z[valido])
    geo_tiff('Superficie_observada_050.tif',sup,'Máximo de retornos por celda de 0,50 m, excluidas clases 7 y 12. Incluye obstáculos. Sin relleno. No es el MDS oficial.')
    resumen['con_superficie']=int((sup!=SIN).sum())
    return resumen
def partes(datos):
    from PIL import Image
    vol=leer(BASE/'Volumenes_Catastro.json')
    alturas=leer(GEOM/'volumenes.json')
    x,y,z,c=datos[datos[:,3]==6].T
    kdt=cKDTree(np.column_stack((x,y)))
    mdsn=np.asarray(Image.open(WCS/'mdsn_e025.tif'))
    assert mdsn.shape==(599,599)
    pix=1500/599
    indice=np.array(np.where(mdsn>0)).T
    x10=(indice[:,1]+.5)*pix-750
    y10=750-(indice[:,0]+.5)*pix
    h10=mdsn[indice[:,0],indice[:,1]]
    tree10=cKDTree(np.column_stack((x10,y10)))
    filas=[]
    dif=[]
    for pos,(plantas,anillos) in enumerate(vol):
        pol=sh.Polygon(anillos[0],anillos[1:])
        if not sh.is_valid(pol): pol=sh.make_valid(pol)
        a,b,d,e=pol.bounds
        m=((a+d)/2,(b+e)/2)
        r=np.hypot(d-a,e-b)/2+.002
        ids=np.asarray(kdt.query_ball_point(m,r),int)
        ids=ids[sh.contains_xy(pol,x[ids],y[ids])]
        dentro=sh.buffer(pol,-.35)
        int_ids=ids[sh.contains_xy(dentro,x[ids],y[ids])] if not dentro.is_empty else []
        ids10=np.asarray(tree10.query_ball_point(m,r),int)
        ids10=ids10[sh.contains_xy(pol,x10[ids10],y10[ids10])]
        base=round(900+alturas[pos][1],3)
        fuente=int_ids if len(int_ids)>=12 else ids
        estado='núcleo' if len(int_ids)>=12 else 'escasa o borde' if len(ids) else 'sin muestra'
        valores=serie(z[fuente]) if len(fuente) else [None]*4
        delta=round(valores[1]-base,3) if len(fuente) else None
        if estado=='núcleo': dif.append(delta)
        filas.append([f'Parte_{pos:04d}',plantas,round(pol.area,2),base,len(ids),len(int_ids),estado,
            *valores,delta,len(ids10),float(np.median(h10[ids10])) if len(ids10) else None])
    escribir_csv('Edificacion_2025.csv','parte plantas_DGC area_m2 techo_maqueta_m n_clase_6 n_interior_035 fuente p05_m p50_m p95_m max_m delta_p50_maqueta_m n_celdas_MDSn_primera_cobertura mediana_altura_sobre_suelo_MDSn_m',filas)
    return {'partes':len(filas),'con_clase_6':sum(f[4]>0 for f in filas),'con_12_o_mas_en_nucleo':len(dif),
        'delta_p50_maqueta_mediana_m':round(float(np.median(dif)),3),
        'absoluta_p50_maqueta_mediana_m':round(float(np.median(np.abs(dif))),3),
        'absoluta_p50_maqueta_p95_m':round(float(np.percentile(np.abs(dif),95)),3),
        'mas_de_3m_en_nucleo':int((np.abs(dif)>3).sum())}
def perfiles(datos):
    calles={k:p for nombre,tipo,p,puente,tunel,k in leer(BASE/'Calles_OSM.json')}
    lineas={'Inicio':sh.LineString(calles['292739224']+calles['32451203'][1:]+calles['32451172'][1:]+calles['31729919'][1:6]),
        'Subida':sh.LineString(calles['292662915'][::-1])}
    mdt=np.asarray(leer(BASE/'MDT05.json'))
    def mdt05(x,y):
        i,j=(747.5-y)/5,(x+747.5)/5
        a,b=int(i),int(j)
        u,v=i-a,j-b
        return float((1-u)*((1-v)*mdt[a,b]+v*mdt[a,b+1])+u*((1-v)*mdt[a+1,b]+v*mdt[a+1,b+1]))
    x,y,z,c=datos.T
    recorte=(c==2)&(x>-80)&(x<70)&(y>-65)&(y<110)
    x,y,z=x[recorte],y[recorte],z[recorte]
    tree=cKDTree(np.column_stack((x,y)))
    filas=[]
    resumen={}
    for nombre,linea in lineas.items():
        inicio=len(filas)
        dif=[]
        for m in np.r_[np.arange(0,linea.length,.25),linea.length]:
            punto=linea.interpolate(m)
            X,Y=punto.x,punto.y
            d,k=tree.query([X,Y])
            ids=tree.query_ball_point([X,Y],.75)
            ref=mdt05(X,Y)
            # La mediana es un contraste local. No se asigna a un peldaño.
            niveles=serie(z[ids]) if len(ids)>=3 and d<=.6 else [None]*4
            delta=round(niveles[1]-ref,3) if niveles[1] is not None else None
            if delta is not None:dif.append(delta)
            filas.append([nombre,round(float(m),3),round(X,3),round(Y,3),round(ref,3),round(float(d),3),
                round(float(z[k]),3),len(ids),*niveles[:3],delta])
        f=filas[inicio:]
        resumen[nombre]={'longitud_xy_m':round(linea.length,3),'muestras':len(f),'con_apoyo_local':len(dif),
            'distancia_MAX_a_clase_2_m':max(t[5] for t in f),
            'inicio_fin_medianas_clase_2_m':[f[0][9],f[-1][9]],
            'delta_mediano_m':round(float(np.median(dif)),3),
            'delta_absoluto_mediano_m':round(float(np.median(np.abs(dif))),3),
            'delta_absoluto_p95_m':round(float(np.percentile(np.abs(dif),95)),3),
            'delta_absoluto_max_m':round(float(np.max(np.abs(dif))),3),
            'superan_05_m':int((np.abs(dif)>.5).sum())}
    escribir_csv('Contraste_rasante.csv','tramo distancia_eje_m X_local Y_local MDT05_m distancia_retorno_clase_2_m cota_retorno_proximo_m n_radio_075 p05_m p50_m p95_m delta_p50_MDT05_m',filas)
    return resumen
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('carpeta',type=Path)
    args=parser.parse_args()
    datos=leer_laz(args.carpeta)
    resumen=dict(credito=CREDITO,registros=len(datos),clases=np.bincount(datos[:,3].astype(int)).tolist())
    resumen['perfiles']=perfiles(datos)
    print(resumen['perfiles'],flush=True)
    resumen['edificios']=partes(datos)
    print(resumen['edificios'],flush=True)
    resumen['raster']=raster(datos)
    guardar('Resumen.json',resumen)
    print(resumen['raster'])
