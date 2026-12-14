"""Experimento opcional de transición. La malla occidental se puede utilizar sin este recorte."""
from pie_oeste import *
def recorte(ref):
    mod=np.argwhere(abs(ref-dem)>1.e-7)
    cells=sorted({(int(i+a),int(j+b))for i,j in mod for a in (-1,0)for b in (-1,0)})
    ids={};verts=[];caras=[]
    def vert(i,j):
        if (i,j)not in ids:
            ids[i,j]=len(verts)
            verts.append([(j-305)*.5,(305-i)*.5,ref[i,j]])
        return ids[i,j]
    for i,j in cells:
        a,b,c,d=vert(i,j),vert(i+1,j),vert(i,j+1),vert(i+1,j+1)
        caras+=[[a,b,c,0],[b,d,c,0]]
    par=dict(version=1,crs='EPSG:25830',origen=[437250,4572050,900],celdas=cells,vertices=verts,triangulos=caras)
    reg=sh.union_all(sh.polygons(np.array(verts)[np.array(caras)[:,:3],:2]))
    assert abs(reg.area-.25*len(cells))<1.e-8
    cont=sh.get_coordinates(reg.boundary)
    assert np.max(abs(tri(cont,ref)-tri(cont,dem)))<1.e-9
    return par,reg
def contrastar(ref,reg):
    eco0=tri(xy,dem);eco1=tri(xy,ref)
    E0=eco0-z;E1=eco1-z
    d=y-base(x)
    c2=(c==2)&(abs(eco0-eco1)>1.e-8)
    c2a=(c==2)&(x> -148.6)&(x< -143.)&(d>0)&(d<1.75)
    c12a=(c==12)&(x> -148.6)&(x< -143.)&(d>0)&(d<1.75)&(abs(z-74.85)<.30)
    ecodatos={}
    for nombre,mask in [('todo_c2_modificado',c2),('lateral_c2',c2a),('lateral_solape',c12a)]:
        ecodatos[nombre]=dict(antes=stats(E0[mask]),ensayo=stats(E1[mask]),peor_aumento=red(np.max(abs(E1[mask])-abs(E0[mask]))))
    vías=leer(A/'Calles/Atributos_OSM.json')['vias']
    rutas=[]
    for q in vías:
        if q['id']not in (35913295,1080409808,292739206,1080409809):continue
        p=sh.LineString(q['xy'])
        pts=sh.get_coordinates(sh.segmentize(p,.01))
        v=pts[(pts[:,0]>=-152.4)&(pts[:,0]<-142.)]
        d0=tri(v,dem);d1=tri(v,ref)
        if not len(v):continue
        assert np.max(abs(d1-d0))<1.e-7,(q['id'],max(abs(d1-d0)))
        rutas.append(dict(osm=q['id'],muestras=len(v),dmin=red(p.distance(reg)),dz_max=red(max(abs(d1-d0)))))
    perfil={}
    for tipo,mdt in [('antes',dem),('ensayo',ref)]:
        grad=[]
        for d0 in np.arange(.275,1.601,.025):
            t=np.linspace(-150.2,-143.,420)
            q=np.c_[t,base(t)+d0];h=tri(q,mdt)
            grad.append(max(abs(np.diff(h))/np.linalg.norm(np.diff(q,axis=0),axis=1)))
        perfil[tipo]={'desvio_maximo_sobre_linea':red(np.max(abs(tri(L,mdt)-Z))),'gradiente_maximo_entre_vias':stats(np.array(grad))}
    return dict(eco=ecodatos,rutas=rutas,perfil=perfil,nodos_alzados=int(sum((ref-dem>1.e-7).ravel())),nodos_rebajados=int(sum((ref-dem< -1.e-7).ravel())),cambio_maximo=red(np.max(abs(ref-dem))))
def emitir():
    ref=generar(suave=.60,curva=.40,margen=1.,fluidez=.1)
    par,reg=recorte(ref)
    control=contrastar(ref,reg)
    control.update(area=red(reg.area),celdas=len(par['celdas']),vertices=len(par['vertices']),caras=len(par['triangulos']))
    print(control['perfil'],control['rutas'])
    print(control['celdas'],control['nodos_alzados'],control['cambio_maximo'])
    guardar(D1/'PieOeste.json',par);guardar(D1/'Comprobacion_pie.json',control)
if __name__=='__main__':emitir()
