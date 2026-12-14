"""Rectificación plana de aperturas. Medidas de imagen, sin alterar ni proyectar fotografías.
Los puntos iniciales son esquinas de vanos en píxeles. La profundidad de jambas y la
distorsión del objetivo impiden interpretar el resultado como levantamiento métrico.
"""
from pathlib import Path
import numpy as np,csv,json
root=Path(__file__).resolve().parent
def rectificar(corners,W,H):
    rows=[]; rhs=[]
    for (i,j),(x,z) in zip(corners,[(0,0),(W,0),(W,H),(0,H)]):
        rows+=[[i,j,1,0,0,0,-x*i,-x*j],[0,0,0,i,j,1,-z*i,-z*j]]
        rhs+=[x,z]
    return np.r_[np.linalg.solve(rows,rhs),1].reshape(3,3)
def tabla(nombre,foto,corners,W,H,vanos):
    def proj(i,j):
        p=m@[i,j,1]
        return p[:2]/p[2]
    with (root/(nombre+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f,delimiter=';')
        out.writerow(['foto','anclas_inf_izq_inf_der_sup_der_sup_izq_px','ancho_ancla_m','alto_ancla_m','planta','eje','cuadrilatero_IT_DT_DB_IB_px','eje_x_plano_m','ancho_plano_m','base_z_plano_m','dintel_z_plano_m','reservas'])
        for j,planta in enumerate(vanos):
            lateral=nombre=='Plaza834' and j==0
            imagen='plaza2015.jpg a 1280 × 850 de Commons' if lateral else foto
            anclas=[(594,831),(710,826),(723,372),(607,291)] if lateral else corners
            m=rectificar(anclas,W,H)
            for i,(l,r,t,b,s,tb,rb,lb) in enumerate(planta):
                xy=[(l,t),(r,b),(s,tb),(rb,lb)]
                p=[proj(a,b) for a,b in xy]
                campos=[np.mean(p,axis=0)[0],np.mean([p[1][0]-p[0][0],p[2][0]-p[3][0]]),np.mean([p[2][1],p[3][1]]),np.mean([p[0][1],p[1][1]])]
                out.writerow([imagen,json.dumps(anclas),W,H,j,i+1,json.dumps(xy),*np.round(campos,3),'Aproximación. Base ocluida' if (nombre in ['Plaza821','Plaza834'] and j==0) else 'Perspectiva y profundidad de jamba sin calibrar'])
tabla('Trigo','Fotografias/casa.jpg',[(23,665),(1187,640),(1128,80),(72,62)],14.613846,7.70,[
    [(153,243,436,435,234,599,144,599),(364,451,432,431,447,592,360,593),(562,691,430,428,695,644,562,645),(800,883,427,427,889,582,805,582),(988,1075,426,426,1084,580,997,580)],
    [(176,265,157,157,251,358,162,358),(373,458,161,161,452,358,367,358),(576,678,165,165,680,355,573,355),(786,865,165,165,875,356,794,356),(964,1042,168,168,1061,355,980,355)]])
tabla('Plaza821','norte.jpg a 1920 × 1440 de Commons',[(844,1004),(1095,1000),(1086,513),(848,578)],7.600118,12.93,[
    [(858,887,912,911,886,1004,857,1004),(935,988,909,907,989,1002,936,1002),(1032,1060,915,914,1060,1000,1032,1000)],
    [(883,915,791,786,914,863,883,864),(947,980,780,777,982,859,948,860),(1018,1053,770,766,1055,851,1021,854)],
    [(883,915,678,671,915,748,883,752),(947,980,665,660,981,739,947,742),(1018,1053,653,646,1055,728,1018,732)],
    [(883,913,588,581,914,649,883,653),(946,977,574,567,978,636,946,641),(1016,1049,557,549,1051,622,1018,628)]])
tabla('Plaza834','norte.jpg a 1920 × 1440 de Commons',[(1094,998),(1314,997),(1294,433),(1084,485)],5.904447,14.078,[
    [(611,641,719,719,641,827,611,827),(664,697,724,724,697,826,664,826)],
    [(1120,1166,758,752,1167,847,1122,849),(1208,1254,746,739,1257,844,1211,846)],
    [(1118,1161,625,618,1163,710,1120,715),(1205,1250,612,605,1252,700,1207,705)],
    [(1113,1159,495,485,1161,583,1114,590),(1199,1247,471,458,1252,564,1201,574)]])
