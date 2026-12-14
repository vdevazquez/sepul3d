#include "Elvira.h"
#include "MovimientoElvira.h"
#include "Calle.h"
#include "Interfaz.h"
#include "Nucleo/Guardar.h"
#include "Nucleo/Perfil.h"
#include "Nucleo/Fueros.h"
#include "Nucleo/Fernan.h"
#include "Nucleo/Muretes.h"
static_assert(SepFueros::Plano==SepMuretes::Revision);
#include "Nucleo/Subida.h"
#include "CollisionShape.h"
#include "CollisionQueryParams.h"
#include "Nucleo/Continuidad.h"
#include "Nucleo/Claves.h"
#include "Nucleo/Medicion.h"
#include "Nucleo/Camara.h"
#include "Nucleo/Ramal.h"
#include "Nucleo/Auxilio.h"
#include "Nucleo/Encuentro.h"
#include "HAL/PlatformTime.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformMemory.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/DateTime.h"
#include "UnrealClient.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraTypes.h"
#include "Camera/CameraActor.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundWaveProcedural.h"
#include "Components/CapsuleComponent.h"
#include "DrawDebugHelpers.h"
#include "Engine/LocalPlayer.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"

ASepulvedaMode::ASepulvedaMode()
{
    DefaultPawnClass = AElvira::StaticClass();
    HUDClass = AInterfaz::StaticClass();
}

void ASepulvedaMode::RestartPlayer(AController* NewPlayer)
{
    if (!IsValid(NewPlayer) || NewPlayer->GetPawn()) return;
    // En Entry no hay PlayerStart de proyecto. Se coloca al personaje sobre la malla en BeginPlay.
    const bool bSubida=FParse::Param(FCommandLine::Get(),TEXT("Subida")) || GetWorld()->GetMapName().Contains(TEXT("Subida"));
    RestartPlayerAtTransform(NewPlayer, FTransform(FRotator(0,bSubida ? -65. : 59.59,0), FVector(-4300,1900,9000)));
}

AElvira::AElvira(const FObjectInitializer& Inicializador)
    : Super(Inicializador.SetDefaultSubobjectClass<UMovimientoElvira>(ACharacter::CharacterMovementComponentName))
{
    PrimaryActorTick.bCanEverTick = true;
    Reproductor = CreateDefaultSubobject<UAudioComponent>(TEXT("Mezcla"));
    Reproductor->SetupAttachment(GetRootComponent());
    Reproductor->bAutoActivate = false;
    Reproductor->bAllowSpatialization = false;
    GetCapsuleComponent()->InitCapsuleSize(28,85);
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Visibility,ECR_Ignore);
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
    bUseControllerRotationYaw = false;
    auto* M = GetCharacterMovement();
    M->bOrientRotationToMovement = true;
    M->RotationRate = FRotator(0,540,0);
    M->MaxWalkSpeed = 165;
    M->MaxAcceleration = 520;
    M->BrakingDecelerationWalking = 590;
    M->GroundFriction = 5;
    M->MaxStepHeight = 28;
    M->SetWalkableFloorAngle(40);
    M->bCanWalkOffLedges = false;
    Brazo = CreateDefaultSubobject<USpringArmComponent>(TEXT("BrazoCamara"));
    Brazo->SetupAttachment(GetRootComponent());
    Brazo->bUsePawnControlRotation = true;
    Brazo->TargetArmLength = 365;
    Brazo->TargetOffset = FVector(0,0,66);
    Brazo->bDoCollisionTest = true;
    Brazo->ProbeChannel = ECC_Camera;
    Brazo->ProbeSize = 14;
    Brazo->bEnableCameraLag = true;
    Brazo->CameraLagSpeed = 13;
    Brazo->CameraLagMaxDistance = 35;
    Camara = CreateDefaultSubobject<UCameraComponent>(TEXT("Camara"));
    Camara->SetupAttachment(Brazo,USpringArmComponent::SocketName);
    Camara->bConstrainAspectRatio=false;
    // FOV horizontal para 16:9 equivalente a 56 grados verticales.
    Camara->SetFieldOfView(float(SepVista::Horizontal(56.,16./9.)));
}

void AElvira::ResolverTeclas(FString& Texto) const
{
    // El identificador de acción evita ambigüedad cuando se intercambian dos teclas.
    for (const auto& Par:RotulosTeclas)
        Texto.ReplaceInline(*Par.Key,*Par.Value,ESearchCase::CaseSensitive);
}

void AElvira::SetupPlayerInputComponent(UInputComponent* Componente)
{
    Super::SetupPlayerInputComponent(Componente);
    auto* Entrada = Cast<UEnhancedInputComponent>(Componente);
    auto* PC = Cast<APlayerController>(GetController());
    if (!Entrada || !PC || !PC->GetLocalPlayer()) return;
    auto* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer());
    if (!Sub) return;
    if (Mandos) Sub->RemoveMappingContext(Mandos);
    Entradas.Reset();
    Mandos = NewObject<UInputMappingContext>(this);
    const auto Nueva = [&](EInputActionValueType Tipo)
    {
        UInputAction* A = NewObject<UInputAction>(this);
        A->ValueType = Tipo;
        Entradas.Add(A);
        return A;
    };
    RotulosTeclas.Reset();
    const auto Clave = [this](const TCHAR* Nombre, FKey Defecto)
    {
        FKey Efectiva=Defecto;
        FString Personal;
        if (GConfig && GConfig->GetString(TEXT("Sepulveda.Teclas"), Nombre, Personal,GGameIni))
        {
            const FKey Otra{FName(*Personal)};
            if (Otra.IsValid()) Efectiva=Otra;
            else UE_LOG(LogTemp,Warning,TEXT("Tecla de %s desconocida. Se conserva el valor predeterminado."),Nombre);
        }
        FString NombreVisible=Efectiva.GetDisplayName(false).ToString();
        if (NombreVisible.IsEmpty()) NombreVisible=Efectiva.ToString();
        if (Efectiva==EKeys::LeftShift) NombreVisible=TEXT("Mayús");
        else if (Efectiva==EKeys::MouseScrollUp) NombreVisible=TEXT("Rueda ↑");
        else if (Efectiva==EKeys::MouseScrollDown) NombreVisible=TEXT("Rueda ↓");
        else if (Efectiva==EKeys::SpaceBar) NombreVisible=TEXT("Espacio");
        else if (Efectiva==EKeys::Up) NombreVisible=TEXT("↑");
        else if (Efectiva==EKeys::Down) NombreVisible=TEXT("↓");
        else if (Efectiva==EKeys::Tab) NombreVisible=TEXT("Tab");
        else if (Efectiva==EKeys::Left) NombreVisible=TEXT("←");
        else if (Efectiva==EKeys::Right) NombreVisible=TEXT("→");
        else if (Efectiva==EKeys::PageUp) NombreVisible=TEXT("Re Pág");
        else if (Efectiva==EKeys::PageDown) NombreVisible=TEXT("Av Pág");
        else if (Efectiva==EKeys::Home) NombreVisible=TEXT("Inicio");
        else if (Efectiva==EKeys::End) NombreVisible=TEXT("Fin");
        RotulosTeclas.Add(FString::Printf(TEXT("{%s}"),Nombre),NombreVisible);
        return Efectiva;
    };
    auto Eje = [&](const TCHAR* Nombre, FKey Positiva, FKey Negativa, FKey Mando,
                   void (AElvira::*Funcion)(const FInputActionValue&))
    {
        UInputAction* A = Nueva(EInputActionValueType::Axis1D);
        Mandos->MapKey(A,Clave(Nombre,Positiva));
        if (Negativa.IsValid())
        {
            auto& Map = Mandos->MapKey(A,Clave(*(FString(Nombre)+TEXT("Negativo")),Negativa));
            Map.Modifiers.Add(NewObject<UInputModifierNegate>(Mandos));
        }
        if (Mando.IsValid()) Mandos->MapKey(A,Mando);
        Entrada->BindAction(A,ETriggerEvent::Triggered,this,Funcion);
    };
    Eje(TEXT("Avance"),EKeys::W,EKeys::S,EKeys::Gamepad_LeftY,&AElvira::Andar);
    Eje(TEXT("Lateral"),EKeys::D,EKeys::A,EKeys::Gamepad_LeftX,&AElvira::Lateral);
    Eje(TEXT("RatonX"),EKeys::MouseX,FKey(),FKey(),&AElvira::MirarX);
    Eje(TEXT("RatonY"),EKeys::MouseY,FKey(),FKey(),&AElvira::MirarY);
    Eje(TEXT("GirarX"),EKeys::Gamepad_RightX,FKey(),FKey(),&AElvira::GirarX);
    Eje(TEXT("GirarY"),EKeys::Gamepad_RightY,FKey(),FKey(),&AElvira::GirarY);
    auto Boton = [&](const TCHAR* Nombre, EPulsoSep Funcion, FKey Tecla, FKey Mando=FKey())
    {
        UInputAction* A = Nueva(EInputActionValueType::Boolean);
        const FKey Asignada=Clave(Nombre,Tecla);
        Mandos->MapKey(A,Asignada);
        Entrada->BindAction(A,ETriggerEvent::Started,this,&AElvira::Pulsar,Funcion,Asignada.IsGamepadKey());
        if (Mando.IsValid() && Mando!=Asignada)
        {
            UInputAction* Alternativa=Nueva(EInputActionValueType::Boolean);
            Mandos->MapKey(Alternativa,Mando);
            Entrada->BindAction(Alternativa,ETriggerEvent::Started,this,&AElvira::Pulsar,Funcion,true);
        }
    };
    using B = EPulsoSep;
    Boton(TEXT("Interactuar"),B::Accion,EKeys::E,EKeys::Gamepad_FaceButton_Bottom);
    Boton(TEXT("Salir"),B::Salir,EKeys::Q,EKeys::Gamepad_FaceButton_Right);
    Boton(TEXT("Cambiar"),B::Ciclar,EKeys::Tab,EKeys::Gamepad_RightShoulder);
    Boton(TEXT("Anterior"),B::Subir,EKeys::Up,EKeys::Gamepad_DPad_Up);
    Boton(TEXT("Siguiente"),B::Bajar,EKeys::Down,EKeys::Gamepad_DPad_Down);
    Boton(TEXT("Diario"),B::Diario,EKeys::J,EKeys::Gamepad_FaceButton_Top);
    Boton(TEXT("Descanso"),B::Descanso,EKeys::R,EKeys::Gamepad_Special_Right);
    Boton(TEXT("Ramal"),B::Ramal,EKeys::F,EKeys::Gamepad_FaceButton_Left);
    Boton(TEXT("Mapa"),B::Mapa,EKeys::M,EKeys::Gamepad_Special_Left);
    Boton(TEXT("Ayuda"),B::Ayuda,EKeys::H,EKeys::Gamepad_LeftShoulder);
    Boton(TEXT("Guardar"),B::Guardar,EKeys::F5);
    Boton(TEXT("Cargar"),B::Cargar,EKeys::F9);
    Boton(TEXT("Guias"),B::Tecnico,EKeys::F3);
    Boton(TEXT("Orto"),B::Orto,EKeys::F2);
    Boton(TEXT("Vano"),B::Laboratorio,EKeys::F6);
    Boton(TEXT("Referencias"),B::Referencias,EKeys::P);
    Boton(TEXT("Reducir"),B::Reducir,EKeys::V);
    Boton(TEXT("Acercar"),B::Acercar,EKeys::MouseScrollUp);
    Boton(TEXT("Alejar"),B::Alejar,EKeys::MouseScrollDown);
    Boton(TEXT("Izquierda"),B::Izquierda,EKeys::Left,EKeys::Gamepad_DPad_Left);
    Boton(TEXT("Derecha"),B::Derecha,EKeys::Right,EKeys::Gamepad_DPad_Right);
    Boton(TEXT("PaginaAnterior"),B::PaginaAnterior,EKeys::PageUp);
    Boton(TEXT("PaginaSiguiente"),B::PaginaSiguiente,EKeys::PageDown);
    Boton(TEXT("InicioLibro"),B::InicioLibro,EKeys::Home);
    Boton(TEXT("FinLibro"),B::FinLibro,EKeys::End);
    Boton(TEXT("Texto"),B::Texto,EKeys::T);
    Boton(TEXT("Ojos"),B::Vista,EKeys::C,EKeys::Gamepad_RightThumbstick);
    UInputAction* Carrera = Nueva(EInputActionValueType::Boolean);
    Mandos->MapKey(Carrera,Clave(TEXT("Correr"),EKeys::LeftShift));
    Mandos->MapKey(Carrera,EKeys::Gamepad_LeftThumbstick);
    Entrada->BindAction(Carrera,ETriggerEvent::Started,this,&AElvira::Correr);
    Entrada->BindAction(Carrera,ETriggerEvent::Completed,this,&AElvira::Caminar);
    Entrada->BindAction(Carrera,ETriggerEvent::Canceled,this,&AElvira::Caminar);
    Sub->AddMappingContext(Mandos,10);
    PC->SetInputMode(FInputModeGameOnly());
}

void AElvira::BeginPlay()
{
    Super::BeginPlay();
    const TCHAR* Args = FCommandLine::Get();
    const FString Mapa = GetWorld()->GetMapName();
    FParse::Value(Args,TEXT("Medir="),MedirDurante);
    MedirDurante = FMath::Clamp(MedirDurante,0.f,600.f);
    if (MedirDurante>0)
    {
        Intervalos.Reserve(int32(MedirDurante*180));
        Posiciones.Reserve(int32(MedirDurante*180));
        OjosMedidos.Reserve(int32(MedirDurante*180));
        Brazos.Reserve(int32(MedirDurante*180));
        MulasMedidas.Reserve(int32(MedirDurante*180));
    }
    else if (FParse::Param(Args,TEXT("Capturas"))) Foto=0;
    bool bLab = FParse::Param(Args,TEXT("Laboratorio")) || Mapa.Contains(TEXT("PasoLab"));
    int32 Recurso=-1,HoraBanco=9;
    FParse::Value(Args,TEXT("Recurso="),Recurso);
    FParse::Value(Args,TEXT("HoraSolar="),HoraBanco);
    if (Recurso<0 || Recurso>31) Recurso=-1;
    const bool bRecursos = Recurso>=0 || FParse::Param(Args,TEXT("Recursos")) || Mapa.Contains(TEXT("Recursos"));
    bBancoVacio = FParse::Param(Args,TEXT("Vacio")) || Mapa.Contains(TEXT("Vacio"));
    // Cierre automático reservado al proceso independiente del banco. Nunca en PIE.
    if (!GIsEditor && GetWorld()->WorldType==EWorldType::Game && FParse::Param(Args,TEXT("game")) &&
        (bBancoVacio || Recurso>=0) && (MedirDurante>0 || Foto>=0))
    {
        int32 Serie=0;
        if (FParse::Value(Args,TEXT("SerieBanco="),Serie) && Serie>0)
        {
            SerieBanco=Serie;
            const FString Ruta=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Ensayos"),TEXT("Banco"),FString::FromInt(Serie));
            IFileManager::Get().MakeDirectory(*Ruta,true);
            PrefijoBanco=FPaths::Combine(Ruta,FString::Printf(TEXT("%02d_%02dh"),bBancoVacio ? -1 : Recurso,FMath::Clamp(HoraBanco,0,23)));
        }
    }
    bSubida = !bRecursos && !bBancoVacio && (FParse::Param(Args,TEXT("Subida")) || Mapa.Contains(TEXT("Subida")));
    int32 Perfil = 1;
    FParse::Value(Args,TEXT("Perfil="),Perfil);
    Ranura = FString::Printf(TEXT("Trigo_%02d"),FMath::Clamp(Perfil,1,99));
    bEnsayoRuta = !bRecursos && !bBancoVacio && FParse::Param(Args,TEXT("EnsayoRuta"));
    int32 NumeroPunto=0;
    Sep::PuntoControl Ejemplo;
    const bool bRetorno=FParse::Param(Args,TEXT("EnsayoRetorno"));
    const bool bIda=FParse::Param(Args,TEXT("EnsayoIda"));
    const bool bVuelta=FParse::Param(Args,TEXT("EnsayoVuelta"));
    const bool bPorteBase=FParse::Param(Args,TEXT("EnsayoPorte"));
    const int32 SentidoCruce=bIda?1:bVuelta?-1:0;
    const bool bPorte=bRetorno || bPorteBase || SentidoCruce!=0;
    if (int(bIda)+int(bVuelta)+int(bRetorno)+int(bPorteBase)>1)
    {
        GetCharacterMovement()->DisableMovement();
        Avisar(TEXT("Selecciona un solo itinerario de prueba con la mula."),600);
        return;
    }
    const bool bPunto=FParse::Value(Args,TEXT("Punto="),NumeroPunto);
    const bool bEjemplo=bPorte || bPunto;
    bVistas=FParse::Param(Args,TEXT("Vistas")) && !bRecursos && !bBancoVacio &&
        !bEjemplo && !bEnsayoRuta && MedirDurante<=0.;
    if (bVistas) { bLab=true; bSubida=true; }
    if (bPorte && !bPunto) NumeroPunto=5;
    if (bEjemplo)
    {
        if (bEnsayoRuta || bSubida || bRecursos || bBancoVacio || (bPorte && NumeroPunto!=5) ||
            !ACalle::LeerEjemplo(NumeroPunto,Ejemplo))
        {
            GetCharacterMovement()->DisableMovement();
            Avisar(TEXT("Usa -Punto=1 a 9 en el mapa principal sin otros ensayos. Verifica los datos de Puntos.spl."),600);
            return;
        }
        bLab=Ejemplo.Laboratorio;
    }
    bGuardar = !bEjemplo && !bEnsayoRuta && !bSubida && !bRecursos && !bBancoVacio && !FParse::Param(Args,TEXT("SinGuardar"));
    // Solo se cierra una pasada de itinerario iniciada fuera del editor con
    // identificador explícito, sin partida y con ventana de medición finita.
    if (!GIsEditor && GetWorld()->WorldType==EWorldType::Game && FParse::Param(Args,TEXT("game")) &&
        !bGuardar && bLab && (bPorte || bEnsayoRuta) && MedirDurante>0)
    {
        int32 Serie=0;
        if (FParse::Value(Args,TEXT("SerieMarcha="),Serie) && Serie>0)
        {
            const FString Ruta=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Ensayos"),TEXT("Marcha"),FString::FromInt(Serie));
            const TCHAR* Nombre=bSubida ? TEXT("subida") : bIda ? TEXT("ida") : bVuelta ? TEXT("vuelta") :
                bRetorno ? TEXT("retorno") : bPorte ? TEXT("porte") : TEXT("trigo");
            IFileManager::Get().MakeDirectory(*Ruta,true);
            PrefijoMarcha=FPaths::Combine(Ruta,Nombre);
        }
    }
    Calle = GetWorld()->SpawnActor<ACalle>();
    if (Calle)
    {
        Calle->Recurso=bBancoVacio ? -1 : Recurso;
        Calle->HoraBanco=FMath::Clamp(HoraBanco,0,23);
        Calle->bPatron=FParse::Param(Args,TEXT("Patron"));
        const bool bAcabadoLigero=FParse::Param(Args,TEXT("MaterialesLigeros"));
        Calle->bSinTejidos=bAcabadoLigero || FParse::Param(Args,TEXT("SinTejidos"));
        Calle->bSinCaliza=bAcabadoLigero || FParse::Param(Args,TEXT("SinCaliza"));
        Calle->bSinAdoquin=bAcabadoLigero || FParse::Param(Args,TEXT("SinAdoquin"));
        Calle->bSinAtlas=bAcabadoLigero || FParse::Param(Args,TEXT("SinAtlas"));
        Calle->bAsfalto=FParse::Param(Args,TEXT("Asfalto"));
        Calle->AroCuenta=AroCuentaValidado;
        Calle->AroMolino=AroMolinoValidado;
    }
    if (!Calle || !Calle->Construir(bLab,bRecursos,bBancoVacio,bSubida))
    {
        GetCharacterMovement()->DisableMovement();
        Avisar(Calle ? Calle->Error : TEXT("No se pudo crear el escenario."),600);
        return;
    }
    bListo = true;
    if (Calle->bBanco) Estado.Minuto=Calle->HoraBanco*60;
    if (!bVistas)
        OnCharacterMovementUpdated.AddUniqueDynamic(this,&AElvira::TrasMovimiento);
    if (Calle->Recurso>=0) bBancoVacio=true;
    if (!Calle->bBanco && !bVistas && !FParse::Param(Args,TEXT("NoSound")))
    {
        Sonido.ConMusica=!FParse::Param(Args,TEXT("SinMusica"));
        if (!FParse::Param(Args,TEXT("SinFauna")) &&
            (!ACalle::CargarVoces(DatosVoces) || !Sonido.Voces.Cargar(DatosVoces.GetData(),DatosVoces.Num())))
            UE_LOG(LogTemp,Warning,TEXT("Sin voces animales. Revisar Datos/Fauna.spl."));
        Pista = NewObject<USoundWaveProcedural>(this);
        Pista->NumChannels=1;
        Pista->SetSampleRate(SepAudio::Frecuencia);
        Pista->Duration=INDEFINITELY_LOOPING_DURATION;
        Reproductor->SetSound(Pista);
        Mezclar();
        Reproductor->Play();
    }
    const FControlSep& Valores = Calle->Control;
    Distancia = Valores.Camara;
    GetCapsuleComponent()->SetCapsuleRadius(Valores.Radio);
    GetCharacterMovement()->MaxAcceleration = Valores.Aceleracion;
    GetCharacterMovement()->BrakingDecelerationWalking = Valores.Frenada;
    GetCharacterMovement()->MaxWalkSpeed = Valores.Andar;
    GetCharacterMovement()->RotationRate = FRotator(0,FMath::RadiansToDegrees(Valores.Giro),0);
    Camara->SetFieldOfView(float(SepVista::Horizontal(Valores.FOV,16./9.)));
    const FVector P = bSubida ? Calle->Piso(FVector(188.67,2121,0)) : Calle->Inicio;
    const bool bHayPartida=bGuardar && !FParse::Param(Args,TEXT("PartidaNueva")) &&
        UGameplayStatics::DoesSaveGameExist(Ranura,0);
    if (bEjemplo)
    {
        Estado=Ejemplo.Caso;
        RestoReloj=Ejemplo.Fraccion;
        Distancia=float(Ejemplo.Distancia);
        if (bPorte) bGuiando=Calle->PrepararPorte(Guia,Ejemplo,bRetorno,SentidoCruce);
        Calle->SituarEjemplo(Ejemplo);
        const FVector Apoyo=Calle->Piso(FVector(Ejemplo.Pie.X,Ejemplo.Pie.Y,0));
        Colocar(Apoyo,FRotator(-FMath::RadiansToDegrees(Ejemplo.Inclinacion),
                               FMath::RadiansToDegrees(Ejemplo.Mirada),0));
        SetActorRotation(FRotator(0,FMath::RadiansToDegrees(Ejemplo.Rumbo),0));
    }
    else if (!Calle->bBanco && !bSubida && !bEnsayoRuta && !bHayPartida)
    {
        FVector Inicial;
        if (!Calle->IniciarEntrada(Inicial))
        {
            bListo=false;
            GetCharacterMovement()->DisableMovement();
            Avisar(TEXT("Revisar el apoyo de la llegada desde Los Fueros."),600);
            return;
        }
        Colocar(Inicial,FRotator(-FMath::RadiansToDegrees(SepGeo::InclinacionInicial),
                                 FMath::RadiansToDegrees(SepGeo::MiradaInicial),0.));
    }
    else
    {
        const double Alza=SepVista::AlzarEnTrigo(0.,bEnsayoRuta && !bSubida && !Calle->bBanco);
        Colocar(P,FRotator(-12.9-FMath::RadiansToDegrees(Alza),Calle->bBanco ? 0. : (bSubida ? -65. : 59.59),0));
    }
    if (bSubida) bTecnico = !bEnsayoRuta;
    if (bEnsayoRuta) bGuiando=Calle->PrepararGuia(Guia,bSubida);
    if (bHayPartida)
    {
        if (!CargarPartida())
        {
            bGuardar = false;
            Avisar(TEXT("Guardado incompatible o dañado. Se conserva el original. Abre otro perfil para guardar."),12);
        }
    }
    else if (SentidoCruce && bGuiando) Avisar(TEXT("Paso de ensayo con S2. {Salir} para interrumpir. Sin guardado."),6);
    else if (bRetorno && bGuiando) Avisar(TEXT("Prueba desde el Museo. Mula cargada, inicio técnico. {Avance} {LateralNegativo} {AvanceNegativo} {Lateral} o {Salir} interrumpen. Sin guardado."),8);
    else if (bPorte) Avisar(bGuiando ? TEXT("Porte al Trigo. Guía sin guardar. Interrumpe con {Avance} {LateralNegativo} {AvanceNegativo} {Lateral} o {Salir}.") :
                                      TEXT("No se pudo preparar el porte del segundo saco."),7);
    else if (bEjemplo) Avisar(FString::Printf(TEXT("Punto de prueba %d · {Interactuar} para interactuar. Guardado desactivado."),NumeroPunto),7);
    else if (bEnsayoRuta) Avisar(bGuiando ? TEXT("Recorrido guiado · {Avance} {LateralNegativo} {AvanceNegativo} {Lateral} o {Salir} para interrumpir. Partida sin guardar.") :
                                         TEXT("No se pudo preparar el recorrido. Revisa los ejes."),5);
    else if (bSubida) Avisar(TEXT("Prueba aislada · Subida El Salvador. Los peldaños están sin verificar."),9);
    else if (Calle->Recurso>=0) Avisar(FString::Printf(TEXT("Banco · pieza %02d · %02d h solares"),Calle->Recurso,Calle->HoraBanco),7);
    else if (Calle->bBanco) Avisar(bBancoVacio ? TEXT("Control vacío") : TEXT("Banco de recursos · escala y cámara"),7);
    else Avisar(TEXT("Sepúlveda de hoy. Una historia de 1300     ·     {Interactuar}  Interactuar     {Diario}  Diario     {Ayuda}  Ayuda"),9);

    if (bVistas)
    {
        if (IniciarVistas(Args)) return;
        FinVistas(false);
        bVistas=false;
        Avisar(TEXT("No se pudieron leer las tomas. Revisa Datos/Camaras.spl y las estaciones de inicio y fin."),12);
    }
    ActualizarCamara();
    Calle->Actualizar(Estado,0,Pies(),GetActorRotation(),0,bTecnico);
    NotificarJornada();
}

void AElvira::Colocar(FVector Donde, FRotator Orientacion)
{
    ImpulsoGuardado={};
    if (auto* Pie=Cast<UMovimientoElvira>(GetCharacterMovement())) Pie->ReiniciarPaso();
    GetCharacterMovement()->StopMovementImmediately();
    SetActorLocationAndRotation(Donde+FVector(0,0,88),FRotator(0,Orientacion.Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
    if (GetController()) GetController()->SetControlRotation(Orientacion);
    UltimoPiso = Donde;
    LongitudUtil=-1.;
}

FJornadaSep AElvira::ConsultarJornada() const
{
    const TCHAR* Finales[]={TEXT("abierta"),TEXT("publica"),TEXT("privada"),TEXT("silencio")};
    const TCHAR* Encargos[]={TEXT("ninguno"),TEXT("ofertaInes"),TEXT("aceptadoInes"),TEXT("promesaSol"),TEXT("confirmadoSol")};
    const TCHAR* Adelantos[]={TEXT("ofrecido"),TEXT("disponible"),TEXT("cobrado"),TEXT("portePerdido"),TEXT("cancelado")};
    const TCHAR* Lugares[]={TEXT("corral"),TEXT("mula"),TEXT("horno")};
    const auto Actual=Sep::Consultar(Estado);
    FJornadaSep J;
    J.Dia=Estado.Dia;
    J.Minuto=Estado.Minuto;
    J.Resolucion=FName(Finales[int(Actual.Resolucion)]);
    J.Porte=FName(Encargos[int(Actual.Encargo)]);
    J.Adelanto=FName(Adelantos[int(Actual.Adelanto)]);
    J.ViajesDeElvira=Actual.DeudaElvira;
    J.ViajesDeMartin=Actual.DeudaMartin;
    J.bMartinConservaTrabajo=Actual.TrabajoMartin;
    J.bSanchaConservaCliente=Actual.ClienteSancha;
    J.bMolinoActivo=Actual.MolinoActivo;
    J.bReparacionTardia=Actual.ReparacionTardia;
    J.DiaDesenlace=Actual.DiaDesenlace;
    J.DiaDevolucionTardia=Actual.DiaDevolucionTardia;
    J.bRecuperacionParcial=Estado.RecuperacionParcial();
    J.S1=FName(Lugares[int(Estado.Sacos[0])]);
    J.S2=FName(Lugares[int(Estado.Sacos[1])]);
    J.Pan=Estado.Pan();
    J.Cola=Estado.Cola();
    J.VocesEscuchadas=MemoriaFila.Largo;
    J.bOidoEnEstaHornada=MemoriaFila.Oido(Estado);
    J.Abre=Estado.AbreHorno();
    J.Cierra=Estado.CierraHorno();
    return J;
}

TArray<FName> AElvira::AccionesDelDialogo() const
{
    TArray<FName> R;
    if (DialogoFila>=0 && Respuesta.IsEmpty() && RevisionOferta==Estado.Revision) R.Add(FName(TEXT("escuchar")));
    if (Dialogo!=Sep::Sitio::Total && RevisionOferta==Estado.Revision)
        for (const auto A : Opciones) R.Add(FName(UTF8_TO_TCHAR(Sep::Acciones[int(A)])));
    return R;
}

void AElvira::NotificarJornada()
{
    if (!Calle || bSubida || Calle->bBanco) return;
    if (JornadaComunicada==Estado.Dia && HoraComunicada==Estado.Minuto && RevisionComunicada==Estado.Revision) return;
    const bool bInicial=JornadaComunicada<0;
    const bool bCambio=bInicial || JornadaComunicada!=Estado.Dia;
    JornadaComunicada=Estado.Dia;
    HoraComunicada=Estado.Minuto;
    RevisionComunicada=Estado.Revision;
    int32 Ahora=0;
    for (int32 I=0; I<Sep::Personas; ++I)
    {
        const auto Id=Sep::Sitio(I);
        const auto& V=Calle->Vecino(Id);
        if (V.bPresente) Ahora |= 1<<I;
        const FString T=Calle->Tarea(Estado,Id);
        if (bInicial || bool(PresenciaComunicada&(1<<I))!=V.bPresente || T!=TareasComunicadas[I])
        {
            TareasComunicadas[I]=T;
            AlCambiarTurno(FName(UTF8_TO_TCHAR(Sep::Sitios[I])),V.bPresente,T);
        }
    }
    PresenciaComunicada=Ahora;
    if (bCambio) AlComenzarJornada(ConsultarJornada());
}

bool AElvira::PuedeAtribuir() const { return Estado.Atribucion(); }
int32 AElvira::SacosEntregados() const { return Estado.Cantidad(Sep::Ubicacion::Horno); }
FVector AElvira::Pies() const { return GetActorLocation()-FVector(0,0,GetCapsuleComponent()->GetScaledCapsuleHalfHeight()); }
SepLectura::Entorno AElvira::ContextoDiario() const
{
    if (!bListo || !Calle || Estado.Escena!=Sep::Espacio::Calle) return {};
    const FVector Pie=Pies(), Puesto=Calle->Vecino(Sep::Sitio::Ines).Punto;
    const double AlPuesto=FVector::Dist2D(Pie,Puesto);
    const bool bOferta=Calle->Accesible(Pie,Sep::Sitio::Ines);
    const bool bVista=!bOferta && AlPuesto<=1050. && Calle->RamalLibre(Pie,Puesto,8.f);
    return SepLectura::Situar(AlPuesto,bVista,bOferta,
        bOferta && Calle->Contexto(Estado,Sep::Sitio::Ines).MulaCerca);
}
bool AElvira::Menu() const { return bVistas || bDiario || bMapa || bAyuda || DialogoFila>=0 || Dialogo!=Sep::Sitio::Total; }

void AElvira::TrasMovimiento(float DeltaSegundos,FVector Anterior,FVector VelocidadPrevia)
{
    (void)VelocidadPrevia;
    auto* Pie=Cast<UMovimientoElvira>(GetCharacterMovement());
    const FVector Ahora=GetActorLocation();
    // No se tratan como pasos las reubicaciones explícitas de una partida.
    if (!bListo || !Calle || DeltaSegundos<=0. || Estado.Escena!=Sep::Espacio::Calle ||
        FVector::Dist2D(Anterior,Ahora)>Calle->Control.Correr*DeltaSegundos+35.)
    {
        if (Pie) Pie->ReiniciarPaso();
        return;
    }
    if (!bSubida && !Calle->bBanco)
    {
        const auto Perfil=Calle->PerfilMula(Anterior);
        if (Perfil.Presente)
        {
            const double Fraccion=SepGeo::FraccionPaso(Perfil,{Anterior.X,Anterior.Y,Anterior.Z},
                {Ahora.X,Ahora.Y,Ahora.Z},Calle->Control.Radio);
            if (Fraccion<1.)
            {
                const FVector Apoyo=FMath::Lerp(Anterior,Ahora,Fraccion);
                SetActorLocation(Apoyo,true);
                GetCharacterMovement()->StopMovementImmediately();
                if (Pie) Pie->ReiniciarPaso();
                return;
            }
        }
    }
    if (Pie) Pie->ConfirmarPaso();
}

void AElvira::ProponerPaso(FVector Direccion,float Escala)
{
    // Evalúa el frenado del ramal con la inercia recuperada antes de aplicarla.
    const auto Inercia=ImpulsoGuardado.Tomar(!bGuiando);
    const bool bReanudar=Inercia.X!=0. || Inercia.Y!=0.;
    if (Estado.Ramal)
    {
        const double Vel=bReanudar ? FMath::Sqrt(Inercia.X*Inercia.X+Inercia.Y*Inercia.Y) : GetVelocity().Size2D();
        const double Freno=Vel*Vel/(2.*Calle->Control.Frenada);
        const double Avance=FMath::Clamp(Freno+Vel*GetWorld()->GetDeltaSeconds(),5.,44.);
        const FVector P=Pies(), M=Calle->PuntoMula();
        const FVector Intencion=(GetPendingMovementInputVector()+Direccion*Escala).GetSafeNormal2D();
        const FVector Prueba=Calle->Piso(P+Intencion*Avance);
        if (!SepGeo::PermitirPaso({P.X,P.Y,P.Z},{Prueba.X,Prueba.Y,Prueba.Z},{M.X,M.Y,M.Z},
                                  Calle->EnEscalera(Prueba),Calle->RamalLibre(M,Prueba)))
        {
            ConsumeMovementInputVector();
            const double Hora=GetWorld()->GetTimeSeconds();
            if (Hora>=SiguienteAvisoRamal)
            {
                SiguienteAvisoRamal=Hora+3.;
                Avisar(TEXT("La mula se detiene. Acércate a ella o suelta el ramal con {Ramal}."),3);
            }
            return;
        }
    }
    if (bReanudar) GetCharacterMovement()->Velocity=FVector(Inercia.X,Inercia.Y,0.);
    AddMovementInput(Direccion,Escala);
}

void AElvira::Andar(const FInputActionValue& Valor)
{
    const float V = Valor.Get<float>();
    if (bListo && !Menu() && FMath::Abs(V)>.12f)
    {
        if (bGuiando) TerminarGuia(SepGeo::ResultadoRuta::Interrumpido);
        ProponerPaso(FRotator(0,GetControlRotation().Yaw,0).Vector(),V);
    }
}

void AElvira::Lateral(const FInputActionValue& Valor)
{
    const float V = Valor.Get<float>();
    if (bListo && !Menu() && FMath::Abs(V)>.12f)
    {
        if (bGuiando) TerminarGuia(SepGeo::ResultadoRuta::Interrumpido);
        ProponerPaso(FRotator(0,GetControlRotation().Yaw+90,0).Vector(),V);
    }
}
void AElvira::MirarX(const FInputActionValue& V) { if (!Menu()) AddControllerYawInput(V.Get<float>()*.14f); }
void AElvira::MirarY(const FInputActionValue& V) { if (!Menu()) AddControllerPitchInput(V.Get<float>()*.14f); }
void AElvira::GirarX(const FInputActionValue& V)
{
    if (!Menu() && FMath::Abs(V.Get<float>())>.15f) AddControllerYawInput(V.Get<float>()*145*GetWorld()->GetDeltaSeconds());
}
void AElvira::GirarY(const FInputActionValue& V)
{
    if (!Menu() && FMath::Abs(V.Get<float>())>.15f) AddControllerPitchInput(V.Get<float>()*105*GetWorld()->GetDeltaSeconds());
}
void AElvira::Correr()
{
    if (bGuiando) TerminarGuia(SepGeo::ResultadoRuta::Interrumpido);
    bCorrer = true;
}
void AElvira::Caminar() { bCorrer = false; }

void AElvira::CalcCamera(float DeltaTime,FMinimalViewInfo& OutResult)
{
    Super::CalcCamera(DeltaTime,OutResult);
    if (Maniobra.Activa() && Calle)
    {
        const auto& T=Calle->VistaTraslado();
        OutResult.Location=FVector(T.Ojo.X,T.Ojo.Y,T.Ojo.Z);
        OutResult.Rotation=(FVector(T.Blanco.X,T.Blanco.Y,T.Blanco.Z)-OutResult.Location).Rotation();
        int32 Ax=0,Ay=0;
        if (auto* PC=Cast<APlayerController>(GetController())) PC->GetViewportSize(Ax,Ay);
        const double Aspecto=Ax>0 && Ay>0?double(Ax)/Ay:16./9.;
        OutResult.FOV=float(SepVista::Horizontal(Calle->Control.FOV,Aspecto));
        return;
    }
    if (bListo && Calle && !bVistas && Estado.Escena==Sep::Espacio::Calle)
        Calle->ProtegerLente(OutResult.Location,Estado);
}

void AElvira::ActualizarCamara()
{
    if (bPrimera) {LongitudUtil=-1.;RetomaLateral=0.;}
    Brazo->TargetArmLength = bPrimera ? 0.f : Distancia;
    if (bPrimera)
    {
        Brazo->SocketOffset=FVector::ZeroVector;
        Camara->SetRelativeRotation(FRotator::ZeroRotator);
    }
    Brazo->TargetOffset = FVector(0,0,bPrimera && Calle ? Calle->Control.Ojo-87. : 66.);
    Brazo->bEnableCameraLag = !(bPrimera || bReducir);
    if (Calle)
    {
        Calle->OcultarFigura(bPrimera || bOcultaPorCercania);
        if (auto* PC = Cast<APlayerController>(GetController()))
        {
            AActor* Vista = Calle->CamaraRelato(Estado.Escena);
            if (PC->GetViewTarget()!=(Vista ? Vista : this)) PC->SetViewTarget(Vista ? Vista : this);
        }
    }
}

namespace
{
    SepVista::PasoGuiado EncuadreDelPaso(const SepGeo::Guia& Guia,bool EnMarcha)
    {
        if (!EnMarcha || Guia.PrimerUmbral<0.) return {};
        const int Sentido=Guia.DesdeMuseo?-1:Guia.Cruce;
        return {Guia.Influencia(),Guia.Estacion-Guia.SegundoUmbral,Guia.Estacion-Guia.PrimerUmbral,Sentido};
    }
}

void AElvira::AdaptarVista(float Dt)
{
    if (auto* PC = Cast<APlayerController>(GetController()))
    {
        int32 Ax=0,Ay=0;
        PC->GetViewportSize(Ax,Ay);
        if (Ax>0 && Ay>0 && (Ax!=AnchoVista || Ay!=AltoVista))
        {
            AnchoVista=Ax;
            AltoVista=Ay;
            Camara->SetFieldOfView(float(SepVista::Horizontal(Calle->Control.FOV,double(Ax)/Ay)));
        }
    }
    const FVector Pivote=GetActorLocation()+Brazo->TargetOffset;
    BrazoReal=FVector::Dist(Pivote,Camara->GetComponentLocation());
    if (bPrimera || Estado.Escena!=Sep::Espacio::Calle) return;
    const FRotator R=GetControlRotation();
    double Presencia=0.;
    if (!Estado.Ramal && !bSubida && !Calle->bBanco)
    {
        const auto Pie=Pies(),Animal=Calle->PuntoMula();
        Presencia=SepVista::PresenciaMula(Pie.X,Pie.Y,Animal.X,Animal.Y,FMath::DegreesToRadians(R.Yaw));
    }
    SepVista::Acompanar(Seguimiento,LadoCamara,Dt,Estado.Ramal,LongitudUtil<0.,Presencia);
    const auto Portal=EncuadreDelPaso(Guia,bGuiando);
    // La guía ya filtra el hombro y la longitud. En los cruces controlados
    // se evita un segundo filtro del pivote distinto del usado en el ensayo.
    const bool bFiltrar=!bReducir && !Portal.Sentido;
    if (Brazo->bEnableCameraLag!=bFiltrar) Brazo->bEnableCameraLag=bFiltrar;
    const double DistanciaBase=Distancia+Seguimiento*102.-Portal.Acortar();
    const bool bIzquierda=!Estado.Ramal && Calle->HombroIzquierdo(Pies(),FMath::DegreesToRadians(R.Yaw));
    const double Angular=LongitudUtil<0. ? 0. : FMath::Clamp(
        FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(RumboAnterior,R.Yaw))/FMath::Max(.001,double(Dt)),-1.65,1.65);
    RumboAnterior=R.Yaw;
    FVector Vel=GetVelocity();
    Vel.Z=0.;
    const bool bPrever=Vel.SizeSquared2D()>=.01 || FMath::Abs(Angular)>=.01;
    const auto ComprobarBrazo=[&](double Lado,double T)
    {
        const FVector Desde=Pivote+Vel*T;
        const FRotator Giro(R.Pitch,R.Yaw+FMath::RadiansToDegrees(Angular*FMath::Min(T,.26)),0.);
        const FVector Hasta=Desde-Giro.Vector()*DistanciaBase+FRotationMatrix(Giro).GetUnitAxis(EAxis::Y)*Lado;
        FHitResult Impacto;
        return GetWorld()->SweepSingleByChannel(Impacto,Desde,Hasta,FQuat::Identity,ECC_Camera,
                FCollisionShape::MakeSphere(Brazo->ProbeSize),FCollisionQueryParams(NAME_None,false,this))
                ? double(Impacto.Time) : 1.;
    };
    const double Limite=SepVista::MargenOptico(DistanciaBase,Camara->FieldOfView);
    const bool bSalidaLibre=SepVista::FueraDelVano(Portal);
    const double LateralLibre=Portal.Hombro(SepVista::AnticiparHombro(Seguimiento,bIzquierda,Limite,bPrever,ComprobarBrazo,bSalidaLibre));
    LadoCamara=FMath::Clamp(SepVista::Retomar(LadoCamara,LateralLibre,Dt,RetomaLateral,bSalidaLibre),-Limite,Limite);
    const double LongitudIdeal=FMath::Sqrt(DistanciaBase*DistanciaBase+LadoCamara*LadoCamara);
    const auto Prever=[&](double T){return ComprobarBrazo(LadoCamara,T);};
    if (!bPrever)
    {
        const double Contacto=Prever(0.);
        LongitudUtil=SepVista::Longitud(LongitudUtil,LongitudIdeal,Dt,bReducir,[&](double T){return T==0. ? Contacto : 1.;});
    }
    else LongitudUtil=SepVista::Longitud(LongitudUtil,LongitudIdeal,Dt,bReducir,Prever);
    const double Factor=LongitudUtil/LongitudIdeal;
    Brazo->TargetArmLength=float(Factor*DistanciaBase);
    Brazo->SocketOffset=FVector(0,LadoCamara*Factor,0);
    // Encuadre óptico independiente de la posición física del brazo.
    Camara->SetRelativeRotation(FRotator(FMath::RadiansToDegrees(Portal.Encuadrar(LongitudUtil)),0.,0.));
    const bool bOculta=SepVista::Oculta(bOcultaPorCercania,BrazoReal);
    if (bOculta!=bOcultaPorCercania)
    {
        bOcultaPorCercania=bOculta;
        Calle->OcultarFigura(bOculta);
    }
}

void AElvira::Avisar(FString Texto, float Segundos)
{
    Aviso = MoveTemp(Texto);
    Duracion = Segundos;
}

void AElvira::ActualizarFoco(bool bSiguiente)
{
    auto Lista=Calle->Cercanos(Estado,Pies(),FRotator(0,GetControlRotation().Yaw,0).Vector());
    if (Estado.Ramal && Lista.Num()>1) Lista.Remove(Sep::Id(Sep::Sitio::Mula));
    VecinosCerca=Lista.Num();
    if (Lista.IsEmpty())
    {
        Foco=Sep::Sitio::Total;
        FocoFila=-1;
        bFocoManual=false;
        return;
    }
    const int32 Anterior=FocoFila>=0 ? Sep::Lugares+FocoFila : Sep::Id(Foco);
    const int32 I=Lista.IndexOfByKey(Anterior);
    const int32 Elegido=bSiguiente ? Lista[(I+1)%Lista.Num()] :
        (I==INDEX_NONE || !bFocoManual ? Lista[0] : Anterior);
    bFocoManual=bSiguiente || (I!=INDEX_NONE && bFocoManual);
    FocoFila=Elegido>=Sep::Lugares ? Elegido-Sep::Lugares : -1;
    Foco=FocoFila>=0 ? Sep::Sitio::Total : Sep::Sitio(Elegido);
}

void AElvira::AbrirFila(int32 Cliente)
{
    if (!Calle || !Calle->AccesibleFila(Estado,Pies(),Cliente)) return;
    Cerrar();
    GetCharacterMovement()->StopMovementImmediately();
    DialogoFila=Cliente;
    LineaFila=SepVoces::Indice(Estado,Cliente);
    RevisionOferta=Estado.Revision;
    Indice=0;
    if (MemoriaFila.Recuerda(LineaFila)) Respuesta=Calle->ReplicaEn(LineaFila).Respuesta;
}

void AElvira::EscucharFila()
{
    if (!Calle || !Respuesta.IsEmpty()) { Cerrar(); return; }
    if (!MemoriaFila.Escuchar(Estado,DialogoFila,LineaFila,RevisionOferta,
                            Calle->AccesibleFila(Estado,Pies(),DialogoFila)))
    {
        Cerrar();
        Avisar(TEXT("La fila ha cambiado. Acércate de nuevo al puesto."));
        return;
    }
    Respuesta=Calle->ReplicaEn(LineaFila).Respuesta;
    const FString Codigo=FString::Printf(TEXT("fila%d"),DialogoFila);
    AlActuar(FName(*Codigo),FName(TEXT("escuchar")),Estado.Revision);
    GuardarPartida(false);
    NotificarJornada();
}

bool AElvira::RecuerdosFila(TArray<FString>& Dichos) const
{
    if (!Calle) return false;
    for (int32 I=0;I<MemoriaFila.Largo;++I)
    {
        const int32 K=MemoriaFila.ClaveEn(I);
        const auto& Quien=Calle->ClienteEn(SepVoces::Persona(K));
        Dichos.Add(FString::Printf(TEXT("%s · «%s»"),*Quien.Nombre,*Calle->ReplicaEn(K).Respuesta));
    }
    return MemoriaFila.Oido(Estado);
}

void AElvira::Abrir(Sep::Sitio Id)
{
    if (Id==Sep::Sitio::Total) return;
    Cerrar();
    Dialogo = Id;
    GetCharacterMovement()->StopMovementImmediately();
    RevisarOpciones();
}

void AElvira::RevisarOpciones()
{
    Opciones.Reset();
    Indice = 0;
    bConfirmacion = false;
    RevisionOferta = Estado.Revision;
    if (Dialogo==Sep::Sitio::Total) return;
    const auto C = Calle->Contexto(Estado,Dialogo);
    for (int I=0; I<int(Sep::Acto::Total); ++I)
    {
        auto A = Sep::Acto(I);
        if (Sep::Permite(Estado,Dialogo,A,C)) Opciones.Add(A);
    }
}

void AElvira::Cerrar()
{
    if (Maniobra.Activa())
    {
        Maniobra.Cancelar();
        if (Calle) Calle->RetirarTraslado();
    }
    SinEspacio=Sep::Acto::Total;
    ConsultaHistorica.Cerrar();
    bDiario = bMapa = bAyuda = bConfirmacion = bMapaDesdeDiario = false;
    Dialogo = Sep::Sitio::Total;
    DialogoFila=LineaFila=-1;
    Respuesta.Empty();
    Opciones.Reset();
}

FString AElvira::TituloAccion(Sep::Acto A) const
{
    using T = Sep::Acto;
    if (A==T::Recuperar && Estado.Cantidad(Sep::Ubicacion::Mula)) return TEXT("Volver junto a la mula cargada");
    if (A==T::PedirAyuda && !Reunida()) return Estado.Cantidad(Sep::Ubicacion::Mula) ?
        TEXT("Pedir ayuda y volver junto a la mula") : TEXT("Pedir ayuda y traer a la mula");
    if (A==T::Amanecer && !Estado.Abierta()) return TEXT("Descansar hasta las nueve");
    if (A==T::Aceptar) return Dialogo==Sep::Sitio::Ines ? TEXT("Cobrar el adelanto y aceptar el porte") : TEXT("Confirmar el turno del viaje");
    return Calle->Datos(A).Etiqueta;
}

bool AElvira::Reunida() const
{
    if (!Estado.Ramal) return false;
    const FVector P=Pies(),M=Calle->PuntoMula();
    return SepGeo::Reunida(Estado.Ramal,{P.X,P.Y,P.Z},{M.X,M.Y,M.Z},Calle->RamalLibre(M,P,9.f));
}

bool AElvira::VolverALaMula()
{
    FVector Destino;
    const bool bCargada=Estado.Cantidad(Sep::Ubicacion::Mula)>0;
    if (!Calle->RecuperarMula(Pies(),FMath::DegreesToRadians(GetControlRotation().Yaw),bCargada,Destino))
        return false;
    if (bCargada) Colocar(Destino,FRotator(GetControlRotation().Pitch,(Calle->PuntoMula()-Destino).Rotation().Yaw,0));
    return true;
}

void AElvira::Elegir(Sep::Acto A)
{
    using T = Sep::Acto;
    using S = Sep::Sitio;
    if (!Calle->Accesible(Pies(),Dialogo) || Estado.Revision!=RevisionOferta)
    {
        Cerrar();
        Avisar(TEXT("La situación ha cambiado. Acércate de nuevo."));
        return;
    }
    if (!bConfirmacion && (A==T::Queja || A==T::Pacto || A==T::Callar || A==T::Reparar || A==T::Aceptar))
    {
        bConfirmacion = true;
        return;
    }
    if (Dialogo==S::Mula && A==T::Tomar && (Calle->EnEscalera(Pies()) || Calle->EnEscalera(Calle->PuntoMula())))
    {
        Respuesta=TEXT("Sal de los peldaños. Solo puedes tomar el ramal desde la calle.");
        return;
    }
    const S Lugar = Dialogo;
    const auto C = Calle->Contexto(Estado,Lugar);
    if (!Sep::Permite(Estado,Lugar,A,C)) { RevisarOpciones(); return; }
    if (SepPorte::Trasladar(A) && SinEspacio!=A && !Calle->bBanco &&
        !FParse::Param(FCommandLine::Get(),TEXT("SinManiobra")))
    {
        int32 Ax=0,Ay=0;
        if (auto* PC=Cast<APlayerController>(GetController())) PC->GetViewportSize(Ax,Ay);
        const double Aspecto=Ax>0 && Ay>0?double(Ax)/Ay:16./9.;
        const double Largo=Calle->IniciarTraslado(Estado,A,Aspecto,bReducir,Pies(),
                                                     FMath::DegreesToRadians(GetControlRotation().Yaw));
        if (!Maniobra.Abrir(Estado,Lugar,A,C,Largo))
        {
            Calle->RetirarTraslado();
            SinEspacio=A;
            Respuesta=TEXT("Falta espacio para el giro. Cambia la posición de la mula o pulsa {Interactuar} de nuevo para trasladar el saco sin animación.");
        }
        return;
    }
    SinEspacio=T::Total;
    Sep::Estado Nuevo = Estado;
    if (!Sep::Aplicar(Nuevo,Lugar,A,C)) { RevisarOpciones(); return; }
    const bool bSujeta=A==T::PedirAyuda && Reunida();
    if ((A==T::Recuperar || (A==T::PedirAyuda && !bSujeta)) && !VolverALaMula())
    {
        Respuesta = TEXT("No hay sitio seguro aquí. Aléjate de los escalones y vuelve a pedir ayuda.");
        return;
    }
    CompletarAccion(A,Nuevo,bSujeta);
}

void AElvira::FinalizarManiobra(bool bCancelar)
{
    if (!Maniobra.Activa() || !Calle) return;
    const auto A=Maniobra.Accion;
    const auto Lugar=Maniobra.Lugar;
    FVector Destino=FVector::ZeroVector;
    bool bMover=false;
    const bool bPosible=!bCancelar && Calle->ValidarTraslado(Pies(),Destino,bMover);
    Calle->RetirarTraslado();
    if (bCancelar)
    {
        Maniobra.Cancelar();
        Respuesta=TEXT("Traslado cancelado. El saco sigue donde estaba.");
        return;
    }
    auto Nuevo=Estado;
    const bool bAccesible=bPosible && Lugar==Dialogo && Calle->Accesible(Pies(),Lugar);
    if (!Maniobra.Confirmar(Nuevo,Calle->Contexto(Estado,Lugar),bAccesible))
    {
        Cerrar();
        Avisar(TEXT("La situación ha cambiado. El saco sigue donde estaba."));
        return;
    }
    // La misma confirmación publica el saco y la posición. Hasta aquí
    // el paso lateral solo ha afectado a las mallas del porte.
    if (bMover) Calle->ReponerMula(Destino,false);
    CompletarAccion(A,Nuevo,false);
}

void AElvira::CompletarAccion(Sep::Acto A,const Sep::Estado& Nuevo,bool bSujeta)
{
    using T=Sep::Acto;
    using S=Sep::Sitio;
    const S Lugar=Dialogo;
    FString Resultado = Calle->Datos(A).Respuesta;
    if (A==T::Recuperar && Estado.Cantidad(Sep::Ubicacion::Mula)) Resultado = TEXT("Vuelves junto a la mula. La carga sigue con ella.");
    if (A==T::Aceptar)
        Resultado = Lugar==S::Ines ? TEXT("Inés te cuenta el adelanto en la mano. Has tomado el porte que iba a llevar Martín.") :
                                     TEXT("El carro está apalabrado para ti. Sigues debiendo a Sol un viaje.");
    if (A==T::Reunir)
    {
        const int32 N=int(bool(Nuevo.Ovejas&1))+int(bool(Nuevo.Ovejas&2))+int(bool(Nuevo.Ovejas&4));
        Resultado = N==3 ? TEXT("Las tres están a salvo. Sancha puede hablar al pie de la subida.") :
                           FString::Printf(TEXT("Una oveja vuelve al rebaño. Llevas %d de 3."),N);
    }
    if (A==T::Intrusion && Nuevo.Testigos)
    {
        for (int32 I=0; I<Sep::Personas; ++I)
            if (Nuevo.Testigos & (1<<I)) Resultado += TEXT(" Te ha visto ") + Calle->Vecino(S(I)).Nombre + TEXT(".");
    }
    if ((A==T::DescargarS1 || A==T::DescargarS2) && Nuevo.Cantidad(Sep::Ubicacion::Horno)==2)
    {
        if (!Nuevo.Pacto)
            Resultado = TEXT("Los dos llegaron para otra hornada. Hoy la cola sigue ahí y el adelanto se perdió.");
        else if (Estado.HornoAbierto())
            Resultado = TEXT("Inés recibió el segundo saco. Ya hay pan y Martín conserva el porte. Sol aguarda el viaje que le debes.");
        else
            Resultado = TEXT("Dejaste el segundo saco en el puesto. Inés recogió el trigo al alba. Martín conserva el porte. Sol aguarda el viaje que le debes.");
    }
    const bool bNuevoDia = Nuevo.Dia!=Estado.Dia;
    const bool bCambiaEscena = Estado.Escena!=Nuevo.Escena;
    if (Nuevo.Tiempo!=Estado.Tiempo)
    {
        RestoReloj=0.;
        Calle->FraccionMinuto=0.f;
    }
    Estado = Nuevo;
    if (A==T::Tomar) Sonido.Voces.Avisar(SepAudio::Gesto::Tomar);
    if (A==T::CargarS1 || A==T::CargarS2) Sonido.Voces.Avisar(SepAudio::Gesto::Cargar);
    if (A==T::DescargarS1 || A==T::DescargarS2) Sonido.Voces.Avisar(SepAudio::Gesto::Descargar);
    if (A==T::Reunir) Sonido.Voces.Avisar(SepAudio::Gesto::Reunir);
    if (bNuevoDia || Lugar==S::Mula || A==T::Noche || A==T::Amanecer) Calle->bLlegando=false;
    if (bCambiaEscena) ActualizarCamara();
    Calle->Actualizar(Estado,0,Pies(),GetActorRotation(),0,bTecnico);
    NotificarJornada();
    if (Estado.Escena!=Sep::Espacio::Calle)
    {
        Dialogo = S::Escena;
        Respuesta = Resultado;
        RevisarOpciones();
    }
    else if (bNuevoDia || A==T::Volver || A==T::Recuperar || (A==T::PedirAyuda && !bSujeta) || A==T::Tomar || A==T::Soltar || A==T::Reunir
             || A==T::Noche || A==T::Amanecer)
    {
        Cerrar();
        Avisar(Resultado,8);
    }
    else
    {
        Respuesta = Resultado;
        RevisarOpciones();
    }
    AlActuar(FName(UTF8_TO_TCHAR(Sep::Sitios[Sep::Id(Lugar)])),FName(UTF8_TO_TCHAR(Sep::Acciones[int(A)])),Estado.Revision);
    GuardarPartida(false);
}

void AElvira::Pulsar(const FInputActionValue& Valor, EPulsoSep Tecla, bool bDelMando)
{
    if (!bListo) return;
    using B = EPulsoSep;
    using S = Sep::Sitio;
    using T = Sep::Acto;
    if (Maniobra.Activa())
    {
        if (Tecla==B::Salir) FinalizarManiobra(true);
        return;
    }
    if (bVistas)
    {
        if (Tecla==B::Salir) { DejarVistas(); return; }
        if (bSerieVistas) return;
        if (Tecla==B::Subir || Tecla==B::Bajar)
            VistaActual=(VistaActual+Estaciones.Num()+(Tecla==B::Subir?-1:1))%Estaciones.Num();
        else if (Tecla==B::Accion || Tecla==B::Laboratorio) bDetalleVista=!bDetalleVista;
        else if (Tecla==B::Descanso) LuzVista=LuzVista==540 ? 720 : LuzVista==720 ? 906 : 540;
        else return;
        EnfocarVista();
        return;
    }
    if (bGuiando)
    {
        TerminarGuia(SepGeo::ResultadoRuta::Interrumpido);
        if (Tecla==B::Salir) return;
    }
    bLecturaConMando=bDelMando;
    if (bDelMando && bDiario)
    {
        if (Tecla==B::Ramal) Tecla=B::Texto;
        if (!ConsultaHistorica.Visible())
        {
            if (Tecla==B::Ayuda) Tecla=B::PaginaAnterior;
            if (Tecla==B::Ciclar) Tecla=B::PaginaSiguiente;
        }
    }
    if (Tecla==B::Texto) { TamTexto = TamTexto>1.3f ? 1.f : TamTexto+.2f; return; }
    // En la calle y el facsímil, la cruceta horizontal conserva el zoom.
    if (!bDiario || ConsultaHistorica.Visible())
    {
        if (Tecla==B::Izquierda) Tecla=B::Acercar;
        else if (Tecla==B::Derecha) Tecla=B::Alejar;
    }
    if (bMapa && bMapaDesdeDiario && (Tecla==B::Diario || Tecla==B::Mapa || Tecla==B::Salir))
    {
        bMapa=bMapaDesdeDiario=false;
        bDiario=true;
        return;
    }
    if (bDiario && ConsultaHistorica.Visible())
    {
        if (Tecla==B::Salir || Tecla==B::Diario) ConsultaHistorica.Cerrar();
        else if (Tecla==B::Subir || Tecla==B::Bajar) ConsultaHistorica.Mover(Tecla==B::Subir?-1:1);
        else if (Tecla==B::Acercar || Tecla==B::Alejar) ConsultaHistorica.Enfocar(Tecla==B::Alejar?-1:1);
        else if (Tecla==B::Accion) ConsultaHistorica.Enfocar(0);
        else if (Tecla==B::Ciclar) ConsultaHistorica.Alternar();
        // La visita al archivo no escribe, carga ni avanza una partida.
        return;
    }
    if (Tecla==B::Guardar) { GuardarPartida(true); return; }
    if (Tecla==B::Cargar) { if (!CargarPartida()) Avisar(TEXT("No hay una partida compatible en este perfil.")); return; }
    if (Tecla==B::Salir)
    {
        if (bConfirmacion) bConfirmacion = false;
        else if (Estado.Escena!=Sep::Espacio::Calle) Elegir(T::Volver);
        else Cerrar();
        return;
    }
    if (Menu())
    {
        if (bDiario)
        {
            if (Tecla==B::Accion) ConsultaHistorica.Abrir();
            else if (Tecla==B::Diario) Cerrar();
            else if (Tecla==B::Mapa) { bDiario=false; bMapa=bMapaDesdeDiario=true; }
            else if (Tecla==B::Subir || Tecla==B::Acercar) LecturaDiario.Desplazar(-1);
            else if (Tecla==B::Bajar || Tecla==B::Alejar) LecturaDiario.Desplazar(1);
            else if (Tecla==B::Izquierda) LecturaDiario.Ir(LecturaDiario.Actual-1);
            else if (Tecla==B::Derecha) LecturaDiario.Ir(LecturaDiario.Actual+1);
            else if (Tecla==B::PaginaAnterior) LecturaDiario.Pagina(-1);
            else if (Tecla==B::PaginaSiguiente) LecturaDiario.Pagina(1);
            else if (Tecla==B::InicioLibro) LecturaDiario.Ir(0);
            else if (Tecla==B::FinLibro) LecturaDiario.Fin();
            return;
        }
        else if (DialogoFila>=0)
        {
            if (Tecla==B::Accion) EscucharFila();
            else if (Tecla==B::Ciclar)
            {
                Cerrar();
                ActualizarFoco(true);
                if (FocoFila>=0) AbrirFila(FocoFila);
                else Abrir(Foco);
            }
            return;
        }
        else if (bMapa && Tecla==B::Mapa) Cerrar();
        else if (bAyuda && Tecla==B::Ayuda) Cerrar();
        else if (Tecla==B::Accion)
        {
            if (Opciones.IsValidIndex(Indice)) Elegir(Opciones[Indice]);
            else Cerrar();
        }
        else if ((Tecla==B::Subir || Tecla==B::Bajar) && Opciones.Num()>0)
        {
            bConfirmacion = false;
            Indice = (Indice+Opciones.Num()+(Tecla==B::Subir ? -1 : 1))%Opciones.Num();
        }
        return;
    }
    switch (Tecla)
    {
        case B::Accion:
            if (!bBancoVacio && !bSubida)
            {
                if (FocoFila>=0) AbrirFila(FocoFila);
                else Abrir(Foco);
            }
            break;
        case B::Ciclar: if (!bSubida && !bBancoVacio) ActualizarFoco(true); break;
        case B::Diario: LecturaDiario=SepLectura::Indice{}; bDiario = !bSubida && !Calle->bBanco; break;
        case B::Descanso: if (!bBancoVacio && !bSubida) Abrir(S::Descanso); break;
        case B::Mapa: bMapa = true; break;
        case B::Ayuda: bAyuda = true; break;
        case B::Tecnico: bTecnico = !bTecnico; break;
        case B::Orto:
            if (Calle->AlternarOrto()) Avisar(Calle->bOrto ? TEXT("Referencia cenital PNOA · IGN, CC BY 4.0.") : TEXT("Superficie neutra."));
            else Avisar(TEXT("La ortofoto requiere generar M_Orto en el editor."));
            break;
        case B::Referencias:
            if (!Calle->bLaboratorio) Avisar(TEXT("Para comparar el vuelo de julio de 2023, activa el laboratorio con {Vano}."));
            else if (!Calle->PuedeMostrar(Pies(),Calle->PuntoMula(),Calle->Referencias,(Calle->Referencias+1)%3))
                Avisar(TEXT("Un tronco o coche ocuparía el paso. Aleja primero a Elvira y a la mula."));
            else
            {
                Calle->MostrarReferencias((Calle->Referencias+1)%3);
                Avisar(Calle->Referencias==0 ? TEXT("PNOA · vegetación y vehículos ocultos.") :
                       Calle->Referencias==1 ? TEXT("Vegetación · vuelos de 2023 y 2025. Solo los troncos tienen colisión.") :
                       TEXT("Vegetación · vuelos de 2023 y 2025. Vehículos provisionales de 2023."));
                GuardarPartida(false);
            }
            break;
        case B::Laboratorio:
            if (Calle->AlternarVano(Pies(),Estado))
            {
                Colocar(Calle->Piso(Pies()),GetControlRotation());
                Avisar(Calle->bLaboratorio ? TEXT("LABORATORIO · Paso provisional en Parte_0591. Sin levantamiento.") :
                                             TEXT("Referencia original · Parte_0591 maciza."),7);
                GuardarPartida(false);
            }
            else if (!Calle->bLaboratorio && Calle->AfectaLevante(Pies(),Calle->PuntoMula(),
                       Calle->Vecino(Sep::Sitio::Mula).Raiz->GetComponentRotation().Yaw,Estado.Ramal))
                Avisar(TEXT("El apoyo oriental del pórtico ocuparía este espacio. Aleja a Elvira y a la mula de los escalones antes de cambiar de plano."),7);
            else if (!Calle->bLaboratorio && Calle->AfectaMuretes(Pies(),Calle->PuntoMula(),
                       Calle->Vecino(Sep::Sitio::Mula).Raiz->GetComponentRotation().Yaw,Estado.Ramal))
                Avisar(TEXT("Un murete o la peana de Alfonso VI ocuparía este paso. Aleja a Elvira, la mula y la rienda antes de cambiar de plano."),7);
            else if (!Calle->bLaboratorio && Calle->AfectaFernan(Pies(),Calle->PuntoMula(),
                       Calle->Vecino(Sep::Sitio::Mula).Raiz->GetComponentRotation().Yaw,Estado.Ramal))
                Avisar(TEXT("El pretil de Fernán González separa las dos calles. Aleja a Elvira y a la mula del borde antes de cambiar de plano."),7);
            else if (!Calle->bLaboratorio && Calle->AfectaPretil(Pies(),Calle->PuntoMula(),Estado.Ramal))
                Avisar(TEXT("El pretil de Los Fueros ocuparía este espacio. Sitúa a Elvira y a la mula en el mismo lado de la calle."),7);
            else if (!Calle->bLaboratorio && Calle->DentroDelCierre(Pies(),Calle->PuntoMula()))
                Avisar(TEXT("El cierre del giro de El Salvador ocupa este espacio. Lleva a Elvira y a la mula a la calle antes de cambiar de plano."),7);
            else Avisar(TEXT("Aleja a Elvira y a la mula del vano o del objeto que ocuparía el paso."));
            break;
        case B::Reducir: bReducir = !bReducir; ActualizarCamara(); Avisar(bReducir ? TEXT("Cámara sin retardo") : TEXT("Cámara amortiguada")); break;
        case B::Acercar: Distancia = FMath::Max(110.f,Distancia-35); ActualizarCamara(); break;
        case B::Alejar: Distancia = FMath::Min(540.f,Distancia+35); ActualizarCamara(); break;
        case B::Vista: bPrimera = !bPrimera; ActualizarCamara(); break;
        case B::Ramal:
            if (bBancoVacio || bSubida) break;
            if (Estado.Ramal)
            {
                if (!Sep::Aplicar(Estado,S::Mula,T::Soltar)) break;
                AlActuar(FName(TEXT("mula")),FName(TEXT("soltar")),Estado.Revision);
                Avisar(TEXT("Has soltado el ramal."));
                GuardarPartida(false);
            }
            else if (Calle->Accesible(Pies(),S::Mula)) { Abrir(S::Mula); Elegir(T::Tomar); }
            else Avisar(TEXT("Acércate a la mula o pídela en Descanso."));
            break;
        default: break;
    }
}

void AElvira::SeguirGuia(float Dt)
{
    using R=SepGeo::ResultadoRuta;
    const auto P=Pies();
    const auto O=Guia.Avanzar({P.X,P.Y,P.Z},Dt);
    if (Guia.Resultado!=R::EnCurso) { TerminarGuia(Guia.Resultado); return; }
    if (O.Recoger)
    {
        if (!Calle->Accesible(P,Sep::Sitio::Mula)) { TerminarGuia(R::SinRamal); return; }
        Abrir(Sep::Sitio::Mula);
        Elegir(Sep::Acto::Tomar);
    }
    if (!Estado.Ramal && (Guia.Porte || (!bSubida && Guia.Recogida>=0 && (Guia.Suelta<0 || O.Soltar))))
    {
        TerminarGuia(R::SinRamal);
        return;
    }
    if (O.Soltar)
    {
        if (!Sep::Aplicar(Estado,Sep::Sitio::Mula,Sep::Acto::Soltar)) { TerminarGuia(R::SinRamal); return; }
        AlActuar(FName(TEXT("mula")),FName(TEXT("soltar")),Estado.Revision);
        Avisar(TEXT("Ramal suelto. Giro de cámara en la curva."),3);
    }
    const auto Portal=EncuadreDelPaso(Guia,true);
    const double Alza=SepVista::AlzarEnTrigo(Guia.Tiempo,bEnsayoRuta && !bSubida && !Guia.Porte);
    const double Inclinacion=Portal.Inclinacion(12.9*SepVista::Radianes+Alza,
        GetActorLocation().Z+Brazo->TargetOffset.Z,Distancia+(Estado.Ramal?102.:0.)-Portal.Acortar());
    const FRotator Mirada(-FMath::RadiansToDegrees(Inclinacion),FMath::RadiansToDegrees(O.Mirada),0);
    if (GetController())
    {
        const auto Actual=GetControlRotation();
        auto Nueva=FMath::RInterpConstantTo(Actual,Mirada,Dt,235.f);
        if (!bSubida)
        {
            const FVector Animal=Calle->PuntoMula();
            const double Angulo=FMath::DegreesToRadians(Actual.Yaw);
            const double Presencia=SepVista::PresenciaMula(P.X,P.Y,Animal.X,Animal.Y,Angulo);
            Nueva.Yaw=FMath::RadiansToDegrees(SepVista::OrientarGuia(Angulo,O.Mirada,Dt,Estado.Ramal,Presencia));
        }
        GetController()->SetControlRotation(Nueva);
    }
    double Rumbo=O.Rumbo;
    if (!bSubida && O.Intensidad>0.)
    {
        const FVector M=Calle->PuntoMula();
        const double R=Calle->Control.Radio;
        Rumbo=SepGeo::Bordear({P.X,P.Y,P.Z},{M.X,M.Y,M.Z},Rumbo,R+Calle->Control.RadioMula,
            Guia.LadoAnimal,[&](SepGeo::Posicion Q)
        {
            const FVector Meta=Calle->Piso(FVector(Q.X,Q.Y,Q.Z));
            return Calle->Transitable(Meta,R+4.) && Calle->LibreDeActores(Meta,R+4.) &&
                (!Estado.Ramal || !Calle->EnEscalera(Meta));
        },Calle->PerfilMula(P));
    }
    if (O.Intensidad>0.) ProponerPaso(FVector(FMath::Cos(Rumbo),FMath::Sin(Rumbo),0.),float(O.Intensidad));
}

void AElvira::TerminarGuia(SepGeo::ResultadoRuta Motivo)
{
    if (!bGuiando) return;
    bGuiando=false;
    Guia.Resultado=Motivo;
    using R=SepGeo::ResultadoRuta;
    const TCHAR* Fin=Motivo==R::Meta ? TEXT("Meta alcanzada") :
        Motivo==R::Detenido ? TEXT("Sin avance durante 1,3 s") :
        Motivo==R::Desviado ? TEXT("Fuera del itinerario") :
        Motivo==R::SinRamal ? TEXT("La mula quedó fuera de alcance") : TEXT("Interrumpido");
    const auto P=Pies();
    const FString Registro = FString::Printf(
        TEXT("%s. Ensayo de %s. Capa de laboratorio %d.\n")
        TEXT("Duración simulada %.4f s. Estación %.4f m de %.4f m. Regreso %d. Desviación máxima %.4f m.\n")
        TEXT("Acciones previstas sobre el ramal, inicio %.4f s y fin %.4f s. Un valor negativo indica que se omitió.\n")
        TEXT("Posición ETRS89 UTM 30N E %.3f, N %.3f, cota de los pies %.3f m.\n"),
        Fin,bSubida?TEXT("Subida El Salvador"):Guia.Cruce>0?TEXT("Paso con S2 hacia el Museo"):
        Guia.Cruce<0?TEXT("Paso con S2 hacia la plaza"):Guia.DesdeMuseo?TEXT("Retorno desde el Museo"):Guia.Porte?TEXT("Segundo saco al Trigo"):TEXT("Trigo al Museo"),
        int(Calle->bLaboratorio),Guia.Tiempo,
        Guia.Estacion*.01,Guia.Total()*.01,int(Guia.Regreso),Guia.MayorDesvio*.01,Guia.Recogida,Guia.Suelta,
        437250+P.Y*.01,4572050+P.X*.01,900+P.Z*.01);
    const FString Carpeta=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Ensayos"));
    IFileManager::Get().MakeDirectory(*Carpeta,true);
    const FString Archivo=PrefijoMarcha.IsEmpty() ?
        FPaths::Combine(Carpeta,TEXT("Recorrido_")+FDateTime::UtcNow().ToString(TEXT("%Y%m%d_%H%M%S"))+TEXT(".txt")) :
        PrefijoMarcha+TEXT("_fin.txt");
    const bool bInforme=FFileHelper::SaveStringToFile(Registro,*Archivo,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    if (Guia.Porte && !Guia.Cruce && Motivo==R::Meta && bInforme)
    {
        FocoFila=-1;
        Foco=Sep::Sitio::Ines;
        bFocoManual=true;
        Avisar(TEXT("Porte terminado. Habla con Inés para descargar el segundo saco. Ensayo sin guardar."),10);
        return;
    }
    Avisar(FString(Fin)+(bInforme?TEXT(". Resultado en Saved/Ensayos. Tomas el control."):TEXT(". No se pudo guardar el informe.")),10);
}

void AElvira::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    // Si al recibir el primer cuadro no hay entrada, una pulsación posterior
    // debe arrancar desde el reposo. También al abrir el diario o una charla.
    ImpulsoGuardado.Tomar(false);
    if (!bListo) return;
    if (bVistas) { RegistrarVista(); return; }
    if (Maniobra.Activa())
    {
        const bool bFin=Maniobra.Avanzar(DeltaSeconds);
        Calle->MostrarTraslado(Maniobra.Tiempo);
        if (bFin) FinalizarManiobra(false);
        Mezclar();
        return;
    }
    AdaptarVista(DeltaSeconds);
    if (Foto>=0 || MedirDurante>0 || CierreMedicion>=0.) RegistrarCuadro();
    Duracion = FMath::Max(0.f,Duracion-DeltaSeconds);
    if (Menu()) { Mezclar(); return; }
    if (bGuiando) SeguirGuia(DeltaSeconds);
    const FVector P = Pies();
    const bool bEscalera = Calle->EnEscalera(P);
    const int Carga = Estado.Cantidad(Sep::Ubicacion::Mula);
    const FControlSep& Valores = Calle->Control;
    GetCharacterMovement()->SetWalkableFloorAngle(bEscalera ? 46.5f : 40.f);
    // CharacterMovement suele descartar la componente vertical al andar por una pendiente.
    const bool bBaja = bEscalera && P.Z<UltimoPiso.Z-.01;
    const float Escalera = bBaja ? Valores.Bajar : Valores.Subir;
    const float Tope = bEscalera ? Escalera : (Estado.Ramal ? (Carga ? Valores.Cargada : Valores.Ramal) : Valores.Correr);
    float VelocidadMaxima=bCorrer ? Tope : FMath::Min(Valores.Andar,Tope);
    if (SepSubida::Procede(Calle->bLaboratorio,bCorrer,bGuiando,Estado.Ramal,bEscalera))
    {
        FVector Intencion=GetPendingMovementInputVector();
        if (Intencion.IsNearlyZero()) Intencion=GetLastMovementInputVector();
        VelocidadMaxima=float(SepSubida::PasoLateral(P.X,P.Y,Intencion.X,Intencion.Y,
                                                    VelocidadMaxima,Valores.Andar,Valores.Correr));
    }
    GetCharacterMovement()->MaxWalkSpeed=VelocidadMaxima;
    if (!SepPerfil::EnMapa(P.X,P.Y) || P.Z < -24000 ||
        (Calle->bBanco && (FMath::Abs(P.X)>950 || FMath::Abs(P.Y)>950)))
    {
        if (bGuiando) TerminarGuia(SepGeo::ResultadoRuta::Desviado);
        Colocar(UltimoPiso,GetControlRotation());
        Avisar(TEXT("Fin de los datos disponibles. Vuelves al último apoyo."));
        return;
    }
    if (GetCharacterMovement()->IsMovingOnGround() && FMath::Abs(P.X)<74200 && FMath::Abs(P.Y)<74200)
        UltimoPiso = P;
    Sep::Reloj(Estado,RestoReloj,DeltaSeconds,bSubida || Calle->bBanco);
    Calle->FraccionMinuto=float(RestoReloj);
    Calle->Actualizar(Estado,DeltaSeconds,P,GetActorRotation(),GetVelocity().Size2D(),bTecnico);
    Mezclar();
    NotificarJornada();
    if (!bSubida && !bBancoVacio) ActualizarFoco(false);
    if (bTecnico)
        DrawDebugCapsule(GetWorld(),GetActorLocation(),85,Valores.Radio,FQuat::Identity,FColor::Green,false,0,0,1.5f);
    if (Calle->bHayVano && !Calle->bLaboratorio && GetWorld()->GetTimeSeconds()>SiguienteAviso &&
        FVector::Dist2D(P,FVector(7550,33,0))<1400)
    {
        Avisar(TEXT("Parte_0591 bloquea el eje. {Vano} lejos del arco activa un vano de laboratorio sin verificar."),8);
        SiguienteAviso = GetWorld()->GetTimeSeconds()+25;
    }
    GrabarEn -= DeltaSeconds;
    if (bGuardar && GrabarEn<=0 && GetCharacterMovement()->IsMovingOnGround()) GuardarPartida(false);
}

bool AElvira::GuardarPartida(bool bManual)
{
    if (Maniobra.Activa()) return false;
    GrabarEn = 20;
    if (!bGuardar || !Calle)
    {
        if (bManual) Avisar(TEXT("Guardado desactivado en esta sesión."));
        return false;
    }
    auto* D = Cast<USepPartida>(UGameplayStatics::CreateSaveGameObject(USepPartida::StaticClass()));
    if (!D) return false;
    const auto Datos = Sep::Guardar(Estado);
    if (MemoriaFila.Largo) D->OidoEnElTrigo.Append(MemoriaFila.Datos.data(),MemoriaFila.Largo*3);
    D->Version = 4;
    D->Plano = SepFueros::Plano;
    D->Grano.SetNum(SepTrigo::Capacidad);
    const int32 CantidadDatos=Calle->Reguero.Escribir(D->Grano.GetData(),D->Grano.Num());
    if (CantidadDatos<0) return false;
    D->Grano.SetNum(CantidadDatos);
    if (CantidadDatos>0 && !Menu() && GetCharacterMovement()->IsMovingOnGround())
    {
        const FVector Actual=GetVelocity().GetClampedToMaxSize2D(Calle->Control.Correr);
        D->Impulso=FVector2D(Actual.X,Actual.Y);
        if (!SepTrigo::Impulso{Actual.X,Actual.Y}.Valido(D->Version,true,Calle->Control.Correr)) return false;
    }
    D->bLaboratorio=Calle->bLaboratorio;
    D->bRondaLope=SepPerfil::GuardarRonda(D->bLaboratorio,Calle->EnRonda());
    if (D->bRondaLope)
    {
        const auto& Lope=Calle->Vecino(Sep::Sitio::Lope);
        D->PieLope=Lope.Punto;
        D->GiroLope=Lope.Raiz->GetComponentRotation().Yaw;
    }
    D->Paseantes.SetNum(2);
    for (int32 I=0;I<2;++I)
    {
        const auto Persona=Calle->Paseante(I);
        auto& V=D->Paseantes[I];
        V.bPresente=Persona.Presente;
        V.Posicion=FVector(Persona.Pos.X,Persona.Pos.Y,Persona.Pos.Z);
        V.Rumbo=Persona.Giro;
    }
    D->GiroElvira = GetActorRotation().Yaw;
    D->GiroMula = Calle->Vecino(Sep::Sitio::Mula).Raiz->GetComponentRotation().Yaw;
    D->bVistaOjos = bPrimera;
    D->Registro.Append(Datos.data(),int32(Datos.size()));
    D->Pies = Pies();
    D->Mirada = GetControlRotation();
    D->Mula = Calle->PuntoMula();
    D->bLlegando = Calle->bLlegando;
    D->PasoLlegada = Calle->PasoLlegada;
    D->LadoMula = Calle->LadoMula;
    D->Paseo = Calle->Paseo;
    D->Reloj = RestoReloj;
    D->Referencias = Calle->Referencias;
    D->bReducirMovimiento = bReducir;
    D->Texto = TamTexto;
    D->Distancia = Distancia;
    const auto Medir=[&](FVector P,FVector& Q){return Calle->MedirPiso(P,Q);};
    SepTrigo::Rastro ControlTrigo;
    if (!Calle->LeerReguero(D->Version,D->Grano,ControlTrigo) ||
        !SepPerfil::PuedeGuardar(D->Pies,D->Mula,Calle->Control.Radio+Calle->Control.RadioMula,Estado.Ramal,Medir) ||
        (D->bLaboratorio && (Calle->DentroDelCierre(D->Pies,D->Mula) ||
         Calle->AfectaPretil(D->Pies,D->Mula,Estado.Ramal))) ||
        (D->bRondaLope && !Calle->RondaValida(D->PieLope,D->GiroLope,D->Pies,D->Mula)))
    {
        GrabarEn=3;
        Avisar(TEXT("Guardado aplazado. Busca suelo libre para reintentarlo. La ranura sigue intacta."),4);
        return false;
    }
    const bool bOk = UGameplayStatics::SaveGameToSlot(D,Ranura,0);
    if (!bOk) Avisar(TEXT("No se pudo escribir el guardado."),9);
    else if (bManual) Avisar(TEXT("Partida guardada · ")+Ranura);
    return bOk;
}

bool AElvira::CargarPartida()
{
    if (!bGuardar || !Calle) return false;
    auto* D = Cast<USepPartida>(UGameplayStatics::LoadGameFromSlot(Ranura,0));
    if (!D || D->Version<1 || D->Version>4 || D->Pies.ContainsNaN()
        || D->Plano<1 || D->Plano>SepFueros::Plano
        || !SepPerfil::RondaValida(D->Version,D->bLaboratorio,D->bRondaLope)
        || !FMath::IsFinite(D->GiroElvira) || !FMath::IsFinite(D->GiroMula)
        || D->Mula.ContainsNaN() || D->Mirada.ContainsNaN() || !FMath::IsFinite(D->Distancia)
        || !FMath::IsFinite(D->Texto) || (D->bLaboratorio && !Calle->bHayVano)) return false;
    SepTrigo::Impulso Inercia{D->Impulso.X,D->Impulso.Y};
    if (!Inercia.Valido(D->Version,!D->Grano.IsEmpty(),Calle->Control.Correr)) return false;
    if (D->Paseantes.Num()!=(D->Version>=3 ? 2 : 0)) return false;
    for (const auto& V:D->Paseantes)
        if (V.Posicion.ContainsNaN() || V.Posicion.SizeSquared()>1.e10 || !FMath::IsFinite(V.Rumbo) ||
            FMath::Abs(V.Rumbo)>3.15) return false;
    Sep::Estado Temporal;
    if (!Sep::Recuperar(D->Registro.GetData(),D->Registro.Num(),Temporal)) return false;
    SepVoces::Historia Oido;
    if (!Oido.Leer(D->OidoEnElTrigo.GetData(),D->OidoEnElTrigo.Num(),Temporal)) return false;
    if (!SepPerfil::EnMapa(D->Pies.X,D->Pies.Y) || !SepPerfil::EnMapa(D->Mula.X,D->Mula.Y)) return false;
    if (!FMath::IsFinite(D->Reloj) || D->Reloj<0 || D->Reloj>=1 || !FMath::IsFinite(D->Paseo) ||
        D->Paseo<0 || D->Paseo>(D->Version<3?244.:SepCalle::Vuelta*.01) || D->LadoMula< -1 || D->LadoMula>1 || D->Referencias<0 || D->Referencias>2 || !FMath::IsFinite(D->PasoLlegada)
        || (D->bLlegando && (D->PasoLlegada<0 || D->PasoLlegada>60))) return false;
    const bool bAnterior = Calle->bLaboratorio;
    const int32 CapaAnterior = Calle->Referencias;
    Calle->RestaurarCapa(D->bLaboratorio);
    Calle->MostrarReferencias(D->Referencias);
    FVector Punto,Animal;
    const auto Medir=[&](FVector P,FVector& Q){return Calle->MedirPiso(P,Q);};
    const auto Abortar=[&]()
    {
        Calle->RestaurarCapa(bAnterior);
        Calle->MostrarReferencias(CapaAnterior);
        return false;
    };
    SepTrigo::Rastro Reguero;
    if (!Calle->LeerReguero(D->Version,D->Grano,Reguero) ||
        (Reguero.Previo>0. && D->PasoLlegada>0.)) return Abortar();
    const auto ApoyoActual=[&](FVector AntesDe,FVector& Actual)
    {
        if (SepPerfil::Apoyo(AntesDe,Actual,Medir)) return true;
        if (!Medir(AntesDe,Actual)) return false;
        const SepGeo::Posicion Desde{AntesDe.X,AntesDe.Y,AntesDe.Z},Hasta{Actual.X,Actual.Y,Actual.Z};
        return SepFueros::ApoyoAnterior(Desde,Hasta,D->Plano,D->bLaboratorio) ||
               SepFernan::ApoyoAnterior(Desde,Hasta,D->Plano,D->bLaboratorio);
    };
    if (!ApoyoActual(D->Pies,Punto) || !ApoyoActual(D->Mula,Animal) ||
        !Calle->AjustarPuerta(Punto,Calle->Control.Radio,D->Version==1) ||
        !Calle->AjustarPuerta(Animal,Calle->Control.RadioMula,D->Version==1)) return Abortar();
    const bool bUmbral=FVector::Dist2D(Punto,D->Pies)>.01 || FVector::Dist2D(Animal,D->Mula)>.01;
    const bool bCierre=D->bLaboratorio && Calle->DentroDelCierre(Punto,Animal);
    const bool bPretil=D->bLaboratorio && Calle->AfectaPretil(Punto,Animal,Temporal.Ramal);
    double RumboAnimal=D->GiroMula;
    // Una partida antigua puede tener un actor junto a la iglesia y el otro
    // al pie del cierre o del pretil. Cada lugar conserva su propio rescate.
    bool bSoportal=false,bLevante=false,bFernan=false,bMuretes=false;
    if (!Calle->AjustarMuretes(Punto,Animal,RumboAnimal,Temporal.Ramal,D->Plano,bMuretes) ||
        !Calle->AjustarFernan(Punto,Animal,RumboAnimal,Temporal.Ramal,D->Plano,bFernan) ||
        !Calle->AjustarCierre(Punto,Animal,Temporal.Ramal) ||
        !Calle->AjustarPretil(Punto,Animal,Temporal.Ramal,D->Plano) ||
        !Calle->AjustarLevante(Punto,Animal,RumboAnimal,Temporal.Ramal,D->Plano,bLevante) ||
        !Calle->AjustarSoportal(Punto,Animal,RumboAnimal,Temporal.Ramal,D->Plano,bSoportal) ||
        !Calle->AjustarMuebles(Punto,Animal,Temporal.Ramal) ||
        (D->bLaboratorio && (Calle->DentroDelCierre(Punto,Animal) ||
        Calle->AfectaPretil(Punto,Animal,Temporal.Ramal)))) return Abortar();
    const bool bMulaMovida=(bCierre || bLevante || bFernan || bMuretes) && FVector::Dist2D(Animal,D->Mula)>.01;
    if (D->bRondaLope)
    {
        const auto& Lope=Calle->Vecino(Sep::Sitio::Lope);
        if (!Temporal.Presente(Sep::Sitio::Lope,Lope.Abre,Lope.Cierra) ||
            !Calle->RondaValida(D->PieLope,D->GiroLope,Punto,Animal)) return Abortar();
    }
    const bool bAjuste=bMuretes || bLevante || bFernan || FVector::Dist2D(Punto,D->Pies)>.01 || FVector::Dist2D(Animal,D->Mula)>.01;
    const double Separacion=FVector::Dist2D(Punto,Animal);
    if (!SepPerfil::Separados(Separacion,Calle->Control.Radio+Calle->Control.RadioMula,Temporal.Ramal,bAjuste))
        return Abortar();
    if (bAjuste && (!SepPerfil::Apoyo(Punto,Punto,Medir) || !SepPerfil::Apoyo(Animal,Animal,Medir)))
        return Abortar();
    // Se recupera la capa grabada, incluso al pulsar F9 inmediatamente después de F6.
    Estado = Temporal;
    MemoriaFila=Oido;
    FocoFila=-1;
    Foco=Sep::Sitio::Total;
    bFocoManual=false;
    JornadaComunicada=-1;
    Cerrar();
    Calle->ReponerMula(Animal,D->bLlegando && !bMulaMovida);
    Calle->PasoLlegada = D->PasoLlegada;
    Calle->ReponerReguero(Reguero);
    Calle->LadoMula = (bCierre || bPretil || bSoportal || bLevante || bFernan || bMuretes) && Temporal.Ramal ? 0 : D->LadoMula;
    Calle->Paseo = D->Paseo;
    Calle->RestaurarRonda(D->bRondaLope,D->PieLope,D->GiroLope);
    for (int32 I=0;I<D->Paseantes.Num();++I)
    {
        const auto& V=D->Paseantes[I];
        const FVector Q=V.Posicion;
        Calle->ReponerPaseante(I,{{Q.X,Q.Y,Q.Z},V.Rumbo,0.,V.bPresente},Punto,Animal);
    }
    RestoReloj = D->Reloj;
    Calle->FraccionMinuto=float(RestoReloj);
    // El mapa de entradas puede despachar el eje antes que F9 en el mismo
    // cuadro. Reaplica esa intención desde el nuevo rumbo después de colocar.
    const FVector IntencionAnterior=ConsumeMovementInputVector();
    const double Correccion=D->Mirada.Yaw-GetControlRotation().Yaw;
    Colocar(Punto,D->Mirada);
    const auto VelocidadInicial=Inercia.Tomar(Estado.Escena==Sep::Espacio::Calle,bAjuste);
    ImpulsoGuardado={VelocidadInicial.X,VelocidadInicial.Y};
    if (D->Version>=2) SetActorRotation(FRotator(0,D->GiroElvira,0));
    if (D->Version>=2 || bLevante || bSoportal || bFernan || bMuretes)
        Calle->Vecino(Sep::Sitio::Mula).Raiz->SetWorldRotation(FRotator(0,RumboAnimal,0));
    if ((bCierre || bPretil) && Temporal.Ramal)
        Calle->Vecino(Sep::Sitio::Mula).Raiz->SetWorldRotation(FRotator(0,(Punto-Animal).Rotation().Yaw,0));
    bPrimera=D->bVistaOjos;
    bOcultaPorCercania=false;
    Seguimiento=Estado.Ramal ? 1. : 0.;
    LadoCamara=26.+118.*Seguimiento;
    RetomaLateral=0.;
    bReducir = D->bReducirMovimiento;
    TamTexto = FMath::Clamp(D->Texto,1.f,1.4f);
    Distancia = FMath::Clamp(D->Distancia,110.f,540.f);
    if (!IntencionAnterior.IsNearlyZero() && Estado.Escena==Sep::Espacio::Calle && !bAjuste)
        ProponerPaso(FRotator(0.,Correccion,0.).RotateVector(IntencionAnterior),1.f);
    ActualizarCamara();
    Calle->Actualizar(Estado,0,Pies(),GetActorRotation(),0,bTecnico);
    NotificarJornada();
    if (Estado.Escena!=Sep::Espacio::Calle) Abrir(Sep::Sitio::Escena);
    if (bMuretes || (bLevante && (bCierre || bPretil)) || (bFernan && (bCierre || bPretil || bLevante || bSoportal))) Avisar(TEXT("Partida recuperada. Elvira y la mula vuelven a tener paso libre. Se conservan la carga y las decisiones."),9);
    else if (bFernan) Avisar(TEXT("Partida recuperada junto al pretil de Fernán González. La carga, el ramal y las decisiones se conservan."),9);
    else if (bLevante) Avisar(TEXT("Partida recuperada junto al pórtico de El Salvador. Se conservan la carga y el estado del ramal."),9);
    else if (bCierre) Avisar(TEXT("Partida recuperada en un punto libre de la Subida El Salvador junto a la tapia. Se conservan las decisiones y la carga."),9);
    else if (bPretil) Avisar(TEXT("Partida recuperada en Los Fueros junto al pretil. Se conservan las decisiones y la carga."),9);
    else if (bSoportal) Avisar(TEXT("Partida recuperada junto al soportal de la plaza. Se conservan la carga y el estado del ramal."),9);
    else if (bUmbral) Avisar(TEXT("Partida recuperada. Se ajustó el apoyo a los nuevos umbrales del Azogue."),9);
    else if (bAjuste) Avisar(TEXT("Partida recuperada. Se buscó un apoyo libre junto al nuevo mobiliario."),9);
    else Avisar(TEXT("Partida recuperada · ")+Ranura);
    return true;
}

void AElvira::Mezclar()
{
    if (!Pista || !Calle) return;
    const FVector P=Pies(), M=Calle->PuntoMula();
    const double Casco=FVector::Dist2D(M,MulaAnterior)/100.;
    MulaAnterior=M;
    Sonido.Situar(P.Z/100.,Casco<1.?Casco:0.,FVector::Dist2D(P,M)/100.,
                  Estado.Escena==Sep::Espacio::Molino,Calle->DistanciaRebano(P));
    Calle->EscucharPisada(Sonido);
    SepAudio::Muestras PCM;
    for (int32 I=0; I<3 && Pista->GetAvailableAudioByteCount()<SepAudio::Bloque*2; ++I)
    {
        Sonido.Voces.IniciarBloque(Calle->Escuchar(Estado,P));
        Sonido.Generar(PCM);
        Pista->QueueAudio(reinterpret_cast<const uint8*>(PCM.data()),int32(PCM.size()*sizeof(int16)));
    }
}

void AElvira::RegistrarCuadro()
{
    const double Ahora = FPlatformTime::Seconds();
    if ((SerieBanco>0 || !PrefijoMarcha.IsEmpty()) && CierreMedicion>=0.)
    {
        if (Ahora>=CierreMedicion && (EsperaImagen.IsEmpty() || IFileManager::Get().FileSize(*EsperaImagen)>0 ||
                                    Ahora>CierreMedicion+12.))
        {
            FPlatformMisc::RequestExit(false);
            CierreMedicion=-1.;
        }
        return;
    }
    if (Arranque < 0)
    {
        Arranque = Ahora + (SerieBanco>0 ? 5. : 0.);
        UltimoCuadro = Arranque;
    }
    if (Ahora<Arranque) return;
    const double Tiempo = Ahora-Arranque;
    if (Foto>=0)
    {
        const double Instante=bGuiando ? Guia.Tiempo : Tiempo;
        FString Nombre;
        const auto& Cruce=Calle->Umbrales();
        const auto Extremo=Guia.Cruce?Guia.Punto(Guia.Total()):SepGeo::Posicion{};
        const FVector Meta=Guia.Cruce?FVector(Extremo.X,Extremo.Y,0.):Guia.Porte ? Calle->Vecino(Sep::Sitio::Ines).Punto :
            (!bSubida && Calle->bLaboratorio && Cruce.Num()==4) ? (Cruce[1]+Cruce[2])*.5 :
            bSubida ? FVector(3987,-6007,0) : FVector(7550,33,0);
        if (Foto<6 && Instante>=Foto*15.)
        {
            Nombre=FString::Printf(TEXT("t%03d"),Foto*15);
            ++Foto;
        }
        else if ((Guia.DesdeMuseo || Guia.Cruce) && !bFotoRetorno && Cruce.Num()==4 && FVector::Dist2D(Pies(),(Cruce[1]+Cruce[2])*.5)<95.)
        {
            bFotoRetorno=true;
            Nombre=FString::Printf(TEXT("Carga_Azogue_%.2fs"),Instante);
        }
        else if (!bFotoMeta && !Calle->bBanco && FVector::Dist2D(Pies(),Meta)<(Guia.Porte ? 200. : 150.))
        {
            bFotoMeta=true;
            Nombre=FString::Printf(TEXT("%s_%.2fs"),Guia.Cruce ? TEXT("Fin_Azogue") : Guia.Porte ? TEXT("Porte") : bSubida ? TEXT("Alto") : TEXT("Azogue"),Instante);
        }
        else if (bSubida && bFotoMeta && !bFotoRetorno && FVector::Dist2D(Pies(),FVector(188.67,2121,0))<150.)
        {
            bFotoRetorno=true;
            Nombre=FString::Printf(TEXT("Regreso_%.2fs"),Instante);
        }
        if (!Nombre.IsEmpty())
        {
            if (SerieBanco>0)
            {
                Foto=-1;
                EsperaImagen=FPaths::ConvertRelativePathToFull(PrefijoBanco+TEXT(".png"));
                FScreenshotRequest::RequestScreenshot(EsperaImagen,false,false,false);
                CierreMedicion=Ahora+1.;
                return;
            }
            if (Calle->bBanco) Nombre=FString::Printf(TEXT("Banco_%02d_%02dh_"),Calle->Recurso,Calle->HoraBanco)+Nombre;
            const FString Ruta = FPaths::Combine(FPaths::ScreenShotDir(),
                FString::Printf(TEXT("Sepulveda_%s_%s_%s.png"),Calle->bBanco?TEXT("Recursos"):(bSubida?TEXT("Subida"):TEXT("Trigo")),
                                *Nombre,*FDateTime::UtcNow().ToString(TEXT("%Y%m%d_%H%M%S"))));
            FScreenshotRequest::RequestScreenshot(Ruta,true,false,false);
        }
        if (Guia.Cruce && bFotoMeta && bFotoRetorno) Foto=-1;
        if (Foto>=6 && (Calle->bBanco || (bFotoMeta && (!bSubida || bFotoRetorno)))) Foto=-1;
        return;
    }
    const double Ms = (Ahora-UltimoCuadro)*1000.;
    UltimoCuadro = Ahora;
    if (Ms<=0) return;
    Intervalos.Add(Ms);
    Posiciones.Add(Pies());
    OjosMedidos.Add(Camara->GetComponentLocation());
    const bool bConAnimal=!bSubida && !Calle->bBanco;
    MulasMedidas.Add(bConAnimal ? Calle->PuntoMula() : FVector::ZeroVector);
    Brazos.Emplace(BrazoReal,bPrimera ? 0. : Distancia+Seguimiento*102.-EncuadreDelPaso(Guia,bGuiando).Acortar(),Camara->FieldOfView);
    if (Tiempo<MedirDurante) return;
    MedirDurante = 0;
    const FString Directorio = FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Ensayos"));
    IFileManager::Get().MakeDirectory(*Directorio,true);
    const FString Codigo = FDateTime::UtcNow().ToString(TEXT("%Y%m%d_%H%M%S"));
    const FString Prefijo = SerieBanco>0 ? PrefijoBanco : !PrefijoMarcha.IsEmpty() ? PrefijoMarcha :
        FPaths::Combine(Directorio,TEXT("Sepulveda_")+Codigo);
    FString Serie=TEXT("i,ms,este_m,norte_m,cota_pies_m,camara_este_m,camara_norte_m,camara_cota_m,brazo_cm,objetivo_cm,fov_horizontal_grados,altura_ojo_m,ojo_mula_xy_m,ojo_mula_z_m\n");
    for (int32 I=0; I<Intervalos.Num(); ++I)
    {
        const FVector& Q=Posiciones[I];
        const FVector& O=OjosMedidos[I];
        const FVector& B=Brazos[I];
        // Consulta la rasante después de cerrar la ventana de medida.
        const FVector& Animal=MulasMedidas[I];
        const double SobreSuelo=(O.Z-Calle->Piso(O).Z)*.01;
        Serie+=FString::Printf(TEXT("%d,%.5f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f\n"),
            I,Intervalos[I],437250+Q.Y*.01,4572050+Q.X*.01,900+Q.Z*.01,
            437250+O.Y*.01,4572050+O.X*.01,900+O.Z*.01,B.X,B.Y,B.Z,SobreSuelo,
            bConAnimal?FVector::Dist2D(O,Animal)*.01:-1.,bConAnimal?(O.Z-Animal.Z)*.01:-1.);
    }
    const auto Res = SepMedir::Resumir(Intervalos.GetData(),Intervalos.Num());
    const FPlatformMemoryStats Mem = FPlatformMemory::GetStats();
    int32 Ancho=0,Alto=0;
    if (auto* PC = Cast<APlayerController>(GetController())) PC->GetViewportSize(Ancho,Alto);
    const FString Resumen = FString::Printf(
        TEXT("Intervalos entre ticks de juego. CPU y GPU por separado sin medir.\n")
        TEXT("Mapa %s, laboratorio %d, banco %d, subida %d, visor %d × %d, resolución interna sin medir.\n")
        TEXT("Recurso %d, hora de banco %d, patrón %d.\n")
        TEXT("Muestras %d, duración %.3f s, mediana %.3f ms, p95 %.3f ms, p99 %.3f ms, máximo %.3f ms.\n")
        TEXT("Por encima de 16,667 ms %.3f %%, por encima de 33,333 ms %.3f %%. Memoria física del proceso al terminar %.1f MiB.\n"),
        *GetWorld()->GetMapName(),int(Calle->bLaboratorio),int(Calle->bBanco),int(bSubida),Ancho,Alto,
        Calle->Recurso,Calle->HoraBanco,int(Calle->bPatron),
        Intervalos.Num(),Tiempo,Res.Mediana,Res.P95,Res.P99,Res.Maximo,Res.Exceso60,Res.Exceso30,
        double(Mem.UsedPhysical)/(1024.*1024.));
    const bool bSerie=FFileHelper::SaveStringToFile(Serie,*(Prefijo+TEXT(".csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    const bool bResumen=FFileHelper::SaveStringToFile(Resumen,*(Prefijo+TEXT(".txt")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    Avisar(bSerie && bResumen ? TEXT("Medición disponible en Saved/Ensayos.") : TEXT("No se pudo escribir la medición."));
    if (SerieBanco>0 || !PrefijoMarcha.IsEmpty()) CierreMedicion=FPlatformTime::Seconds()+.5;
}
