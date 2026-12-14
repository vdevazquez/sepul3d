"""Desglosa llamadas y triángulos por grupo. Ejecutar python Pruebas/peso.py prueba."""
from browser import *
import sys
which=sys.argv[1] if len(sys.argv)>1 else 'Actual'
dest=BASE/'Rendimiento'
dest.mkdir(exist_ok=True,parents=True)
script=(BASE/'reproducir.js').read_text()
result=[]
with sync_playwright() as pw:
 b,a=abrir(pw,960,540,os.getenv('OPCIONES','?qa=1'),game=os.getenv('JUEGO','Jugar.html'))
 for kind in ['ruta','subida']:
  if kind=='subida':a.reload()
  a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=90000)
  a.evaluate(script,dict(kind=kind,debug=False,scale=.65))
  a.evaluate('''() => {
   let {scene,nodes}=game.stage,keys=new Map(Object.entries(nodes).map(([k,v])=>[v,k]))
   let ns=(m,r)=>{
    if(r.name.startsWith('Estudio'))return 'ensayos/'+r.name
    let k=keys.get(r)
    if(k)return 'escena/'+k.replace(/[0-9]+$/,'')
    if(m.isLine)return 'lineas'
    if(m.geometry.attributes.uv2||m.userData.suelo)return 'suelo'
    if(m.material.alphaTest>.15)return 'pavimento'
    if(m.isMesh&&r===m&&m.geometry.attributes.position.count>1000)return 'volumenes'
    return 'otros'
   }
   for(let r of scene.children)r.traverse(m=>{
    if(!m.geometry||!m.material)return
    let label=ns(m,r),tri=(m.geometry.index?.count??m.geometry.attributes.position.count)/3*(m.isInstancedMesh?m.count:1)
    if(!m.isMesh)tri=0
    for(let k of ['onBeforeRender','onBeforeShadow']){
     const real=m[k],mode=k.endsWith('Shadow')?'sombra':'vista'
     m[k]=function(...args){
      let row=stats[mode][label]??(stats[mode][label]=[0,0])
      row[0]++;row[1]+=tri
      return real.apply(m,args)
     }
    }
   })
   window.stats={vista:{},sombra:{}}
  }''')
  for t in ([0,14,30,49,60,75,93,97,104] if kind=='ruta' else [0,14,45,75,89,136]):
   r=a.evaluate('''t=>{
    window.stats={vista:{},sombra:{}}
    advance(t*60)
    return {segundo:t,...stats,filtro:game.stage.filtro?.resumen}
   }''',t)
   r['ruta']=kind
   result.append(r)
   def resumen(d):
    return sum(i[0] for i in d.values()),sum(i[1] for i in d.values()),' '.join('%s=%d'%(k.split('/')[-1],round(x[1]/1000))for k,x in sorted(d.items(),key=lambda z:-z[1][1])[:5])
   print(kind,t,*resumen(r['vista']),*resumen(r['sombra']),flush=True)
 b.close()
(dest/(which+'_peso.json')).write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
