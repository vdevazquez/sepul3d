"""Control reproducible de personaje, tecla E, charla, réplica y pausa.
Lee la pose en el instante de dibujo y comprueba la inmovilidad del guardado.
"""
from pathlib import Path
import json,sys,hashlib,time,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from browser import abrir,sync_playwright,BASE
a=argparse.ArgumentParser(description=__doc__)
a.add_argument('archivo',type=Path)
a.add_argument('destino',type=Path)
a.add_argument('--ancho',default=1280,type=int)
a.add_argument('--alto',default=800,type=int)
a.add_argument('--eco',action='store_true')
a.add_argument('--reloj',action='store_true',help='Comparar además los eventos de teclado a diez ritmos de dibujo sintéticos')
args=a.parse_args()
args.destino.mkdir(parents=True,exist_ok=True)
informe={'sha256':hashlib.sha256(args.archivo.read_bytes()).hexdigest(),'pantalla':[args.ancho,args.alto],'eco':args.eco,'ensayos':[]}
def abrir_dia(n):
    p.keyboard.press('h')
    with p.expect_file_chooser() as fc:elegir('Importar JSON')
    f=next((BASE/'Mision/Partidas').glob(n+'*'))
    fc.value.set_files(str(f))
    p.wait_for_function("()=>game.menu===''")
    print(f.name,p.evaluate('game.w.nearby()'),flush=True)
    p.evaluate('game.run(4)')

def texto():return p.locator('#sheet').inner_text()
def elegir(t):
    b=p.locator('#sheet button[data-n]').filter(has_text=t)
    assert b.count()==1,(t,texto())
    b.click()

def entrar(n,nombre=None):
    abrir_dia(n)
    p.keyboard.press('e')
    if p.evaluate('game.menu')=='pick' and nombre:elegir(nombre)
    print(p.evaluate('game.menu'),texto()[:145],flush=True)

def prueba(k,momentos):
    antes=p.evaluate('game.w.data')
    ultimo=0
    for i in momentos:
        imagen=f'{k}_{i:03}.jpg'
        m=p.evaluate('(n)=>{ game.run(n);return window.muestra }',i-ultimo)
        ultimo=i
        assert p.evaluate('game.w.data')==antes, k
        p.screenshot(path=str(args.destino/imagen),quality=94)
        informe['ensayos'].append({'archivo':imagen,**m})
        print(imagen,m['menu'],m.get('dialogo'),m.get('segundos'),m['inmueble'],flush=True)
    (args.destino/'prueba.json').write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n')

with sync_playwright() as pw:
 b,p=abrir(pw,args.ancho,args.alto,'?qa=1&sinMSAA'+('&ahorro' if args.eco else ''),str(args.archivo.resolve()))
 p.set_default_timeout(230000)
 errores=[]
 p.on('pageerror',lambda e:errores.append(str(e)))
 p.on('console',lambda msg:errores.append(msg.text) if msg.type=='error' else None)
 p.wait_for_selector('#load',state='hidden')
 informe['chromium']=b.version
 if args.reloj:
    banco=p.evaluate(Path(__file__).with_name('entreactos.js').read_text())
    (args.destino/'teclas.json').write_text(json.dumps(banco,indent=1,ensure_ascii=False)+'\n')
    print('Pulsos de teclado',banco['iguales'],[(v['hz'],v['n'],v['toque'],v['primeraDiferencia']) for v in banco['datos']],flush=True)
 p.evaluate("""()=>{
  const {stage:s}=game,render=s.renderizar
  s.renderizar=(e,c,a)=>{
   const hoja=document.querySelector('#sheet')
   const panel=hoja.getBoundingClientRect()
   const estado=s.actuacion||{}
   const q=window.muestra={...estado,menu:game.menu,camara:c.position.toArray(),pantalla:[panel.left,panel.top,panel.width,panel.height],
     titulo:hoja.querySelector('h1')?.innerText,inmueble:game.w.data.t,orientacion:c.quaternion.toArray(),zoom:c.zoom,offset:c.view?.enabled?[c.view.offsetX,c.view.offsetY]:[0,0],posturas:{}}
   render(e,c,a)
   for(const k of ['elvira','sol','ines','lope','domingo','martin','sancha','yusuf',...Array.from({length:7},(_,i)=>'fila'+i)]){
    const actor=s.nodes[k]
    if(!actor?.visible)continue
    const anclas={},cabeza=actor.getObjectByName('Cabeza y tocado')
    for(const [et,n] of [['cabeza',cabeza],...actor.getObjectByName('Jubón, manto y cinto').children
       .filter(g=>g.name==='Manga').map((g,j)=>['antebrazo'+j,g.getObjectByName('Antebrazo y mano')])]){
       const u=n.getWorldPosition(c.position.clone()),r=u.clone().project(c)
       const x=innerWidth*(1+r.x)/2,y=innerHeight*(1-r.y)/2
       anclas[et]={p:u.toArray(),q:n.quaternion.toArray(),xy:[x,y],enCuadro:Math.abs(r.x)<1&&Math.abs(r.y)<1&&r.z>0&&r.z<1,trasTexto:x>=panel.left&&x<panel.right&&y>=panel.top&&y<panel.bottom}
    }
    q.posturas[k]=anclas
   }
  }
 }""")
 try:
    for n,nombre,k in [('02','Sol','Sol'),('09','Inés','Ines'),('01','Lope','Lope'),('03','Lope','TrasAcusar')]:
        entrar(n,nombre)
        if p.evaluate("game.menu")!='talk':
            print('Interlocutor fuera de alcance',n,texto(),flush=True)
            p.keyboard.press('Escape')
            continue
        assert p.evaluate("game.stage.actuacion.dialogo")=={'Inés':'ines','Lope':'lope','Sol':'sol'}[nombre],(n,texto())
        prueba(k,[0,45,144,277] if k in ['Sol','Ines'] else [61,138])
        if n=='09':
            elegir('Hablar con la gente de la fila')
            if p.evaluate("game.menu")=='pick':elegir('Beltrán')
            prueba('Beltran',[0,39,164])
            p.locator('#sheet [data-n="0"]').click()
            prueba('Cantero',[0,22,141])
        p.keyboard.press('Escape')
        p.evaluate('game.run(20)')
        p.keyboard.press('h')
        prueba('Pausa'+k,[0,60])
        assert informe['ensayos'][-1]['reloj']==informe['ensayos'][-2]['reloj']
        p.keyboard.press('Escape')
    assert not errores,errores
    if args.reloj:assert banco['iguales'],banco['datos']
 finally:
    informe['errores']=errores
    (args.destino/'prueba.json').write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n')
    b.close()
