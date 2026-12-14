#include "Elvira.h"
#include "Calle.h"
#include "Interfaz.h"
#include "Nucleo/Guardar.h"
#include "Nucleo/Continuidad.h"
#include "Nucleo/Claves.h"
#include "Nucleo/Medicion.h"
#include "Nucleo/Camara.h"
#include "Nucleo/Ramal.h"
#include "HAL/PlatformTime.h"
#include "HAL/PlatformMemory.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/DateTime.h"
#include "UnrealClient.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundWaveProcedural.h"
#include "Components/CapsuleComponent.h"
#include "DrawDebugHelpers.h"
#include "Engine/LocalPlayer.h"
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

AElvira::AElvira()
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
    const auto Clave = [](const TCHAR* Nombre, FKey Defecto)
    {
        FString Personal;
        if (GConfig && GConfig->GetString(TEXT("Sepulveda.Teclas"), Nombre, Personal,GGameIni))
        {
            const FKey Otra{FName(*Personal)};
            if (Otra.IsValid()) return Otra;
        }
        return Defecto;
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
        Mandos->MapKey(A,Clave(Nombre,Tecla));
        if (Mando.IsValid()) Mandos->MapKey(A,Mando);
        Entrada->BindAction(A,ETriggerEvent::Started,this,&AElvira::Pulsar,Funcion);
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
    Boton(TEXT("Acercar"),B::Acercar,EKeys::MouseScrollUp,EKeys::Gamepad_DPad_Left);
    Boton(TEXT("Alejar"),B::Alejar,EKeys::MouseScrollDown,EKeys::Gamepad_DPad_Right);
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
    }
    else if (FParse::Param(Args,TEXT("Capturas"))) Foto=0;
    bool bLab = FParse::Param(Args,TEXT("Laboratorio")) || Mapa.Contains(TEXT("PasoLab"));
    int32 Recurso=-1,HoraBanco=9;
    FParse::Value(Args,TEXT("Recurso="),Recurso);
    FParse::Value(Args,TEXT("HoraSolar="),HoraBanco);
    if (Recurso<0 || Recurso>24) Recurso=-1;
    const bool bRecursos = Recurso>=0 || FParse::Param(Args,TEXT("Recursos")) || Mapa.Contains(TEXT("Recursos"));
    bBancoVacio = FParse::Param(Args,TEXT("Vacio")) || Mapa.Contains(TEXT("Vacio"));
    bSubida = !bRecursos && !bBancoVacio && (FParse::Param(Args,TEXT("Subida")) || Mapa.Contains(TEXT("Subida")));
    int32 Perfil = 1;
    FParse::Value(Args,TEXT("Perfil="),Perfil);
    Ranura = FString::Printf(TEXT("Trigo_%02d"),FMath::Clamp(Perfil,1,99));
    bEnsayoRuta = !bRecursos && !bBancoVacio && FParse::Param(Args,TEXT("EnsayoRuta"));
    int32 NumeroPunto=0;
    Sep::PuntoControl Ejemplo;
    const bool bPorte=FParse::Param(Args,TEXT("EnsayoPorte"));
    const bool bPunto=FParse::Value(Args,TEXT("Punto="),NumeroPunto);
    const bool bEjemplo=bPorte || bPunto;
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
    Calle = GetWorld()->SpawnActor<ACalle>();
    if (Calle)
    {
        Calle->Recurso=bBancoVacio ? -1 : Recurso;
        Calle->HoraBanco=FMath::Clamp(HoraBanco,0,23);
        Calle->bPatron=FParse::Param(Args,TEXT("Patron"));
    }
    if (!Calle || !Calle->Construir(bLab,bRecursos,bBancoVacio,bSubida))
    {
        GetCharacterMovement()->DisableMovement();
        Avisar(Calle ? Calle->Error : TEXT("No se pudo crear el escenario."),600);
        return;
    }
    bListo = true;
    if (Calle->bBanco) Estado.Minuto=Calle->HoraBanco*60;
    if (Calle->Recurso>=0) bBancoVacio=true;
    if (!Calle->bBanco && !FParse::Param(Args,TEXT("NoSound")))
    {
        Sonido.ConMusica=!FParse::Param(Args,TEXT("SinMusica"));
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
    if (bEjemplo)
    {
        Estado=Ejemplo.Caso;
        RestoReloj=Ejemplo.Fraccion;
        Distancia=float(Ejemplo.Distancia);
        Calle->SituarEjemplo(Ejemplo);
        if (bPorte) bGuiando=Calle->PrepararPorte(Guia,Ejemplo);
        const FVector Apoyo=Calle->Piso(FVector(Ejemplo.Pie.X,Ejemplo.Pie.Y,0));
        Colocar(Apoyo,FRotator(-FMath::RadiansToDegrees(Ejemplo.Inclinacion),
                               FMath::RadiansToDegrees(Ejemplo.Mirada),0));
        SetActorRotation(FRotator(0,FMath::RadiansToDegrees(Ejemplo.Rumbo),0));
    }
    else Colocar(P,FRotator(-12.9,Calle->bBanco ? 0. : (bSubida ? -65. : 59.59),0));
    if (bSubida) bTecnico = !bEnsayoRuta;
    if (bEnsayoRuta) bGuiando=Calle->PrepararGuia(Guia,bSubida,P);
    if (bGuardar && !FParse::Param(Args,TEXT("PartidaNueva")) &&
        UGameplayStatics::DoesSaveGameExist(Ranura,0))
    {
        if (!CargarPartida())
        {
            bGuardar = false;
            Avisar(TEXT("Guardado incompatible o dañado. Se conserva el original. Abre otro perfil para guardar."),12);
        }
    }
    else if (bPorte) Avisar(bGuiando ? TEXT("Porte al Trigo. Guía sin guardar. Interrumpe con WASD o Q.") :
                                      TEXT("No se pudo preparar el porte del segundo saco."),7);
    else if (bEjemplo) Avisar(FString::Printf(TEXT("Punto de prueba %d · E para interactuar. Guardado desactivado."),NumeroPunto),7);
    else if (bEnsayoRuta) Avisar(bGuiando ? TEXT("Recorrido guiado · WASD o Q para interrumpir. Partida sin guardar.") :
                                         TEXT("No se pudo preparar el recorrido. Revisa los ejes."),5);
    else if (bSubida) Avisar(TEXT("Prueba aislada · Subida El Salvador. Los peldaños están sin verificar."),9);
    else if (Calle->Recurso>=0) Avisar(FString::Printf(TEXT("Banco · pieza %02d · %02d h solares"),Calle->Recurso,Calle->HoraBanco),7);
    else if (Calle->bBanco) Avisar(bBancoVacio ? TEXT("Control vacío") : TEXT("Banco de recursos · escala y cámara"),7);
    else Avisar(TEXT("Sepúlveda de hoy. Una historia de 1300     ·     E  Interactuar     J  Diario     H  Ayuda"),9);

    ActualizarCamara();
    Calle->Actualizar(Estado,0,Pies(),GetActorRotation(),0,bTecnico);
    NotificarJornada();
}

void AElvira::Colocar(FVector Donde, FRotator Orientacion)
{
    GetCharacterMovement()->StopMovementImmediately();
    SetActorLocationAndRotation(Donde+FVector(0,0,88),FRotator(0,Orientacion.Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
    if (GetController()) GetController()->SetControlRotation(Orientacion);
    UltimoPiso = Donde;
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
    J.S1=FName(Lugares[int(Estado.Sacos[0])]);
    J.S2=FName(Lugares[int(Estado.Sacos[1])]);
    J.Pan=Estado.Pan();
    J.Cola=Estado.Cola();
    J.Abre=Estado.AbreHorno();
    J.Cierra=Estado.CierraHorno();
    return J;
}

TArray<FName> AElvira::AccionesDelDialogo() const
{
    TArray<FName> R;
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
bool AElvira::Menu() const { return bDiario || bMapa || bAyuda || Dialogo!=Sep::Sitio::Total; }

void AElvira::ProponerPaso(FVector Direccion,float Escala)
{
    if (Estado.Ramal)
    {
        const double Vel=GetVelocity().Size2D();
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
                Avisar(TEXT("La mula se detiene. Acércate a ella o suelta el ramal con F."),3);
            }
            return;
        }
    }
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

void AElvira::ActualizarCamara()
{
    Brazo->TargetArmLength = bPrimera ? 0.f : Distancia;
    if (bPrimera) Brazo->SocketOffset=FVector::ZeroVector;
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
    Seguimiento=SepVista::Amortiguar(Seguimiento,Estado.Ramal ? 1. : 0.,Dt,2.15);
    Brazo->TargetArmLength=float(Distancia+Seguimiento*102.);
    const FRotator R=GetControlRotation();
    const FVector Derecha=FRotationMatrix(R).GetUnitAxis(EAxis::Y);
    const FVector Fin=Pivote-R.Vector()*Brazo->TargetArmLength;
    const double Maximo=26.+118.*Seguimiento;
    double LateralLibre=0;
    // Si hay obstáculo, agotar primero el espacio lateral. El brazo comprueba después la distancia final.
    const bool bIzquierda=!Estado.Ramal && Calle->HombroIzquierdo(Pies(),FMath::DegreesToRadians(R.Yaw));
    const double Lados[3]={bIzquierda ? -32. : Maximo,bIzquierda ? -18. : Maximo*.6,bIzquierda ? 0. : Maximo*.3};
    for (const double Lado : Lados)
    {
        if (!GetWorld()->SweepTestByChannel(Pivote,Fin+Derecha*Lado,FQuat::Identity,ECC_Camera,
                FCollisionShape::MakeSphere(Brazo->ProbeSize),FCollisionQueryParams(NAME_None,false,this)))
        {
            LateralLibre=Lado;
            break;
        }
    }
    LadoCamara=SepVista::Amortiguar(LadoCamara,LateralLibre,Dt,bReducir ? 5. : 10.);
    Brazo->SocketOffset=FVector(0,LadoCamara,0);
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
    auto Lista = Calle->Cercanos(Pies(),FRotator(0,GetControlRotation().Yaw,0).Vector());
    if (Estado.Ramal && Lista.Num()>1) Lista.Remove(Sep::Sitio::Mula);
    VecinosCerca = Lista.Num();
    if (Lista.IsEmpty()) { Foco = Sep::Sitio::Total; bFocoManual = false; return; }
    const int32 I = Lista.IndexOfByKey(Foco);
    if (bSiguiente)
    {
        Foco = Lista[(I+1)%Lista.Num()];
        bFocoManual = true;
    }
    else if (I==INDEX_NONE || !bFocoManual)
    {
        Foco = Lista[0];
        bFocoManual = false;
    }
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
    bDiario = bMapa = bAyuda = bConfirmacion = false;
    Dialogo = Sep::Sitio::Total;
    Respuesta.Empty();
    Opciones.Reset();
}

FString AElvira::TituloAccion(Sep::Acto A) const
{
    using T = Sep::Acto;
    if (A==T::Recuperar && Estado.Cantidad(Sep::Ubicacion::Mula)) return TEXT("Volver junto a la mula cargada");
    if (A==T::Amanecer && !Estado.Abierta()) return TEXT("Descansar hasta las nueve");
    if (A==T::Aceptar) return Dialogo==Sep::Sitio::Ines ? TEXT("Cobrar el adelanto y aceptar el porte") : TEXT("Confirmar el turno del viaje");
    return Calle->Datos(A).Etiqueta;
}

bool AElvira::VolverALaMula()
{
    if (!Estado.Cantidad(Sep::Ubicacion::Mula)) return Calle->RecuperarMula(Pies());
    const FVector P = Calle->PuntoMula();
    if (FVector::Dist2D(P,Pies())<195 && Calle->Accesible(Pies(),Sep::Sitio::Mula)) return true;
    for (int32 I=0; I<24; ++I)
    {
        const double A = I*PI/6.;
        const FVector D(FMath::Cos(A),FMath::Sin(A),0);
        const FVector Sitio = Calle->Piso(P + D*(I<12 ? 155. : 210.));
        if (Calle->EnEscalera(Sitio) || !Calle->Transitable(Sitio,30) || !Calle->LibreDeActores(Sitio,30) ||
            !Calle->Visible(Sitio+FVector(0,0,90),P+FVector(0,0,90))) continue;
        Colocar(Sitio,FRotator(-10,(-D).Rotation().Yaw,0));
        return true;
    }
    return false;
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
    const S Lugar = Dialogo;
    const auto C = Calle->Contexto(Estado,Lugar);
    Sep::Estado Nuevo = Estado;
    if (!Sep::Aplicar(Nuevo,Lugar,A,C)) { RevisarOpciones(); return; }
    if ((A==T::Recuperar || A==T::PedirAyuda) && !VolverALaMula())
    {
        Respuesta = TEXT("No hay sitio seguro aquí. Aléjate de los escalones y vuelve a pedir ayuda.");
        return;
    }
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
        Resultado = Nuevo.Pacto ? TEXT("Inés recibe el segundo saco. Al alba hay pan y Martín conserva el porte. Sol te espera.") :
                                  TEXT("Los dos han vuelto para otra hornada. El adelanto de hoy sigue perdido.");
    const bool bNuevoDia = Nuevo.Dia!=Estado.Dia;
    const bool bCambiaEscena = Estado.Escena!=Nuevo.Escena;
    if (Nuevo.Tiempo!=Estado.Tiempo)
    {
        RestoReloj=0.;
        Calle->FraccionMinuto=0.f;
    }
    Estado = Nuevo;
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
    else if (bNuevoDia || A==T::Volver || A==T::Recuperar || A==T::PedirAyuda || A==T::Tomar || A==T::Soltar || A==T::Reunir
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

void AElvira::Pulsar(const FInputActionValue& Valor, EPulsoSep Tecla)
{
    if (!bListo) return;
    using B = EPulsoSep;
    using S = Sep::Sitio;
    using T = Sep::Acto;
    if (bGuiando)
    {
        TerminarGuia(SepGeo::ResultadoRuta::Interrumpido);
        if (Tecla==B::Salir) return;
    }
    if (Tecla==B::Texto) { TamTexto = TamTexto>1.3f ? 1.f : TamTexto+.2f; return; }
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
        if (bDiario && Tecla==B::Diario) Cerrar();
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
        case B::Accion: if (!bBancoVacio && !bSubida) Abrir(Foco); break;
        case B::Ciclar: if (!bSubida && !bBancoVacio) ActualizarFoco(true); break;
        case B::Diario: bDiario = !bSubida; break;
        case B::Descanso: if (!bBancoVacio && !bSubida) Abrir(S::Descanso); break;
        case B::Mapa: bMapa = true; break;
        case B::Ayuda: bAyuda = true; break;
        case B::Tecnico: bTecnico = !bTecnico; break;
        case B::Orto:
            if (Calle->AlternarOrto()) Avisar(Calle->bOrto ? TEXT("Referencia cenital PNOA · IGN, CC BY 4.0.") : TEXT("Superficie neutra."));
            else Avisar(TEXT("La ortofoto requiere generar M_Orto en el editor."));
            break;
        case B::Referencias:
            if (!Calle->bLaboratorio) Avisar(TEXT("Para comparar el vuelo de julio de 2023, activa el laboratorio con F6."));
            else if (!Calle->PuedeMostrar(Pies(),Calle->PuntoMula(),Calle->Referencias,(Calle->Referencias+1)%3))
                Avisar(TEXT("Un tronco o coche ocuparía el paso. Aleja primero a Elvira y a la mula."));
            else
            {
                Calle->MostrarReferencias((Calle->Referencias+1)%3);
                Avisar(Calle->Referencias==0 ? TEXT("PNOA 2023 · referencias de copas y vehículos ocultas.") :
                       Calle->Referencias==1 ? TEXT("PNOA 2023 · copas provisionales, con colisión de troncos.") :
                       TEXT("PNOA 2023 · copas y coches provisionales, con colisión."));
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
    const FRotator Mirada(-12.9,FMath::RadiansToDegrees(O.Mirada),0);
    if (GetController()) GetController()->SetControlRotation(FMath::RInterpConstantTo(GetControlRotation(),Mirada,Dt,235.f));
    if (O.Intensidad>0.) ProponerPaso(FVector(FMath::Cos(O.Rumbo),FMath::Sin(O.Rumbo),0.),float(O.Intensidad));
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
        Fin,bSubida?TEXT("Subida El Salvador"):Guia.Porte?TEXT("Segundo saco al Trigo"):TEXT("Trigo al Museo"),
        int(Calle->bLaboratorio),Guia.Tiempo,
        Guia.Estacion*.01,Guia.Total()*.01,int(Guia.Regreso),Guia.MayorDesvio*.01,Guia.Recogida,Guia.Suelta,
        437250+P.Y*.01,4572050+P.X*.01,900+P.Z*.01);
    const FString Carpeta=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Ensayos"));
    IFileManager::Get().MakeDirectory(*Carpeta,true);
    const FString Archivo=FPaths::Combine(Carpeta,TEXT("Recorrido_")+FDateTime::UtcNow().ToString(TEXT("%Y%m%d_%H%M%S"))+TEXT(".txt"));
    const bool bInforme=FFileHelper::SaveStringToFile(Registro,*Archivo,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    if (Guia.Porte && Motivo==R::Meta && bInforme)
    {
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
    if (!bListo) return;
    AdaptarVista(DeltaSeconds);
    if (Foto>=0 || MedirDurante>0) RegistrarCuadro();
    Duracion = FMath::Max(0.f,Duracion-DeltaSeconds);
    Mezclar();
    if (Menu()) return;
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
    GetCharacterMovement()->MaxWalkSpeed = bCorrer ? Tope : FMath::Min(Valores.Andar,Tope);
    if (FMath::Abs(P.X)>74400 || FMath::Abs(P.Y)>74400 || P.Z < -24000 ||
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
    NotificarJornada();
    if (!bSubida && !bBancoVacio) ActualizarFoco(false);
    if (bTecnico)
        DrawDebugCapsule(GetWorld(),GetActorLocation(),85,Valores.Radio,FQuat::Identity,FColor::Green,false,0,0,1.5f);
    if (Calle->bHayVano && !Calle->bLaboratorio && GetWorld()->GetTimeSeconds()>SiguienteAviso &&
        FVector::Dist2D(P,FVector(7550,33,0))<1400)
    {
        Avisar(TEXT("Parte_0591 bloquea el eje. F6 lejos del arco activa un vano de laboratorio sin verificar."),8);
        SiguienteAviso = GetWorld()->GetTimeSeconds()+25;
    }
    GrabarEn -= DeltaSeconds;
    if (bGuardar && GrabarEn<=0 && GetCharacterMovement()->IsMovingOnGround()) GuardarPartida(false);
}

bool AElvira::GuardarPartida(bool bManual)
{
    GrabarEn = 20;
    if (!bGuardar || !Calle)
    {
        if (bManual) Avisar(TEXT("Guardado desactivado en esta sesión."));
        return false;
    }
    auto* D = Cast<USepPartida>(UGameplayStatics::CreateSaveGameObject(USepPartida::StaticClass()));
    if (!D) return false;
    const auto Datos = Sep::Guardar(Estado);
    D->Registro.Append(Datos.data(),int32(Datos.size()));
    D->Pies = Pies();
    D->Mirada = GetControlRotation();
    D->Mula = Calle->PuntoMula();
    D->bLlegando = Calle->bLlegando;
    D->PasoLlegada = Calle->PasoLlegada;
    D->LadoMula = Calle->LadoMula;
    D->Paseo = Calle->Paseo;
    D->Reloj = RestoReloj;
    D->bLaboratorio = Calle->bLaboratorio;
    D->Referencias = Calle->Referencias;
    D->bReducirMovimiento = bReducir;
    D->Texto = TamTexto;
    D->Distancia = Distancia;
    const bool bOk = UGameplayStatics::SaveGameToSlot(D,Ranura,0);
    if (!bOk) Avisar(TEXT("No se pudo escribir el guardado."),9);
    else if (bManual) Avisar(TEXT("Partida guardada · ")+Ranura);
    return bOk;
}

bool AElvira::CargarPartida()
{
    if (!bGuardar || !Calle) return false;
    auto* D = Cast<USepPartida>(UGameplayStatics::LoadGameFromSlot(Ranura,0));
    Sep::Registro Datos{};
    if (!D || D->Version!=1 || D->Registro.Num()!=int32(Datos.size()) || D->Pies.ContainsNaN()
        || D->Mula.ContainsNaN() || D->Mirada.ContainsNaN() || !FMath::IsFinite(D->Distancia)
        || !FMath::IsFinite(D->Texto) || (D->bLaboratorio && !Calle->bHayVano)) return false;
    Sep::Estado Temporal;
    for (int32 I=0; I<D->Registro.Num(); ++I) Datos[I] = D->Registro[I];
    if (!Sep::Recuperar(Datos,Temporal)) return false;
    if (FMath::Abs(D->Pies.X)>74500 || FMath::Abs(D->Pies.Y)>74500 ||
        FMath::Abs(D->Mula.X)>74500 || FMath::Abs(D->Mula.Y)>74500) return false;
    if (!FMath::IsFinite(D->Reloj) || D->Reloj<0 || D->Reloj>=1 || !FMath::IsFinite(D->Paseo) ||
        D->Paseo<0 || D->Paseo>244 || D->LadoMula< -1 || D->LadoMula>1 || D->Referencias<0 || D->Referencias>2 || !FMath::IsFinite(D->PasoLlegada)
        || (D->bLlegando && (D->PasoLlegada<0 || D->PasoLlegada>60))) return false;
    const bool bAnterior = Calle->bLaboratorio;
    Calle->RestaurarCapa(D->bLaboratorio);
    const FVector Punto = Calle->Piso(D->Pies);
    const FVector Animal = Calle->Piso(D->Mula);
    if (FMath::Abs(Punto.Z-D->Pies.Z)>200 || FMath::Abs(Animal.Z-D->Mula.Z)>200)
    {
        Calle->RestaurarCapa(bAnterior);
        return false;
    }
    if (!D->bLaboratorio && Calle->PuedeMostrar(D->Pies,D->Mula,0,D->Referencias) &&
        (FParse::Param(FCommandLine::Get(),TEXT("Laboratorio")) ||
        GetWorld()->GetMapName().Contains(TEXT("PasoLab")))) Calle->RestaurarCapa(true);
    Estado = Temporal;
    JornadaComunicada=-1;
    Cerrar();
    Calle->ReponerMula(Animal,D->bLlegando);
    Calle->PasoLlegada = D->PasoLlegada;
    Calle->LadoMula = D->LadoMula;
    Calle->Paseo = D->Paseo;
    RestoReloj = D->Reloj;
    Calle->FraccionMinuto=float(RestoReloj);
    Colocar(Calle->Piso(Punto),D->Mirada);
    Calle->MostrarReferencias(D->Referencias);
    bReducir = D->bReducirMovimiento;
    TamTexto = FMath::Clamp(D->Texto,1.f,1.4f);
    Distancia = FMath::Clamp(D->Distancia,110.f,540.f);
    ActualizarCamara();
    Calle->Actualizar(Estado,0,Pies(),GetActorRotation(),0,bTecnico);
    NotificarJornada();
    if (Estado.Escena!=Sep::Espacio::Calle) Abrir(Sep::Sitio::Escena);
    Avisar(TEXT("Partida recuperada · ")+Ranura);
    return true;
}

void AElvira::Mezclar()
{
    if (!Pista || !Calle) return;
    const FVector P=Pies(), M=Calle->PuntoMula();
    const double Paso=FVector::Dist2D(P,PosicionAnterior)/100.;
    const double Casco=FVector::Dist2D(M,MulaAnterior)/100.;
    PosicionAnterior=P;
    MulaAnterior=M;
    Sonido.Situar(P.Z/100.,Paso<1.?Paso:0.,Casco<1.?Casco:0.,FVector::Dist2D(P,M)/100.,
                  Calle->EnEscalera(P),Estado.Escena==Sep::Espacio::Molino,
                  Calle->TipoSuelo(P),Calle->DistanciaRebano(P));
    SepAudio::Muestras PCM;
    for (int32 I=0; I<3 && Pista->GetAvailableAudioByteCount()<SepAudio::Bloque*4; ++I)
    {
        Sonido.Generar(PCM);
        Pista->QueueAudio(reinterpret_cast<const uint8*>(PCM.data()),int32(PCM.size()*sizeof(int16)));
    }
}

void AElvira::RegistrarCuadro()
{
    const double Ahora = FPlatformTime::Seconds();
    if (Arranque < 0)
    {
        Arranque = Ahora;
        UltimoCuadro = Ahora;
    }
    const double Tiempo = Ahora-Arranque;
    if (Foto>=0)
    {
        const double Instante=bGuiando ? Guia.Tiempo : Tiempo;
        FString Nombre;
        if (Foto<6 && Instante>=Foto*15.)
        {
            Nombre=FString::Printf(TEXT("t%03d"),Foto*15);
            ++Foto;
        }
        else if (!bFotoMeta && !Calle->bBanco && FVector::Dist2D(Pies(),
            bSubida ? FVector(3987,-6007,0) : FVector(7550,33,0))<150.)
        {
            bFotoMeta=true;
            Nombre=FString::Printf(TEXT("%s_%.2fs"),bSubida ? TEXT("Alto") : TEXT("Azogue"),Instante);
        }
        else if (bSubida && bFotoMeta && !bFotoRetorno && FVector::Dist2D(Pies(),FVector(188.67,2121,0))<150.)
        {
            bFotoRetorno=true;
            Nombre=FString::Printf(TEXT("Regreso_%.2fs"),Instante);
        }
        if (!Nombre.IsEmpty())
        {
            if (Calle->bBanco) Nombre=FString::Printf(TEXT("Banco_%02d_%02dh_"),Calle->Recurso,Calle->HoraBanco)+Nombre;
            const FString Ruta = FPaths::Combine(FPaths::ScreenShotDir(),
                FString::Printf(TEXT("Sepulveda_%s_%s_%s.png"),Calle->bBanco?TEXT("Recursos"):(bSubida?TEXT("Subida"):TEXT("Trigo")),
                                *Nombre,*FDateTime::UtcNow().ToString(TEXT("%Y%m%d_%H%M%S"))));
            FScreenshotRequest::RequestScreenshot(Ruta,true,false);
        }
        if (Foto>=6 && (Calle->bBanco || (bFotoMeta && (!bSubida || bFotoRetorno)))) Foto=-1;
        return;
    }
    const double Ms = (Ahora-UltimoCuadro)*1000.;
    UltimoCuadro = Ahora;
    if (Ms<=0) return;
    Intervalos.Add(Ms);
    Posiciones.Add(Pies());
    OjosMedidos.Add(Camara->GetComponentLocation());
    Brazos.Emplace(BrazoReal,Brazo->TargetArmLength,Camara->FieldOfView);
    if (Tiempo<MedirDurante) return;
    MedirDurante = 0;
    const FString Directorio = FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Ensayos"));
    IFileManager::Get().MakeDirectory(*Directorio,true);
    const FString Codigo = FDateTime::UtcNow().ToString(TEXT("%Y%m%d_%H%M%S"));
    const FString Prefijo = FPaths::Combine(Directorio,TEXT("Sepulveda_")+Codigo);
    FString Serie=TEXT("i,ms,este_m,norte_m,cota_pies_m,camara_este_m,camara_norte_m,camara_cota_m,brazo_cm,objetivo_cm,fov_horizontal_grados\n");
    for (int32 I=0; I<Intervalos.Num(); ++I)
    {
        const FVector& Q=Posiciones[I];
        const FVector& O=OjosMedidos[I];
        const FVector& B=Brazos[I];
        Serie+=FString::Printf(TEXT("%d,%.5f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f\n"),
            I,Intervalos[I],437250+Q.Y*.01,4572050+Q.X*.01,900+Q.Z*.01,
            437250+O.Y*.01,4572050+O.X*.01,900+O.Z*.01,B.X,B.Y,B.Z);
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
}
