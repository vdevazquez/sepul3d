#include "Interfaz.h"
#include "Elvira.h"
#include "Engine/Texture2D.h"
#include "HAL/FileManager.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

void AInterfaz::Manuscrito(const AElvira& P)
{
    const auto& Libro=P.ConsultaHistorica;
    const auto& Nota=Libro.Actual();
    const auto& Hoja=Libro.Imagen();
    if (HojaCargada!=Nota.Hoja)
    {
        HojaCargada=Nota.Hoja;
        Facsimil=nullptr;
        // Tres nombres cerrados al compilar. El JPEG no procede de las partidas ni del navegador.
        const FString Ruta=FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Historia"),UTF8_TO_TCHAR(Hoja.Archivo));
        TArray<uint8> JPEG;
        if (IFileManager::Get().FileSize(*Ruta)==Hoja.Bytes && FFileHelper::LoadFileToArray(JPEG,*Ruta)
            && Hoja.Integro(JPEG.GetData(),JPEG.Num()))
        {
            UTexture2D* Imagen=FImageUtils::ImportBufferAsTexture2D(JPEG);
            if (Imagen && Imagen->GetSizeX()==Hoja.Ancho && Imagen->GetSizeY()==Hoja.Alto)
                Facsimil=Imagen;
        }
    }

    const FLinearColor Papel(.95f,.91f,.79f), Texto(.69f,.82f,.79f), Tinta(.92f,.61f,.22f);
    const float Margen=38*U, Ancho=W-2*Margen;
    DrawRect(FLinearColor(.009f,.021f,.024f,1.f),0,0,W,H);
    const FString Tema=FString::Printf(TEXT("FUERO    %d / %d        %s"),Libro.Pagina(),SepFuero::Total,UTF8_TO_TCHAR(Nota.Tema));
    float Y=Margen+Escribir(Tema,Margen,Margen,Ancho,Tinta,1.52f*FactorTexto)+10*U;
    const TCHAR* Planos[]={TEXT("Folio"),TEXT("Pasaje"),TEXT("Renglón")};
    const FString Detalle=FString::Printf(TEXT("Folio %s    ·    Edición de 1953, art. %d    ·    Margen %s    ·    %s"),
        UTF8_TO_TCHAR(Hoja.Nombre),Nota.Numero,UTF8_TO_TCHAR(Nota.Margen),Planos[Libro.Nivel()]);
    Y+=Escribir(Detalle,Margen,Y,Ancho,Texto,FactorTexto)+18*U;
    const FString Teclas=P.bLecturaConMando ? TEXT("Cruceta vertical   Pasaje   ·   A   Ampliación   ·   RB   Nota   ·   X   Letra   ·   B   Diario") :
        TEXT("{Anterior} {Siguiente}   Pasaje    ·    {Interactuar}   Ampliación    ·    {Cambiar}   Cambiar nota    ·    {Texto}   Texto    ·    {Salir}   Diario");
    const FString Fuente=TEXT("Universidad de Valladolid · Biblioteca Histórica de Santa Cruz · U/Bc Ms 158 · Letra de principios del siglo XVI · Imagen de dominio público");
    const float Pie=H-24*U-Escribir(Teclas,0,0,Ancho,Papel,FactorTexto,false);
    const float Base=Pie-12*U-Escribir(Fuente,0,0,Ancho,Texto,.98f,false);
    Escribir(Teclas,Margen,Pie,Ancho,Papel,FactorTexto);
    Escribir(Fuente,Margen,Base,Ancho,Texto,.98f);
    const bool bRenglon=Libro.Nivel()==2;
    const float Izquierda=bRenglon?Ancho:Ancho*.555f;
    const float Separador=26*U, X=Margen+Izquierda+Separador, Derecha=Ancho-Izquierda-Separador;
    const FString Oracion=UTF8_TO_TCHAR(Nota.Oracion);
    const float Cita=Base-Escribir(Oracion,0,0,Izquierda,Papel,1.23f*FactorTexto,false)-26*U;
    Escribir(Oracion,Margen,Cita,Izquierda,Papel,1.23f*FactorTexto);
    const float Alto=FMath::Max(1.f,Cita-Y-15*U);
    DrawRect(FLinearColor(.003f,.009f,.009f),Margen,Y,Izquierda,Alto);
    if (Facsimil)
    {
        const auto M=Libro.Ajustar(Izquierda,Alto);
        DrawTexture(Facsimil.Get(),Margen+M.X,Y+M.Y,M.Ancho,M.Alto,M.U0,M.V0,M.DU,M.DV,
                    FLinearColor::White,BLEND_Opaque);
        if (!bRenglon)
        {
            // Marco sin relleno. No se altera ni se cubre el texto de la copia.
            const float X0=Margen+M.RX,X1=X0+M.RW,Y0=Y+M.RY,Y1=Y0+M.RH;
            const FLinearColor Guia(.41f,.045f,.012f,1.f);
            DrawLine(X0,Y0,X1,Y0,Guia,1.6f*U);
            DrawLine(X1,Y0,X1,Y1,Guia,1.6f*U);
            DrawLine(X1,Y1,X0,Y1,Guia,1.6f*U);
            DrawLine(X0,Y1,X0,Y0,Guia,1.6f*U);
        }
    }
    else Escribir(TEXT("No se pudo verificar el folio local. Revisa Content/Historia."),Margen+20*U,Y+20*U,Izquierda-40*U,Tinta,FactorTexto);

    if (bRenglon) return;
    const auto Notas=[&](float K,bool bMostrar)
    {
        float Linea=Y;
        const auto Parrafo=[&](const FString& T,FLinearColor Color,float Escala)
        {
            Linea+=Escribir(T,X,Linea,Derecha,Color,K*Escala,bMostrar)+13*U;
        };
        if (Libro.Referencias())
        {
            Parrafo(TEXT("CÓMO LEERLO"),Tinta,1.03f);
            Parrafo(UTF8_TO_TCHAR(Nota.Pista),Papel,1.05f);
            Parrafo(TEXT("ESTUDIO DE 1953"),Tinta,1.03f);
            Parrafo(UTF8_TO_TCHAR(Nota.Estudio),Texto,1.00f);
        }
        else
        {
            Parrafo(TEXT("LECTURA"),Tinta,1.03f);
            Parrafo(UTF8_TO_TCHAR(Nota.Lectura),Papel,1.05f);
            Parrafo(TEXT("LÍMITE DE LA FUENTE"),Tinta,1.03f);
            Parrafo(UTF8_TO_TCHAR(Nota.Limite),Texto,1.00f);
        }
        return Linea;
    };
    float Tamano=FactorTexto;
    while (Tamano>.85f && Notas(Tamano,false)>Base-8*U) Tamano-=.04f;
    Notas(Tamano,true);
}
