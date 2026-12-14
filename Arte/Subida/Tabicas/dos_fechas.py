from segundo import *
def por_pasada(anterior,fecha_agosto):
    i=anterior.t<220.e6 if fecha_agosto else anterior.t>220.e6
    return Serie(np.c_[anterior.xy[i],anterior.z[i]],'agosto'if fecha_agosto else 'septiembre',anterior.sencillo[i],
        anterior.luz[i],anterior.c[i],anterior.r[i]if anterior.r is not None else None,anterior.t[i])
def fases(v,p,m,m0,ancho,modo='simple'):
    ext=distancia(p,v,toda_fecha=True)
    g=consulta(p,ancho,77.5,87.6,modo)
    if not len(g.s):return dict(n=0)
    base=ext.get('mediana_bloques',REF)
    pred=cotejar(g,m,m0,base)
    # Comparar posiciones cercanas, sin mezclar las fechas en ninguna pareja.
    out=dict(n=len(g.s),fecha=fecha(float(np.median(p.t[g.i]))),ext=ext,base=base,pred=pred,pares=pares(m,g),
        simples=int(sum(p.sencillo[g.i]))if p.r is not None else None)
    z=np.array([cotejar(g,m,m0,base,s,e)['sin_mediana']for s in [-.15,-.075,0.,.075,.15]for e in [-.15,-.075,0.,.075,.15]],object)
    a=np.array([[c['rms']for c in h]for h in z])
    out['sensibilidad']=dict(casos=len(a),continua=int((a[:,0]>a[:,1]).sum()),a_plomo=int((a[:,0]>a[:,2]).sum()))
    return out
if __name__=='__main__':
    p=recoger();v=nuevo()
    assert p.r is not None, 'Indicar LAZ18 de la consulta pública. Se requiere la marca de retorno sencillo.'
    opts=json.loads(os.getenv('CONFIG','{}'))
    g=consulta(v);m=g.fit(Estimacion(**opts));m0=g.fit(Estimacion(indices=()))
    out=dict(registro=F18,lectura_directa=p.r is not None,cobertura=B['suelo'],estimacion=m.ficha(),fechas={})
    for ago in [True,False]:
        q=por_pasada(p,ago)
        d=out['fechas'][q.nombre]={}
        for a in [1.,1.15,1.3,1.5,1.7]:
            d['completo_'+str(a)]=fases(v,q,m,m0,a,'completo')
            r=fases(v,q,m,m0,a);d[str(a)]=r
            if r['n']:
                print(q.nombre,a,r['n'],r['base'],r['ext']['n_bloques'],r['sensibilidad'],
                    'rms sin nivel',red([x['rms']for x in r['pred']['sin_mediana']],4),
                    [(w['independientes'],w.get('medianas'))for w in r['pares']])
    salvar('Fechas_2018.json',out)
