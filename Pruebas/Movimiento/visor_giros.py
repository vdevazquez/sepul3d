"""Reproduce las dos tomas, comprueba los saltos y coteja los píxeles con FFmpeg."""
from pathlib import Path
import base64
import hashlib
import io
import json
import os
import subprocess
import sys
import zipfile
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

archivo, destino = map(Path, sys.argv[1:3])
destino.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archivo) as z:
    assert z.testzip() is None
    html=z.read("El_giro_de_Elvira.html")
    acta=json.loads(z.read("Grabacion.json"))
    series=[json.loads(z.read("Teclado_"+n+".json"))["fotogramas"] for n in "AB"]
salida=dict(zip=hashlib.sha256(archivo.read_bytes()).hexdigest(),video=acta["sha256"],ventanas=[])
pruebas=[0,58,95,140,198,324,348,411]
with sync_playwright() as pw:
    navegador=pw.chromium.launch(executable_path=os.getenv("CHROMIUM","/usr/bin/chromium"),
                args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"])
    salida["navegador"]=navegador.version
    for ancho, alto in [(1376,948),(980,786),(390,844),(320,640)]:
        p=navegador.new_page(viewport=dict(width=ancho,height=alto),device_scale_factor=1,has_touch=ancho<800)
        p.set_default_timeout(22000)
        errores=[]
        def cargar(r):
            if r.request.resource_type=="document":r.fulfill(content_type="text/html;charset=utf-8",body=html)
            else:
                errores.append(r.request.url[:180])
                r.abort()
        p.route('**/*',cargar)
        p.on("pageerror",lambda e:errores.append(str(e)))
        p.goto("http://127.0.0.1:8397/El_giro_de_Elvira.html")
        p.wait_for_function("()=>video.readyState>=2||video.error")
        assert p.evaluate("()=>[video.videoWidth,video.videoHeight,video.error?.message]")==[1248,840,None],errores
        assert p.evaluate("document.documentElement.scrollWidth")<=ancho
        assert p.evaluate("async()=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await(await fetch(video.src)).arrayBuffer()))).map(x=>x.toString(16).padStart(2,'0')).join('')")==acta["sha256"]
        tomas=[]
        def comprobar(i):
            p.wait_for_function("i=>!video.seeking&&video.paused&&video.readyState>=2&&+selector.value===i&&Math.floor(video.currentTime*30)===i",arg=i)
            x=p.evaluate("()=>[va.textContent,vb.textContent,tiempo.textContent,selector.value,document.documentElement.scrollWidth]")
            assert x[4]<=ancho and [float(v.replace(',','.')) for v in x[:2]]==[round(y[i]['v'],2) for y in series]
            assert x[2]==f'{(i+1)/30:.2f} s'.replace('.',',')
            item=dict(cuadro=i+1,cifras=x[:3])
            if ancho==1376:
                url=p.evaluate('''() => {
                    let c=document.createElement("canvas")
                    c.width=1248;c.height=840
                    c.getContext("2d").drawImage(video,0,0)
                    return c.toDataURL()
                }''')
                muestra=np.asarray(Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert("RGB"),np.float32)
                datos=subprocess.check_output(["ffmpeg","-v","error","-threads","1","-ss",str(i/30),
                    "-i",str(archivo.with_name("Sepulveda_Dos_partidas.mp4")),"-filter_threads","1","-frames:v","1","-threads","1",
                    "-f","rawvideo","-pix_fmt","rgb24","pipe:1"])
                referencia=np.frombuffer(datos,np.uint8).reshape(muestra.shape)
                item["errorRGB"]=round(float(np.mean(abs(muestra-referencia))),3)
                assert item["errorRGB"]<4,item
            tomas.append(item)
        for k,i in enumerate(pruebas[:-1]):
            p.locator('#saltos button').nth(k).click()
            comprobar(i)
        p.locator("#selector").press("End")
        comprobar(411)
        p.locator("#prev").click()
        comprobar(410)
        p.keyboard.press("Shift+ArrowLeft")
        comprobar(395)
        p.keyboard.press("ArrowRight")
        comprobar(396)
        p.locator("#ritmo").select_option(".25")
        assert p.evaluate("video.playbackRate")==.25
        p.locator("#saltos button").nth(2).click()
        p.locator("#repro").click()
        p.wait_for_function("()=>video.currentTime>3.54")
        p.keyboard.press("Space")
        p.wait_for_function("()=>video.paused")
        p.evaluate("()=>ir(108)")
        comprobar(108)
        p.evaluate("window.scrollTo(0,0)")
        p.screenshot(path=destino/f'Giro_{ancho}.jpg',quality=92,full_page=ancho<800)
        assert not errores,errores
        salida["ventanas"].append(dict(ancho=ancho,alto=alto,pruebas=tomas))
        print(ancho,alto,len(tomas),max(q.get("errorRGB",0) for q in tomas),flush=True)
        p.close()
    navegador.close()
(destino/"Giros.json").write_text(json.dumps(salida,ensure_ascii=False,indent=2)+"\n")
