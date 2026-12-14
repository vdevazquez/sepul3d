"""Planificar la conversación en el puesto con las mismas entradas que el jugador."""
from math import pi

def mirar(q,yaw,pitch,zoom,seg=1.5):
    """Arrastrar sobre el lienzo. La rueda actúa durante el barrido."""
    a=q.leer()
    assert not a['menu']
    delta=(yaw-a['yaw']+pi)%(2*pi)-pi
    anterior=q.js('game.w.data.zoom')
    pasos=(round(delta/.004),round((pitch-a['pitch'])/.003),round((zoom-anterior)/.004))
    x0=round(q.op.ancho*.45-pasos[0]/2)
    y0=round(q.op.alto*.47-pasos[1]/2)
    raton=q.p.mouse
    raton.move(x0,y0)
    raton.down()
    q.d['entradas'].append([q.n,'pulsar ratón',[x0,y0]])
    v=(0,0,0)
    cuadros=round(seg*q.fps)
    for i in range(1,cuadros+1):
        u=i/cuadros
        f=u*u*(3-2*u)
        p=tuple(round(n*f) for n in pasos)
        x,y=x0+p[0],y0+p[1]
        assert 0<x<q.op.ancho and 0<y<q.op.alto
        if p[:2]!=v[:2]:
            raton.move(x,y)
            q.d['entradas'].append([q.n,'mover ratón',[x,y]])
        if p[2]!=v[2]:
            raton.wheel(0,p[2]-v[2])
            q.d['entradas'].append([q.n,'rueda',p[2]-v[2]])
            q.p.wait_for_function('z=>Math.abs(game.w.data.zoom-z)<.001',arg=anterior+.004*p[2],timeout=15000)
        q.avanzar(1)
        v=p
    raton.up()
    q.d['entradas'].append([q.n,'soltar ratón',[x,y]])
    q.tiempo(.50)
    b=q.leer()
    assert abs(b['pitch']-pitch)<.004 and abs((yaw-b['yaw']+pi)%(2*pi)-pi)<.005,(a,b,pasos)
    assert abs(q.js('game.w.data.zoom')-zoom)<.003

def fila(q):
    mirar(q,-.515,.475,5.5)

def cerca(q):
    mirar(q,.555,.24,2.4)

def paso(q,tecla):
    q.tecla(tecla,'down')
    q.tiempo(.6)
    q.tecla(tecla,'up')
    q.tiempo(.5)

def cantero(q):
    paso(q,'w')
    mirar(q,-.955,.46,3.8,1.95)
    q.tecla('v')
    assert q.js('game.opt.eye')
    q.tiempo(1.7)
    q.marca('08_Junto_al_cantero')
    q.tecla('e')
    assert q.js("game.menu==='pick'||game.menu==='talk'"),q.leer()

def volver(q):
    q.tecla('v')
    assert not q.js('game.opt.eye')
    q.tiempo(.9)
    mirar(q,-.665,.485,5.75)
    q.tecla('w','down')
    q.tiempo(.16)
    q.tecla('w','up')
    q.tiempo(.55)

def proyectar(q):
    """Extremos de las proyecciones de vértices, antes de oclusión o lectura del panel."""
    return q.js("""pacto=>{
            const {stage,w,opt}=game
            const sheet=document.getElementById('sheet')
            const rect=sheet.getBoundingClientRect()
            const cabezas={}
            for(const k of ['elvira','ines',...(pacto?['sol']:[]),...Array.from({length:w.state.cola},(_,i)=>'fila'+i)]){
                const o=stage.nodes[k]
                if(!o?.visible)continue
                const h=o.getObjectByName('Cabeza y tocado')
                const p=h.geometry.attributes.position
                const coords=h.position.clone()
                h.updateWorldMatrix(true,false)
                let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity,prof=0
                for(let i=0;i<p.count;i++){
                    coords.fromBufferAttribute(p,i).applyMatrix4(h.matrixWorld).project(stage.cam)
                    const x=(1+coords.x)*innerWidth/2,y=(1-coords.y)*innerHeight/2
                    x0=Math.min(x,x0);x1=Math.max(x,x1);y0=Math.min(y,y0);y1=Math.max(y,y1)
                    prof=Math.max(prof,Math.abs(coords.z))
                }
                cabezas[k]=[x0,x1,y0,y1,prof]
            }
            return {cabezas,camara:stage.view,ojo:opt.eye,panel:sheet.hidden?null:[rect.x,rect.right,rect.y,rect.bottom]}
        }""",q.via=='pacto')
