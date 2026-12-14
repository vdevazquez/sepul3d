"""Verifica selecciones con el visor original en Chromium. Python 3 + Playwright."""
from pathlib import Path
import sys, shutil, json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parents[1]/'BaseOriginal'
with sync_playwright() as pw:
    chrome=pw.chromium.launch(executable_path=shutil.which("chromium"))
    p=chrome.new_page(viewport={'width':1450,'height':930})
    p.set_content((base/'Mapa_Sepulveda.html').read_text(encoding='utf-8'))
    p.wait_for_function('im.complete && im.naturalWidth===3000')
    metrics={}
    for name,x,y,span,id in [('Visor_castillo',25,20,169,539),('Visor_azogue',0,78,56,591),('Visor_subida',-19,20,109,535)]:
        p.evaluate('([x,y,s])=>view(x,y,s)',[x,y,span])
        loc=p.evaluate('([x,y])=>loc(x,y)',{539:[39.64,-17.16],591:[.33,75.5],535:[24,7]}[id])
        p.locator('#map').click(position={'x':loc[0],'y':loc[1]})
        t=p.locator('#info').inner_text()
        print(t)
        assert f'Parte_{id:04d}' in t
        p.screenshot(path=str(root/'Capturas'/(name+'.png')))
        metrics[name]=t
    p.locator('#cuesta').click()
    metrics['Subida']=p.locator('#info').inner_text()
    print(metrics['Subida'])
    chrome.close()
    (root/'control_visor.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
