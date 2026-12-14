"""Control pareado con las mismas posiciones, ópticas, medidas en fotos y malla de calle."""
import sys
sys.dont_write_bytecode=True
from proyeccion import *
from collections import Counter
import os
clave_modelo=os.environ.get('REVISION_RELOJ','E')
assert clave_modelo in ('B','C','D','E')
dest=aqui/{'B':'Variante','C':'Perfil','D':'Trenza','E':'Corona'}[clave_modelo]
B=dest/('Reloj_'+clave_modelo+'.glb')
def igual(m):
    # Consistencia de todas las primitivas, triángulo a triángulo, con orientación.
    # Incluye coordenadas de textura, color y normales. El orden de primitivas no cuenta.
    salida={}
    for nombre,v,n,c,t,idx in primitivas(m):
        q=np.c_[v,n,c,t].astype('<f4')[idx]
        q[q==0]=0
        assert np.isfinite(q).all()
        z=v[idx][:,:,2]
        d=np.linalg.norm((v[:,:2]-mundo)[idx],axis=2)
        en=(z.min(1)>97.49)&(d.max(1)<2)
        def conjunto(q):
            return Counter(min(row.tobytes(),row[[1,2,0]].tobytes(),row[[2,0,1]].tobytes())for row in q)
        salida[nombre]=(conjunto(q[~en]),conjunto(q[en]))
    return salida
def resto():
    ga=igual(glb);gb=igual(B)
    assert set(ga)==set(gb)
    dictamen={}
    for k,(ra,area) in ga.items():
        rb,arb=gb[k]
        discrepancia=sum((ra-rb).values())+sum((rb-ra).values())
        print('Continuidad',k,len(ra),len(rb),discrepancia,'| zona',sum(area.values()),sum(arb.values()))
        assert discrepancia==0
        dictamen[k]={'triangulos_fuera':sum(ra.values()),'triangulos_diferentes_fuera':discrepancia,'dentro_G':sum(area.values()),'dentro_variante':sum(arb.values())}
    return dictamen
def recupera():
    material={k.split(' · ')[0]:np.unique(v,axis=0)for k,v,*_ in primitivas(B)}
    metal=material['Metal'];piedra=material['Piedra'];nido=material['Madera']
    def q(u,v,z):return xyz(u,v,z-Z)
    def vert(u,v,z):
        r=q(u,v,z);s=piedra[np.linalg.norm(piedra-r,axis=1).argmin()]
        assert np.linalg.norm(r-s)<.00004,(r,s)
        return s
    def plano(u,v,z):
        r=q(u,v,z);s=metal[np.abs(metal[:,2]-z)<.00002]
        assert len(s)>0
        assert np.linalg.norm(s.mean(0)-r)<.0001,(s.mean(0),r)
        return s.mean(0)
    def centro():
        p=metal[(np.abs(metal[:,2]-103.016)<.1)&(np.linalg.norm((metal[:,:2]-mundo),axis=1)<.095)]
        s=(p.min(0)+p.max(0))*.5
        a=q(.002,0,103.016)
        assert np.linalg.norm(s-a)<.0021,(s,a)
        return a
    return {'punta_cruz':plano(.002,0,103.393),'centro_cruz':centro(),
       'arco':vert(-.037,.383,100.194),'perfil_izquierdo':vert(-.738,.353,101.456),
       'campana_alta':plano(-.037,.012,99.241+.008*.966),'campana_baja':plano(-.037,.012,98.305+.008*.9)},nido[nido[:,2]>100.8]
def medir():
    test=resto()
    mk,wood=recupera()
    antigua=leer(aqui/'Proyeccion.json')
    assert antigua['archivos']['glb']==sha(glb)
    salida={}
    for ano,info in antigua['mediciones'].items():
        tabla={}
        for modo,original in info['lecturas'].items():
            p=np.array(original['pose']);h=original['alto']
            sol={k:correccion(p,h,ref)for k,ref in mk.items()}
            nube=correccion(p,h,wood)
            sol['nido']=np.array([np.mean(nube[nube[:,1]<nube[:,1].min()+1,0]),nube[:,1].min()])
            items={}
            for clave,v in sol.items():
                fila=original['marcas'][clave]
                r={'actual':fila['xy_uv'],'variante':v.round(4).tolist()}
                if modo!='giro':
                    delta=v-fila['observada']
                    r.update(lectura=fila['observada'],tolerancia_lectura=fila['incertidumbre_lectura_px'],
                             error_actual=fila['desplazamiento'],error_variante=delta.round(4).tolist(),
                             distancia_actual=fila['distancia'],distancia_variante=round(float(np.linalg.norm(delta)),4))
                items[clave]=r
            d={'marcas':items,'nido_uv_G':original['nido_caja_uv'],'nido_uv_variante':np.stack((nube.min(0),nube.max(0))).round(4).tolist()}
            if modo!='giro':
                d.update(error_G=cuant([r['distancia_actual'] for k,r in items.items()if k!='nido']),
                         error_variante=cuant([r['distancia_variante'] for k,r in items.items()if k!='nido']))
                print(ano,modo,d['error_G'],d['error_variante'],'punta',items['punta_cruz']['error_variante'])
                if modo=='foto':print({k:r['error_variante']for k,r in items.items()})
            tabla[modo]=d
        salida[ano]=tabla
    report=dict(variante=clave_modelo,archivos={r.name:sha(r)for r in [glb,B,aqui/'Proyeccion.json']},materiales=test,
       control='Mismos centros, orientación, foco y recorte que G. En error se omite el nido y el reloj. Orden mínimo, mediana, P95 y máximo en píxeles a 960 de ancho. Prueba de ajuste sobre las propias imágenes de trabajo, sin testigo métrico independiente.',
       control_xyz_local={k:v.tolist()for k,v in mk.items()},comparaciones=salida)
    (dest/'Contraste.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':medir()
