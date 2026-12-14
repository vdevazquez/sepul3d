"""Verificar el contacto del perímetro de cada sólido con la malla de ensayo. No modifica la base."""
from pathlib import Path
import numpy as np,json,csv,math
from shapely import Polygon
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
g=np.asarray(read(root.parent/'Nube'/'suelo2025.json'))
m=np.asarray(read(root.parents[1]/'BaseOriginal'/'Base_Sepulveda'/'MDT05.json'))-900
volume=read(root/'volumenes.json')
footprints=read(root.parents[1]/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json')
fitted=read(root/'Techos/partes.json')
special={591:75.8,540:78.88-1.62,817:73.55,819:73.55}
with (root/'Techos/control.csv').open(encoding='utf-8-sig',newline='') as f:
    floors={int(r['id']):float(r['base_local_m']) for r in csv.DictReader(f,delimiter=';') if r['estado']=='aceptado'}
def at(xy):
    def tri(xy,data,step):
        i,j=(data.shape[0]-1)*.5+np.array([[0,-1.],[1.,0]])@xy/step
        a,b=i.astype(int),j.astype(int)
        u,v=i-a,j-b
        return np.where(u+v<=1,(1-u-v)*data[a,b]+u*data[a+1,b]+v*data[a,b+1],(u+v-1)*data[a+1,b+1]+(1-u)*data[a,b+1]+(1-v)*data[a+1,b])
    mask=np.max(abs(xy),axis=1)<152.5
    output=np.zeros(len(xy))
    output[mask]=tri(xy[mask].T,g,.5)
    output[~mask]=tri(xy[~mask].T,m,5)
    return output
def support(rings):
    # Todas las intersecciones con las tres familias de aristas del raster.
    # Se suman las de los triángulos de transición por muestreo denso en el borde.
    pts=[]
    for ring in rings:
        for a,b in zip(ring,ring[1:]+ring[:1]):
            u,v=np.asarray(a),np.asarray(b)
            ts=[0]
            for a0,b0 in zip([*u,u[0]-u[1]],[*v,v[0]-v[1]]):
                if abs(a0-b0)>1e-8:
                    knots=np.arange(math.ceil(min(a0,b0)*2),math.floor(max(a0,b0)*2)+1)*.5
                    ts.extend((knots-a0)/(b0-a0))
            if max(np.max(abs(u)),np.max(abs(v)))>152.5:
                ts.extend(np.linspace(0,1,1+math.ceil(math.dist(u,v)*20)))
            pts.extend(u+np.array(ts)[:,None]*(v-u))
    xy=np.array(pts)
    z=at(xy)
    return xy,z
def main():
    report=[];new={};critical=[]
    for i,(_,rings) in enumerate(footprints):
        if not any(max(abs(x),abs(y))<153 for x,y in rings[0]):continue
        if max(map(abs,Polygon(rings[0]).bounds))>742:continue
        src=volume[i][0]
        if i in (394,395,396,586):continue
        xy,z=support(rings)
        idx=z.argmin()
        zmin=float(z[idx])
        kind='casco' if i in fitted else ('singular' if i in special else 'neutro')
        cur=floors.get(i,special.get(i,src))
        newz=cur
        if cur>zmin+.0001:
            if kind=='neutro':newz=math.floor((zmin-.15)*100)/100;new[str(i)]=newz
            else:critical.append(i)
        report.append([i,kind,round(src,4),round(cur,4),round(zmin,4),round(max(0,cur-zmin),4),round(newz,4),*xy[idx].round(4),len(z)])
    with (root/'Apoyos.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';')
        w.writerow('parte familia Z_base_origen Z_base_con_modelo Z_min_suelo separacion_max_m Z_base_estudio X_critica Y_critica muestras'.split())
        w.writerows(report)
    (root/'apoyos_2025.json').write_text(json.dumps(new,separators=(',',':')),encoding='utf-8')
    print(len(report),len(new),critical,sorted(report,key=lambda r:-r[5])[:15])
    print([a for a in report if a[0] in [589,590,591,592,817,819,540,539,542]])
if __name__=='__main__':main()
