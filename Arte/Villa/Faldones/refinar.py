"""Comparar la propuesta de planos con las cubiertas automáticas ya publicadas.
La calibración escoge. Se contrasta la reserva entera y se publica también la
variación frente al vuelo anterior, que permanece fuera del cálculo.
"""
from red import *
import decodificar as leer06
def contraste(origen,destino,carpeta):
    _,viejas,_=regiones()
    A=leer(destino/'Planos.json')
    gr=np.load(carpeta/'Cotas.npy')*.01
    antes=leer06.techos(leer06.extraer()['Cubiertas'])
    res=[];tabla=[];c=Counter();s=Counter()
    control=[[],[]];previo=[[],[]];pre=post=0
    with np.load(origen/'Nuevas.npz')as nube,np.load(origen/'Anteriores.npz')as his:
        for i in viejas:
            p=huella(i);f=nube[str(i)]
            try:
                comprobar(str(i)in A,'sin familia de planos')
                cub,info=contra(p,i,A[str(i)],f,gr)
                v,t,l=[np.array(cub[k])for k in ('xyz','caras','borde')]
                a,b,e=separacion(i,f)
                q=f[b,:3];h=f[a,:3]
                m=soporte(h,q)
                v0,t0=antes[i][:2]
                # Comparamos los dos modelos cuantificados con la misma muestra.
                # La reserva de 2025 participó en la entrada al lote 06.
                def medir(q):
                    return np.abs(evaluar_malla(v0,t0,q)),np.abs(evaluar_malla(v,t,q))
                viejo,nuevo=medir(q)
                for g in [m,np.ones(len(m),bool)]:
                    a0=viejo[g];a1=nuevo[g]
                    comprobar(np.median(a1)<np.median(a0)+.011,'mediana')
                    comprobar(np.percentile(a1,95)<np.percentile(a0,95)+.049,'percentil 95')
                    comprobar(max(a1)<max(a0)+.097,'máximo')
                    comprobar(robusto(a1).mean()<robusto(a0).mean()+.006,'media')
                comprobar(len(t)<len(t0)*.81,'sin ahorro')
                r=medir(f[e,:3]);d=medir(his[str(i)][:,:3])
                for j in range(2):
                    control[j].extend(r[j])
                    previo[j].extend(d[j])
                pre+=len(t0);post+=len(t)
                res.append(cub);tabla.append(dict(info,anterior_cal=stats(viejo),nueva_cal=stats(nuevo),
                    reserva_anterior=stats(r[0]),reserva_plana=stats(r[1]),segunda_anterior=stats(d[0]),segunda_plana=stats(d[1])))
                k='ajustada'
            except Aplazar as a:k=str(a)
            c[k]+=1;s[k]+=p.area
    (destino/'Pliegues.json').write_text(json.dumps(res,separators=(',',':'),allow_nan=False))
    escribir(destino/'Refinadas.json',tabla)
    r=dict(faldones_06=pre,faldones_planos=post,candidatas=len(viejas),seleccionadas=len(res),
        estados=dict(c),areas_m2={k:round(s[k],3)for k in s},control=[stats(q)for q in control],segunda=[stats(q)for q in previo])
    escribir(destino/'Refinar.json',r)
    print(c,round(s['ajustada'],1))
    print(r['control']);print(r['segunda']);print(pre,post)
if __name__=='__main__':contraste(*map(Path,sys.argv[1:4]))
