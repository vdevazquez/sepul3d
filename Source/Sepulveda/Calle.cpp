#include "Calle.h"

#include "Nucleo/Claves.h"
#include "Nucleo/Malla.h"
#include "Nucleo/Ensayo.h"
#include "Nucleo/Relieve.h"
#include "Nucleo/Borde.h"
#include "Nucleo/Llegada.h"
#include "Nucleo/Ramal.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/BoxComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "DrawDebugHelpers.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
    FString RutaDatos(const TCHAR* Nombre)
    {
        return FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Datos"), Nombre);
    }
    template<typename T>
    bool LeerJSON(const TCHAR* Nombre, T& Salida)
    {
        FString Texto;
        if (!FFileHelper::LoadFileToString(Texto, *RutaDatos(Nombre))) return false;
        const TSharedRef<TJsonReader<>> Lector = TJsonReaderFactory<>::Create(Texto);
        return FJsonSerializer::Deserialize(Lector, Salida);
    }

    struct FSeccionSep
    {
        TArray<FVector> Pos, Norm;
        TArray<int32> Tri;
        TArray<FVector2D> UV;
        TArray<FColor> Col;
        TArray<FProcMeshTangent> Tang;

        void Agregar(const SepGeo::Bloque& B)
        {
            const int32 Base = Pos.Num();
            if (B.Id == -1)
            {
                Pos.Reserve(B.N);
                Norm.Init(FVector::ZeroVector, B.N);
                UV.Reserve(B.N);
                for (uint32 V = 0; V < B.N; ++V)
                {
                    const auto P = B.Vertice(V);
                    Pos.Emplace(P.X, P.Y, P.Z);
                    UV.Emplace(0.5 + P.Y / 150000., 0.5 - P.X / 150000.);
                }
            }
            for (uint32 I = 0; I < B.Tri * 3; I += 3)
            {
                const int32 A = B.Indice(I), C = B.Indice(I+1), D = B.Indice(I+2);
                if (B.Id == -1)
                {
                    const FVector N = FVector::CrossProduct(Pos[D]-Pos[A], Pos[C]-Pos[A]);
                    Norm[A] += N; Norm[C] += N; Norm[D] += N;
                    Tri.Add(Base+A); Tri.Add(Base+C); Tri.Add(Base+D);
                }
                else
                {
                    const auto Pa = B.Vertice(A), Pc = B.Vertice(C), Pd = B.Vertice(D);
                    const FVector Va(Pa.X,Pa.Y,Pa.Z), Vc(Pc.X,Pc.Y,Pc.Z), Vd(Pd.X,Pd.Y,Pd.Z);
                    // El cambio ENU->NEU invierte la orientación. UE usa cara vista horaria.
                    const FVector N = FVector::CrossProduct(Vd-Va, Vc-Va).GetSafeNormal();
                    if (N.IsNearlyZero()) continue;
                    for (const FVector& V : {Va,Vc,Vd})
                    {
                        Tri.Add(Pos.Add(V));
                        Norm.Add(N);
                        UV.Emplace(FMath::Abs(N.X) > .5 ? V.Y / 100 : V.X / 100,
                                   FMath::Abs(N.Z) > .5 ? V.Y / 100 : -V.Z / 100);
                    }
                }
            }
            if (B.Id == -1) for (FVector& N : Norm) N.Normalize();
        }
        void Crear(UProceduralMeshComponent* M, UMaterialInterface* Mat, int32 Seccion=0)
        {
            if (Pos.IsEmpty()) return;
            M->bUseAsyncCooking = false;
            M->bUseComplexAsSimpleCollision = true;
            M->SetCollisionProfileName(TEXT("BlockAll"));
            M->SetCanEverAffectNavigation(false);
            M->CreateMeshSection(Seccion, Pos, Tri, Norm, UV, Col, Tang, true);
            M->SetMaterial(Seccion,Mat);
        }
    };
}

ACalle::ACalle()
{
    PrimaryActorTick.bCanEverTick = false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("OrigenUTM")));
    Terreno = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("MDT05"));
    CentroRef = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("MDT05Centro"));
    CentroLab = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("LiDAR2025"));
    BordeLab = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("BordeBarbacana"));
    Masas = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Catastro"));
    Pieza = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Parte0591"));
    Vano = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Ensayo0591"));
    Originales = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("PartesDeEstudio"));
    for (UProceduralMeshComponent* M : {Terreno.Get(),CentroRef.Get(),CentroLab.Get(),BordeLab.Get(),Masas.Get(),Pieza.Get(),Vano.Get(),Originales.Get()})
        M->SetupAttachment(GetRootComponent());

    Sol = CreateDefaultSubobject<UDirectionalLightComponent>(TEXT("LuzSolar"));
    Sol->SetupAttachment(GetRootComponent());
    Sol->SetMobility(EComponentMobility::Movable);
    Sol->SetAtmosphereSunLight(true);
    USkyAtmosphereComponent* Atmosfera = CreateDefaultSubobject<USkyAtmosphereComponent>(TEXT("Atmosfera"));
    Atmosfera->SetupAttachment(GetRootComponent());
    Cielo = CreateDefaultSubobject<USkyLightComponent>(TEXT("Cielo"));
    Cielo->SetupAttachment(GetRootComponent());
    Cielo->SetMobility(EComponentMobility::Movable);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Mat(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    Caja = Cube.Object;
    Barril = Cylinder.Object;
    Material = Mat.Object;
}

UMaterialInterface* ACalle::Tinte(int32 Color)
{
    if (const auto* Ptr = Colores.Find(Color)) return Ptr->Get();
    UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Material,this);
    if (!M) return Material;
    const FColor RGB(uint8(Color >> 16), uint8(Color >> 8), uint8(Color));
    M->SetVectorParameterValue(TEXT("Color"), FLinearColor::FromSRGBColor(RGB));
    Colores.Add(Color,M);
    return M;
}

bool ACalle::CrearBorde(TArray<uint8>& Omitidas)
{
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes,*RutaDatos(TEXT("Borde.spl")))) return false;
    SepGeo::Parche B;
    Omitidas.SetNumUninitialized(SepGeo::CeldasLab);
    if (!SepGeo::LeerBorde(Bytes.GetData(),Bytes.Num(),Omitidas.GetData(),Omitidas.Num(),B)) return false;
    FSeccionSep Partes[3];
    for (uint32 I=0; I<B.Tri; ++I)
    {
        FSeccionSep& S=Partes[B.Indice(I,3)];
        FVector P[3];
        for (uint32 J=0; J<3; ++J)
        {
            const auto Q=B.Vertice(B.Indice(I,J));
            P[J]=FVector(Q.X,Q.Y,Q.Z);
        }
        const FVector N=FVector::CrossProduct(P[2]-P[0],P[1]-P[0]).GetSafeNormal();
        if (N.IsNearlyZero()) return false;
        for (const FVector& V : P)
        {
            S.Tri.Add(S.Pos.Add(V));
            S.Norm.Add(N);
            S.UV.Emplace(.5+V.Y/150000.,.5-V.X/150000.);
        }
    }
    Partes[0].Crear(BordeLab,Tinte(0x88867b),0);
    Partes[1].Crear(BordeLab,Tinte(0xb9ac94),1);
    Partes[2].Crear(BordeLab,Tinte(0xad9f85),2);
    return true;
}

bool ACalle::CrearRelieve()
{
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes,*RutaDatos(TEXT("Maqueta.spl")))) return false;
    FSeccionSep Suelo, Referencia, Laboratorio, Edificios, Azogue, Ensayo, Sustituidas;
    TArray<uint8> SueloNube;
    if (!FFileHelper::LoadFileToArray(SueloNube,*RutaDatos(TEXT("Suelo2025.spl")))) return false;
    TArray<uint8> Omitidas;
    if (!CrearBorde(Omitidas)) return false;
    bool bCentroLeido = false;
    TArray<TSharedPtr<FJsonValue>> Lista;
    if (!LeerJSON(TEXT("Sustituidas.json"),Lista)) return false;
    TSet<int32> EstudiosActivos;
    for (const auto& Valor : Lista)
    {
        const int32 Id=int32(Valor->AsNumber());
        if (Id<0 || Id>1122 || Id==591) return false;
        EstudiosActivos.Add(Id);
    }
    const bool bLeida = SepGeo::Leer(Bytes.GetData(), Bytes.Num(), [&](const SepGeo::Bloque& B)
    {
        if (B.Id == -1)
        {
            Suelo.Agregar(B);
            for (int32 I=0; I<Suelo.Pos.Num(); ++I)
            {
                if (!SepGeo::Central(I)) continue;
                Referencia.Pos.Add(Suelo.Pos[I]);
                Referencia.Norm.Add(Suelo.Norm[I]);
                Referencia.UV.Add(Suelo.UV[I]);
            }
            TArray<int32> Exterior;
            Exterior.Reserve(Suelo.Tri.Num());
            for (int32 I=0; I<Suelo.Tri.Num(); I+=3)
            {
                const int32 A=Suelo.Tri[I], C=Suelo.Tri[I+1], D=Suelo.Tri[I+2];
                if (SepGeo::Central(A) && SepGeo::Central(C) && SepGeo::Central(D))
                {
                    Referencia.Tri.Add(SepGeo::Local(A));
                    Referencia.Tri.Add(SepGeo::Local(C));
                    Referencia.Tri.Add(SepGeo::Local(D));
                }
                else { Exterior.Add(A); Exterior.Add(C); Exterior.Add(D); }
            }
            Suelo.Tri=MoveTemp(Exterior);
            Laboratorio.Pos.Reserve(SepGeo::LadoLab*SepGeo::LadoLab);
            Laboratorio.UV.Reserve(SepGeo::LadoLab*SepGeo::LadoLab);
            Laboratorio.Norm.Reserve(SepGeo::LadoLab*SepGeo::LadoLab);
            Laboratorio.Tri.Reserve(6*(SepGeo::LadoLab-1)*(SepGeo::LadoLab-1));
            bCentroLeido=SepGeo::Interpolar(SueloNube.GetData(),SueloNube.Num(),[&](SepGeo::Posicion P)
            {
                Laboratorio.Pos.Emplace(P.X,P.Y,P.Z);
                Laboratorio.UV.Emplace(.5+P.Y/150000.,.5-P.X/150000.);
                Laboratorio.Norm.Add(FVector::ZeroVector);
            },[&](int32 A,int32 C,int32 D)
            {
                const FVector N=FVector::CrossProduct(Laboratorio.Pos[D]-Laboratorio.Pos[A],Laboratorio.Pos[C]-Laboratorio.Pos[A]);
                Laboratorio.Norm[A]+=N; Laboratorio.Norm[C]+=N; Laboratorio.Norm[D]+=N;
                Laboratorio.Tri.Add(A); Laboratorio.Tri.Add(C); Laboratorio.Tri.Add(D);
            },Omitidas.GetData());
            for (FVector& N : Laboratorio.Norm) N.Normalize();
        }
        else if (B.Id == -2) Ensayo.Agregar(B);
        else if (B.Id == 591) Azogue.Agregar(B);
        else if (EstudiosActivos.Contains(B.Id)) Sustituidas.Agregar(B);
        else Edificios.Agregar(B);
        if (B.Id<0) return;
        // Cada triángulo de muro con dos vértices en la base aporta un único segmento.
        for (uint32 I=0; I<B.Tri*3; I+=3)
        {
            for (uint32 J=0; J<3; ++J)
            {
                const auto A = B.Vertice(B.Indice(I+J));
                const auto D = B.Vertice(B.Indice(I+(J+1)%3));
                const auto C = B.Vertice(B.Indice(I+(J+2)%3));
                if (A.Z==D.Z && A.Z<C.Z && FMath::Abs(A.X-2800)<14500 && FMath::Abs(A.Y-1300)<16500)
                {
                    Lineas.Emplace(A.X,A.Y,A.Z);
                    Lineas.Emplace(D.X,D.Y,D.Z);
                }
            }
        }
    });
    if (!bLeida || !bCentroLeido) return false;
    Suelo.Crear(Terreno,Tinte(0x88867b));
    Referencia.Crear(CentroRef,Tinte(0x88867b));
    Laboratorio.Crear(CentroLab,Tinte(0x88867b));
    Edificios.Crear(Masas,Tinte(0xd8cdb5));
    Azogue.Crear(Pieza,Tinte(0xcbbca3));
    Sustituidas.Crear(Originales,Tinte(0xd8cdb5));
    Ensayo.Crear(Vano,Tinte(0x738a99));
    bHayVano = !Ensayo.Pos.IsEmpty();
    return true;
}

void ACalle::MostrarCapa(bool bConVano)
{
    bLaboratorio = bConVano && bHayVano;
    CentroRef->SetVisibility(!bLaboratorio);
    CentroRef->SetCollisionEnabled(bLaboratorio ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics);
    BordeLab->SetVisibility(bLaboratorio);
    BordeLab->SetCollisionEnabled(bLaboratorio ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
    CentroLab->SetVisibility(bLaboratorio);
    CentroLab->SetCollisionEnabled(bLaboratorio ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
    Pieza->SetVisibility(!bLaboratorio);
    Pieza->SetCollisionEnabled(bLaboratorio ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics);
    // En los estudios solo cambia el aspecto. El único cambio de paso es el vano de 0591.
    Originales->SetVisibility(!bLaboratorio || !bFachadas);
    MostrarReferencias(Referencias);
    Vano->SetVisibility(bLaboratorio && !bFachadas);
    for (const auto& Objeto : Mobiliario)
    {
        Objeto->SetCollisionEnabled(bLaboratorio && bFachadas ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
    }
    Vano->SetCollisionEnabled(bLaboratorio ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
    for (FVecinoSep& V : Gente)
    {
        if (!V.Raiz) continue;
        V.Punto = Piso(V.Punto);
        V.Raiz->SetWorldLocation(Piso(V.Raiz->GetComponentLocation()));
    }
    for (FEjeSep& Eje : Ejes)
        for (auto& P : Eje.Puntos) P=Piso(P);
    for (auto* C : Fila) C->SetWorldLocation(Piso(C->GetComponentLocation()));
    for (auto* C : Rastro) C->SetWorldLocation(Piso(C->GetComponentLocation())+FVector(0,0,1.1));
    for (auto* C : {Puesto,Carro}) if (C) C->SetWorldLocation(Piso(C->GetComponentLocation()));
}

bool ACalle::AlternarVano(FVector Pies, const Sep::Estado& E)
{
    if (!bHayVano || E.Escena != Sep::Espacio::Calle) return false;
    const FBox Margen = Pieza->Bounds.GetBox().ExpandBy(FVector(120,120,350));
    if (Margen.IsInsideOrOn(Pies) || Margen.IsInsideOrOn(PuntoMula())) return false;
    for (const auto& Objeto : Mobiliario)
    {
        const FBox Limite = Objeto->Bounds.GetBox().ExpandBy(FVector(65,65,120));
        if (Limite.IsInsideOrOn(Pies) || Limite.IsInsideOrOn(PuntoMula())) return false;
    }
    if (!bLaboratorio && !PuedeMostrar(Pies,PuntoMula(),0,Referencias)) return false;
    MostrarCapa(!bLaboratorio);
    return true;
}

FVector ACalle::Piso(FVector Pos, bool bForzarEstudio) const
{
    if (bBanco) return FVector(Pos.X,Pos.Y,0);
    FHitResult Hit;
    const FVector Desde(Pos.X,Pos.Y,27000), Hasta(Pos.X,Pos.Y,-27000);
    if (FMath::Abs(Pos.X)<=SepGeo::Semilado && FMath::Abs(Pos.Y)<=SepGeo::Semilado)
    {
        if ((bLaboratorio || bForzarEstudio) && BordeLab->LineTraceComponent(Hit,Desde,Hasta,FCollisionQueryParams(NAME_None,true))) return Hit.ImpactPoint;
        auto* M=(bLaboratorio || bForzarEstudio) ? CentroLab.Get() : CentroRef.Get();
        if (M->LineTraceComponent(Hit,Desde,Hasta,FCollisionQueryParams(NAME_None,true))) return Hit.ImpactPoint;
    }
    if (Terreno->LineTraceComponent(Hit,Desde,Hasta,FCollisionQueryParams(NAME_None,true)))
        return Hit.ImpactPoint;
    return Pos;
}

bool ACalle::Visible(FVector A, FVector B) const
{
    return !GetWorld()->LineTraceTestByChannel(A,B,ECC_Visibility,FCollisionQueryParams(NAME_None,true));
}

bool ACalle::Transitable(FVector Pos, double Radio) const
{
    if (FMath::Abs(Pos.X) > 74500 || FMath::Abs(Pos.Y) > 74500) return false;
    return !GetWorld()->OverlapBlockingTestByChannel(Pos+FVector(0,0,85), FQuat::Identity, ECC_Visibility,
        FCollisionShape::MakeCapsule(float(Radio),67.f), FCollisionQueryParams(NAME_None,true));
}

SepAudio::Piso ACalle::TipoSuelo(FVector Pies) const
{
    if (!bLaboratorio) return SepAudio::Piso::Neutro;
    for (const auto& S : Suelos)
    {
        bool bDentro=false;
        for (int32 I=0,J=S.Poligono.Num()-1; I<S.Poligono.Num(); J=I++)
        {
            const auto& A=S.Poligono[I];
            const auto& B=S.Poligono[J];
            if ((A.Y>Pies.Y)!=(B.Y>Pies.Y) && Pies.X<A.X+(Pies.Y-A.Y)*(B.X-A.X)/(B.Y-A.Y))
                bDentro=!bDentro;
        }
        if (bDentro) return S.Tipo;
    }
    return SepAudio::Piso::Neutro;
}

double ACalle::DistanciaRebano(FVector Pies) const
{
    double D=100.;
    if (!bAislada && !bBanco)
        for (int I=0; I<3; ++I)
        {
            const auto* R=Gente[Sep::Id(Sep::Sitio::Oveja1)+I].Raiz;
            if (R) D=FMath::Min(D,FVector::Dist2D(Pies,R->GetComponentLocation())*.01);
        }
    return D;
}

bool ACalle::EnEscalera(FVector Pies) const
{
    if (bBanco) return false;
    Pies.Z = 0;
    for (const FEjeSep& Eje : Ejes)
    {
        if (!Eje.bEscalera) continue;
        for (int32 I=1; I<Eje.Puntos.Num(); ++I)
        {
            FVector A = Eje.Puntos[I-1], B = Eje.Puntos[I];
            A.Z = B.Z = 0;
            if (FMath::PointDistToSegmentSquared(Pies,A,B) < 105.*105.) return true;
        }
    }
    return false;
}

bool ACalle::LeerTablas()
{
    TSharedPtr<FJsonObject> Lugares, TextoMision, Movimiento;
    TArray<TSharedPtr<FJsonValue>> Trazas;
    if (!LeerJSON(TEXT("lugares.json"),Lugares) || !LeerJSON(TEXT("mision.json"),TextoMision)
        || !LeerJSON(TEXT("EjesOSM.json"),Trazas) || !Lugares.IsValid() || !TextoMision.IsValid()) return false;
    if (!LeerJSON(TEXT("control.json"),Movimiento) || !Movimiento.IsValid()) return false;
    const auto Cm = [&](const TCHAR* K) { return float(Movimiento->GetNumberField(K)*100.); };
    Control.Andar = Cm(TEXT("andar"));
    Control.Correr = Cm(TEXT("correr"));
    Control.Subir = Cm(TEXT("subir"));
    Control.Bajar = Cm(TEXT("bajar"));
    Control.Ramal = Cm(TEXT("ramal"));
    Control.Cargada = Cm(TEXT("cargada"));
    Control.Aceleracion = Cm(TEXT("aceleracion"));
    Control.Frenada = Cm(TEXT("frenada"));
    Control.Radio = Cm(TEXT("radioElvira"));
    Control.RadioMula = Cm(TEXT("radioMula"));
    Control.Alcance = Cm(TEXT("alcance"));
    Control.Camara = Cm(TEXT("distanciaCamara"));
    Control.Ojo = Cm(TEXT("ojo"));
    Control.Giro = float(Movimiento->GetNumberField(TEXT("giro")));
    Control.FOV = float(Movimiento->GetNumberField(TEXT("fovVertical")));
    if (Control.Radio<=0 || Control.Radio>=85 || Control.RadioMula<=0 || Control.RadioMula>=67
        || Control.FOV<30 || Control.FOV>95 || Control.Andar<=0 || Control.Camara<100) return false;
    auto Punto = [&](const TArray<TSharedPtr<FJsonValue>>& XY)
    {
        if (XY.Num()!=2) return FVector::ZeroVector;
        const auto P = SepGeo::Unreal(XY[0]->AsNumber(),XY[1]->AsNumber(),0);
        return Piso(FVector(P.X,P.Y,0));
    };
    TMap<FString,int32> Tramos;
    for (const auto& Valor : Trazas)
    {
        const auto& FilaEje = Valor->AsArray();
        if (FilaEje.Num()!=2) return false;
        const FString Id = FilaEje[0]->AsString();
        FEjeSep& Eje = Ejes.AddDefaulted_GetRef();
        Eje.bEscalera = Id!=TEXT("292739224") && Id!=TEXT("32451203") && Id!=TEXT("32451172") && Id!=TEXT("31729919");
        const auto& Puntos = FilaEje[1]->AsArray();
        for (int32 I=0; I<Puntos.Num() && (Id != TEXT("31729919") || I<6); ++I)
            Eje.Puntos.Add(Punto(Puntos[I]->AsArray()));
        if (Id==TEXT("292739224")) Trigo=Eje.Puntos;
        if (Id==TEXT("292662915")) Cuesta=Eje.Puntos;
        if (!Eje.bEscalera) Tramos.Add(Id,Ejes.Num()-1);
    }
    for (const TCHAR* Id : {TEXT("292739224"),TEXT("32451203"),TEXT("32451172"),TEXT("31729919")})
    {
        const int32* Indice=Tramos.Find(FString(Id));
        if (!Indice || Ejes[*Indice].Puntos.Num()<2) return false;
        const auto& R=Ejes[*Indice].Puntos;
        if (!Recorrido.IsEmpty() && FVector::Dist2D(Recorrido.Last(),R[0])>.01) return false;
        for (int32 I=Recorrido.IsEmpty()?0:1; I<R.Num(); ++I)
        {
            const double M=Recorrido.IsEmpty()?0.:Abscisas.Last()+FVector::Dist2D(Recorrido.Last(),R[I])*.01;
            Recorrido.Add(R[I]);
            Abscisas.Add(M);
        }
    }
    if (Abscisas.IsEmpty() || FMath::Abs(Abscisas.Last()-187.021)>.01) return false;
    Inicio = Punto(Lugares->GetArrayField(TEXT("elvira")));
    Puesto = Grupo(Punto(Lugares->GetArrayField(TEXT("puesto"))));
    Gente.SetNum(Sep::Lugares);
    const auto Personas = TextoMision->GetObjectField(TEXT("personas"));
    const auto Tabla = TextoMision->GetObjectField(TEXT("acciones"));
    if (!Personas.IsValid() || !Tabla.IsValid()) return false;
    const TCHAR* Nombres[] = { TEXT("Mula"), TEXT("Rastro de trigo"), TEXT("Corral · depósito móvil"),
        TEXT("Cuenta de molienda"), TEXT("Oveja I"), TEXT("Oveja II"), TEXT("Oveja III"),
        TEXT("Rodadas"), TEXT("Descanso"), TEXT("Escena del relato") };
    for (int32 I=0; I<Sep::Lugares; ++I)
    {
        const FString K(UTF8_TO_TCHAR(Sep::Sitios[I]));
        FVecinoSep& V = Gente[I];
        if (I<Sep::Id(Sep::Sitio::Descanso))
        {
            if (!Lugares->HasField(K)) return false;
            V.Punto = Punto(Lugares->GetArrayField(K));
        }
        if (I<Sep::Personas)
        {
            if (!Personas->HasField(K)) return false;
            const auto Dic = Personas->GetObjectField(K);
            V.Nombre = Dic->GetStringField(TEXT("nombre"));
            V.Oficio = Dic->GetStringField(TEXT("oficio"));
            V.Tarea = Dic->GetStringField(TEXT("tarea"));
            V.Abre = int32(Dic->GetNumberField(TEXT("inicio")));
            V.Cierra = int32(Dic->GetNumberField(TEXT("fin")));
            V.Dialogo[0] = Dic->GetStringField(TEXT("saludo"));
            V.Dialogo[1] = Dic->GetStringField(TEXT("publica"));
            V.Dialogo[2] = Dic->GetStringField(TEXT("privada"));
            V.Dialogo[3] = Dic->GetStringField(TEXT("silencio"));
        }
        else V.Nombre = Nombres[I-Sep::Personas];
    }
    Acciones.SetNum(int(Sep::Acto::Total));
    for (int32 I=0; I<Acciones.Num(); ++I)
    {
        const FString K(UTF8_TO_TCHAR(Sep::Acciones[I]));
        if (!Tabla->HasField(K)) return false;
        const auto Dic = Tabla->GetObjectField(K);
        Acciones[I].Etiqueta = Dic->GetStringField(TEXT("etiqueta"));
        Acciones[I].Respuesta = Dic->GetStringField(TEXT("respuesta"));
    }
    return true;
}

void ACalle::Iluminar(int32 Minuto)
{
    if (Minuto/5 == UltimaLuz) return;
    UltimaLuz = Minuto/5;
    // Aproximación solar de octubre. Hora solar local, mediodía a las 12.
    const double L = FMath::DegreesToRadians(41.297);
    const double D = FMath::DegreesToRadians(-11.2);
    const double H = FMath::DegreesToRadians((Minuto/60.-12.)*15.);
    FVector Astro(FMath::Cos(L)*FMath::Sin(D) - FMath::Sin(L)*FMath::Cos(D)*FMath::Cos(H),
                  -FMath::Cos(D)*FMath::Sin(H),
                  FMath::Sin(L)*FMath::Sin(D) + FMath::Cos(L)*FMath::Cos(D)*FMath::Cos(H));
    const bool bNoche = Astro.Z <= 0;
    if (bNoche) Astro = -Astro;
    Sol->SetWorldRotation((-Astro).Rotation());
    Sol->SetIntensity(bNoche ? .85f : float(2. + 8. * Astro.Z));
    Sol->SetLightColor(bNoche ? FLinearColor(.38f,.51f,.82f) : FLinearColor(1.f,.87f,.71f));
    Cielo->SetIntensity(bNoche ? .17f : .8f);
    // La recaptura completa es cara. Se limita al arranque y al salto explícito al amanecer o la noche.
    if (UltimaLuz == 108 || UltimaLuz == 252) Cielo->RecaptureSky();
}

bool ACalle::Construir(bool bConVano, bool bBancoRecursos, bool bVacio, bool bSoloSubida)
{
    bBanco = bBancoRecursos || bVacio;
    bAislada = bSoloSubida && !bBanco;
    if (auto* Base = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materiales/M_Maqueta.M_Maqueta"),nullptr,LOAD_NoWarn))
        Material = Base;
    MaterialVertices = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materiales/M_Ensayo.M_Ensayo"),nullptr,LOAD_NoWarn);
    if (!Material || !Caja || !Barril)
    {
        Error = TEXT("Faltan recursos /Engine/BasicShapes.");
        return false;
    }
    if (!bBanco && !CrearRelieve())
    {
        Error = TEXT("No se pudieron validar Datos/Maqueta.spl, Suelo2025.spl y Borde.spl.");
        return false;
    }
    if (!bBanco)
    {
        bFachadas = CrearEnsayos();
        if (!bFachadas)
        {
            Error = TEXT("No se pudieron validar Datos/Ensayos.spl y el mobiliario.");
            return false;
        }
    }
    MostrarCapa(bConVano);
    if (!LeerTablas())
    {
        Error = TEXT("Revisar Datos/mision.json, lugares.json y EjesOSM.json.");
        return false;
    }
    if (!bBanco && (Inicio.Z<6500 || Inicio.Z>9500))
    {
        Error = TEXT("Falló la prueba de colisión del Trigo. Comprobar el cocinado de la malla.");
        return false;
    }
    if (bBanco)
    {
        Inicio = FVector::ZeroVector;
        UStaticMeshComponent* Base = Forma(GetRootComponent(),Caja,FVector(0,0,-10),FVector(2000,2000,20),0x726f67);
        Base->SetCollisionProfileName(TEXT("BlockAll"));
        Base->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
        for (int32 I=0; I<Sep::Id(Sep::Sitio::Descanso); ++I)
            Gente[I].Punto = FVector(300+(I/5)*230,(I%5-2)*250,0);
        Puesto->SetWorldLocation(FVector(850,650,0));
        bLlegando = false;
    }
    if (bAislada) bLlegando=false;
    Iluminar(bBanco ? HoraBanco*60 : 540);
    if (bVacio) return true;
    if (!CrearPersonajes())
    {
        Error = TEXT("Revisar Datos/Figuras.spl y Movimientos.spl.");
        return false;
    }
    return true;
}

USceneComponent* ACalle::Grupo(FVector Punto)
{
    USceneComponent* G = NewObject<USceneComponent>(this);
    AddInstanceComponent(G);
    G->SetupAttachment(GetRootComponent());
    G->RegisterComponent();
    G->SetWorldLocation(Punto);
    return G;
}

UStaticMeshComponent* ACalle::Forma(USceneComponent* Padre, UStaticMesh* Malla, FVector Pos,
                                   FVector Tam, int32 Color, FRotator Giro)
{
    UStaticMeshComponent* Parte = NewObject<UStaticMeshComponent>(this);
    AddInstanceComponent(Parte);
    Parte->SetupAttachment(Padre);
    Parte->SetStaticMesh(Malla);
    Parte->SetMaterial(0,Tinte(Color));
    Parte->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Parte->SetCanEverAffectNavigation(false);
    Parte->SetRelativeTransform(FTransform(Giro,Pos,Tam/100.));
    Parte->RegisterComponent();
    return Parte;
}

void ACalle::ActualizarPuesto(const Sep::Estado& E)
{
    using S = Sep::Sitio;
    using H = Sep::Hecho;
    if (Gente.IsEmpty() || !Jugadora) return;
    for (int32 I=0; I<Sep::Personas; ++I)
    {
        FVecinoSep& V = Gente[I];
        const bool bPresente = E.Presente(S(I),V.Abre,V.Cierra);
        if (bPresente != V.bPresente)
        {
            V.bPresente = bPresente;
            V.Raiz->SetVisibility(bPresente,true);
            if (V.Volumen) V.Volumen->SetCollisionEnabled(bPresente ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
        }
    }
    const bool bAbierto = Vecino(S::Ines).bPresente;
    for (int32 I=0; I<Pan.Num(); ++I)
        Pan[I]->SetVisibility(bAbierto && I < E.Pan());
    for (int32 I=0; I<Fila.Num(); ++I)
    {
        const bool bVisible = bAbierto && I < E.Cola();
        Fila[I]->SetVisibility(bVisible,true);
        CuerposFila[I]->SetCollisionEnabled(bVisible ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
    }
    for (int32 I=0; I<3; ++I)
    {
        FVecinoSep& V = Gente[Sep::Id(S::Oveja1)+I];
        const bool bLibre = !(E.Ovejas & (1<<I));
        if (V.bPresente != bLibre)
        {
            V.bPresente = bLibre;
            V.Raiz->SetWorldLocation(bLibre ? V.Punto :
                Piso(bBanco ? Vecino(S::Sancha).Punto + FVector((I-1)*63.,-88.,0) :
                     FVector(100.+70.*I,1900.-80.*I,0)));
        }
    }
    const bool bTapada = !E.Hay(H::Intrusion) && !E.Hay(H::Permiso) && !E.Liberados()
                        && E.Cantidad(Sep::Ubicacion::Corral)>0;
    Lona->SetVisibility(bTapada);
    LonaRecogida->SetVisibility(!bTapada);
}

bool ACalle::LibreDeActores(FVector Pos,double Radio,const UCapsuleComponent* Ignorar) const
{
    for (const UCapsuleComponent* C : Cuerpos)
    {
        if (C==Ignorar || C->GetCollisionEnabled()==ECollisionEnabled::NoCollision ||
            C->GetCollisionResponseToChannel(ECC_Pawn)!=ECR_Block) continue;
        const FVector Centro=C->GetComponentLocation();
        const double Semialto=C->GetScaledCapsuleHalfHeight();
        if (Centro.Z+Semialto<Pos.Z || Centro.Z-Semialto>Pos.Z+160.) continue;
        if (FVector::Dist2D(Centro,Pos)<Radio+C->GetScaledCapsuleRadius()) return false;
    }
    return true;
}

bool ACalle::RamalLibre(FVector Animal,FVector Pie) const
{
    return !GetWorld()->SweepTestByChannel(Animal+FVector(0,0,120),Pie+FVector(0,0,90),FQuat::Identity,
        ECC_Visibility,FCollisionShape::MakeSphere(6.f),FCollisionQueryParams(NAME_None,true));
}

bool ACalle::HombroIzquierdo(FVector Pie,double Giro) const
{
    if (bBanco || FMath::Cos(Giro+1.15)<=.88) return false;
    const FVector XY(Pie.X,Pie.Y,0.);
    for (int32 I=1; I<Cuesta.Num(); ++I)
    {
        const FVector A(Cuesta[I-1].X,Cuesta[I-1].Y,0.);
        const FVector B(Cuesta[I].X,Cuesta[I].Y,0.);
        if (FMath::PointDistToSegmentSquared(XY,A,B)<125.*125.)
            return !Transitable(Pie,58.);
    }
    return false;
}

bool ACalle::TramoMula(FVector A, FVector B) const
{
    if (EnEscalera(B) || !Transitable(B,Control.RadioMula) ||
        !LibreDeActores(B,Control.RadioMula,Vecino(Sep::Sitio::Mula).Volumen)) return false;
    return !GetWorld()->SweepTestByChannel(A+FVector(0,0,104),B+FVector(0,0,104),FQuat::Identity,
        ECC_Visibility,FCollisionShape::MakeCapsule(Control.RadioMula,94),FCollisionQueryParams(NAME_None,true));
}

bool ACalle::PrepararGuia(SepGeo::Guia& Guia, bool bSubida, FVector Apoyo)
{
    if (bBanco) return false;
    Guia.Subida=bSubida;
    if (bSubida)
    {
        if (Cuesta.Num()<2 || !Guia.Incluir({Apoyo.X,Apoyo.Y,0.})) return false;
        for (int32 I=Cuesta.Num()-2; I>=0; --I)
            if (!Guia.Incluir({Cuesta[I].X,Cuesta[I].Y,0.})) return false;
        return FMath::Abs(Guia.Total()-9283.)<1.;
    }
    for (const FVector& P : Recorrido) if (!Guia.Incluir({P.X,P.Y,0.})) return false;
    if (FMath::Abs(Guia.Total()-18702.1)>1.) return false;
    PasoLlegada=8.24;
    ReponerMula(PuntoRuta(PasoLlegada),true);
    Gente[Sep::Id(Sep::Sitio::Mula)].Raiz->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(1.28),0));
    return true;
}

bool ACalle::LeerEjemplo(int32 Numero, Sep::PuntoControl& DatosPunto)
{
    TArray<uint8> Bytes;
    return FFileHelper::LoadFileToArray(Bytes,*RutaDatos(TEXT("Puntos.spl"))) &&
        Sep::LeerPunto(Bytes.GetData(),Bytes.Num(),Numero,DatosPunto);
}

bool ACalle::PrepararPorte(SepGeo::Guia& Guia,const Sep::PuntoControl& DatosPunto) const
{
    if (bBanco || !DatosPunto.Caso.Ramal || DatosPunto.Caso.Cantidad(Sep::Ubicacion::Mula)!=1) return false;
    SepGeo::Guia Eje;
    for (const FVector& P : Recorrido) if (!Eje.Incluir({P.X,P.Y,0.})) return false;
    const auto& P=Vecino(Sep::Sitio::Ines).Punto;
    return SepGeo::PrepararPorte(Guia,Eje,DatosPunto.Pie,DatosPunto.Animal,{P.X,P.Y,0.});
}

void ACalle::SituarEjemplo(const Sep::PuntoControl& DatosPunto)
{
    ReponerMula(FVector(DatosPunto.Animal.X,DatosPunto.Animal.Y,0),false);
    auto& M=Gente[Sep::Id(Sep::Sitio::Mula)];
    M.Raiz->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(DatosPunto.GiroMula),0));
    Paseo=FMath::Fmod(DatosPunto.Tiempo*1.13,244.);
    FraccionMinuto=float(DatosPunto.Fraccion);
}

void ACalle::ReponerMula(FVector Pos, bool bEnCamino)
{
    FVecinoSep& V = Gente[Sep::Id(Sep::Sitio::Mula)];
    V.Punto = Piso(Pos);
    V.Raiz->SetWorldLocation(V.Punto);
    bLlegando = bEnCamino;
    LadoMula=0;
}

bool ACalle::RecuperarMula(FVector Pies)
{
    if (EnEscalera(Pies)) return false;
    for (int I=0; I<24; ++I)
    {
        const double Angulo = I*PI/6.;
        FVector Offset(FMath::Cos(Angulo),FMath::Sin(Angulo),0);
        const FVector P = Piso(Pies + Offset*(I<12 ? 155. : 205.));
        if (!TramoMula(Pies,P)) continue;
        ReponerMula(P,false);
        Gente[Sep::Id(Sep::Sitio::Mula)].Raiz->SetWorldRotation((-Offset).Rotation());
        return true;
    }
    return false;
}

void ACalle::ActualizarMula(Sep::Estado& E, float Dt, FVector Pies)
{
    using S = Sep::Sitio;
    auto& M = Gente[Sep::Id(S::Mula)];
    const FVector Antes = M.Punto;
    if (E.Ramal) bLlegando=false;

    if (bLlegando && Dt>0)
    {
        double Proximo=PasoLlegada;
        const SepGeo::Posicion Pie{Pies.X,Pies.Y,0};
        const auto Objetivo=SepGeo::Siguiente(Proximo,Dt,{M.Punto.X,M.Punto.Y,0},Trigo.Num(),[&](int I)
        {
            const FVector& P=Trigo[I];
            return SepGeo::Posicion{P.X,P.Y,0};
        },&Pie,&LadoMula);
        const FVector P=Piso(FVector(Objetivo.X,Objetivo.Y,0));
        if (FVector::Dist2D(M.Punto,P)<.001) PasoLlegada=Proximo;
        else if (FVector::Dist2D(P,Pies)>Control.RadioMula+Control.Radio && TramoMula(M.Punto,P))
        {
            M.Raiz->SetWorldRotation(FMath::RInterpConstantTo(M.Raiz->GetComponentRotation(),
                FRotator(0,(P-M.Punto).Rotation().Yaw,0),Dt,166.2f));
            M.Raiz->SetWorldLocation(P);
            M.Punto=P;
            PasoLlegada=Proximo;
        }
        if (PasoLlegada<0) bLlegando=false;
    }
    else if (E.Ramal)
    {
        const auto Paso=SepGeo::SeguirRamal({M.Punto.X,M.Punto.Y,M.Punto.Z},{Pies.X,Pies.Y,Pies.Z},
            FMath::DegreesToRadians(M.Raiz->GetComponentRotation().Yaw),Dt,E.Cantidad(Sep::Ubicacion::Mula)>0,
            [&](SepGeo::Posicion Delta)
        {
            const FVector Prueba=Piso(FVector(Delta.X,Delta.Y,Delta.Z));
            return TramoMula(M.Punto,Prueba) && RamalLibre(Prueba,Pies);
        });
        M.Raiz->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(Paso.Giro),0));
        if (Paso.Centro.X!=M.Punto.X || Paso.Centro.Y!=M.Punto.Y)
        {
            M.Punto=Piso(FVector(Paso.Centro.X,Paso.Centro.Y,Paso.Centro.Z));
            M.Raiz->SetWorldLocation(M.Punto);
        }
    }
    Animar(Trote,Dt,Dt>0 ? FVector::Dist2D(Antes,M.Punto)/Dt : 0.);
    for (int32 I=0; I<Rastro.Num(); ++I)
    {
        const bool bYaPaso=!bLlegando || PasoLlegada>=.75*I;
        if (Rastro[I]->IsVisible()!=bYaPaso) Rastro[I]->SetVisibility(bYaPaso,true);
    }
    for (auto* Tramo : Ramal) Tramo->SetVisibility(E.Ramal);
    if (E.Ramal)
    {
        const FVector A = Jugadora->GetComponentTransform().TransformPosition(Marcha.Ancla);
        const FVector B = M.Raiz->GetComponentTransform().TransformPosition(Trote.Ancla);
        FVector Prev=A;
        const double Caida=FMath::Clamp((295.-FVector::Dist(A,B))*.14,2.,18.);
        for (int32 I=0; I<Ramal.Num(); ++I)
        {
            const double T=double(I+1)/Ramal.Num();
            FVector Q=FMath::Lerp(A,B,T);
            Q.Z-=FMath::Sin(T*PI)*Caida;
            Ramal[I]->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(Q-Prev).ToQuat(),(Prev+Q)*.5,
                FVector(.024,.024,((Q-Prev).Size()+.25)/100.)));
            Prev=Q;
        }
    }
    for (int32 I=0; I<2; ++I)
    {
        const double L = I==0 ? -1. : 1.;
        FVector P, Escala(1);
        FRotator R = FRotator::ZeroRotator;
        switch (E.Sacos[I])
        {
            case Sep::Ubicacion::Corral:
                P = Vecino(S::Corral).Raiz->GetComponentTransform().TransformPosition(FVector(0,L*28,67.9));
                R = Vecino(S::Corral).Raiz->GetComponentRotation();
                break;
            case Sep::Ubicacion::Mula:
            {
                const auto B = Trote.Ciclo.Pose(0,Trote.Fase,Trote.Peso).Aplicar(-3.6,L*37.7,100.6,true);
                P = M.Raiz->GetComponentTransform().TransformPosition({B.X,B.Y,B.Z});
                R = FRotator(2.35,M.Raiz->GetComponentRotation().Yaw+L*90.,L*7.45);
                Escala = FVector(.91,.91,.935);
                break;
            }
            default: P = Puesto->GetComponentLocation() + FVector(0,L*28,0); break;
        }
        Sacos[I]->SetWorldTransform(FTransform(R,P,Escala));
    }
}

void ACalle::Actualizar(Sep::Estado& E, float Dt, FVector Pies, FRotator Giro, double Rapidez, bool bGuias)
{
    Iluminar(bBanco ? HoraBanco*60 : E.Minuto);
    if (!Jugadora) return;
    Jugadora->SetWorldLocationAndRotation(Piso(Pies),Giro);
    Animar(Marcha,Dt,Rapidez);
    if (!bAislada)
    {
        ActualizarPuesto(E);
        ActualizarMula(E,Dt,Pies);
        if (!bBanco) Pasear(E,Dt,Pies);
    }
    if (!bAislada && E.Minuto!=UltimoMinuto)
    {
        UltimoMinuto = E.Minuto;
        for (int32 I=0; I<Sep::Personas; ++I)
        for (int32 J=0; J<Sep::Personas; ++J)
        {
            if (I==J || !Gente[I].bPresente || !Gente[J].bPresente ||
                FVector::Dist2D(Gente[I].Punto,Gente[J].Punto)>550) continue;
            const FVector Z(0,0,145);
            const bool bContacto = Visible(Gente[I].Punto+Z,Gente[J].Punto+Z);
            Sep::Conversar(E,Sep::Sitio(I),Sep::Sitio(J),bContacto);
        }
    }
    if (bGuias && !bBanco)
    {
        for (const auto& Eje : Ejes)
        for (int32 I=1; I<Eje.Puntos.Num(); ++I)
        {
            const FVector Z(0,0,18);
            DrawDebugLine(GetWorld(), Eje.Puntos[I-1]+Z,Eje.Puntos[I]+Z,
                          Eje.bEscalera ? FColor::Orange : FColor::Cyan,false,0,0,6.f);
        }
    }
}

bool ACalle::Accesible(FVector Pies, Sep::Sitio Id) const
{
    if (Id==Sep::Sitio::Escena || Id==Sep::Sitio::Descanso) return true;
    if (!Jugadora || Id >= Sep::Sitio::Total) return false;
    const auto& V = Vecino(Id);
    if (!V.bPresente && Id!=Sep::Sitio::Ines) return false;
    return FVector::Dist2D(Pies,V.Punto)<=(Control.Alcance+(Id==Sep::Sitio::Mula ? 55.f : 0.f)) && FMath::Abs(Pies.Z-V.Punto.Z)<140
        && Visible(Pies+FVector(0,0,145),V.Punto+FVector(0,0,100));
}

TArray<Sep::Sitio> ACalle::Cercanos(FVector Pies, FVector Frente) const
{
    TArray<Sep::Sitio> R;
    for (int I=0; I<Sep::Id(Sep::Sitio::Descanso); ++I)
        if (Accesible(Pies,Sep::Sitio(I))) R.Add(Sep::Sitio(I));
    const auto Peso = [&](Sep::Sitio S)
    {
        const FVector D = Vecino(S).Punto-Pies;
        return D.Size2D() - 115.*FVector::DotProduct(D.GetSafeNormal2D(),Frente);
    };
    R.Sort([&](Sep::Sitio A, Sep::Sitio B) { return Peso(A) < Peso(B); });
    return R;
}

Sep::Contexto ACalle::Contexto(const Sep::Estado& E, Sep::Sitio Id) const
{
    Sep::Contexto C;
    const auto& V = Vecino(Id);
    const FVector Z(0,0,135);
    C.Disponible = Id==Sep::Sitio::Corral ? false : V.bPresente;
    C.MulaCerca = FVector::Dist2D(PuntoMula(),V.Punto)<=(E.Ayudante ? 600 : 440) && Visible(PuntoMula()+Z,V.Punto+Z);
    if (Id==Sep::Sitio::Corral && !E.Hay(Sep::Hecho::Intrusion))
    {
        for (int32 I=0; I<Sep::Personas; ++I)
            if (Gente[I].bPresente && FVector::Dist2D(Gente[I].Punto,V.Punto)<650
                && Visible(Gente[I].Punto+Z,V.Punto+Z)) C.Testigos |= 1<<I;
    }
    return C;
}

FString ACalle::Nombre(Sep::Sitio Id) const
{
    const auto& V = Vecino(Id);
    if (Id==Sep::Sitio::Ines && !V.bPresente) return TEXT("Puesto de Inés");
    return V.Oficio.IsEmpty() ? V.Nombre : V.Nombre + TEXT("  /  ") + V.Oficio;
}

FString ACalle::Tarea(const Sep::Estado& E, Sep::Sitio Id) const
{
    using S=Sep::Sitio;
    if (!Sep::Persona(Id) || !Vecino(Id).bPresente) return FString();
    if (Id==S::Martin && !E.TrabajoMartin()) return TEXT("Buscar trabajo fuera de la villa");
    if (Id==S::Sancha && E.Ovejas==7) return TEXT("Vigilar el rebaño reunido");
    if (!E.Abierta())
    {
        if (Id==S::Domingo) return TEXT("Despachar la harina de la mañana");
        if (Id==S::Yusuf) return TEXT("Cobrar la reparación terminada");
        if (Id==S::Sol && E.DeudaElvira) return TEXT("Preparar el carro de Elvira");
    }
    return Vecino(Id).Tarea;
}

FString ACalle::Texto(const Sep::Estado& E, Sep::Sitio Id) const
{
    using S = Sep::Sitio;
    using H = Sep::Hecho;
    if (Sep::Persona(Id))
    {
        const auto& V = Vecino(Id);
        if (!V.bPresente && Id==S::Ines)
            return FString::Printf(TEXT("Inés atiende de %02d:%02d a %02d:%02d. La tablilla sigue a la vista. Aquí puedes dejar la carga."),
                E.AbreHorno()/60,E.AbreHorno()%60,E.CierraHorno()/60,E.CierraHorno()%60);
        if (!V.bPresente) return TEXT("Ha terminado el turno.");
        FString T = V.Dialogo[int(E.Resolucion)];
        if (Id==S::Martin && E.Hay(H::Reparar))
            T = E.Cantidad(Sep::Ubicacion::Horno)==2 ? TEXT("Ya están los dos en el horno. Quedan tu porte y el pan que faltó.") :
                                                   TEXT("Sol soltó la prenda. Para esta hornada llegamos tarde. Lleva los dos al Trigo.");
        if (Id==S::Martin && E.Abierta() && E.Hay(H::Confesion))
            T = E.Pacto ? TEXT("Te debo el jornal. Lleva los dos al puesto del Trigo, hermana.") :
                          TEXT("Habla con Sol, hermana. Si aún necesita el viaje, aceptará tu palabra.");
        if (Id==S::Domingo && E.Hay(H::Reparar)) T = TEXT("Los seis de ayer están molidos. Para la carga que venga ahora hará falta otra jornada.");
        if (Id==S::Sol && E.Hay(H::Reparar)) T = TEXT("Tu viaje queda para mañana. Haz llegar el trigo a Inés.");
        if (Id==S::Domingo && E.Abierta() && E.Hay(H::AroAusente) && !E.Hay(H::Admitir))
            T = TEXT("Has visto lo del aro, entonces. Pregúntame por qué calló la rueda.");
        if (Id==S::Lope && E.Abierta() && E.Hay(H::CulpaRechazada))
            T = TEXT("Trae las marcas de salida y llegada, la señal de los sacos y una declaración. Aún te escucho.");
        if (Id==S::Sancha && E.Abierta() && E.Ovejas)
        {
            if (E.Hay(H::Testigo)) T = TEXT("Si Lope llama, iré. No me pidas que lo diga en cada esquina.");
            else if (E.Ovejas==7) T = TEXT("Las tres están a salvo. Ahora sí puedo decirte qué vi junto al corral.");
            else T = TEXT("Me faltan ovejas. Sigue hacia arriba.");
        }
        if (Id==S::Sol && E.Abierta() && E.Pacto) T = TEXT("Ya está firmado. Lleva los dos y vuelve mañana por el carro.");
        if (Id==S::Sancha && E.Resolucion==Sep::Final::Publica && E.Hay(H::Testigo))
            T = TEXT("Ayer di mi nombre ante Lope. El que me compraba la lana hoy ha pasado de largo.");
        if (E.Testigos & Sep::Mascara(Id)) T = TEXT("Te vi levantar la lona. ") + T;
        else if (E.Saben & Sep::Mascara(Id))
            T = Gente[E.Origen[Sep::Id(Id)]].Nombre + TEXT(" me contó lo de la lona. ") + T;
        else if (E.RecuerdaNoche(Id)) T = TEXT("Se nos acabó el sebo del candil al alba. ") + T;
        return T;
    }
    switch (Id)
    {
        case S::Mula: return E.Ramal ? TEXT("Te sigue del ramal. Evita las escaleras.") : TEXT("Bajo la costura asoman granos de trigo.");
        case S::Grano: return TEXT("Granos húmedos y hebras de cáñamo. El reguero sigue el paso de la mula.");
        case S::Corral:
            if (E.Hay(H::Permiso) || E.Hay(H::Intrusion) || E.Liberados())
                return FString::Printf(TEXT("Quedan %d en el corral. %d van en la mula y %d están en el horno."),
                    E.Cantidad(Sep::Ubicacion::Corral),E.Cantidad(Sep::Ubicacion::Mula),E.Cantidad(Sep::Ubicacion::Horno));
            return TEXT("La lona está atada. Puedes pedir permiso a Martín en la Plaza de España.");
        case S::Cuenta: return TEXT("Una tablilla del molino y la pieza retirada. La cuenta está a la vista.");
        case S::Huellas: return TEXT("Rodadas junto al carro. Las marcas siguen hacia Barbacana.");
        case S::Descanso: return E.Abierta() ?
            TEXT("Puedes descansar y decidir mañana. Las cargas se conservan.") :
            TEXT("El pueblo guarda memoria de tu decisión. Puedes descansar y volver al amanecer.");
        case S::Escena: return E.Escena==Sep::Espacio::Molino ?
            TEXT("Molino de Coloma · Recuerdo de la inspección junto al Caslilla. La rueda está quieta.") :
            TEXT("Horno · Recuerdo de Inés. Ocho ataduras y una tablilla junto al rescoldo.");
        default: return TEXT("Una oveja se ha apartado del rebaño de Sancha.");
    }
}


void ACalle::OcultarFigura(bool bOculta)
{
    if (Jugadora) Jugadora->SetVisibility(!bOculta,true);
}

bool ACalle::CrearEnsayos()
{
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes,*RutaDatos(TEXT("Ensayos.spl")))) return false;
    // El material de vértices se crea en el editor mediante Content/Python/crear_mapas.py.
    // Sin él se conserva la geometría y se utiliza un tono medio por sección.
    UMaterialInterface* Mat = MaterialVertices;
    // Un componente por primitiva permite a la escena descartar fachadas y zonas de suelo
    // fuera del encuadre. Compartir instancias de material evita recrear acabados idénticos.
    TMap<FVector2D,UMaterialInstanceDynamic*> Acabados;
    const bool bCorrecto = SepGeo::LeerEnsayo(Bytes.GetData(),Bytes.Num(),[&](const SepGeo::Visual& B)
    {
        FSeccionSep G;
        G.Norm.Reserve(B.N);
        G.Pos.Reserve(B.N);
        G.UV.Reserve(B.N);
        G.Col.Reserve(B.N);
        for (uint32 V=0; V<B.N; ++V)
        {
            const auto Q = B.Vertice(V);
            G.Pos.Emplace(Q.P.X,Q.P.Y,Q.P.Z);
            G.Norm.Emplace(Q.Normal.X,Q.Normal.Y,Q.Normal.Z);
            G.UV.Emplace(Q.U,Q.V);
            G.Col.Emplace(Q.R,Q.G,Q.B,Q.A);
        }
        G.Tri.Reserve(B.Tri*3);
        for (uint32 K=0; K<B.Tri*3; ++K) G.Tri.Add(B.Indice(K));
        auto* PiezaVisual=NewObject<UProceduralMeshComponent>(this);
        AddInstanceComponent(PiezaVisual);
        PiezaVisual->SetupAttachment(GetRootComponent());
        PiezaVisual->SetCanEverAffectNavigation(false);
        PiezaVisual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        PiezaVisual->SetVisibility(false);
        if (B.Parte==2003) PiezaVisual->SetCastShadow(false);
        PiezaVisual->CreateMeshSection(0,G.Pos,G.Tri,G.Norm,G.UV,G.Col,G.Tang,false);
        UMaterialInterface* Acabado=nullptr;
        if (Mat)
        {
            auto*& Inst=Acabados.FindOrAdd(FVector2D(B.Rugosidad,B.Metal));
            if (!Inst)
            {
                Inst=UMaterialInstanceDynamic::Create(Mat,this);
                if (Inst)
                {
                    Inst->SetScalarParameterValue(TEXT("Rugosidad"),B.Rugosidad);
                    Inst->SetScalarParameterValue(TEXT("Metal"),B.Metal);
                }
            }
            Acabado=Inst;
        }
        PiezaVisual->SetMaterial(0,Acabado ? Acabado : Tinte(int32(B.Medio)));
        PiezaVisual->RegisterComponent();
        Estudios.Add(PiezaVisual);
        GruposVisuales.Add(B.Parte);
    });
    if (!bCorrecto)
    {
        for (auto& Componente : Estudios) Componente->DestroyComponent();
        Estudios.Reset();
        GruposVisuales.Reset();
        return false;
    }
    TArray<TSharedPtr<FJsonValue>> Zonas;
    if (!LeerJSON(TEXT("firmes.json"),Zonas)) return false;
    for (const auto& J : Zonas)
    {
        const auto Zona=J->AsObject();
        if (!Zona.IsValid()) return false;
        FFirmeSep& S=Suelos.AddDefaulted_GetRef();
        const FString Tipo=Zona->GetStringField(TEXT("tipo"));
        S.Tipo=Tipo==TEXT("empedrado_irregular") ? SepAudio::Piso::Grada :
               Tipo==TEXT("losa_clara") ? SepAudio::Piso::Losa :
               (Tipo==TEXT("adoquin_azogue") ? SepAudio::Piso::Azogue : SepAudio::Piso::Adoquin);
        for (const auto& K : Zona->GetArrayField(TEXT("puntos")))
        {
            const auto& XY=K->AsArray();
            if (XY.Num()!=2) return false;
            S.Poligono.Emplace(XY[1]->AsNumber()*100.,XY[0]->AsNumber()*100.);
        }
        if (S.Poligono.Num()<3) return false;
    }
    TArray<TSharedPtr<FJsonValue>> Objetos;
    TSharedPtr<FJsonObject> CotasVuelo;
    if (!LeerJSON(TEXT("objetos_pnoa.json"),Objetos) || !LeerJSON(TEXT("cotasVuelo.json"),CotasVuelo) ||
        !CotasVuelo.IsValid()) return false;
    for (const auto& O : Objetos)
    {
        const auto Objeto = O->AsObject();
        if (!Objeto.IsValid()) return false;
        if (Objeto->GetBoolField(TEXT("conflicto"))) continue;
        const FString Tipo = Objeto->GetStringField(TEXT("tipo"));
        if (Tipo!=TEXT("vehiculo") && Tipo!=TEXT("copa")) return false;
        FReferenciaSep& R = Vuelo.AddDefaulted_GetRef();
        auto& P = R.Planta;
        P.Vehiculo = Tipo==TEXT("vehiculo");
        P.X = Objeto->GetNumberField(TEXT("y"))*100.;
        P.Y = Objeto->GetNumberField(TEXT("x"))*100.;
        P.Azimut = Objeto->GetNumberField(TEXT("azimut"));
        P.Largo = Objeto->GetNumberField(TEXT("largo"))*100.;
        P.Ancho = Objeto->GetNumberField(TEXT("ancho"))*100.;
        const TSharedPtr<FJsonObject>* Cota = nullptr;
        if (!CotasVuelo->TryGetObjectField(Objeto->GetStringField(TEXT("id")),Cota) ||
            !Cota || !Cota->IsValid() || !(*Cota)->TryGetNumberField(TEXT("alto"),P.Alto)) return false;
        P.Alto*=100.;
        if (!P.Valido()) return false;
        if (P.Vehiculo)
        {
            auto* CajaCoche = NewObject<UBoxComponent>(this);
            CajaCoche->InitBoxExtent(FVector(P.Largo,P.Ancho,P.Alto)*.5);
            R.Volumen = CajaCoche;
        }
        else
        {
            auto* Tronco = NewObject<UCapsuleComponent>(this);
            Tronco->InitCapsuleSize(float(P.RadioTronco),float(P.Alto*.5));
            R.Volumen = Tronco;
        }
        AddInstanceComponent(R.Volumen);
        R.Volumen->SetupAttachment(GetRootComponent());
        R.Volumen->SetCollisionProfileName(TEXT("BlockAll"));
        R.Volumen->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        R.Volumen->SetCanEverAffectNavigation(false);
        R.Volumen->SetGenerateOverlapEvents(false);
        R.Volumen->CanCharacterStepUpOn = ECB_No;
        R.Volumen->RegisterComponent();
    }
    TArray<TSharedPtr<FJsonValue>> PlantaMuebles;
    if (!LeerJSON(TEXT("mobiliario_museo.json"),PlantaMuebles)) return false;
    TArray<TSharedPtr<FJsonValue>> PlantaTrigo;
    if (!LeerJSON(TEXT("mobiliario_trigo.json"),PlantaTrigo) || PlantaMuebles.Num()!=3) return false;
    TArray<TSharedPtr<FJsonValue>> OtrosMuebles;
    if (!LeerJSON(TEXT("mobiliario_lotes.json"),OtrosMuebles)) return false;
    PlantaTrigo.Append(OtrosMuebles);
    TArray<double> Alturas;
    Alturas.Add(75.);
    Alturas.Add(55.);
    Alturas.Add(120.);
    for (const auto& M : PlantaTrigo)
    {
        const auto Registro=M->AsObject();
        if (!Registro.IsValid()) return false;
        PlantaMuebles.Add(MakeShared<FJsonValueArray>(Registro->GetArrayField(TEXT("puntos"))));
        Alturas.Add(Registro->GetNumberField(TEXT("alto"))*100.);
    }
    int32 I = 0;
    for (const auto& M : PlantaMuebles)
    {
        if (!M.IsValid()) return false;
        const auto& P = M->AsArray();
        const int32 N=P.Num();
        if (N<3 || N>32) return false;
        TArray<FVector> V;
        FVector Centro=FVector::ZeroVector;
        for (const auto& Nodo : P)
        {
            const auto& Par=Nodo->AsArray();
            if (Par.Num()!=2) return false;
            const auto A=SepGeo::Unreal(Par[0]->AsNumber(),Par[1]->AsNumber(),0);
            const FVector Q=Piso(FVector(A.X,A.Y,0),true);
            Centro+=Q;
            V.Add(Q);
        }
        const double Alto = Alturas[I];
        if (Alto<4. || Alto>1200.) return false;
        Centro=Centro/double(N)+FVector(0,0,Alto*.5);
        // Los contornos convexos se triangulan en su posición real, incluidos los remates
        // triangulares del murete de Santos. Solo se activa su colisión en la capa de estudio.
        const FVector Z(0,0,Alto);
        FSeccionSep Malla;
        const auto Cara=[&](FVector A,FVector B,FVector C)
        {
            if (FVector::DotProduct(FVector::CrossProduct(C-A,B-A),A-Centro)<0.) Swap(B,C);
            Malla.Tri.Add(Malla.Pos.Add(A));
            Malla.Tri.Add(Malla.Pos.Add(B));
            Malla.Tri.Add(Malla.Pos.Add(C));
        };
        for (int32 J=1; J<N-1; ++J)
        {
            Cara(V[0],V[J],V[J+1]);
            Cara(V[0]+Z,V[J]+Z,V[J+1]+Z);
        }
        for (int32 J=0; J<N; ++J)
        {
            const int32 K=(J+1)%N;
            Cara(V[J],V[K],V[J]+Z);
            Cara(V[K],V[K]+Z,V[J]+Z);
        }
        auto* Obstaculo=NewObject<UProceduralMeshComponent>(this);
        AddInstanceComponent(Obstaculo);
        Obstaculo->SetupAttachment(GetRootComponent());
        Obstaculo->SetVisibility(false);
        Obstaculo->SetCastShadow(false);
        Obstaculo->CanCharacterStepUpOn=ECB_No;
        Obstaculo->RegisterComponent();
        Malla.Crear(Obstaculo,Material);
        Mobiliario.Add(Obstaculo);
        ++I;
    }
    return true;
}

UProceduralMeshComponent* ACalle::Figura(USceneComponent* Padre, int32 Modelo, FMarchaSep* Movimiento)
{
    const auto& B = Modelos[Modelo];
    auto* M = NewObject<UProceduralMeshComponent>(this);
    AddInstanceComponent(M);
    M->SetupAttachment(Padre);
    M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    M->SetCanEverAffectNavigation(false);
    M->RegisterComponent();
    FSeccionSep G;
    G.Pos.Reserve(B.N);
    G.Norm.Reserve(B.N);
    G.UV.Reserve(B.N);
    G.Col.Reserve(B.N);
    for (uint32 V=0; V<B.N; ++V)
    {
        const auto Q = B.Vertice(V);
        G.Pos.Emplace(Q.P.X,Q.P.Y,Q.P.Z);
        G.Norm.Emplace(Q.Normal.X,Q.Normal.Y,Q.Normal.Z);
        G.UV.Emplace(Q.U,Q.V);
        G.Col.Emplace(Q.R,Q.G,Q.B,Q.A);
    }
    G.Tri.Reserve(B.Tri*3);
    for (uint32 K=0; K<B.Tri*3; ++K) G.Tri.Add(B.Indice(K));
    M->CreateMeshSection(0,G.Pos,G.Tri,G.Norm,G.UV,G.Col,G.Tang,false);
    M->SetMaterial(0,MaterialVertices ? MaterialVertices.Get() : Tinte(int32(B.Medio)));
    if (Movimiento)
    {
        Movimiento->Malla = M;
        Movimiento->Inicial = G.Pos;
        Movimiento->NormalInicial = G.Norm;
        Movimiento->Deformada = MoveTemp(G.Pos);
        Movimiento->Normales = MoveTemp(G.Norm);
        Movimiento->UV = MoveTemp(G.UV);
        Movimiento->Colores = MoveTemp(G.Col);
    }
    return M;
}

UCapsuleComponent* ACalle::Cuerpo(USceneComponent* Padre, float Radio, float Semialto)
{
    UCapsuleComponent* Componente = NewObject<UCapsuleComponent>(this);
    AddInstanceComponent(Componente);
    Componente->SetupAttachment(Padre);
    Componente->SetCapsuleSize(Radio,Semialto);
    Componente->SetRelativeLocation(FVector(0,0,Semialto));
    Componente->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Componente->SetCollisionObjectType(ECC_WorldDynamic);
    Componente->SetCollisionResponseToAllChannels(ECR_Ignore);
    Componente->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Componente->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
    Componente->SetCanEverAffectNavigation(false);
    Componente->RegisterComponent();
    Cuerpos.Add(Componente);
    return Componente;
}

bool ACalle::CrearPersonajes()
{
    using S = Sep::Sitio;
    if (!FFileHelper::LoadFileToArray(BytesModelos,*RutaDatos(TEXT("Figuras.spl"))) ||
        !FFileHelper::LoadFileToArray(BytesCiclos,*RutaDatos(TEXT("Movimientos.spl")))) return false;
    if (!SepGeo::LeerEnsayo(BytesModelos.GetData(),BytesModelos.Num(),
        [&](const SepGeo::Visual& M){ Modelos.Add(M); },true)) return false;
    if (!SepGeo::LeerCiclos(BytesCiclos.GetData(),BytesCiclos.Num(),[&](const SepGeo::Ciclo& C)
        {
            if (C.Modelo==7) Trote.Ciclo=C;
            else if (C.Modelo==15) Marcha.Ciclo=C;
            else if (C.Modelo==5) MarchaLope.Ciclo=C;
            else if (C.Modelo==16 || C.Modelo==17) PasoVecino[C.Modelo-16].Ciclo=C;
        })) return false;
    if (Trote.Ciclo.N!=Modelos[7].N || Marcha.Ciclo.N!=Modelos[15].N || MarchaLope.Ciclo.N!=Modelos[5].N ||
        PasoVecino[0].Ciclo.N!=Modelos[16].N || PasoVecino[1].Ciclo.N!=Modelos[17].N) return false;

    if (bBanco && Modelos.IsValidIndex(Recurso))
    {
        const auto& B=Modelos[Recurso];
        FBox CajaLocal(ForceInit);
        for (uint32 I=0; I<B.N; ++I)
        {
            const auto Q=B.Vertice(I).P;
            CajaLocal+=FVector(Q.X,Q.Y,Q.Z);
        }
        // Un solo modelo en la sala. El apoyo de los decorados se normaliza solo para esta prueba.
        auto* PiezaBanco=Grupo(FVector(175,0,-CajaLocal.Min.Z));
        PiezaBanco->SetWorldRotation(FRotator(0,180.,0));
        Figura(PiezaBanco,Recurso);
        if (Recurso!=8 && Recurso!=14 && Recurso<23)
        {
            auto* Volumen=NewObject<UBoxComponent>(this);
            AddInstanceComponent(Volumen);
            Volumen->SetupAttachment(PiezaBanco);
            Volumen->SetRelativeLocation(CajaLocal.GetCenter());
            Volumen->InitBoxExtent(CajaLocal.GetExtent());
            Volumen->SetCollisionProfileName(TEXT("BlockAll"));
            Volumen->RegisterComponent();
        }
        if (bPatron)
        {
            auto* Patron=Grupo(FVector(175,235,0));
            Patron->SetWorldRotation(FRotator(0,180.,0));
            Figura(Patron,15);
            for (int32 I=0; I<8; ++I)
                Forma(GetRootComponent(),Caja,FVector(175,-225,12.5+25.*I),FVector(7,7,25),I%2?0x53504a:0xdfd7bd);
        }
        return true;
    }
    Jugadora = Grupo(Inicio);
    Figura(Jugadora,15,&Marcha);
    if (bAislada) return true;
    BaseLope=Vecino(S::Lope).Punto;
    for (int32 I=0; I<Sep::Id(S::Descanso); ++I)
    {
        auto& V = Gente[I];
        V.Raiz = Grupo(V.Punto);
        if (I==Sep::Id(S::Corral))
        {
            Lona = Figura(V.Raiz,9);
            LonaRecogida = Figura(V.Raiz,22);
            V.Raiz->SetWorldRotation(FRotator(0,180,0));
            V.Volumen = Cuerpo(V.Raiz,94,94);
        }
        else
        {
            Figura(V.Raiz,I,I==Sep::Id(S::Mula) ? &Trote : I==Sep::Id(S::Lope) ? &MarchaLope : nullptr);
            if (I<Sep::Personas)
            {
                constexpr double Yaws[7]={180.,143.24,180.,-88.81,180.,88.81,-28.65};
                V.Raiz->SetWorldRotation(FRotator(0,Yaws[I],0));
                V.Volumen = Cuerpo(V.Raiz,25.7f,80);
            }
            else if (I==Sep::Id(S::Mula))
            {
                V.Raiz->SetWorldRotation(FRotator(0,90.,0));
                V.Volumen=Cuerpo(V.Raiz,Control.RadioMula,77);
            }
            else if (I==Sep::Id(S::Cuenta)) V.Volumen = Cuerpo(V.Raiz,46,73);
            else if (I>=Sep::Id(S::Oveja1) && I<=Sep::Id(S::Oveja3)) V.Volumen = Cuerpo(V.Raiz,31.5f,42);
        }
    }
    const FVector P = Vecino(S::Martin).Punto;
    Carro = Grupo(Piso(bBanco ? P + FVector(50,150,0) : FVector(-2040,5680,0)));
    Figura(Carro,9);
    Cuerpo(Carro,94,94);
    for (int32 I=0; I<10; ++I)
        Ramal.Add(Forma(GetRootComponent(),Barril,FVector::ZeroVector,{2.4,2.4,100},0x735032));
    for (int32 I=0; I<2; ++I) Sacos[I] = Figura(GetRootComponent(),20+I);
    Puesto->SetWorldRotation(FRotator(0,180,0));
    Figura(Puesto,18);
    Cuerpo(Puesto,96,112.5f);
    const int32 Columnas[5] = {2,1,3,0,4};
    for (int32 I=0; I<14; ++I)
    {
        const int32 FilaPan = I/5;
        auto* Hogaza = Figura(Puesto,19);
        Hogaza->SetRelativeLocation(FVector((1-FilaPan)*26.2,(Columnas[I%5]-2)*31.8+(FilaPan==2?13.8:0),92.6));
        Pan.Add(Hogaza);
    }
    for (int32 I=0; I<7; ++I)
    {
        const FVector C = Piso(bBanco ? Vecino(S::Ines).Punto + FVector(-90.-I*69.,(I%2)*18.,0) :
                                  FVector(-3740.-39.*I,2565.-82.*I,0));
        USceneComponent* Cliente = Grupo(C);
        Cliente->SetWorldRotation(FRotator(0,67.6,0));
        Figura(Cliente,16+I%2);
        Fila.Add(Cliente);
        CuerposFila.Add(Cuerpo(Cliente,23,80));
    }

    if (!bBanco)
    {
        for (int32 I=0; I<2; ++I)
        {
            Viandantes[I]=Grupo(PuntoRuta(144.-I*19.));
            Figura(Viandantes[I],16+I,&PasoVecino[I]);
        }
        for (int32 I=0; I<24; ++I)
        {
            auto* G=Grupo(Piso(PuntoRuta(I*.75)+FVector(FMath::Sin(I*1.94)*21.,0,0))+FVector(0,0,1.1));
            G->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(I*1.25),0));
            Figura(G,8);
            Rastro.Add(G);
        }
    }
    // Los dos decorados narrativos quedan fuera del recorte de 1,5 km y sin colisión.
    // La cámara cambia temporalmente. El personaje y la carga nunca abandonan su calle.
    const auto Escena = [&](int32 Modelo, FVector Origen)
    {
        Figura(Grupo(Origen),Modelo);
        ACameraActor* Vista = GetWorld()->SpawnActor<ACameraActor>();
        if (Vista)
        {
            const FVector Ojo = Origen+FVector(435,-140,140);
            Vista->SetActorLocationAndRotation(Ojo,(Origen+FVector(0,0,12)-Ojo).Rotation());
            Vista->GetCameraComponent()->SetFieldOfView(57);
            Vista->GetCameraComponent()->bConstrainAspectRatio=false;
        }
        return Vista;
    };
    VistaMolino = Escena(23,FVector(100000,100000,8000));
    VistaHorno = Escena(24,FVector(100000,-100000,8000));
    return true;
}

AActor* ACalle::CamaraRelato(Sep::Espacio Escena) const
{
    if (Escena==Sep::Espacio::Molino) return VistaMolino.Get();
    if (Escena==Sep::Espacio::Horno) return VistaHorno.Get();
    return nullptr;
}

void ACalle::Animar(FMarchaSep& M, float Dt, double Velocidad)
{
    if (!M.Malla) return;
    const auto& Clip = M.Ciclo;
    const FTransform Raiz = M.Malla->GetComponentTransform();
    const auto Actual = Raiz.GetLocation();
    const double Recorrido = FVector::Dist2D(Actual,M.Anterior);
    const float Yaw = float(Raiz.Rotator().Yaw);
    if (M.bActualizada && Recorrido<.1 && Velocidad<.1 && M.Peso<.001f && FMath::Abs(Yaw-M.Yaw)<.05f) return;
    if (M.bActualizada && Recorrido<100) M.Fase += float(Recorrido)/(Clip.Velocidad*Clip.Duracion);
    M.Fase -= FMath::FloorToFloat(M.Fase);
    M.Peso = FMath::FInterpConstantTo(M.Peso,FMath::Clamp(float(Velocidad)/65.f,0.f,1.f),Dt,6.f);
    M.Anterior=Actual;
    M.Yaw=Yaw;
    M.bActualizada=true;
    const auto Punto = Clip.Ancla(M.Fase,M.Peso);
    M.Ancla = FVector(Punto.X,Punto.Y,Punto.Z);

    // Se remuestrean los dos ciclos medidos según distancia real recorrida, no por fotograma.
    for (uint32 Parte=0; Parte<Clip.Partes; ++Parte)
    {
        const auto Delta = Clip.Pose(Parte,M.Fase,M.Peso);
        const auto Fin = Clip.Inicio(Parte)+Clip.Cantidad(Parte);
        for (uint32 I=Clip.Inicio(Parte); I<Fin; ++I)
        {
            const auto& B = M.Inicial[I];
            const auto& N = M.NormalInicial[I];
            const auto Q = Delta.Aplicar(B.X,B.Y,B.Z,true);
            const auto R = Delta.Aplicar(N.X,N.Y,N.Z,false);
            M.Deformada[I] = FVector(Q.X,Q.Y,Q.Z);
            M.Normales[I] = FVector(R.X,R.Y,R.Z).GetSafeNormal();
        }
    }
    // Ajuste de apoyo aproximado al relieve de colisión, sin discretizar peldaños.
    const auto Apoyo = [&](uint32 Pie)
    {
        const uint32 InicioPie=Clip.Inicio(Pie);
        const uint32 FinPie=InicioPie+Clip.Cantidad(Pie);
        FVector Centro = FVector::ZeroVector;
        for (uint32 I=InicioPie; I<FinPie; ++I) Centro+=M.Deformada[I];
        Centro/=double(FinPie-InicioPie);
        const double Z = Piso(Raiz.TransformPosition(Centro)).Z - Actual.Z;
        for (uint32 I=InicioPie; I<FinPie; ++I) M.Deformada[I].Z+=Z;
        for (uint32 I=Clip.Inicio(Pie-1); I<InicioPie; ++I)
            M.Deformada[I].Z+=Z*FMath::Clamp((48.-M.Inicial[I].Z)/36.,0.,1.);
    };
    if (Clip.Modelo==7) { Apoyo(7); Apoyo(10); Apoyo(13); Apoyo(16); }
    else if (Clip.Modelo==16) { Apoyo(8); Apoyo(11); }
    else { Apoyo(7); Apoyo(9); }
    const TArray<FProcMeshTangent> SinTangentes;
    M.Malla->UpdateMeshSection(0,M.Deformada,M.Normales,M.UV,M.Colores,SinTangentes);
}

bool ACalle::PuedeMostrar(FVector Pies, FVector Animal, int32 Actual, int32 Nuevo) const
{
    for (const FReferenciaSep& R : Vuelo)
    {
        const auto& P=R.Planta;
        if (P.Capa()<=Actual || P.Capa()>Nuevo) continue;
        if (P.Ocupa(Pies.X,Pies.Y,Control.Radio) || P.Ocupa(Animal.X,Animal.Y,Control.RadioMula)) return false;
    }
    return true;
}

void ACalle::MostrarReferencias(int32 Modo)
{
    Referencias = FMath::Clamp(Modo,0,2);
    // F2 muestra la ortofoto bajo los objetos. El firme superpuesto la ocultaría.
    for (int32 I=0; I<Estudios.Num(); ++I)
    {
        const auto GrupoVisual=GruposVisuales[I];
        const bool bMostrar=GrupoVisual==2003 ? !bOrto : GrupoVisual==2004 ? Referencias>0 :
                            GrupoVisual==2005 ? Referencias>1 : true;
        Estudios[I]->SetVisibility(bLaboratorio && bFachadas && bMostrar);
    }
    for (const FReferenciaSep& R : Vuelo)
    {
        const auto& P=R.Planta;
        const bool bActiva = bLaboratorio && Referencias>=P.Capa();
        if (bActiva)
        {
            const FVector Z(0,0,P.Alto*.5);
            R.Volumen->SetWorldLocationAndRotation(Piso(FVector(P.X,P.Y,0))+Z,FRotator(0,P.Azimut,0));
        }
        R.Volumen->SetCollisionEnabled(bActiva ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
    }
}

bool ACalle::AlternarOrto()
{
    if (bBanco) return false;
    UMaterialInterface* M = bOrto ? Tinte(0x88867b) :
        LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materiales/M_Orto.M_Orto"),nullptr,LOAD_NoWarn);
    if (!M) return false;
    for (UProceduralMeshComponent* C : {Terreno.Get(),CentroRef.Get(),CentroLab.Get(),BordeLab.Get()}) C->SetMaterial(0,M);
    bOrto = !bOrto;
    MostrarReferencias(Referencias);
    return true;
}

FVector ACalle::PuntoRuta(double Metros) const
{
    if (Recorrido.IsEmpty()) return Inicio;
    if (Metros<=0.) return Recorrido[0];
    for (int32 I=1; I<Abscisas.Num(); ++I)
    {
        if (Abscisas[I]<Metros) continue;
        const double L=Abscisas[I]-Abscisas[I-1];
        return L>0. ? FMath::Lerp(Recorrido[I-1],Recorrido[I],(Metros-Abscisas[I-1])/L) : Recorrido[I];
    }
    return Recorrido.Last();
}

void ACalle::OrientarPersonas(float Dt, FVector Pies)
{
    constexpr double Yaws[7]={180.,143.24,180.,-88.81,180.,88.81,-28.65};
    for (int32 I=0; I<Sep::Personas; ++I)
    {
        auto& V=Gente[I];
        if (!V.bPresente || (I==Sep::Id(Sep::Sitio::Lope) && bRondaActiva)) continue;
        const FVector Delta=Pies-V.Punto;
        const double Yaw=Delta.Size2D()<360. ? Delta.Rotation().Yaw : Yaws[I];
        const FRotator R(0,Yaw,0);
        V.Raiz->SetWorldRotation(FMath::RInterpConstantTo(V.Raiz->GetComponentRotation(),R,Dt,175.f));
    }
}

void ACalle::Pasear(const Sep::Estado& E, float Dt, FVector Pies)
{
    using S=Sep::Sitio;
    const auto Mover=[&](USceneComponent* Raiz, FMarchaSep& MarchaLocal, FVector Destino, double Maximo, bool bReponer)
    {
        const FVector Pos=Raiz->GetComponentLocation();
        const double Distancia=FVector::Dist2D(Pos,Destino);
        const bool bColocar=bReponer || !MarchaLocal.bActualizada;
        const double Fraccion=bColocar || Distancia<.001 ? 1. : FMath::Min(1.,Dt*Maximo/Distancia);
        const FVector Q=Piso(FMath::Lerp(Pos,Destino,Fraccion));
        const FVector Z(0,0,85);
        const bool bLibre=bColocar || (Distancia>.001 && Transitable(Q,26.) &&
            !GetWorld()->SweepTestByChannel(Pos+Z,Q+Z,FQuat::Identity,ECC_Visibility,
                   FCollisionShape::MakeCapsule(26.f,65.f),FCollisionQueryParams(NAME_None,true)));
        const double D=bLibre ? FVector::Dist2D(Pos,Q) : 0.;
        if (bLibre)
        {
            if (D>.01)
            {
                const FRotator R(0,(Q-Pos).Rotation().Yaw,0);
                Raiz->SetWorldRotation(bColocar ? R : FMath::RInterpConstantTo(Raiz->GetComponentRotation(),R,Dt,225.f));
            }
            Raiz->SetWorldLocation(Q);
        }
        Animar(MarchaLocal,Dt,Dt>0.f && !bColocar ? D/Dt : 0.);
    };

    // Ida desde el encuentro ante el Azogue, contacto con Domingo y vuelta.
    // La ronda existe solo en el ensayo cuyo hueco permite cruzar el eje.
    auto& Lope=Gente[Sep::Id(S::Lope)];
    const double Minutos=E.Minuto%60+FraccionMinuto;
    const bool bRonda=bLaboratorio && Lope.bPresente && Minutos>=24 && Minutos<36;
    const FVector InicioRonda=PuntoRuta(161.);
    const double Enlace=FVector::Dist2D(BaseLope,InicioRonda)*.01;
    const double L=bRonda ? FMath::Min(FMath::Min(Minutos-24.,36.-Minutos)*2.45/Sep::MinutosPorSegundo,Enlace+23.90) : 0.;
    const FVector DestinoLope=L<=Enlace ? FMath::Lerp(BaseLope,InicioRonda,L/FMath::Max(.001,Enlace)) :
                                            PuntoRuta(161.+L-Enlace);
    if (bRonda!=bRondaActiva)
    {
        bRondaActiva=bRonda;
        Lope.Volumen->SetCollisionResponseToChannel(ECC_Pawn,bRonda ? ECR_Ignore : ECR_Block);
    }
    Mover(Lope.Raiz,MarchaLope,DestinoLope,255.,Dt==0 || !bRonda);
    Lope.Punto=Lope.Raiz->GetComponentLocation();
    if (bRonda && L>=Enlace+23.89)
        Lope.Raiz->SetWorldRotation(FRotator(0,(Vecino(S::Domingo).Punto-Lope.Punto).Rotation().Yaw,0));
    OrientarPersonas(Dt,Pies);

    // Dos recorridos en sentidos alternos. Los desvíos se ensayan sin mover las fachadas.
    Paseo=FMath::Fmod(Paseo+Dt*1.13,244.);
    const bool bHorario=E.Minuto>=370 && E.Minuto<1200;
    for (int32 I=0; I<2; ++I)
    {
        USceneComponent* Raiz=Viandantes[I];
        if (Raiz->IsVisible()!=bHorario) Raiz->SetVisibility(bHorario,true);
        if (!bHorario) continue;
        const double F=FMath::Fmod(Paseo+I*19.,244.);
        const double Estacion=22.+FMath::Abs(F-122.);
        const FVector Centro=PuntoRuta(Estacion);
        const FVector Frente=(PuntoRuta(Estacion+(F>122. ? .3 : -.3))-Centro).GetSafeNormal2D();
        const FVector Izquierda(Frente.Y,-Frente.X,0);
        FVector Objetivo=Centro;
        double Mejor=-1.e9;
        for (const double Desvio : {83.,110.,138.,55.,30.,0.,-55.,-84.,-112.,-139.})
        {
            const FVector Q=Piso(Centro+Izquierda*Desvio);
            if (!Transitable(Q,31.)) continue;
            const FVector Z(0,0,80);
            if (!Visible(Piso(Centro)+Z,Q+Z)) continue;
            double Nota=-FMath::Abs(83.-Desvio);
            const auto Evitar=[&](FVector Otro,double Radio)
            {
                Nota-=9.*FMath::Max(0.,Radio-FVector::Dist2D(Otro,Q));
            };
            Evitar(Pies,80.);
            Evitar(PuntoMula(),138.);
            Evitar(Viandantes[1-I]->GetComponentLocation(),70.);
            Evitar(Vecino(S::Corral).Punto,140.);
            Evitar(Carro->GetComponentLocation(),140.);
            for (int32 J=0; J<Sep::Personas; ++J)
                if (Gente[J].bPresente) Evitar(Gente[J].Punto,72.);
            if (Nota>Mejor) { Mejor=Nota; Objetivo=Q; }
            if (Nota==0.) break;
        }
        Mover(Raiz,PasoVecino[I],Objetivo,165.,Dt==0);
    }
}
