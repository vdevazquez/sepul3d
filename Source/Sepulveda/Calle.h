#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Nucleo/Mision.h"
#include "Nucleo/Puntos.h"
#include "Nucleo/Guia.h"
#include "Nucleo/Convivencia.h"
#include "Nucleo/Puerta.h"
#include "Nucleo/Enseres.h"
#include "Nucleo/Tomas.h"
#include "Nucleo/Audio.h"
#include "Nucleo/Animacion.h"
#include "Nucleo/Espera.h"
#include "Nucleo/Voces.h"
#include "Nucleo/Zancada.h"
#include "Nucleo/Contactos.h"
#include "Nucleo/Tejido.h"
#include "Nucleo/Obstaculo.h"
#include "Nucleo/Flanco.h"
#include "Nucleo/Cordon.h"
#include "Nucleo/Muestreo.h"
#include "Nucleo/Tabicas.h"
#include "Nucleo/Rotulo.h"
#include "Nucleo/Reguero.h"
#include "Nucleo/Ensamblaje.h"
#include "Nucleo/Cascos.h"
#include "Calle.generated.h"

class UProceduralMeshComponent;
class UStaticMesh;
class UStaticMeshComponent;
class UDirectionalLightComponent;
class USkyLightComponent;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UCapsuleComponent;
class ACameraActor;

struct FApoyoObjetoSep
{
    UProceduralMeshComponent* Malla=nullptr;
    int32 Modelo=0;
    TArray<FVector> Pos[3],Normales[3];
    FVector Altura[3];
    FRotator Giro[3];
    TArray<FVector2D> UV;
    TArray<FColor> Col;
};

struct FMarchaSep
{
    SepGeo::Ciclo Ciclo{};
    SepPaso::Zancada Paso;
    SepPaso::Vuelos Pisadas;
    FVector Impacto[2]{FVector::ZeroVector,FVector::ZeroVector};
    double Desnivel[2]{}, Rapidez=0.;
    UProceduralMeshComponent* Malla = nullptr;
    TArray<FVector> Inicial, NormalInicial, Deformada, Normales;
    TArray<FVector2D> UV, PatronTela, TramaTela;
    TArray<FColor> Colores;
    float Fase = 0;
    float Peso = 0;
    FVector Ancla = FVector::ZeroVector;
    FVector Anterior = FVector::ZeroVector;
    float Yaw = 0;
    bool bActualizada = false;
};

// La segunda sección usa puños articulados. La primera conserva el
// vestido de la marcha hasta volver al control de la jugadora.
struct FPrendaSep
{
    bool bCreada=false;
    TArray<FVector> Pos, Norm;
    TArray<FVector2D> UV, PatronTela, TramaTela;
    TArray<FColor> Colores;
    TArray<int32> Tri;
};

// Copia visual de la maniobra. Nunca sustituye los volúmenes del juego
// ni los datos persistidos de la partida. Se desecha al terminar o cancelar.
struct FTrasladoSep
{
    SepPorte::Disposicion Entorno;
    SepPorte::Camino Camino;
    SepPorte::PasoLateral Cesion;
    SepPorte::Encuadre Encuadre;
    SepPorte::Piezas Partes;
    SepPorte::Figura Figura;
    SepPorte::PlanoCamara Vista,Antes;
    SepPorte::Retirada Paso;
    SepPorte::Cascos Apoyos;
    FPrendaSep Abrigo;
    bool bRamal=false;
    double Ultimo=0.,Escuchado=0.;
    FTransform Raiz[3],Sacos[2];
    TArray<FVector> Forma[3],Normales[3];
    bool bVisible[2]{},bViandantes[2]{},bJugadora=false,bActivo=false;
    double Orientacion=0.;
};

struct FReferenciaSep
{
    UPrimitiveComponent* Volumen = nullptr;
    SepGeo::Obstaculo Planta;
};

struct FFirmeSep
{
    SepAudio::Piso Tipo = SepAudio::Piso::Neutro;
    TArray<FVector2D> Poligono;
};

struct FControlSep
{
    float Andar = 165, Correr = 420, Subir = 115, Bajar = 136, Ramal = 190, Cargada = 148;
    float Aceleracion = 520, Frenada = 840, Giro = 5.1f, Radio = 27.5f, RadioMula = 57;
    double GiroManual=5.55, AceleracionGiro=36.6;
    float Alcance = 265, Camara = 365, FOV = 56, Ojo = 165;
};

struct FVecinoSep
{
    USceneComponent* Raiz = nullptr; // Propiedad del actor mediante AddInstanceComponent.
    UCapsuleComponent* Volumen = nullptr;
    FString Nombre, Oficio, Tarea;
    FString Dialogo[6];
    int32 Abre = 0;
    int32 Cierra = 1440;
    FVector Punto = FVector::ZeroVector;
    FVector PuestoInicial = FVector::ZeroVector;
    bool bPresente = true;
};

struct FClienteSep
{
    FString Nombre, Oficio, Rasgo;
};

struct FReplicaSep
{
    FString Saludo, Pregunta, Respuesta;
};

struct FAccionSep
{
    FString Etiqueta;
    FString Respuesta;
};

struct FEjeSep
{
    bool bEscalera = false;
    TArray<FVector> Puntos;
};

UCLASS()
class SEPULVEDA_API ACalle : public AActor
{
    GENERATED_BODY()

public:
    ACalle();
    bool Construir(bool bConVano, bool bBancoRecursos, bool bVacio, bool bSoloSubida);
    bool bAislada = false;
    int32 Recurso = -1;
    int32 HoraBanco = 9;
    bool bPatron = false;
    bool bSinTejidos = false;
    bool bSinCaliza = false;
    bool bSinAdoquin = false;
    bool bSinAtlas = false;
    bool bAsfalto = false;
    UPROPERTY(Transient) TObjectPtr<UStaticMesh> AroCuenta;
    UPROPERTY(Transient) TObjectPtr<UStaticMesh> AroMolino;
    double Paseo = 0;
    float FraccionMinuto = 0;
    void Actualizar(Sep::Estado& Estado, float Dt, FVector Pies, FRotator Giro, double Rapidez, bool bGuias);
    double IniciarTraslado(const Sep::Estado& E,Sep::Acto Accion,double Aspecto,bool bQuieta,
                           FVector Pies,double RumboInicial);
    bool ValidarTraslado(FVector Pies,FVector& Destino,bool& bMover) const;
    void MostrarTraslado(double Tiempo);
    void RetirarTraslado();
    const SepPorte::PlanoCamara& VistaTraslado() const { return Traslado.Vista; }
    bool AlternarVano(FVector Pies, const Sep::Estado& E);
    bool AlternarOrto();
    bool bOrto = false;
    int32 Referencias = 1;
    void MostrarReferencias(int32 Modo);
    bool PuedeMostrar(FVector Pies, FVector Animal, int32 Actual, int32 Nuevo) const;
    bool RecuperarMula(FVector Pies,double Giro,bool bCargada,FVector& Destino);
    static bool CargarVoces(TArray<uint8>& DatosVoces);
    static bool CargarVistas(TArray<SepVista::Toma>& Vistas);
    void Contraste(bool bDetalle,int32 Minuto);
    SepAudio::Entorno Escuchar(const Sep::Estado& E,FVector Pies) const;
    void RestaurarCapa(bool bConVano) { MostrarCapa(bConVano); }
    bool PuedeConmutar(FVector Pies, FVector Animal,int32 Modo) const;
    bool AjustarPuerta(FVector& Pies,double Radio,bool bAntigua) const;
    void OcultarFigura(bool bOculta);
    void ProtegerLente(FVector Ojo,const Sep::Estado& E);
    const TArray<FEjeSep>& Rutas() const { return Ejes; }
    const TArray<FVector>& Planta() const { return Lineas; }
    const TArray<FVector>& Umbrales() const { return PasoAzogue; }
    static bool LeerEjemplo(int32 Numero, Sep::PuntoControl& DatosPunto);
    void ReponerMula(FVector Pos, bool bEnCamino);
    void SituarEjemplo(const Sep::PuntoControl& DatosPunto);
    bool PrepararPorte(SepGeo::Guia& Guia, Sep::PuntoControl& DatosPunto,bool bRetorno,int SentidoCruce) const;
    bool PrepararGuia(SepGeo::Guia& Guia, bool bSubida);
    FVector Piso(FVector Pos, bool bForzarEstudio=false) const;
    bool MedirPiso(FVector Pos,FVector& Apoyo,bool bForzarEstudio=false) const;
    bool Visible(FVector A, FVector B) const;
    bool EnEscalera(FVector Pies) const;
    SepAudio::Piso TipoSuelo(FVector Pies) const;
    void EscucharPisada(SepAudio::Mezcla& Sonido);
    double DistanciaRebano(FVector Pies) const;
    bool Transitable(FVector Pos, double Radio) const;
    bool LibreDeActores(FVector Pos,double Radio,const UCapsuleComponent* Ignorar=nullptr) const;
    bool RamalLibre(FVector Animal,FVector Pie,float Radio=6.f) const;
    bool DentroDelCierre(FVector Pies,FVector Animal) const;
    bool AfectaPretil(FVector Pies,FVector Animal,bool bRamal) const;
    bool AjustarPretil(FVector& Pie,FVector& Animal,bool bRamal,int32 PlanoGuardado) const;
    bool AjustarCierre(FVector& Pie,FVector& Animal,bool bRamal) const;
    bool AjustarSoportal(FVector& Pie,FVector& Animal,double& Giro,bool bRamal,int32 PlanoGuardado,bool& bCambio) const;
    bool AfectaLevante(FVector Pie,FVector Animal,double Giro,bool bRamal) const;
    bool AjustarLevante(FVector& Pie,FVector& Animal,double& Giro,bool bRamal,int32 PlanoGuardado,bool& bCambio) const;
    bool AfectaMuretes(FVector Pie,FVector Animal,double Giro,bool bRamal) const;
    bool AjustarMuretes(FVector& Pie,FVector& Animal,double& Giro,bool bRamal,int32 PlanoGuardado,bool& bCambio) const;
    bool AfectaFernan(FVector Pie,FVector Animal,double Giro,bool bRamal) const;
    bool AjustarFernan(FVector& Pie,FVector& Animal,double& Giro,bool bRamal,int32 PlanoGuardado,bool& bCambio) const;
    bool AplicarRescate(FVector& Pie,FVector& Animal,double& Giro,bool bRamal,SepGeo::Posicion A,SepGeo::Posicion B,double Angulo,bool bPeldanos=false) const;
    bool AjustarMuebles(FVector& Pie,FVector& Animal,bool bRamal) const;
    bool HombroIzquierdo(FVector Pie,double Giro) const;
    bool Accesible(FVector Pies, Sep::Sitio Id) const;
    bool NombreVisible(FVector Origen, Sep::Sitio Id, const AActor* Interprete,int32 Cliente=-1) const;
    Sep::Contexto Contexto(const Sep::Estado& E, Sep::Sitio Id) const;
    bool AccesibleFila(const Sep::Estado& E,FVector Pies,int32 I) const;
    TArray<int32> Cercanos(const Sep::Estado& E,FVector Pies, FVector Frente) const;
    const FClienteSep& ClienteEn(int32 I) const {return Clientes[I];}
    const FReplicaSep& ReplicaEn(int32 K) const {return Replicas[K];}
    FString Texto(const Sep::Estado& E, Sep::Sitio Id) const;
    FString Nombre(Sep::Sitio Id) const;
    FString Tarea(const Sep::Estado& E, Sep::Sitio Id) const;
    const FAccionSep& Datos(Sep::Acto A) const { return Acciones[int(A)]; }
    const FVecinoSep& Vecino(Sep::Sitio Id) const { return Gente[Sep::Id(Id)]; }
    FVector Inicio = FVector::ZeroVector;
    SepGeo::Cuello PerfilMula(FVector Pie) const;
    FVector PuntoMula() const { return Gente[Sep::Id(Sep::Sitio::Mula)].Punto; }
    bool EnRonda() const { return bRondaActiva; }
    bool RondaValida(FVector Pos,double Giro,FVector Pies,FVector Animal);
    void RestaurarRonda(bool bActiva,FVector Pos,double Giro);
    SepCalle::Caminante Paseante(int32 I) const;
    void ReponerPaseante(int32 I,SepCalle::Caminante Persona,FVector Pies,FVector Animal);
    bool IniciarEntrada(FVector& Pie);
    bool LeerReguero(int32 Version,const TArray<double>& Datos,SepTrigo::Rastro& Resultado) const;
    void ReponerReguero(const SepTrigo::Rastro& Nuevo);
    SepTrigo::Rastro Reguero;
    bool bLlegando = true;
    double PasoLlegada = 0;
    int32 LadoMula = 0;
    bool bLaboratorio = false;
    bool bBanco = false;
    bool bHayVano = false;
    FString Error;
    FControlSep Control;
    AActor* CamaraRelato(Sep::Espacio Escena) const;

private:
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Terreno;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> CentroRef;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> CentroLab;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> BordeLab;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Masas;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Pieza;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Vano;
    UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Estudios;
    TArray<uint32> GruposVisuales;
    TArray<SepRotulo::Grupo> SectoresRotulos;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Originales;
    UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Mobiliario;
    UPROPERTY() TObjectPtr<UStaticMesh> Caja;
    UPROPERTY() TObjectPtr<UMaterialInterface> MaterialVertices;
    UPROPERTY() TObjectPtr<UMaterialInterface> MaterialTejido;
    UPROPERTY() TObjectPtr<UStaticMesh> Barril;
    UPROPERTY() TObjectPtr<UMaterialInterface> Material;
    UPROPERTY() TMap<int32, TObjectPtr<UMaterialInstanceDynamic>> Colores;
    UPROPERTY() TObjectPtr<UDirectionalLightComponent> Sol;
    UPROPERTY() TObjectPtr<USkyLightComponent> Cielo;

    TArray<FVecinoSep> Gente;
    TArray<FAccionSep> Acciones;
    TArray<FEjeSep> Ejes;
    TArray<FReferenciaSep> Vuelo;
    TArray<FFirmeSep> Suelos;
    TArray<FVector> Lineas;
    TArray<FVector> Trigo, Recorrido, Cuesta;
    TArray<double> Abscisas, AbscisasLab;
    TArray<FVector> RecorridoLab, PasoAzogue;
    SepGeo::Puerta ColisionPuerta;
    SepGeo::Linderos ParedesMula;
    SepGeo::Muestreo SondaLaboratorio;
    SepGeo::MuestreoReferencia SondaOriginal;
    double DesvioPaso=0.;
    TArray<USceneComponent*> Rastro;
    TArray<FApoyoObjetoSep> ObjetosDeSuelo;
    void AsentarObjetos(USceneComponent* Solo=nullptr);
    void DisponerGrano(int32 I,FVector Pos);
    void MostrarGrano(FVector Pie);
    void AnimarGranos();
    int32 Depositados=0;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Semillas;
    FVector BaseLope = FVector::ZeroVector;
    bool bRondaActiva = false;
    SepCalle::Ronda IdaYVuelta;
    FVector PieAnterior=FVector::ZeroVector;
    UCapsuleComponent* VolumenVecino[2]{};
    USceneComponent* Viandantes[2]{};
    FMarchaSep MarchaLope, PasoVecino[2];
    FVector PuntoRuta(double Metros) const;
    void Pasear(Sep::Estado& E, float Dt, FVector Pies);
    void OrientarPersonas(float Dt, FVector Pies);
    FClienteSep Clientes[7];
    FReplicaSep Replicas[21];
    bool LeerClientes();
    TArray<USceneComponent*> Fila;
    FMarchaSep Posturas[7];
    SepEspera::Reloj RelojesFila[7];
    SepEspera::Calce ApoyosFila[7][2];
    void AnimarFila(float Dt,FVector Pies);
    TArray<FVector> InicioClientes;
    TArray<SepGeo::HuellaMueble> HuellasMuebles;
    TArray<USceneComponent*> Pan;
    TArray<UCapsuleComponent*> CuerposFila, Cuerpos;
    USceneComponent* Sacos[2]{};
    USceneComponent* LonaRecogida = nullptr;
    UPROPERTY() TObjectPtr<ACameraActor> VistaHorno;
    UPROPERTY() TObjectPtr<ACameraActor> VistaMolino;
    TArray<uint8> BytesModelos, BytesCiclos, BytesHilos;
    TArray<SepTejido::Pieza> Tejidos;
    TArray<SepGeo::Visual> Modelos;
    FMarchaSep Marcha, Trote;
    FTrasladoSep Traslado;
    double CotaTraslado(SepGeo::Posicion Punto) const;
    bool LimiteTraslado(SepGeo::Posicion Punto,double Radio,bool bVista) const;
    TArray<UStaticMeshComponent*> Ramal;
    SepCordon::Cabo GestoRamal;
    void DibujarRamal(const Sep::Estado& E,float Dt,double Rapidez);
    USceneComponent* Lona = nullptr;
    USceneComponent* Jugadora = nullptr;
    USceneComponent* Puesto = nullptr;
    USceneComponent* Carro = nullptr;
    int32 UltimaLuz = -1;
    int32 UltimoMinuto = -1;
    bool LeerTablas();
    bool CrearRelieve();
    SepTabicas::Contacto AlturasBota;
    bool CrearBorde(TArray<uint8>& Omitidas,const SepTabicas::Presentacion& Escalones);
    void VerTabicas(bool bDetalle);
    double PisoVisible(SepGeo::Posicion Q) const;
    bool CrearEnsayos();
    bool bFachadas = false;
    void Iluminar(int32 Minuto);
    void MostrarCapa(bool bConVano);
    bool CrearPersonajes();
    UProceduralMeshComponent* Figura(USceneComponent* Padre, int32 Modelo, FMarchaSep* Movimiento = nullptr);
    void Animar(FMarchaSep& M, float Dt, double Velocidad);
    UCapsuleComponent* Cuerpo(USceneComponent* Padre, float Radio, float Semialto);
    void ActualizarMula(Sep::Estado& E,float Dt,FVector Pies,double Rapidez);
    bool Acomodar(FVector Origen, FVector Pies, UCapsuleComponent* Volumen, USceneComponent* Raiz, bool bReiniciar, FVector* SoloDestino=nullptr);
    void ActualizarPuesto(const Sep::Estado& E,FVector Pies);
    bool TramoMula(FVector A, FVector B) const;
    UMaterialInterface* Tinte(int32 Color);
    USceneComponent* Grupo(FVector Punto);
    UStaticMeshComponent* Forma(USceneComponent* Padre, UStaticMesh* Malla, FVector Pos,
                                FVector Tam, int32 Color, FRotator Giro = FRotator::ZeroRotator);
};
