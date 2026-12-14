#include "Interfaz.h"
#include "Elvira.h"
#include "Calle.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "GameFramework/PlayerController.h"

namespace
{
    const FLinearColor Fond(.012f,.038f,.04f,.95f);
    const FLinearColor Marfil(.96f,.86f,.67f,1);
    const FLinearColor Oro(.92f,.54f,.17f,1);
    const FLinearColor Gris(.52f,.68f,.63f,1);
    const FLinearColor Claro(.94f,.96f,.96f,1);
    const FLinearColor Alerta(1.f,.37f,.2f,1);
    FString Hora(int Minuto) { return FString::Printf(TEXT("%02d:%02d"),Minuto/60,Minuto%60); }
}

float AInterfaz::Escribir(const FString& Texto,float X,float Y,float Ancho,FLinearColor Tinta,float Escala,bool bDibujar,TArray<FString>* Salida)
{
    if (Texto.IsEmpty()) return 0;
    UFont* Fuente = GEngine->GetMediumFont();
    if (!Fuente) return 0;
    const float K = U*Escala;
    float RefW=0,RefH=0;
    GetTextSize(TEXT("Ágj"),RefW,RefH,Fuente,K);
    const float Alto = FMath::Max(15*K,RefH+3*U);
    float Dy = 0;
    TArray<FString> Palabras;
    if (Texto.Contains(TEXT("{")))
    {
        FString Indicado=Texto;
        if (const auto* Persona=Cast<AElvira>(PlayerOwner->GetPawn())) Persona->ResolverTeclas(Indicado);
        Indicado.ParseIntoArrayWS(Palabras);
    }
    else Texto.ParseIntoArrayWS(Palabras);
    FString Linea;
    const auto Pintar = [&]()
    {
        if (bDibujar) DrawText(Linea,Tinta,X,Y+Dy,Fuente,K,false);
        if (Salida) Salida->Add(Linea);
        Dy += Alto;
    };
    for (const FString& P : Palabras)
    {
        const FString Intento = Linea.IsEmpty() ? P : Linea+TEXT(" ")+P;
        float AnchoTexto=0,AltoTexto=0;
        GetTextSize(Intento,AnchoTexto,AltoTexto,Fuente,K);
        if (!Linea.IsEmpty() && AnchoTexto>Ancho)
        {
            Pintar();
            Linea=P;
        }
        else Linea=Intento;
    }
    if (!Linea.IsEmpty()) Pintar();
    return Dy;
}

void AInterfaz::Marco(float X,float Y,float Ancho,float Alto)
{
    DrawRect(Fond,X,Y,Ancho,Alto);
    DrawRect(Oro,X,Y,Ancho,2*U);
}

void AInterfaz::DrawHUD()
{
    Super::DrawHUD();
    if (!Canvas || !PlayerOwner || !GEngine) return;
    auto* P = Cast<AElvira>(PlayerOwner->GetPawn());
    if (!P || P->SerieBanco>0) return;
    W=float(Canvas->SizeX); H=float(Canvas->SizeY);
    U=FMath::Max(.25f,FMath::Min(W/1280.f,H/720.f));
    FactorTexto=P->TamTexto;
    const auto* C=P->Pueblo();
    if (!P->bListo || !C)
    {
        Marco(0,0,W,100*U);
        Escribir(P->Aviso,32*U,30*U,W-64*U,Alerta,1.3f);
        return;
    }
    if (P->Traslado().Activa())
    {
        const auto& T=P->Traslado();
        const int32 Numero=SepPorte::Indice(T.Accion)+1;
        const FString Frase=FString::Printf(TEXT("%s el saco %d     ·     {Salir} o B  Cancelar"),
            SepPorte::Cargar(T.Accion)?TEXT("Cargando"):TEXT("Entregando"),Numero);
        const float Largo=FMath::Min(W-36*U,644*U*FactorTexto);
        const float Alto=Escribir(Frase,0,0,Largo-42*U,Marfil,1.f,false)+26*U;
        const float X=(W-Largo)*.5f,Y=H-Alto-26*U;
        Marco(X,Y,Largo,Alto);
        Escribir(Frase,X+21*U,Y+12*U,Largo-42*U,Marfil,1.f);
        DrawRect(Oro,X,Y+Alto-3*U,Largo*float(T.Tiempo/T.Duracion),3*U);
        return;
    }
    if (P->bVistas)
    {
        if (!P->bSerieVistas)
        {
            Marco(25*U,H-112*U,W-50*U,86*U);
            Escribir(P->EstadoVista,45*U,H-98*U,W-90*U,Oro,1.10f);
            Escribir(TEXT("{Anterior} {Siguiente}  Estación    {Interactuar}  Comparar en la misma rasante    {Descanso}  Luz    {Salir}  Recorrer la Subida    /    IGN · DGC · © OSM"),
                     45*U,H-66*U,W-90*U,Marfil);
        }
        return;
    }
    const auto& E=P->Caso();
    if (P->bMapa) { Plano(*P,*C); return; }
    if (P->bAyuda) { Ayuda(P->PuedeGuardar()); return; }
    if (P->bDiario)
    {
        if (P->ConsultaHistorica.Visible()) Manuscrito(*P); else Cuaderno(*P);
        return;
    }
    if (E.Escena!=Sep::Espacio::Calle) DrawRect(FLinearColor(.01f,.025f,.03f,.12f),0,0,W,H);
    const FString Estado = C->bBanco ? TEXT("Banco de recursos") : P->bSubida ? TEXT("Subida aislada · perfil provisional") :
        C->bLaboratorio ? TEXT("LABORATORIO · fachadas y vano provisionales") : TEXT("Maqueta · geometría original");
    const float X=25*U, Y=22*U;
    Marco(X,Y,387*U,82*U);
    Escribir(TEXT("SEPÚLVEDA    /    EL PESO DEL AGUA"),X+14*U,Y+9*U,370*U,Oro,.95f);
    Escribir(FString::Printf(TEXT("Día %d   ·   %s   ·   Los dos sacos"),E.Dia,*Hora(E.Minuto)),
             X+14*U,Y+31*U,370*U,Claro,1.12f);
    Escribir(Estado,X+14*U,Y+56*U,370*U,C->bLaboratorio?Alerta:Gris,.95f);
    if (E.Ramal || E.Liberados())
    {
        Marco(W-303*U,Y,278*U,64*U);
        Escribir(E.Ramal?TEXT("Ramal en mano   ·   {Ramal}  Soltar"):TEXT("Mula suelta   ·   {Descanso}  Recuperar"),
                 W-289*U,Y+10*U,260*U,Oro);
        Escribir(FString::Printf(TEXT("Carga %d / 2     ·     Entregados %d / 2"),
            E.Cantidad(Sep::Ubicacion::Mula),E.Cantidad(Sep::Ubicacion::Horno)),W-289*U,Y+34*U,260*U,Marfil);
    }
    if (C->bOrto)
    {
        Marco(X,Y+156*U,455*U,39*U);
        Escribir(TEXT("PNOA · IGN CC BY 4.0   /   Superposición cenital de control"),X+14*U,Y+165*U,435*U,Oro,.9f);
    }
    if (C->bLaboratorio && C->Referencias>0)
    {
        const float Top = Y+(C->bOrto ? 202 : 156)*U;
        Marco(X,Top,455*U,39*U);
        Escribir(C->Referencias==1 ? TEXT("{Referencias}   /   Vegetación · vuelos de 2023 y 2025") :
                 TEXT("{Referencias}   /   Vegetación · vuelos de 2023 y 2025   /   Coches de 2023"),X+14*U,Top+9*U,435*U,Gris,.9f);
    }
    if (P->bTecnico)
    {
        FVector Q=P->Pies();
        const FString Medida = FString::Printf(TEXT("ETRS89 / UTM 30N    E %.2f    N %.2f    h %.2f m     ·     %.2f m/s"),
            437250+Q.Y*.01,4572050+Q.X*.01,900+C->Piso(Q).Z*.01,P->GetVelocity().Size2D()*.01);
        Marco(X,Y+91*U,606*U,55*U);
        Escribir(Medida,X+14*U,Y+98*U,590*U,Marfil,.98f);
        Escribir(C->EnEscalera(Q) ? TEXT("OSM · escaleras. Peldaños y descansillos pendientes de medición.") :
                 (C->bLaboratorio ? TEXT("LiDAR 2025 · cota interpolada   /   {Ojos}  Vista a 1,65 m   /   {Guias}  Guías") :
                  TEXT("MDT05 · cota interpolada     /     {Ojos}  Vista a 1,65 m     /     {Guias}  Guías")),
                 X+14*U,Y+120*U,590*U,Gris,.93f);
    }
    if (P->Dialogo!=Sep::Sitio::Total || P->DialogoFila>=0) { Dialogar(*P,*C); return; }
    if (P->Foco!=Sep::Sitio::Total || P->FocoFila>=0)
    {
        const float Ancho=485*U;
        Marco((W-Ancho)/2,H-152*U,Ancho,47*U);
        const FString Extra = P->VecinosCerca>1 ? TEXT("     ·     {Cambiar}  Cambiar") : TEXT("");
        FVector Origen;
        FRotator Mirada;
        PlayerOwner->GetPlayerViewPoint(Origen,Mirada);
        const FString Asunto=!C->NombreVisible(Origen,P->Foco,P,P->FocoFila) ? FString(TEXT("Interacción cercana")) :
            P->FocoFila>=0 ? C->ClienteEn(P->FocoFila).Nombre+TEXT(" · Fila del pan") : C->Nombre(P->Foco);
        Escribir(TEXT("{Interactuar}   /   ")+Asunto+Extra,(W-Ancho)/2+18*U,H-138*U,Ancho-35*U,Marfil,1.1f);
    }
    if (P->Duracion>0 && !P->Aviso.IsEmpty())
    {
        const float Ancho=FMath::Min(W*.87f,1000*U);
        const float Alto=Escribir(P->Aviso,0,0,Ancho-42*U,Marfil,FactorTexto,false)+24*U;
        Marco((W-Ancho)/2,H-Alto-35*U,Ancho,Alto);
        Escribir(P->Aviso,(W-Ancho)/2+20*U,H-Alto-24*U,Ancho-42*U,Marfil,FactorTexto);
    }
    else
    {
        DrawRect(Fond,0,H-34*U,W,34*U);
        Escribir(TEXT("{Diario}  Diario       {Mapa}  Plano       {Descanso}  Descanso       {Ayuda}  Controles       {Vano}  Vano de laboratorio"),
                 25*U,H-25*U,W*.62f,Marfil,.92f);
        Escribir(TEXT("DGC  ·  IGN CC BY 4.0  ·  © OpenStreetMap ODbL"),
                 W-408*U,H-25*U,394*U,Gris,.85f);
    }
}

void AInterfaz::Dialogar(const AElvira& P,const ACalle& C)
{
    const float Ancho=FMath::Min(980*U,W-74*U), X=(W-Ancho)*.5f, Area=Ancho-55*U;
    const bool bEnFila=P.DialogoFila>=0;
    const bool bPregunta=bEnFila && P.Respuesta.IsEmpty();
    const FString T=!P.Respuesta.IsEmpty() ? P.Respuesta :
        bEnFila ? C.ReplicaEn(P.LineaFila).Saludo : C.Texto(P.Caso(),P.Dialogo);
    const int32 Num=bPregunta ? 1 : P.Opciones.Num();
    const FString Tarea=bEnFila ? FString::Printf(TEXT("Plaza del Trigo · Fila del pan · %s%s"),
        *C.ClienteEn(P.DialogoFila).Rasgo,bPregunta ? TEXT("") : TEXT(" · Anotado en el diario")) : C.Tarea(P.Caso(),P.Dialogo);
    const FString Nombre=bEnFila ? C.ClienteEn(P.DialogoFila).Nombre+TEXT(" · ")+
        C.ClienteEn(P.DialogoFila).Oficio : C.Nombre(P.Dialogo);
    const float K=FactorTexto;
    const auto Medir=[&](const FString& S,float Tam,float Espacio)
    {
        return Escribir(S,0,0,Espacio,Marfil,Tam,false);
    };
    const float AlturaTitulo=Medir(Nombre,1.18f*K,Area)+9*U;
    const float AlturaTarea=Tarea.IsEmpty()?0.f:Medir(Tarea,K,Area)+8*U;
    const float Lineas=Medir(T,K*1.14f,Area);
    const FString Confirmar=P.PuedeGuardar() ? TEXT("Se guardará la decisión.") : TEXT("Prueba sin guardar.");
    const FString Teclas=P.bConfirmacion ? Confirmar+TEXT("    {Interactuar}  Confirmar     {Salir}  Cancelar") :
        (Num?TEXT("{Anterior} {Siguiente}  Elegir     {Interactuar}  Aceptar     {Salir}  Volver     {Texto}  Texto"):TEXT("{Salir}  Volver"));
    const FString Control=bEnFila ?
        FString::Printf(TEXT("%s%s{Salir}  Volver     {Texto}  Texto"),
            bPregunta ? TEXT("{Interactuar}  Preguntar     ") : TEXT(""),
            P.VecinosCerca>1 ? TEXT("{Cambiar}  Cambiar     ") : TEXT("")) :
        Num ? FString::Printf(TEXT("%d / %d      %s"),P.Indice+1,Num,*Teclas) : Teclas;
    const float Fijo=68*U+AlturaTitulo+AlturaTarea+Lineas+Medir(Control,K,Area);
    float Alto=Fijo;
    TArray<float> Filas;
    TArray<FString> Rotulos;
    for (int32 I=0;I<Num;++I)
    {
        const auto R=bPregunta ? C.ReplicaEn(P.LineaFila).Pregunta : P.TituloAccion(P.Opciones[I]);
        const float Fila=FMath::Max(38*U,Medir(R,1.06f*K,Area-27*U)+15*U);
        Filas.Add(Fila);
        Rotulos.Add(R);
        Alto+=Fila;
    }
    // El bloque puede crecer por accesibilidad. Siempre se reserva espacio para la opción elegida.
    int32 Primera=0, Fin=Num;
    while (Alto>H-76*U && Fin-Primera>1)
    {
        if (P.Indice-Primera>Fin-1-P.Indice) Alto-=Filas[Primera++];
        else Alto-=Filas[--Fin];
    }
    const float Inicio=H-Alto-37*U;
    Marco(X,Inicio,Ancho,Alto);
    float Y=Inicio+17*U;
    Escribir(Nombre,X+25*U,Y,Area,Oro,1.18f*K);
    Y+=AlturaTitulo;
    if (!Tarea.IsEmpty())
    {
        Escribir(Tarea,X+25*U,Y,Area,Gris,K);
        Y+=AlturaTarea;
    }
    Escribir(T,X+25*U,Y,Area,Marfil,K*1.14f);
    Y+=Lineas+18*U;
    for (int32 I=Primera; I<Fin; ++I)
    {
        if (P.Indice==I)
        {
            DrawRect(FLinearColor(.07f,.19f,.17f,1),X+17*U,Y,Ancho-34*U,Filas[I]-3*U);
            DrawRect(Oro,X+17*U,Y,4*U,Filas[I]-3*U);
        }
        Escribir(Rotulos[I],X+40*U,Y+6*U,Area-27*U,P.Indice==I?Oro:Claro,1.06f*K);
        Y+=Filas[I];
    }
    Escribir(Control,X+25*U,Y+12*U,Area,P.bConfirmacion?Alerta:Gris,K);
}

void AInterfaz::Cuaderno(AElvira& P)
{
    using Hito=Sep::Hecho;
    const auto& E=P.Caso();
    const auto Entorno=P.ContextoDiario();
    TArray<FString> V,D,F;
    if (E.Hay(Hito::Ocho)) ((E.Leidos&Sep::Bit(Hito::Ocho))?V:D).Add(TEXT("Salieron ocho del horno."));
    if (E.Hay(Hito::Seis)) ((E.Leidos&Sep::Bit(Hito::Seis))?V:D).Add(TEXT("Seis llegaron al molino."));
    if (E.Hay(Hito::Comparacion)) V.Add(TEXT("La diferencia es de dos sacos."));
    if (E.Hay(Hito::MarcaCorral)) V.Add(TEXT("Dos sacos del corral llevan la espiga partida."));
    if (E.Hay(Hito::Rastro)) V.Add(TEXT("En el suelo hay grano y fibras de cáñamo."));
    if (E.Hay(Hito::Huellas)) V.Add(TEXT("Las rodadas siguen hacia el Azogue."));
    if (E.Hay(Hito::Cubierta)) V.Add(TEXT("El grano cayó de una cubierta vieja."));
    if (E.Hay(Hito::AroAusente)) V.Add(TEXT("La inspección previa encontró el molino sin aro."));
    if (E.Hay(Hito::Reparacion)) V.Add(TEXT("La orden de reparación es anterior al viaje."));
    if (E.Hay(Hito::Testigo)) D.Add(TEXT("Sancha vio descargar a Martín."));
    if (E.Hay(Hito::Confesion)) D.Add(TEXT("Martín dejó la prenda por un viaje que debía a Sol."));
    if (E.Hay(Hito::Admitir)) D.Add(TEXT("Domingo decidió parar la molienda."));
    if (E.Hay(Hito::Trato)) D.Add(TEXT("Sol acepta un viaje por la prenda."));
    if (E.Hay(Hito::CulpaRechazada)) D.Add(TEXT("Lope pide pruebas sobre la carga."));
    if (D.IsEmpty()) D.Add(TEXT("Inés reclama dos sacos. Mi hermano Martín respondía del porte."));
    if (E.Abierta() && !E.Pacto)
    {
        if (!E.Hay(Hito::Ocho)) F.Add(TEXT("Ver a Inés en el Trigo."));
        if (!E.Hay(Hito::Seis)) F.Add(TEXT("Examinar la cuenta junto al Museo de los Fueros. El paso directo requiere {Vano} en laboratorio."));
        if (!E.Hay(Hito::MarcaCorral)) F.Add(TEXT("Revisar el depósito ante el Azogue. Martín está en la Plaza de España."));
        if (!E.Hay(Hito::Confesion) && !E.Hay(Hito::Testigo)) F.Add(TEXT("Volver con Martín o ayudar a Sancha al pie de la Subida."));
        if (E.Atribucion()) F.Add(TEXT("Puedo llevar pruebas a Lope."));
        if (E.Hay(Hito::Confesion)) F.Add(TEXT("Puedo pactar con Sol."));
        F.Add(TEXT("También puedo callar en Descanso."));
    }
    if (E.Liberados())
    {
        const int Pendientes=E.Cantidad(Sep::Ubicacion::Corral);
        if (Pendientes==2) F.Add(TEXT("Cargar los sacos en el corral del Azogue."));
        if (Pendientes==1) F.Add(E.Sacos[0]==Sep::Ubicacion::Corral ?
            TEXT("Cargar el saco de la izquierda en el corral del Azogue.") :
            TEXT("Cargar el saco de la derecha en el corral del Azogue."));
        if (E.Cantidad(Sep::Ubicacion::Mula))
            F.Add(!Entorno.EnPuesto ? TEXT("Llevar la mula al puesto del Trigo y entregar la carga.") :
                  Entorno.MulaCerca ? TEXT("Entregar la carga aquí, en el puesto de Inés.") :
                                      TEXT("Acercar la mula al puesto para entregar la carga."));
        if (E.Cantidad(Sep::Ubicacion::Horno)<2) F.Add(E.Ayudante ?
            TEXT("{Descanso} permite recuperar la mula.") : TEXT("{Descanso} permite recuperar la mula o pedir ayuda."));
        D.Add(TEXT("Le debo un porte a Sol."));
    }
    const bool bEscuchado=P.RecuerdosFila(D);
    if (!E.Abierta())
    {
        if (!E.TrabajoMartin())
        {
            D.Add(TEXT("Lope restituyó los sacos. Martín ha perdido el porte."));
            if (!E.ClienteSancha()) D.Add(TEXT("Sancha ha perdido un cliente."));
            if (!E.Hay(Hito::Trabajo)) F.Add(TEXT("Inés ofrece un porte con adelanto."));
            else V.Add(TEXT("He aceptado el porte y cobrado el adelanto de Inés."));
        }
        if (E.Resolucion==Sep::Final::Privada)
        {
            D.Add(TEXT("Martín conserva la recua."));
            if (E.Hay(Hito::Trabajo)) V.Add(TEXT("He confirmado el turno del viaje para Sol."));
            else F.Add(TEXT("Confirmar el turno del viaje con Sol."));
        }
        if (E.Resolucion==Sep::Final::Silencio)
        {
            if (E.DevueltaTarde())
            {
                V.Add(E.RecuperacionParcial() ? TEXT("Callé.") : TEXT("Callé y perdí el adelanto."));
                V.Add(E.DiaDevolucionTardia==0 ? TEXT("Los dos sacos llegaron al horno. Falta la fecha de devolución.") :
                      E.RecuperacionParcial() ? TEXT("La devolución tardía alivió la cola. El adelanto se perdió.") :
                                               TEXT("Los dos sacos llegaron tarde para esta hornada."));
            }
            else V.Add(TEXT("La cola ha crecido. Inés ha retirado el adelanto."));
            if (!E.Liberados()) F.Add(TEXT("Aún puedo hablar con Martín para reparar el daño."));
        }
        if (!E.HornoAbierto() && (!bEscuchado || (!E.TrabajoMartin() && !E.Hay(Hito::Trabajo))))
            F.Add(FString::Printf(TEXT("El puesto de Inés abre a las %s."),*Hora(E.AbreHorno())));
        else if (!bEscuchado) F.Add(Entorno.EnTrigo ? TEXT("Escuchar a los vecinos del Trigo.") :
                                    TEXT("Volver a la Plaza del Trigo y escuchar a los vecinos."));
    }
    using AvisoDiario=SepLectura::Aviso;
    const TCHAR* Compromiso=TEXT("Le faltan dos sacos a Inés. Tengo que averiguar qué ocurrió.");
    switch (SepLectura::Compromiso(E))
    {
        case AvisoDiario::Transportar: Compromiso=TEXT("Debo a Sol un viaje. Los dos sacos han de llegar al Trigo."); break;
        case AvisoDiario::Demora: Compromiso=TEXT("El trigo sigue sin llegar. Inés ha tenido que hacer menos pan."); break;
        case AvisoDiario::SolPendiente: Compromiso=TEXT("Debo a Sol un viaje. Aún he de confirmar el turno con ella."); break;
        case AvisoDiario::SolConfirmada: Compromiso=TEXT("Debo a Sol un viaje. Le he confirmado el turno."); break;
        case AvisoDiario::OfertaInes: Compromiso=TEXT("Lope restituyó los sacos. Inés me ofrece un porte con adelanto."); break;
        case AvisoDiario::Cobrado: Compromiso=TEXT("Lope restituyó los sacos. He cobrado el adelanto del porte de Inés."); break;
        case AvisoDiario::Callar: Compromiso=TEXT("Callé y perdí el adelanto. Todavía puedo hablar con Martín."); break;
        case AvisoDiario::Reparacion: Compromiso=TEXT("Debo a Sol un viaje. Aún puedo devolver el trigo, aunque sea tarde."); break;
        case AvisoDiario::Devuelta: Compromiso=TEXT("Debo a Sol un viaje. Los sacos llegaron tarde al horno."); break;
        case AvisoDiario::Alivio: Compromiso=TEXT("Debo a Sol un viaje. La cola se acortó, pero perdí el adelanto."); break;
        case AvisoDiario::Investigar: break;
    }

    TArray<FString> Recua,Fuentes;
    for (int32 J=0;J<2;++J)
    {
        const auto Donde=E.Sacos[J];
        const TCHAR* EstadoSaco=Donde==Sep::Ubicacion::Mula?TEXT("en la mula"):
            Donde==Sep::Ubicacion::Horno?TEXT("entregado en el horno"):
            E.Hay(Hito::MarcaCorral)?TEXT("en el corral junto al Azogue"):TEXT("sin localizar");
        Recua.Add(FString::Printf(TEXT("Saco %d  ·  %s."),J+1,EstadoSaco));
    }
    if (E.Ramal) Recua.Add(TEXT("Tengo el ramal de la mula."));
    if (E.Ayudante) Recua.Add(TEXT("El mozo me ayuda con la carga."));
    Recua.Add(FString::Printf(TEXT("Puesto de Inés  ·  de %s a %s."),*Hora(E.AbreHorno()),*Hora(E.CierraHorno())));
    if (E.HornoAbierto()) Recua.Add(FString::Printf(TEXT("Quedan %d hogazas. Hay %d personas en la cola."),E.Pan(),E.Cola()));
    Recua.Add(P.bLecturaConMando ? TEXT("Vista abre el plano. Al volver se conserva esta página.") : TEXT("{Mapa} abre el plano. Al volver se conserva esta página."));
    Fuentes.Add(TEXT("Otoño de 1300. Los dos sacos es una ficción basada en el Fuero de Sepúlveda."));
    Fuentes.Add(P.bLecturaConMando ? TEXT("A abre los folios sobre el aro. La copia manuscrita es de principios del siglo XVI.") :
          TEXT("{Interactuar} abre los folios sobre el aro. La copia manuscrita es de principios del siglo XVI."));
    Fuentes.Add(TEXT("La consulta histórica se hace fuera del testimonio de Elvira. No altera el relato ni el reloj."));

    if (V.IsEmpty()) V.Add(TEXT("Sin anotaciones."));
    if (D.IsEmpty()) D.Add(TEXT("Sin anotaciones."));
    if (F.IsEmpty()) F.Add(TEXT("Sin anotaciones."));
    const TArray<FString>* Grupos[]={&V,&D,&F,&Recua,&Fuentes};
    const TCHAR* Etiquetas[]={TEXT("Visto"),TEXT("Oído"),TEXT("Falta"),TEXT("Recua"),TEXT("Fuero")};
    const TCHAR* Titulos[]={TEXT("He visto"),TEXT("Me han dicho"),TEXT("Me falta"),TEXT("La recua"),TEXT("Fuentes históricas")};
    UFont* Fuente=GEngine->GetMediumFont();
    if (!Fuente) return;

    // En una ventana alta la lectura no hereda la reducción horizontal
    // del plano. DrawHUD recalcula la escala base al comenzar cada cuadro.
    U=FMath::Max(U,FMath::Min(W/640.f,H/660.f));
    const float Ancho=FMath::Min(W-64*U,1160*U);
    const float X=(W-Ancho)*.5f;
    const float Izq=X+34*U,Area=Ancho-68*U;
    const float Arriba=27*U,Abajo=H-27*U;
    const float K=1.15f*FactorTexto;
    Marco(X,Arriba,Ancho,Abajo-Arriba);
    const FString Titulo=FString::Printf(TEXT("CUADERNO DE ELVIRA   ·   Día %d   ·   %s"),E.Dia,*Hora(E.Minuto));
    float Y=Arriba+21*U;
    Y+=Escribir(Titulo,Izq,Y,Area,Oro,1.35f*FactorTexto)+8*U;
    Y+=Escribir(Compromiso,Izq,Y,Area,Claro,1.20f*FactorTexto)+16*U;
    const float Pestanas=Y;
    const float Paso=Area/SepLectura::Apartados;
    float RotuloMax=0.;
    for (const auto* Rotulo:Etiquetas)
    {
        float AnchoRotulo=0,AltoRotulo=0;
        GetTextSize(Rotulo,AnchoRotulo,AltoRotulo,Fuente,U*K);
        RotuloMax=FMath::Max(AnchoRotulo,RotuloMax);
    }
    const float KPestana=K*FMath::Min(1.f,(Paso-10*U)/FMath::Max(1.f,RotuloMax));
    const float AltoPestana=Escribir(TEXT("Fuero"),0,0,Paso,Oro,KPestana,false)+16*U;
    Y+=AltoPestana+18*U;
    const float AltoLinea=Escribir(TEXT("Ágj"),0,0,Area,Claro,K,false)+4*U;
    float TamMandos=FactorTexto;
    const FString Teclas1=P.bLecturaConMando ? TEXT("Cruceta horizontal   Apartado   ·   Vertical   Leer   ·   LB RB   Página") :
        TEXT("{Izquierda} {Derecha}  Apartado   ·   {Anterior} {Siguiente} o rueda  Leer   ·   {PaginaAnterior} {PaginaSiguiente}  Página   ·   {InicioLibro} {FinLibro}  Extremos");
    const FString Teclas2=P.bLecturaConMando ? TEXT("A   Fuero   ·   Vista   Plano   ·   X   Letra   ·   B   Volver") :
        TEXT("{Interactuar}  Fuero   ·   {Mapa}  Plano   ·   {Texto}  Letra   ·   {Diario} o {Salir}  Volver");
    float Pie1=0,PieY=0;
    for (int32 I=0;I<9;++I)
    {
        Pie1=Escribir(Teclas1,0,0,Area,Gris,TamMandos,false);
        const float Pie2=Escribir(Teclas2,0,0,Area-174*U,Gris,TamMandos,false);
        PieY=Abajo-Pie1-Pie2-29*U;
        if (PieY-Y>=4*AltoLinea+12*U || I==8) break;
        TamMandos*=.93f;
    }
    const int32 Caben=FMath::Max(1,FMath::FloorToInt((PieY-Y-12*U)/AltoLinea));
    TArray<FString> Filas;
    SepLectura::Marcas Marcas{};
    for (int32 I=0;I<SepLectura::Apartados;++I)
    {
        Marcas[I]=Filas.Num();
        Filas.Add(Titulos[I]);
        for (const auto& Frase:*Grupos[I]) Escribir(Frase,0,0,Area-51*U,Marfil,K,false,&Filas);
        if (I+1<SepLectura::Apartados) Filas.Add(FString());
    }
    auto& Lectura=P.LecturaDiario;
    if (!Lectura.Ajustar(Marcas,Filas.Num(),Caben)) return;
    for (int32 I=0;I<SepLectura::Apartados;++I)
    {
        const bool bElegida=I==Lectura.Actual;
        const float A=Izq+Paso*I;
        const FString Etiqueta=Etiquetas[I];
        float Largo=0,Alto=0;
        GetTextSize(Etiqueta,Largo,Alto,Fuente,U*KPestana);
        if (bElegida) DrawRect(FLinearColor(.93f,.62f,.28f,.16f),A,Pestanas,Paso,AltoPestana);
        DrawRect(bElegida?Oro:Gris,A,Pestanas+AltoPestana-2*U,Paso,bElegida?3*U:1*U);
        DrawText(Etiqueta,bElegida?Oro:Claro,A+(Paso-Largo)*.5f,Pestanas+(AltoPestana-Alto)*.5f,Fuente,U*KPestana,false);
    }
    for (int32 I=Lectura.Inicio;I<Lectura.Ultimo();++I)
    {
        if (Filas[I].IsEmpty()) continue;
        const bool bEncabezado=std::find(Marcas.begin(),Marcas.end(),I)!=Marcas.end();
        const float LineaY=Y+AltoLinea*(I-Lectura.Inicio);
        DrawText(Filas[I],bEncabezado?Oro:Marfil,Izq+(bEncabezado?0.f:22*U),LineaY,Fuente,U*K,false);
    }
    if (Lectura.Maximo()>0)
    {
        const float Riel=Caben*AltoLinea;
        const float Tramo=FMath::Max(17*U,Riel*Caben/Filas.Num());
        DrawRect(FLinearColor(.16f,.23f,.23f,1),Izq+Area-6*U,Y,5*U,Riel);
        DrawRect(Oro,Izq+Area-6*U,Y+(Riel-Tramo)*Lectura.Inicio/Lectura.Maximo(),5*U,Tramo);
    }
    DrawRect(Gris,Izq,PieY-6*U,Area,U);
    Escribir(Teclas1,Izq,PieY,Area,Gris,TamMandos);
    Escribir(Teclas2,Izq,PieY+Pie1+6*U,Area-174*U,Gris,TamMandos);
    const auto Progreso=FString::Printf(TEXT("%d–%d / %d"),Lectura.Inicio+1,Lectura.Ultimo(),Lectura.Total);
    float LargoProg=0,AltoProg=0;
    GetTextSize(Progreso,LargoProg,AltoProg,Fuente,U*TamMandos);
    const float TamProgreso=TamMandos*FMath::Min(1.f,153*U/FMath::Max(1.f,LargoProg));
    Escribir(Progreso,Izq+Area-156*U,PieY+Pie1+6*U,156*U,Oro,TamProgreso);
}

void AInterfaz::Plano(const AElvira& P,const ACalle& C)
{
    const float L=FMath::Min(H-130*U,W-555*U);
    const float X=64*U,Y=(H-L)*.5f;
    Marco(30*U,28*U,W-60*U,H-56*U);
    DrawRect(FLinearColor(.023f,.067f,.065f,1),X,Y,L,L);
    const auto XY=[&](FVector Q)
    {
        return FVector2D(X+L*(.5+(Q.Y-1300.)/20500.),Y+L*(.5-(Q.X-2800.)/20500.));
    };
    const auto Dentro=[&](FVector2D V){return V.X>X && V.X<X+L && V.Y>Y && V.Y<Y+L;};
    const auto Linea=[&](FVector A,FVector B,FLinearColor Color,float Grosor)
    {
        const auto V=XY(A),D=XY(B);
        if (Dentro(V)&&Dentro(D)) DrawLine(float(V.X),float(V.Y),float(D.X),float(D.Y),Color,U*Grosor);
    };
    for (int32 I=1; I<C.Planta().Num(); I+=2) Linea(C.Planta()[I-1],C.Planta()[I],FLinearColor(.24f,.32f,.27f),1);
    for (const auto& E : C.Rutas())
        for (int32 I=1; I<E.Puntos.Num(); ++I)
            Linea(E.Puntos[I-1],E.Puntos[I],E.bEscalera?Alerta:Claro,2);
    if (C.bLaboratorio)
        for (int32 I=1; I<C.Umbrales().Num(); ++I)
            Linea(C.Umbrales()[I-1],C.Umbrales()[I],FLinearColor(.35f,.86f,.45f,1),2.5f);
    const float D=X+L+42*U;
    float Ty=Y+15*U;
    Escribir(TEXT("SEPÚLVEDA   /   Casco central"),D,Ty,W-D-45*U,Oro,1.4f);
    Ty+=52*U;
    for (auto Sitio : {Sep::Sitio::Ines,Sep::Sitio::Martin,Sep::Sitio::Sol,Sep::Sitio::Yusuf,
                       Sep::Sitio::Sancha,Sep::Sitio::Lope,Sep::Sitio::Corral,Sep::Sitio::Domingo,Sep::Sitio::Mula})
    {
        if (P.bSubida || C.bBanco) break;
        const auto Q=XY(C.Vecino(Sitio).Punto);
        const auto Texto=C.Vecino(Sitio).Nombre;
        const auto Color=C.Vecino(Sitio).bPresente?Marfil:Gris;
        if (Dentro(Q)) DrawRect(Oro,float(Q.X)-3*U,float(Q.Y)-3*U,6*U,6*U);
        const FVector Delta=C.Vecino(Sitio).Punto-P.Pies();
        const FString R=FString::Printf(TEXT("%s    ·    %.0f m %s   %.0f m %s"),*Texto,FMath::Abs(Delta.X/100.),
                                         Delta.X>0?TEXT("N"):TEXT("S"),FMath::Abs(Delta.Y/100.),Delta.Y>0?TEXT("E"):TEXT("O"));
        Ty+=Escribir(R,D,Ty,W-D-62*U,Color,1)+12*U;
    }
    const auto Q=XY(P.Pies());
    if (Dentro(Q)) DrawRect(Alerta,float(Q.X)-6*U,float(Q.Y)-6*U,12*U,12*U);
    Ty+=18*U;
    Ty+=Escribir(TEXT("Norte arriba   /   205 m de lado. Elvira en rojo. Blanco, eje OSM. Naranja, escaleras. Verde, maniobra del laboratorio."),
                 D,Ty,W-D-72*U,Gris)+15*U;
    Escribir(TEXT("Desplazamientos en planta. No indican accesos. DGC, MDT05 IGN y © OpenStreetMap ODbL 1.0."),
             D,Ty,W-D-72*U,Gris,.94f);
    Escribir(P.bLecturaConMando ? TEXT("Vista o B   Volver") : P.bMapaDesdeDiario ? TEXT("{Mapa} o {Salir}   Volver al diario") : TEXT("{Mapa} o {Salir}   Volver"),D,H-91*U,W-D-64*U,Oro,1.09f);
}

void AInterfaz::Ayuda(bool bGuarda)
{
    const float X=96*U,Y=48*U, Ancho=W-2*X;
    Marco(X,Y,Ancho,H-2*Y);
    float Linea=Y+35*U;
    Linea+=Escribir(TEXT("SEPÚLVEDA    /    CONTROLES"),X+35*U,Linea,Ancho-70*U,Oro,1.55f)+24*U;
    for (const TCHAR* T : {
        TEXT("{Avance} {LateralNegativo} {AvanceNegativo} {Lateral} y ratón    ·    Mover y mirar. {Correr} para correr. Con mando, ambos sticks y pulsación izquierda."),
        TEXT("{Interactuar} / A    ·    Interactuar y confirmar. {Salir} / B para volver. {Anterior} {Siguiente} o cruceta para elegir."),
        TEXT("{Cambiar} / RB    ·    Cambiar de interlocutor si hay varios al alcance. {Ramal} / X toma o suelta el ramal."),
        TEXT("{Diario} / Y    ·    Diario. {Descanso} / Menú para descansar o recuperar la mula. {Mapa} / Vista abre el plano."),
        TEXT("{Acercar} {Alejar} / cruceta lateral    ·    Distancia de cámara. {Ojos} / pulsación derecha para vista a 1,65 m."),
        TEXT("{Reducir}    ·    Reducir movimiento de cámara. {Texto} cambia el tamaño de los textos."),
        bGuarda ? TEXT("{Orto}    ·    Ortofoto de control. {Guias} activa guías. {Guardar} guarda. {Cargar} recupera. Autoguardado activo.") :
                  TEXT("{Orto}    ·    Ortofoto de control. {Guias} activa guías. Guardado y recuperación inactivos en esta sesión."),
        TEXT("{Vano}    ·    Alterna la Parte_0591 original con el vano de ensayo. Hay que alejarse del paso."),
        TEXT("{Referencias}    ·    En laboratorio alterna vegetación de 2023 y 2025, añade coches de 2023 u oculta ambos."),
        TEXT("El arco y los peldaños requieren medición de campo. {Vano} activa el ensayo LiDAR y los firmes."),
        TEXT("Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC BY 4.0 scne.es · © Junta de Castilla y León · ITACyL · www.jcyl.es"),
        TEXT("{Ayuda} / LB o {Salir} / B    ·    Volver a la calle.")})
    {
        Linea+=Escribir(T,X+35*U,Linea,Ancho-70*U,Marfil,1.05f)+14*U;
    }
}
