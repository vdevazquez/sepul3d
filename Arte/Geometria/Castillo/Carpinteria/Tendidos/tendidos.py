"""Tendidos aéreos a ambos lados de la casa del Regidor.

Ajuste de flecha aparente y dispersión entre vistas. Las XY de las sujeciones de
ensayo se mantienen en esquinas de los modelos disponibles. Ninguna inferencia
sobre función, instalación o carga de los tendidos.
"""
from cables import *
from scipy.optimize import least_squares
anclas={'Trigo':[np.array([50.31,-25.61,85.33]),rr(-.09,.254,85.445)],
        'Barbacana':[rr(9.928,.157,85.54),ff(.0,.0,85.8)]}
faroles={'Trigo':np.array([50.919,-25.031,84.869]),'Barbacana':np.array([52.751,-8.84,85.12])}
luces={'Trigo':{'2016':[278,427],'2018':[348,341],'2025':[56,687]},
        'Barbacana':{'2016':[705,424],'2018':[814,336],'2025':[903,669]}}
# Observación a 960 px de ancho. Cerca de los dos aleros la línea se confunde
# con el fondo. Se evita una lectura del extremo de Trigo de 2016, tapado.
traza={'Trigo':{
    '2016':[[302,433],[324,431],[341,429],[356,426]],
    '2018':[[334,330],[350,334],[363,337],[376,340],[393,342],[410,344],[427,343],[446,341],[462,337]],
    '2025':[[26,665],[40,670],[73,680],[93,684],[111,687],[144,694],[162,696],[195,697],[214,697],[243,694],[270,690],[287,685]]},
    'Barbacana':{
    '2016':[[617,415],[624,416],[636,419],[649,422],[664,421],[678,418],[690,412],[702,406],[714,398]],
    '2018':[[729,324],[736,326],[746,328],[758,330],[770,331],[782,330],[793,328],[805,327],[815,323],[826,318]],
    '2025':[[749,654],[758,658],[773,662],[788,665],[808,667],[823,667],[844,664],[859,661],[875,657],[892,650],[911,642],[930,634]]}}
def forma(nombre,z):
    a,b=anclas[nombre];s=np.linspace(0,1,65)
    v=a*(1-s[:,None])+b*s[:,None]
    v[:,2]=z[0]*(1-s)+z[1]*s-4*z[2]*s*(1-s)
    return v
def calibrar(nombre,filtro,ajuste):
    a,b=anclas[nombre]
    z0=[a[2],b[2],.37]
    rs=np.linspace(0,1,65)
    def errores(z,k):
        p=proy(k,forma(nombre,z))
        if ajuste:
            r=rs if nombre=='Barbacana'else 1-rs
            delta=np.array(luces[nombre][k])-proy(k,faroles[nombre])
            p=p+delta[None,:]*r[:,None]
        x,y=np.array(traza[nombre][k]).T
        return np.interp(x,p[:,0],p[:,1])-y
    def objetivo(z):
        return np.concatenate([errores(z,k)/(1.7 if k=='2025'else 1.4)for k in filtro])
    a=least_squares(objetivo,z0,loss='soft_l1',bounds=([84,84,.05],[87,87,.9]))
    return dict(extremos_y_flecha_m=a.x.round(4).tolist(),error_abs_med_max_px={k:np.quantile(np.abs(errores(a.x,k)),[.5,1.]).round(3).tolist()for k in vistas})
if __name__=='__main__':
    data={}
    for s in ('Trigo','Barbacana'):
        print(s)
        a,b=anclas[s]
        u={'esquinas_xy':[r[:2].tolist()for r in (a,b)],'distancia_en_planta_m':np.linalg.norm(b[:2]-a[:2]),
            'farol_local_xyz_m':faroles[s].tolist(),'farol_aparente':luces[s],'traza_aparente_px':traza[s],
            'desvio_farol_px':{k:(proy(k,faroles[s])-p).round(2).tolist()for k,p in luces[s].items()},'ensayos':{}}
        data[s]=u
        print('Farol previsto menos foto',u['desvio_farol_px'])
        for k in ('2016','2018','2025','conjunto','2025 y 2018','corrección local con el farol'):
            filtro=([k]if k in vistas else(['2018','2025']if k=='2025 y 2018'else vistas))
            v=calibrar(s,filtro,k=='corrección local con el farol')
            u['ensayos'][k]=v
            print(k,v['extremos_y_flecha_m'],v['error_abs_med_max_px'])
    (D/'Tendidos.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
