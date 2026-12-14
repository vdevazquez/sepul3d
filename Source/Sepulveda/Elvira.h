#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/SaveGame.h"
#include "GameFramework/GameModeBase.h"
#include "Nucleo/Mision.h"
#include "Nucleo/Guia.h"
#include "Nucleo/Reguero.h"
#include "Nucleo/Tomas.h"
#include "Nucleo/Manuscrito.h"
#include "Nucleo/Lectura.h"
#include "Nucleo/Voces.h"
#include "Nucleo/Audio.h"
#include "Nucleo/Traslado.h"
#include "Elvira.generated.h"

class UCameraComponent;
class UStaticMesh;
class ACameraActor;
class UAudioComponent;
class USoundWaveProcedural;
class USpringArmComponent;
class UInputMappingContext;
class UInputAction;
class ACalle;
struct FInputActionValue;

USTRUCT(BlueprintType)
struct SEPULVEDA_API FJornadaSep
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 Dia=1;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 Minuto=540;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") FName Resolucion;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") FName Porte;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") FName Adelanto;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 ViajesDeElvira=0;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 ViajesDeMartin=1;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") bool bMartinConservaTrabajo=true;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") bool bSanchaConservaCliente=true;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") bool bMolinoActivo=false;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") bool bReparacionTardia=false;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 DiaDesenlace=0;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 DiaDevolucionTardia=0;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") bool bRecuperacionParcial=false;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") FName S1;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") FName S2;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 Pan=0;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 Cola=0;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 VocesEscuchadas=0;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") bool bOidoEnEstaHornada=false;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 Abre=0;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 Cierra=0;
};

USTRUCT()
struct SEPULVEDA_API FVecinoEnPaseoSep
{
    GENERATED_BODY()

    UPROPERTY(SaveGame) bool bPresente=false;
    UPROPERTY(SaveGame) FVector Posicion=FVector::ZeroVector;
    UPROPERTY(SaveGame) double Rumbo=0.;
};

// Espacio de persistencia sin referencias a actores. Se distinguen versión de la envoltura
// y del registro portable para poder migrarlas por separado.
UCLASS()
class SEPULVEDA_API USepPartida : public USaveGame
{
    GENERATED_BODY()
public:
    UPROPERTY(SaveGame) int32 Version = 1;
    UPROPERTY(SaveGame) int32 Plano = 1;
    UPROPERTY(SaveGame) TArray<int32> Registro;
    UPROPERTY(SaveGame) TArray<int32> OidoEnElTrigo;
    UPROPERTY(SaveGame) FVector Pies = FVector::ZeroVector;
    UPROPERTY(SaveGame) FVector Mula = FVector::ZeroVector;
    UPROPERTY(SaveGame) FRotator Mirada = FRotator::ZeroRotator;
    UPROPERTY(SaveGame) double GiroElvira = 0;
    UPROPERTY(SaveGame) double GiroMula = 0;
    UPROPERTY(SaveGame) bool bVistaOjos = false;
    UPROPERTY(SaveGame) bool bLlegando = true;
    UPROPERTY(SaveGame) double PasoLlegada = 0;
    UPROPERTY(SaveGame) int32 LadoMula = 0;
    UPROPERTY(SaveGame) TArray<double> Grano;
    UPROPERTY(SaveGame) FVector2D Impulso = FVector2D::ZeroVector;
    UPROPERTY(SaveGame) double Paseo = 0;
    UPROPERTY(SaveGame) bool bRondaLope = false;
    UPROPERTY(SaveGame) FVector PieLope = FVector::ZeroVector;
    UPROPERTY(SaveGame) double GiroLope = 0;
    UPROPERTY(SaveGame) TArray<FVecinoEnPaseoSep> Paseantes;
    UPROPERTY(SaveGame) double Reloj = 0;
    UPROPERTY(SaveGame) bool bLaboratorio = false;
    UPROPERTY(SaveGame) int32 Referencias = 1;
    UPROPERTY(SaveGame) bool bReducirMovimiento = false;
    UPROPERTY(SaveGame) float Texto = 1;
    UPROPERTY(SaveGame) float Distancia = 365;
};

enum class EPulsoSep : uint8
{
    Accion, Salir, Ciclar, Subir, Bajar, Diario, Descanso, Mapa, Guardar, Cargar,
    Tecnico, Orto, Laboratorio, Referencias, Reducir, Acercar, Alejar, Texto, Vista, Ayuda, Ramal,
    Izquierda, Derecha, PaginaAnterior, PaginaSiguiente, InicioLibro, FinLibro
};

UCLASS()
class SEPULVEDA_API AElvira : public ACharacter
{
    GENERATED_BODY()

public:
    AElvira(const FObjectInitializer& Inicializador);
    void ResolverTeclas(FString& Texto) const;
    // Opcionales, en centímetros y con pivote en el centro del aro. Sin
    // asignar se conserva la representación provisional de cada escena.
    UPROPERTY(EditDefaultsOnly,BlueprintReadOnly,Category="Sepulveda|Molino")
    TObjectPtr<UStaticMesh> AroCuentaValidado;
    UPROPERTY(EditDefaultsOnly,BlueprintReadOnly,Category="Sepulveda|Molino")
    TObjectPtr<UStaticMesh> AroMolinoValidado;
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* Componente) override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult) override;

    UFUNCTION(BlueprintPure, Category="Sepulveda")
    FJornadaSep ConsultarJornada() const;
    UFUNCTION(BlueprintPure, Category="Sepulveda")
    TArray<FName> AccionesDelDialogo() const;
    UFUNCTION(BlueprintImplementableEvent, Category="Sepulveda")
    void AlComenzarJornada(const FJornadaSep& Jornada);
    UFUNCTION(BlueprintImplementableEvent, Category="Sepulveda")
    void AlCambiarTurno(FName Persona, bool bPresente, const FString& Tarea);
    UFUNCTION(BlueprintPure, Category="Sepulveda")
    bool PuedeAtribuir() const;
    UFUNCTION(BlueprintPure, Category="Sepulveda")
    int32 SacosEntregados() const;
    UFUNCTION(BlueprintImplementableEvent, Category="Sepulveda")
    void AlActuar(FName Lugar, FName Accion, int32 Revision);

    const ACalle* Pueblo() const { return Calle; }
    const Sep::Estado& Caso() const { return Estado; }
    FVector Pies() const;
    SepLectura::Entorno ContextoDiario() const;
    bool Menu() const;
    bool PuedeGuardar() const { return bGuardar && !Maniobra.Activa(); }
    const SepPorte::Reserva& Traslado() const { return Maniobra; }
    SepLectura::Indice LecturaDiario;
    bool bMapaDesdeDiario = false;
    bool bLecturaConMando = false;
    SepFuero::Consulta ConsultaHistorica;
    FString Aviso;
    float Duracion = 0;
    float TamTexto = 1;
    bool bTecnico = false;
    bool bDiario = false;
    bool bMapa = false;
    bool bAyuda = false;
    bool bSubida = false;
    bool bPrimera = false;
    bool bListo = false;
    bool bConfirmacion = false;
    bool bReducir = false;
    int32 Indice = 0;
    int32 VecinosCerca = 0;
    int32 SerieBanco = 0;
    bool bVistas=false, bDetalleVista=false, bSerieVistas=false;
    int32 SerieVistas=0;
    FString EstadoVista;
    int32 FocoFila = -1;
    int32 DialogoFila = -1;
    int32 LineaFila = -1;
    bool RecuerdosFila(TArray<FString>& Dichos) const;
    Sep::Sitio Foco = Sep::Sitio::Total;
    Sep::Sitio Dialogo = Sep::Sitio::Total;
    TArray<Sep::Acto> Opciones;
    FString Respuesta;
    FString Ranura = TEXT("Trigo_01");
    FString TituloAccion(Sep::Acto A) const;

private:
    friend class UMovimientoElvira;
    UPROPERTY() TObjectPtr<ACameraActor> CamaraControl;
    TArray<SepVista::Toma> Estaciones;
    int32 VistaActual=0, UltimaVista=0, LuzVista=540;
    double ProximaVista=0.;
    FString CarpetaVistas, ArchivoVista, ListaVistas, FichaVista;
    bool IniciarVistas(const TCHAR* Comando);
    void FinVistas(bool bCompleta);
    void EnfocarVista();
    void RegistrarVista();
    void DejarVistas();
    UPROPERTY(VisibleAnywhere) TObjectPtr<USpringArmComponent> Brazo;
    UPROPERTY() TObjectPtr<UAudioComponent> Reproductor;
    UPROPERTY() TObjectPtr<USoundWaveProcedural> Pista;
    TArray<uint8> DatosVoces;
    SepAudio::Mezcla Sonido;
    FVector MulaAnterior = FVector::ZeroVector;
    void Mezclar();
    UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Camara;
    UPROPERTY() TObjectPtr<UInputMappingContext> Mandos;
    TMap<FString,FString> RotulosTeclas;
    UPROPERTY() TArray<TObjectPtr<UInputAction>> Entradas;
    UPROPERTY() TObjectPtr<ACalle> Calle;
    Sep::Estado Estado;
    SepVoces::Historia MemoriaFila;
    int32 JornadaComunicada=-1, HoraComunicada=-1, RevisionComunicada=-1, PresenciaComunicada=0;
    FString TareasComunicadas[7];
    void NotificarJornada();
    double RestoReloj = 0;
    float Distancia = 365;
    float SiguienteAviso = 0;
    double SiguienteAvisoRamal = 0;
    SepTrigo::Impulso ImpulsoGuardado;
    bool bCorrer = false;
    bool bGuardar = true;
    bool bBancoVacio = false;
    bool bFocoManual = false;
    int32 RevisionOferta = 0;
    float GrabarEn = 20;
    float MedirDurante = 0;
    int32 Foto = -1;
    double Arranque = -1;
    double UltimoCuadro = 0;
    TArray<double> Intervalos;
    TArray<FVector> Posiciones, OjosMedidos, Brazos, MulasMedidas;
    bool bFotoMeta = false;
    double CierreMedicion = -1.;
    FString PrefijoBanco, PrefijoMarcha, EsperaImagen;
    bool bFotoRetorno = false;
    bool bOcultaPorCercania = false;
    int32 AnchoVista = -1;
    int32 AltoVista = -1;
    double LadoCamara = 0;
    double RetomaLateral = 0;
    double Seguimiento = 0;
    double BrazoReal = 0;
    double LongitudUtil = -1.;
    double RumboAnterior = 0.;
    void AdaptarVista(float Dt);
    void RegistrarCuadro();
    SepGeo::Guia Guia;
    bool bGuiando = false;
    bool bEnsayoRuta = false;
    void SeguirGuia(float Dt);
    void TerminarGuia(SepGeo::ResultadoRuta Motivo);
    FVector UltimoPiso = FVector::ZeroVector;

    void ProponerPaso(FVector Direccion,float Escala);
    void Andar(const FInputActionValue& Valor);
    void Lateral(const FInputActionValue& Valor);
    void MirarX(const FInputActionValue& Valor);
    void MirarY(const FInputActionValue& Valor);
    void GirarX(const FInputActionValue& Valor);
    void GirarY(const FInputActionValue& Valor);
    void Correr();
    void Caminar();
    void Pulsar(const FInputActionValue& Valor, EPulsoSep Tecla, bool bDelMando);
    void ActualizarCamara();
    void ActualizarFoco(bool bSiguiente);
    void Abrir(Sep::Sitio Id);
    void AbrirFila(int32 Cliente);
    void EscucharFila();
    void RevisarOpciones();
    void Cerrar();
    SepPorte::Reserva Maniobra;
    Sep::Acto SinEspacio=Sep::Acto::Total;
    void CompletarAccion(Sep::Acto A,const Sep::Estado& Nuevo,bool bSujeta);
    void FinalizarManiobra(bool bCancelar);
    void Elegir(Sep::Acto A);
    void Avisar(FString Texto, float Segundos = 4);
    bool GuardarPartida(bool bManual);
    bool CargarPartida();
    bool Reunida() const;
    bool VolverALaMula();
    void Colocar(FVector Donde, FRotator Orientacion);
    UFUNCTION()
    void TrasMovimiento(float DeltaSegundos,FVector Anterior,FVector VelocidadPrevia);
};

UCLASS()
class SEPULVEDA_API ASepulvedaMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ASepulvedaMode();
    virtual void RestartPlayer(AController* NewPlayer) override;
};
