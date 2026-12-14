"""Validar en 3D los ecos en la cubierta o en el cierre, incluidos los bajos.
Se conserva la discrepancia vertical con la cubierta por separado. Una pared
puede estar cerca de una muestra errónea y no basta para justificar el tejado.
"""
from datos import *
from superficie import separacion,validation,soporte
from decodificar import techos,terreno,extraer as leer_lote,caras
from relieve import evaluar
import sys,csv
def producto(x,y):return np.einsum('...i,...i->...',x,y)
def mini(tris,p):
    # Proyección normal al plano. Fuera del interior se toma la distancia
    # a la arista más próxima, incluido el vértice extremo del segmento.
    a,b,c=tris.transpose(1,0,2)
    u,v=b-a,c-a
    n=np.cross(u,v)
    h=producto(n,n)
    assert (h>0).all()
    q=p[:,None]-a
    dr=producto(q,n)**2/h
    dentro=np.ones_like(dr,dtype=bool)
    borde=np.full_like(dr,np.inf)
    for x,y in ((a,b),(b,c),(c,a)):
        d=y-x
        t=p[:,None]-x
        dentro &= producto(t,np.cross(n,d))>=-1.e-12
        r=t-np.clip(producto(t,d)/producto(d,d),0,1)[:,:,None]*d
        borde=np.minimum(borde,producto(r,r))
    return np.sqrt(np.where(dentro,dr,borde).min(axis=1))
def distancia3d(tris,p):
    lotes=np.array_split(p,1+len(tris)*len(p)//120000)
    return np.concatenate([mini(tris,t) for t in lotes if len(t)])
def entorno(g,p):
    z=evaluar(g,p)
    sel=np.max(abs(p[:,:2]),axis=1)<=152.5
    z[sel]=altura(p[sel,:2])
    return z
def medir(nube,destino):
    datos=leer_lote()
    formas=techos(datos['Cubiertas'])
    g=terreno(datos['Terreno'])*.01
    obtener=construir(leer_muestras(nube))
    resultado=[];arch=[];peores=[]
    for i,c in formas.items():
        p,col,linea=obtener(huella(i))
        a,_,v=separacion(i,p)
        q=p[v]
        ok=soporte(p[a],q)
        shell=caras(c)
        n=len(c[1])
        techo=distancia3d(shell[:n],q)
        pared=distancia3d(shell[n:],q)
        total=np.minimum(techo,pared)
        vertical=validation(c[0],c[1],q)
        assert np.all(techo<=vertical+.0001)
        apoya=pared<techo
        crit=np.argmax(total)
        for j in np.flatnonzero(total>.45):
            peores.append([i,*(q[j]+[437250,4572050,900]).round(3),round(float(vertical[j]),4),round(float(total[j]),4),('pared' if apoya[j] else 'cubierta')])
        resultado.append([i,len(q),int(ok.sum()),int(apoya.sum()),round(100*np.mean(total>.45),1),
            *np.round([vertical.max(),techo.max(),np.median(total),np.percentile(total,95),total.max(),*q[crit]],4)])
        arch.append(np.c_[vertical,techo,pared,total,ok])
    dv,dt,dp,d,con_apoyo=np.vstack(arch).T
    assert len(d)==leer(casa/'Exterior/Cobertura.json')['discrepancia_bruta_nueva']['n']
    soporte_casa=[];centro=dominio()
    for i in range(len(partes)):
        if i in centro or i in formas:continue
        p=huella(i)
        xy=[]
        for anillo in partes[i][1]:
            for a,b in zip(anillo,anillo[1:]+anillo[:1]):
                r=np.subtract(b,a)
                for t in np.arange(0.,max(.01,np.linalg.norm(r)),.25):
                    xy.append(a+t*r/max(.01,np.linalg.norm(r)))
        xy=np.array(xy)
        z=entorno(g,xy)
        lo,hi=alturas[i]
        soporte_casa.append([i,round(lo,2),round(hi,2),round(min(z),2),round(max(z),2),round(lo-min(z),2),round(hi-max(z),2),round(hi-min(z),2)])
    controles=dict(reserva_con_seleccion=len(d),vertical_m=stats(dv),solo_techo_m=stats(dt),envolvente_m=stats(d),con_apoyo_m=stats(d[con_apoyo>0]),mas_cerca_de_pared=int(sum(dp<dt)),mas_de_45cm=int(sum(d>.45)),mas_de_1m=int(sum(d>1)),
      provisional=len(soporte_casa),base_sobre_relieve_mas_de_5cm=sum(int(f[5]>.05) for f in soporte_casa),techo_bajo_relieve_en_algun_punto=sum(int(f[6]<0) for f in soporte_casa),bajo_relieve=sum(int(f[7]<0)for f in soporte_casa),
      aviso='La distancia 3D se calcula a la envolvente y no certifica el paño ni la cubierta. La prueba de apoyo de volúmenes compara la base catastral inicial con el nuevo relieve.')
    for nombre,header,rows in [
     ('Distancias','parte n compatibles asignados_pared pct_gt_45cm max_vertical max_techo mediana_3d p95_3d max_3d E_rel N_rel Z_rel',resultado),
     ('Observaciones','parte E N Z dz d3d cerca',peores),
     ('Volumenes','parte base coronacion terreno_min terreno_max luz_min_base distancia_techo_min distancia_techo_max',soporte_casa)]:
        with (destino/(nombre+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.writer(f,delimiter=';');w.writerow(header.split());w.writerows(rows)
    escribir(destino/'Distancias.json',controles)
    print(json.dumps(controles,ensure_ascii=False,indent=2))
if __name__=='__main__':
    src,dest=map(Path,sys.argv[1:])
    dest.mkdir(exist_ok=True,parents=True)
    medir(src,dest)
