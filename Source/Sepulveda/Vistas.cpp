#include "Elvira.h"
#include "Calle.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformTime.h"
#include "HAL/PlatformMisc.h"
#include "Misc/DateTime.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

bool AElvira::IniciarVistas(const TCHAR* Comando)
{
    bSerieVistas=Foto>=0;
    Foto=-1;
    if (bSerieVistas && FParse::Value(Comando,TEXT("SerieVistas="),SerieVistas) && SerieVistas<=0)
        return false;
    if (!Calle->bLaboratorio || !Calle->bAislada || !ACalle::CargarVistas(Estaciones) || Estaciones.IsEmpty()) return false;
    int32 Primera=Estaciones[0].Numero,Ultima=Estaciones.Last().Numero;
    FParse::Value(Comando,TEXT("VistaInicial="),Primera);
    FParse::Value(Comando,TEXT("VistaFinal="),Ultima);
    FParse::Value(Comando,TEXT("MinutoSolar="),LuzVista);
    if (LuzVista<0 || LuzVista>=1440) return false;
    VistaActual=Estaciones.IndexOfByPredicate([&](const SepVista::Toma& V){return V.Numero==Primera;});
    UltimaVista=Estaciones.IndexOfByPredicate([&](const SepVista::Toma& V){return V.Numero==Ultima;});
    if (VistaActual<0 || UltimaVista<VistaActual) return false;
    if (bSerieVistas)
    {
        const FString Sello=SerieVistas>0 ? FString::FromInt(SerieVistas) : FDateTime::UtcNow().ToString(TEXT("%Y%m%d_%H%M%S_%s"));
        CarpetaVistas=FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Ensayos"),TEXT("Vistas"),Sello));
        if (IFileManager::Get().DirectoryExists(*CarpetaVistas) ||
            !IFileManager::Get().MakeDirectory(*CarpetaVistas,true)) return false;
        ListaVistas=TEXT("archivo;minuto_solar;este_m;norte_m;cota_ojo_m;azimut_grados;inclinacion_grados;focal_mm;campo_horizontal_grados;ancho;alto\n");
    }
    CamaraControl=GetWorld()->SpawnActor<ACameraActor>();
    if (!CamaraControl) return false;
    GetCharacterMovement()->DisableMovement();
    CamaraControl->GetCameraComponent()->bConstrainAspectRatio=true;
    CamaraControl->GetCameraComponent()->SetAspectRatio(16.f/9.f);
    bDetalleVista=!bSerieVistas;
    EnfocarVista();
    ProximaVista=FPlatformTime::Seconds()+5.;
    return true;
}

void AElvira::EnfocarVista()
{
    if (!bVistas || !CamaraControl || !Estaciones.IsValidIndex(VistaActual)) return;
    const auto& T=Estaciones[VistaActual];
    Calle->Contraste(bDetalleVista,LuzVista);
    const FVector Ojo=Calle->Piso(FVector(T.Pie.X,T.Pie.Y,0))+FVector(0,0,165.);
    if (Ojo.Z<3500 || Ojo.Z>15000)
    {
        EstadoVista=FString::Printf(TEXT("C%02d    Falta el apoyo de terreno. Revisa la colisión del ensayo."),T.Numero);
        FinVistas(false);
        return;
    }
    const FRotator Giro(T.InclinarGrados(Ojo.Z),T.RumboGrados(),0.);
    CamaraControl->SetActorLocationAndRotation(Ojo,Giro);
    CamaraControl->GetCameraComponent()->SetFieldOfView(float(T.HorizontalGrados()));
    if (auto* PC=Cast<APlayerController>(GetController())) PC->SetViewTarget(CamaraControl);
    EstadoVista=FString::Printf(TEXT("C%02d    /    LABORATORIO    ·    %s    ·    %.3f mm    ·    ojo 1,65 m    ·    %02d:%02d    ·    h %.2f m"),
        T.Numero,bDetalleVista?TEXT("Estudios y copas"):TEXT("Masas originales"),T.Focal,LuzVista/60,LuzVista%60,900.+Ojo.Z*.01);
    FichaVista=FString::Printf(TEXT(";%d;%.4f;%.4f;%.4f;%.6f;%.6f;%.3f;%.5f"),
        LuzVista,437250.+Ojo.Y*.01,4572050.+Ojo.X*.01,900.+Ojo.Z*.01,Giro.Yaw,Giro.Pitch,T.Focal,T.HorizontalGrados());
    ProximaVista=FPlatformTime::Seconds()+1.5;
}

void AElvira::RegistrarVista()
{
    auto* PC=Cast<APlayerController>(GetController());
    if (!CamaraControl || !PC) return;
    if (PC->GetViewTarget()!=CamaraControl.Get())
    {
        PC->SetViewTarget(CamaraControl);
        ProximaVista=FPlatformTime::Seconds()+1.5;
    }
    if (!bSerieVistas) return;
    const double Ahora=FPlatformTime::Seconds();
    if (Ahora<ProximaVista) return;
    const auto& T=Estaciones[VistaActual];
    if (ArchivoVista.IsEmpty())
    {
        ArchivoVista=FString::Printf(TEXT("C%02d_%s.png"),T.Numero,bDetalleVista?TEXT("B_estudio"):TEXT("A_masas"));
        FScreenshotRequest::RequestScreenshot(FPaths::Combine(CarpetaVistas,ArchivoVista),false,false,false);
        ProximaVista=Ahora+.2;
        return;
    }
    if (IFileManager::Get().FileSize(*FPaths::Combine(CarpetaVistas,ArchivoVista))<=0)
    {
        if (Ahora<ProximaVista+15.) return;
        EstadoVista=TEXT("No se pudo escribir la captura. Revisa permisos y espacio disponible en Saved/Ensayos/Vistas.");
        FinVistas(false);
        return;
    }
    int32 Ancho=0,Alto=0;
    PC->GetViewportSize(Ancho,Alto);
    ListaVistas+=ArchivoVista+FichaVista+FString::Printf(TEXT(";%d;%d\n"),Ancho,Alto);
    if (!FFileHelper::SaveStringToFile(ListaVistas,*FPaths::Combine(CarpetaVistas,TEXT("Camaras.csv")),
        FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
    {
        EstadoVista=TEXT("La captura se guardó, pero faltó escribir su ficha en Saved/Ensayos/Vistas.");
        FinVistas(false);
        return;
    }
    ArchivoVista.Empty();
    if (bDetalleVista && VistaActual==UltimaVista)
    {
        EstadoVista=TEXT("Serie terminada    /    Imágenes y datos en Saved/Ensayos/Vistas");
        FinVistas(true);
        return;
    }
    if (bDetalleVista) ++VistaActual;
    bDetalleVista=!bDetalleVista;
    EnfocarVista();
}

void AElvira::FinVistas(bool bCompleta)
{
    bSerieVistas=false;
    // Solo se cierra una sesión solicitada por el lanzador. La serie manual sigue abierta.
    if (SerieVistas<=0) return;
    if (!bCompleta)
    {
        UE_LOG(LogTemp,Error,TEXT("Serie de vistas %d interrumpida. %s"),SerieVistas,*EstadoVista);
    }
    FPlatformMisc::RequestExit(false);
}

void AElvira::DejarVistas()
{
    bVistas=false;
    FinVistas(false);
    Calle->Contraste(true,540);
    GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    Colocar(Calle->Piso(FVector(188.67,2121,0)),FRotator(-12.9,-65.,0));
    ActualizarCamara();
    if (CamaraControl) CamaraControl->Destroy();
    CamaraControl=nullptr;
    Avisar(TEXT("Prueba aislada de la Subida. Sesión de inspección sin audio ni guardado."),8);
}
