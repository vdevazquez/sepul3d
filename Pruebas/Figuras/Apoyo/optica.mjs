// Los límites de las tomas corresponden a índices de la simulación a 60 Hz.
export const diseno=[
 ['retroceso','01 · Invertir el sentido','retroceso_andar',92,132,215,'Mando manual · Pulsar hacia atrás con la vista fija.'],
 ['cresta','02 · Último repecho','giros_altos_andar',194,276,310,'Marcha asistida · Elvira frena antes de dar la vuelta.'],
 ['giro','03 · Media vuelta','retroceso_andar',185,236,301,'Mando manual · El cuerpo rota sobre una pendiente lateral.'],
 ['descenso','04 · Descenso','bajar_andar',62,157,240,'Marcha asistida · Elvira recoge el talón de la pierna retrasada.'],
 ['freno','05 · Parada breve','giros_bajos_andar',208,315,395,'Marcha asistida · Pausa de 0,09 s al pie de la Subida.'],
 ['carrera','06 · Carrera libre','eje_abajo_correr',843,920,990,'Ensayo sintético a 4,20 m/s · Sin colisiones ni el límite del juego.']
];
// En carrera se mira de frente desde el lado opuesto. La ladera situada al norte
// del eje ocultaba las suelas durante la aproximación al metro 28,43.
export function optica({id,rumbo},movil=false,entero=false){
    const radio=id==='freno'||id==='carrera'?1.39:id==='giro'?1.35:1.17;
    return {
        orbita:Math.PI*.5-rumbo-.248+(id==='carrera'?Math.PI+1.9:0),
        inclinacion:id==='carrera'?.12:id==='giro'?.179:.295,
        base:entero?3.06:radio*(movil?1.12:1),
        foco:entero?.765:movil?.116:id==='giro'?.133:.162
    };
}
