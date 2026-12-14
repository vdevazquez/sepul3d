"""Cuantifica el módulo aproximado de los dos paños oscuros de la Plaza de España.
Las tomas de febrero de 2025 y agosto de 2012 no se intercambian entre paños.
"""
from lineas import *
import csv
L02=[
(0,359,117,322),(117,322,35,304),(119,322,181,345),(182,345,248,369),(248,369,391,332),
(391,332,444,350),(391,332,332,313),(444,350,568,314),(347,437,467,394),(467,394,574,423),
(467,394,574,354),(350,435,258,412),(547,231,476,215),(369,289,441,310),(120,125,179,143)]
# tramos claros de la toma longitudinal, en coordenadas de la imagen completa.
R01=[(131,3047,196,3030),(145,2968,191,2955),(337,3048,384,3030),(702,2937,742,2924),
     (859,2915,881,2901),(344,2800,373,2795),(971,2993,998,2977),(1010,2957,1048,2941),(515,3003,550,2989)]
def recorrer(vertices,poses,ancho,alto):
    ret=[]
    for i,cam in enumerate(poses):
        def loc(x,y):
            return uv(rayo(cam,x*cam[3]/ancho,y*cam[4]/alto))
        seg=np.array([[loc(x,y),loc(a,b)]for x,y,a,b in vertices])
        d=seg[:,1]-seg[:,0];central=seg.mean(1)
        seg_t=np.abs(d[:,0])>=np.abs(d[:,1])
        longs=np.linalg.norm(d,axis=1)
        ret.append(dict(hipotesis_camara=i,ancho_u_m=resumen(longs[seg_t]),fondo_v_m=resumen(longs[~seg_t]),
            uv=central.round(4).tolist(),delta_uv=d.round(4).tolist()))
    return ret
def contraste(directorio):
    im,orig=fotogramas(directorio)
    assert hashlib.sha256((directorio/'norte-original.jpg').read_bytes()).hexdigest()==datos['norte'][0]
    ensayos=[]
    for limite in [18,25,32]:
        pts=localizar(im,orig,limite)
        for i,cam in enumerate(F01):
            for r in [False,True]:
                m=contrastar(pts,cam,r)
                picos,alturas=m['distancias']['picos_m'],m['distancias']['intensidad']
                # Pico más frecuente entre 5 y 40 cm. La estadística incluye
                # múltiplos de piezas observadas en discontinuidad.
                pico=max((a,d)for d,a in zip(picos,alturas)if .05<=d<=.40)[1]
                ensayos.append(dict(hipotesis_camara=i,plano_liso=r,umbral=limite,pico_en_5_40_cm_m=pico,**m))
    cams=recorrer(R01,F01,2386,3086)
    d=recorrer([[x+1610,y+2298,a+1610,b+2298]for x,y,a,b in L02],F02,3648,2736)
    with (ref/'Fotografias.csv').open(encoding='utf-8-sig',newline='')as f:
        fotos={Path(a['archivo']).stem:a for a in csv.DictReader(f,delimiter=';')}
    fuentes=[]
    for k in ('castillo','norte'):
        h,r,w,t=datos[k]
        f=fotos[k]
        fuentes.append({**{n:f[n]for n in ('autor','titulo','fecha_ficha','origen','licencia','condiciones')},
            'url_original':r,'sha256_original':h,'ancho_px':w,'alto_px':t})
    resultados={'fuentes':fuentes,'creditos_terreno':bandas['fuente'],'ejes':'ETRS89 / UTM 30N. Coordenadas de Ajuste_P04.json. U hacia el extremo oriental, V hacia el frente sur.',
        'estadisticos':'Cuantiles p10, p25, p50, p75, p90. Las unidades espaciales de la restitución son metros. Los desvíos de la alineación son grados.',
        'metodo_F01':'Selección de segmentos oscuros en (8,2630)–(1191,3081). Tres umbrales, cuatro cámaras, dos superficies. Los soportes interrumpidos y la iluminación condicionan los resultados. El ancho se orienta con nueve tramos escogidos a mano. No se asigna un número de piezas a cada marca.',
        'metodo_F02':'15 tramos de borde en la rotura de aparejo de 2012. Al origen de las medidas de imagen se suman 1610 y 2298 píxeles. Control de dirección y escala de P05. El fotograma no confirma la permanencia actual. Las variantes 0–2 usan solo los alzados. Las 3–5 añaden bancos y una esquina. Posición de trabajo 3 de Ajuste_P04.',
        'F01':ensayos,'F01_puntos_px':R01,'F01_a_mano':cams,
        'F02_puntos_relativos_px':L02,'F02':d,
        'F01_angulo_mediano_extremos':np.round(np.percentile([k['paralelas']['valores'][2]for k in ensayos],[0,50,100]),3).tolist(),
        'F01_distancia_predominante_extremos_m':np.percentile([k['pico_en_5_40_cm_m']for k in ensayos],[0,50,100]).round(4).tolist(),
        'F01_ancho_de_lectura_m':[a['ancho_u_m']['valores'][2] for a in cams],
        'F02_dos_dimensiones_m':[[a['ancho_u_m']['valores'][2],a['fondo_v_m']['valores'][2]] for a in d]}
    paños=dict(A=A.tolist(),T=T.tolist(),N=N.tolist(),
        P01=dict(ancho=.16,fondo=.24),P05=dict(ancho=.15,fondo=.22),filas=24,columnas=16,
        junta_m=.006,relieve_m=.0075,nota='Estimación visual de módulo medio y orientación. Variación de talla, mortero, fase y color sintéticos. Sin validez para situar una pieza concreta.')
    for nombre,m in [('Contraste',resultados),('Modulos',paños)]:
        (carpeta/(nombre+'.json')).write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    for k in list(resultados.keys())[-4:]:print(k, resultados[k])
if __name__=='__main__':contraste(Path(sys.argv[1]))
