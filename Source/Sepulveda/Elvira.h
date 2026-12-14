#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/SaveGame.h"
#include "GameFramework/GameModeBase.h"
#include "Nucleo/Mision.h"
#include "Nucleo/Guia.h"
#include "Nucleo/Audio.h"
#include "Elvira.generated.h"

class UCameraComponent;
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
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") FName S1;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") FName S2;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 Pan=0;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 Cola=0;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 Abre=0;
    UPROPERTY(BlueprintReadOnly,Category="Sepulveda") int32 Cierra=0;
};

// Espacio de persistencia sin referencias a actores. Se distinguen versión de la envoltura
// y del registro portable para poder migrarlas por separado.
UCLASS()
class SEPULVEDA_API USepPartida : public USaveGame
{
    GENERATED_BODY()
public:
    UPROPERTY(SaveGame) int32 Version = 1;
    UPROPERTY(SaveGame) TArray<int32> Registro;
    UPROPERTY(SaveGame) FVector Pies = FVector::ZeroVector;
    UPROPERTY(SaveGame) FVector Mula = FVector::ZeroVector;
    UPROPERTY(SaveGame) FRotator Mirada = FRotator::ZeroRotator;
    UPROPERTY(SaveGame) bool bLlegando = true;
    UPROPERTY(SaveGame) double PasoLlegada = 0;
    UPROPERTY(SaveGame) int32 LadoMula = 0;
    UPROPERTY(SaveGame) double Paseo = 0;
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
    Tecnico, Orto, Laboratorio, Referencias, Reducir, Acercar, Alejar, Texto, Vista, Ayuda, Ramal
};

UCLASS()
class SEPULVEDA_API AElvira : public ACharacter
{
    GENERATED_BODY()

public:
    AElvira();
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* Componente) override;
    virtual void Tick(float DeltaSeconds) override;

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
    bool Menu() const;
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
    Sep::Sitio Foco = Sep::Sitio::Total;
    Sep::Sitio Dialogo = Sep::Sitio::Total;
    TArray<Sep::Acto> Opciones;
    FString Respuesta;
    FString Ranura = TEXT("Trigo_01");
    FString TituloAccion(Sep::Acto A) const;

private:
    UPROPERTY(VisibleAnywhere) TObjectPtr<USpringArmComponent> Brazo;
    UPROPERTY() TObjectPtr<UAudioComponent> Reproductor;
    UPROPERTY() TObjectPtr<USoundWaveProcedural> Pista;
    SepAudio::Mezcla Sonido;
    FVector PosicionAnterior = FVector::ZeroVector;
    FVector MulaAnterior = FVector::ZeroVector;
    void Mezclar();
    UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Camara;
    UPROPERTY() TObjectPtr<UInputMappingContext> Mandos;
    UPROPERTY() TArray<TObjectPtr<UInputAction>> Entradas;
    UPROPERTY() TObjectPtr<ACalle> Calle;
    Sep::Estado Estado;
    int32 JornadaComunicada=-1, HoraComunicada=-1, RevisionComunicada=-1, PresenciaComunicada=0;
    FString TareasComunicadas[7];
    void NotificarJornada();
    double RestoReloj = 0;
    float Distancia = 365;
    float SiguienteAviso = 0;
    double SiguienteAvisoRamal = 0;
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
    TArray<FVector> Posiciones, OjosMedidos, Brazos;
    bool bFotoMeta = false;
    bool bFotoRetorno = false;
    bool bOcultaPorCercania = false;
    int32 AnchoVista = -1;
    int32 AltoVista = -1;
    double LadoCamara = 0;
    double Seguimiento = 0;
    double BrazoReal = 0;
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
    void Pulsar(const FInputActionValue& Valor, EPulsoSep Tecla);
    void ActualizarCamara();
    void ActualizarFoco(bool bSiguiente);
    void Abrir(Sep::Sitio Id);
    void RevisarOpciones();
    void Cerrar();
    void Elegir(Sep::Acto A);
    void Avisar(FString Texto, float Segundos = 4);
    bool GuardarPartida(bool bManual);
    bool CargarPartida();
    bool VolverALaMula();
    void Colocar(FVector Donde, FRotator Orientacion);
};

UCLASS()
class SEPULVEDA_API ASepulvedaMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ASepulvedaMode();
    virtual void RestartPlayer(AController* NewPlayer) override;
};
