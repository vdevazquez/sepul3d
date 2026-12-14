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
    FString Unir(const TArray<FString>& Frases)
    {
        return Frases.IsEmpty() ? TEXT("Todavía nada.") : FString::Join(Frases,TEXT("  "));
    }
}

float AInterfaz::Escribir(const FString& Texto,float X,float Y,float Ancho,FLinearColor Tinta,float Escala,bool bDibujar)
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
    Texto.ParseIntoArrayWS(Palabras);
    FString Linea;
    const auto Pintar = [&]()
    {
        if (bDibujar) DrawText(Linea,Tinta,X,Y+Dy,Fuente,K,false);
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
    if (!P) return;
    W=float(Canvas->SizeX); H=float(Canvas->SizeY);
    U=FMath::Max(.45f,FMath::Min(W/1280.f,H/720.f));
    FactorTexto=P->TamTexto;
    const auto* C=P->Pueblo();
    if (!P->bListo || !C)
    {
        Marco(0,0,W,100*U);
        Escribir(P->Aviso,32*U,30*U,W-64*U,Alerta,1.3f);
        return;
    }
    const auto& E=P->Caso();
    if (P->bMapa) { Plano(*P,*C); return; }
    if (P->bAyuda) { Ayuda(); return; }
    if (P->bDiario) { Cuaderno(*P); return; }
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
        Escribir(E.Ramal?TEXT("Ramal en mano   ·   F  Soltar"):TEXT("Mula suelta   ·   R  Recuperar"),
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
        Escribir(C->Referencias==1 ? TEXT("P   /   Copas del vuelo de julio de 2023 · ensayo visual") :
                 TEXT("P   /   Copas y vehículos de julio de 2023 · ensayo visual"),X+14*U,Top+9*U,435*U,Gris,.9f);
    }
    if (P->bTecnico)
    {
        FVector Q=P->Pies();
        const FString Medida = FString::Printf(TEXT("ETRS89 / UTM 30N    E %.2f    N %.2f    h %.2f m     ·     %.2f m/s"),
            437250+Q.Y*.01,4572050+Q.X*.01,900+C->Piso(Q).Z*.01,P->GetVelocity().Size2D()*.01);
        Marco(X,Y+91*U,606*U,55*U);
        Escribir(Medida,X+14*U,Y+98*U,590*U,Marfil,.98f);
        Escribir(C->EnEscalera(Q) ? TEXT("OSM · escaleras. Peldaños y descansillos pendientes de medición.") :
                 (C->bLaboratorio ? TEXT("LiDAR 2025 · cota interpolada   /   C  Vista a 1,65 m   /   F3  Guías") :
                  TEXT("MDT05 · cota interpolada     /     C  Vista a 1,65 m     /     F3  Guías")),
                 X+14*U,Y+120*U,590*U,Gris,.93f);
    }
    if (P->Dialogo!=Sep::Sitio::Total) { Dialogar(*P,*C); return; }
    if (P->Foco!=Sep::Sitio::Total)
    {
        const float Ancho=485*U;
        Marco((W-Ancho)/2,H-152*U,Ancho,47*U);
        const FString Extra = P->VecinosCerca>1 ? TEXT("     ·     Tab  Cambiar") : TEXT("");
        Escribir(TEXT("E   /   ")+C->Nombre(P->Foco)+Extra,(W-Ancho)/2+18*U,H-138*U,Ancho-35*U,Marfil,1.1f);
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
        Escribir(TEXT("J  Diario       M  Plano       R  Descanso       H  Controles       F6  Vano de laboratorio"),
                 25*U,H-25*U,W*.62f,Marfil,.92f);
        Escribir(TEXT("DGC  ·  IGN CC BY 4.0  ·  © OpenStreetMap ODbL"),
                 W-408*U,H-25*U,394*U,Gris,.85f);
    }
}

void AInterfaz::Dialogar(const AElvira& P,const ACalle& C)
{
    const float Ancho=FMath::Min(900*U,W-74*U), X=(W-Ancho)*.5f, Area=Ancho-55*U;
    const FString T=P.Respuesta.IsEmpty()?C.Texto(P.Caso(),P.Dialogo):P.Respuesta;
    const float Lineas=Escribir(T,0,0,Area,Marfil,FactorTexto*1.14f,false);
    const int32 Num=P.Opciones.Num();
    const float Fila=38*U;
    const FString Tarea=C.Tarea(P.Caso(),P.Dialogo);
    const float Encabezado=Tarea.IsEmpty() ? 0.f : 25*U;
    const float Alto=155*U+Lineas+Fila*Num+Encabezado;
    const float Inicio=H-Alto-40*U;
    Marco(X,Inicio,Ancho,Alto);
    float Y=Inicio+17*U;
    Escribir(C.Nombre(P.Dialogo),X+25*U,Y,Area,Oro,1.18f);
    Y+=35*U;
    if (!Tarea.IsEmpty())
    {
        Escribir(Tarea,X+25*U,Y,Area,Gris);
        Y+=Encabezado;
    }
    Escribir(T,X+25*U,Y,Area,Marfil,FactorTexto*1.14f);
    Y+=Lineas+20*U;
    for (int32 I=0; I<Num; ++I)
    {
        if (P.Indice==I) DrawRect(FLinearColor(.07f,.19f,.17f,1),X+17*U,Y,Ancho-34*U,Fila-3*U);
        Escribir((P.Indice==I?TEXT("›  "):TEXT("   "))+P.TituloAccion(P.Opciones[I]),
                 X+28*U,Y+7*U,Area,P.Indice==I?Oro:Claro,1.06f);
        Y+=Fila;
    }
    const FString Control=P.bConfirmacion?TEXT("Esta decisión quedará guardada.    E  Confirmar     Q  Cancelar"):
        (Num?TEXT("↑ ↓  Elegir     E  Aceptar     Q  Volver     T  Tamaño del texto"):TEXT("Q  Volver"));
    Escribir(Control,X+25*U,Inicio+Alto-42*U,Area,P.bConfirmacion?Alerta:Gris);
}

void AInterfaz::Cuaderno(const AElvira& P)
{
    using Hito=Sep::Hecho;
    const auto& E=P.Caso();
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
        if (!E.Hay(Hito::Seis)) F.Add(TEXT("Examinar la cuenta junto al Museo de los Fueros. El paso directo requiere F6 en laboratorio."));
        if (!E.Hay(Hito::MarcaCorral)) F.Add(TEXT("Revisar el depósito ante el Azogue. Martín está en la Plaza de España."));
        if (!E.Hay(Hito::Confesion) && !E.Hay(Hito::Testigo)) F.Add(TEXT("Volver con Martín o ayudar a Sancha al pie de la Subida."));
        if (E.Atribucion()) F.Add(TEXT("Puedo llevar pruebas a Lope."));
        if (E.Hay(Hito::Confesion)) F.Add(TEXT("Puedo pactar con Sol."));
        F.Add(TEXT("También puedo callar en Descanso."));
    }
    if (E.Liberados())
    {
        if (E.Cantidad(Sep::Ubicacion::Corral)) F.Add(TEXT("Cargar en el corral junto al Azogue."));
        if (E.Cantidad(Sep::Ubicacion::Mula)) F.Add(TEXT("Entregar la carga en el Trigo."));
        if (E.Cantidad(Sep::Ubicacion::Horno)<2) F.Add(TEXT("R permite recuperar la mula y pedir ayuda."));
        D.Add(TEXT("Le debo un porte a Sol."));
    }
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
            V.Add(TEXT("La cola ha crecido. Inés ha retirado el adelanto."));
            if (!E.Liberados()) F.Add(TEXT("Aún puedo hablar con Martín para reparar el daño."));
        }
        F.Add(TEXT("Recorrer la plaza y escuchar a los vecinos."));
    }
    const float X=64*U, Ancho=W-2*X;
    Marco(X,70*U,Ancho,H-140*U);
    Escribir(TEXT("ELVIRA   /   Los dos sacos"),X+34*U,100*U,Ancho-68*U,Oro,1.75f);
    float Y=163*U;
    const auto Bloque=[&](const TCHAR* Titulo, const TArray<FString>& Lineas)
    {
        Y+=Escribir(Titulo,X+34*U,Y,Ancho-68*U,Gris,1.05f)+9*U;
        Y+=Escribir(Unir(Lineas),X+34*U,Y,Ancho-68*U,Marfil,1.03f*FactorTexto)+26*U;
    };
    Bloque(TEXT("HE VISTO"),V);
    Bloque(TEXT("ME HAN DICHO"),D);
    Bloque(TEXT("ME FALTA"),F);
    Escribir(TEXT("J o Q   Volver a la calle     ·     T   Tamaño del texto"),
             X+34*U,H-118*U,Ancho-68*U,Gris);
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
    Ty+=Escribir(TEXT("Norte arriba   /   205 m de lado. Elvira en rojo. En blanco, el eje de prueba al museo. En naranja, escaleras cartografiadas."),
                 D,Ty,W-D-72*U,Gris)+15*U;
    Escribir(TEXT("Desplazamientos en planta. No indican accesos. DGC, MDT05 IGN y © OpenStreetMap ODbL 1.0."),
             D,Ty,W-D-72*U,Gris,.94f);
    Escribir(TEXT("M o Q   Volver"),D,H-91*U,W-D-64*U,Oro,1.09f);
}

void AInterfaz::Ayuda()
{
    const float X=96*U,Y=48*U, Ancho=W-2*X;
    Marco(X,Y,Ancho,H-2*Y);
    float Linea=Y+35*U;
    Linea+=Escribir(TEXT("SEPÚLVEDA    /    CONTROLES"),X+35*U,Linea,Ancho-70*U,Oro,1.55f)+24*U;
    for (const TCHAR* T : {
        TEXT("W A S D y ratón    ·    Mover y mirar. Mayús para correr. Con mando, ambos sticks y pulsación izquierda."),
        TEXT("E / A    ·    Interactuar y confirmar. Q / B para volver. Flechas arriba y abajo o cruceta para elegir."),
        TEXT("Tab / RB    ·    Cambiar de interlocutor si hay varios al alcance. F / X toma o suelta el ramal."),
        TEXT("J / Y    ·    Diario. R / Menú para descansar o recuperar la mula. M / Vista abre el plano."),
        TEXT("Rueda / cruceta lateral    ·    Distancia de cámara. C / pulsación derecha para vista a 1,65 m."),
        TEXT("V    ·    Reducir movimiento de cámara. T cambia el tamaño de los textos."),
        TEXT("F2    ·    Ortofoto de control. F3 activa guías. F5 guarda. F9 recupera. Autoguardado activo."),
        TEXT("F6    ·    Alterna la Parte_0591 original con el vano de ensayo. Hay que alejarse del paso."),
        TEXT("P    ·    En laboratorio alterna copas, copas y vehículos, u oculta ambos. Referencias de julio de 2023."),
        TEXT("El arco y los peldaños requieren medición de campo. F6 activa el ensayo LiDAR y los firmes."),
        TEXT("Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC BY 4.0 scne.es · © Junta de Castilla y León · ITACyL · www.jcyl.es"),
        TEXT("H / LB o Q / B    ·    Volver a la calle.")})
    {
        Linea+=Escribir(T,X+35*U,Linea,Ancho-70*U,Marfil,1.05f)+14*U;
    }
}
