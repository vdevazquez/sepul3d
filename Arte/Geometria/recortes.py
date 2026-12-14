"""Perfiles y paños sobre los recortes locales de la superficie visual y de ensayo.
Las máscaras bajo 0566 y 0585 son exclusivamente de presentación.
"""
from pathlib import Path
import numpy as np,json
root=Path(__file__).parent.resolve()
levante=root.parent/'Subida/Frentes/Bordes/Pavimento/AccesoEste'
stairs={'0817':root.parent/'Precision'/'Terraza'/'Pie0817.json','0584':root.parent/'Nube'/'Pie0584.json','0530':root.parent/'Subida'/'Pie0530B.json','desembarco':root.parent/'Subida'/'Desembarco.json','pretil':root.parent/'Subida'/'PiePretil.json',
        '0551':root.parent/'Trigo'/'Firme'/'Pie0551.json',
        'perfil_2':root.parent/'Subida'/'Planeamiento'/'Perfil_2.json',
        '0583':root.parent/'Precision'/'PieAzogue'/'Pie0583.json',
        '0591':root.parent/'Precision'/'Paso591'/'Pie0591.json',
        'fueros':root.parent/'Precision'/'Fueros'/'PieFueros.json',
        'levante':levante/'Rasante_estudio.json',
        'encaje':levante/'Encaje_estudio.json',
        '0571':root.parent/'Referencias'/'Fernan'/'Pie0571.json',
        '0556':root/'Portales'/'Corral'/'Pie0556.json',
        '0762':root.parent/'Referencias'/'Sur18'/'Pie0762.json'}
apoyo0583=stairs['0583'].with_name('Apoyo0583.json')

def apoyos_vigentes():
    base=json.loads((root/'apoyos_2025.json').read_text(encoding='utf-8'))
    cambio=json.loads(apoyo0583.read_text(encoding='utf-8'))
    assert base['583']==76.52 and cambio=={'583':76.16}
    return {**base,**cambio}

sources=[root.parent/'Nube'/'Borde.json',*stairs.values()]
class Retales:
    def __init__(self):
        self.table={};self.sectors=[]
        for path in sources:
            if not path.exists():continue
            data=json.loads(path.read_text(encoding="utf-8"))
            V=np.array(data['vertices'],dtype=float);F=np.array(data['triangulos'],dtype=int)[:,:3]
            K=V[F]
            cells=np.array(data['celdas'],dtype=int)
            for i,j in cells:
                key=(i,j)
                assert key not in self.table
                self.table[key]=len(self.sectors)
            dX=K[:,1]-K[:,0];dY=K[:,2]-K[:,0]
            det=dX[:,0]*dY[:,1]-dY[:,0]*dX[:,1]
            assert np.min(det)>0
            self.sectors.append((cells,K,dX,dY,det))
    def elevation(self,x,y,i,j):
        k=self.table.get((i,j))
        if k is None:return
        _,K,dX,dY,det=self.sectors[k]
        u=x-K[:,0,0];v=y-K[:,0,1]
        a=(u*dY[:,1]-v*dY[:,0])/det
        b=(v*dX[:,0]-u*dX[:,1])/det
        good=(a>-.000001)&(b>-.000001)&(a+b<1.000001)
        assert np.any(good)
        val=(K[:,0,2]+a*dX[:,2]+b*dY[:,2])[good]
        assert np.ptp(val)<.00001
        return float(val[0])
    def plan(self,sw):
        # y decrece por filas. La celda se identifica por su esquina NO.
        cell=np.int32(np.rint(np.c_[304-2*sw[:,1],305+2*sw[:,0]]))
        corner=sw[np.array([tuple(p)not in self.table for p in cell])]
        nw,ne,se=corner+[0,.5],corner+.5,corner+[.5,0]
        blocks=[np.stack((nw,corner,ne),1),np.stack((corner,se,ne),1)]
        for cells,K,*_ in self.sectors:
            if (np.max(cells,axis=0)<np.min(cell,axis=0)).any()or(np.max(cell,axis=0)<np.min(cells,axis=0)).any():continue
            blocks.append(K[:,:,:2])
        return np.vstack(blocks)
