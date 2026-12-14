"""Presencia de las fachadas medidas con el controlador nativo. No modifica la ciudad."""
import ctypes,sys,subprocess,tempfile,argparse
from pathlib import Path
from collections import defaultdict
import numpy as np
R=Path(__file__).resolve().parent
G=R.parents[1]/'Geometria'
sys.path.insert(0,str(G/'Presencia'))
import ensayo as A

def medir(m,d,tag):
    w,h=320,180
    pct=lambda n:round(float(n)*100/(w*h),5)
    por=defaultdict(list)
    estados=defaultdict(int)
    detalle=[];vistas=[]
    for r in d['recorridos']:
        if r['suave']: continue
        for b in r['estaciones']:
            x,y,z,yaw,pitch=b['pose']; nombre=b['id'];pk=b['pk_m']
            tramo='arranque' if pk<22.753 else 'giro' if pk<49.769 else 'alto'
            sigla=nombre[:2]
            estados[sigla,tramo]+=1
            id,inv,*_=m.ver([x,y,z],yaw,pitch,w,h,d['fovVertical'],48.)
            total,n=A.muestreo(id)
            neutral=sum(sum(v[:2]) for v in n.values())
            vista=[nombre,pk,tramo,pct(np.sum(id==1)),pct(neutral),pct(total.get('F0372-00-005',0))]
            vistas.append(vista)
            for k,v in sorted(n.items()):
                bruto=sum(v[:2])
                if bruto:por[sigla,tramo,k].append((bruto,nombre))
                if total[k]<17: continue
                detalle.append([nombre,pk,tramo,k,*v,pct(total[k]),pct(bruto)])
    A.tabla(R/('Peso_'+tag+'.csv'),'vista|pk_m|zona|suelo_pct|neutral_pct|F0372-00-005_pct',vistas)
    A.tabla(R/('Muestreo_'+tag+'.csv'),'vista|pk_m|zona|frente|volumen_px|cubierta_2025_px|alzado_px|total_pct|neutral_pct',detalle)
    puntos=[]
    for (sigla,tramo,k),v in por.items():
        maz,nom=max(v);n=estados[sigla,tramo]
        puntos.append([sigla,tramo,k,len(v),n,nom,pct(maz),pct(sum(x for x,_ in v)/n)])
    puntos.sort(key=lambda i:(i[0],i[1],-i[-1]))
    A.tabla(R/('Sintesis_'+tag+'.csv'),'serie|zona|frente|muestras_visibles|muestras_zona|vista_max|neutral_pct_max|neutral_pct_medio',puntos)
    print(tag,len(vistas),'máximo F0372-00-005',max(q[-1] for q in vistas))
    for (s,t),n in estados.items():
        tp=[q for q in puntos if q[0]==s and q[1]==t][:4]
        print(s,t,n,[(q[2],q[5],round(q[6],2),round(q[7],2)) for q in tp])


lotes_de_partida=A.lotes
def contrastar(casco,propuesta=True):
    # Recálculo antes o después de activar los dos lotes. Se puede aportar el Casco de referencia anterior.
    lista=A.leer(casco/'partes.json')
    assert (507 in lista)!=propuesta
    estudia=[]
    A.control.pop('Casco',None)
    for nom in ['Eulogio','Fernan5']:
        p=R/(nom+'_estudio.glb')
        fr=A.leer(p.with_suffix('.json'))['sustituye_visual']
        estudia.append((p,fr))
        A.control.pop(nom,None)
        A.ocultar.difference_update(fr)
        if propuesta:A.ocultar.update(fr)
    A.ocultar.update(lista)
    def lotes():
        yield from lotes_de_partida()
        yield from A.lote(casco/'Casco_2025.glb',lista,True)
        if propuesta:
            for f,ids in estudia:yield from A.lote(f,ids,False)
    A.lotes=lotes
def lanzar():
    p=argparse.ArgumentParser()
    p.add_argument('--casco',type=Path)
    p.add_argument('--base-con-0507',type=Path)
    opt=p.parse_args()
    base=opt.base_con_0507 or (G/'Techos' if 507 in A.casco else None)
    nuevo=opt.casco or (G/'Techos' if 507 not in A.casco else None)
    with tempfile.TemporaryDirectory() as carpeta:
        dll=Path(carpeta)/'proyeccion.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(A.base/'proyeccion.cpp'),'-o',str(dll)],check=True)
        for tag,carpeta,archivo in [('origen',base,'Vistas.json'),('estudio',nuevo,'Vistas_estudio.json')]:
            if carpeta is None:continue
            contrastar(carpeta,tag=='estudio')
            A.mundo=m=A.Escena(ctypes.CDLL(str(dll)))
            A.ver_banco()
            medir(m,A.leer(R/archivo),tag)
            del m;A.mundo=None
if __name__=='__main__':lanzar()
