/** Controles fotográficos para inspeccionar el corte sobre la partida.
 * No ocultar los objetos del mundo para obtener una composición más cómoda.
 * La cámara de 'juego' conserva todos los valores de la cámara jugable.
 */
() => {
    const {stage}=game,{nodes,cam}=stage
    const a=nodes.elvira
    const v=(x=0,y=0,z=0)=>cam.position.clone().set(x,y,z)
    const rad=Math.PI/180
    const angulo=u=>Math.atan2(Math.sin(u),Math.cos(u))
    const {t,s,p}=game.w.data
    const firma=JSON.stringify(game.w.data)
    const cabeza=a.getObjectByName('Cabeza y tocado')
    const suelo=stage.pisadas.vigente(game.w,'elvira',p,game.w.data.a,game.w.speed,0)
    const respaldo=cam.clone()
    // En tercera persona la cámara real puede ocultar a Elvira al pegarse al muro.
    if(!a.visible)throw Error('Elvira no está visible desde esta cámara')
    const control=()=>({
        plano:game.w.data.plano,esteNorte:p,altura:a.position.y,rumbo:game.w.data.a,
        ramal:s.ramal,t,velocidad:game.w.speed,paso:a.userData.ciclo,
        interaccion:game.menu,opciones:game.w.nearby(),
        jugadores:Object.fromEntries(['elvira','ines','sol','martin','lope','mula'].map(k=>[k,
            nodes[k].visible?nodes[k].position.toArray():null]))
    })
    window.encuadre=({vista='frente',forma='viaje',pregunta=0,escucha=0,companera='sol',
                      distancia,grados,fov,altura,sentido=1})=>{
        cam.copy(respaldo)
        const b=nodes[companera]
        let mirada=0
        if(escucha||pregunta){
            const q=a.worldToLocal(b.getWorldPosition(v()))
            mirada=angulo(Math.atan2(-q.x,-q.z))*.72
        }
        let cota,hecho
        try{
            estudio.presentar({forma,pregunta,escucha,velocidad:game.w.speed,t,ramal:s.ramal,mirada})
            if(vista!=='juego'){
                const [g,h,lente,m]=({
                    frente:[-18,1.30,39,1.65],espalda:[155,1.04,43,2.52],
                    cuerpo:[-19,.868,40,2.86],perfil:[69,1.16,42,1.94],
                    retrato:[-8,1.463,20,1.65],marcha:[24,.832,39,3.01],
                    escucha:[-60,1.329,33,1.65],pareja:[0,1.14,36,2.31]
                })[vista]
                const r=(grados??g)*rad,d=distancia??m
                const centro=v(0,altura??h,0)
                let local=v(Math.sin(r)*d,0,-Math.cos(r)*d)
                if(vista==='pareja'){
                    if(!b.visible)throw Error('Falta el interlocutor')
                    const q=a.worldToLocal(b.getWorldPosition(v()))
                    const normal=v(q.z,0,-q.x).normalize()
                    const mitad=q.clone().multiplyScalar(.50)
                    const dir=q.clone().setY(0).normalize()
                    centro.add(mitad)
                    local=mitad.clone().addScaledVector(normal,sentido*d*Math.cos(r)).addScaledVector(dir,d*Math.sin(r))
                }
                if(!suelo)throw Error('Falta la cota interpolada del suelo')
                cota=suelo(local.x,local.z)
                local.y=1.65+cota
                cam.position.copy(a.localToWorld(local))
                cam.lookAt(a.localToWorld(centro))
                cam.fov=fov??lente
                cam.updateProjectionMatrix()
                cam.updateMatrixWorld(true)
            }
            stage.scene.updateMatrixWorld(true)
            stage.renderizar(stage.scene,cam,false)
            const objetivo=cabeza.getWorldPosition(v())
            const matriz=cam.matrixWorld.toArray(),lente=cam.fov
            const aCabeza=objetivo.distanceTo(cam.position)
            const contador=stage.renderer.info.render
            const img=stage.renderer.domElement.toDataURL('image/jpeg',.946).split(',')[1]
            hecho={...control(),vista,forma,escucha,pregunta,mirada,matriz,lente,aCabeza,
                cotaSuelo:cota!==undefined?a.position.y+cota:undefined,
                triangulos:contador.triangles,llamadas:contador.calls,img}
        }finally{
            cam.copy(respaldo)
            estudio.restaurar()
        }
        if(JSON.stringify(game.w.data)!==firma)throw Error('La inspección ha modificado la partida')
        return hecho
    }
    return control()
}
