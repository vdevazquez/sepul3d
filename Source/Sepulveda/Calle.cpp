#include "Calle.h"
#include "Nucleo/Auxilio.h"
#include "Nucleo/Levante.h"
#include "Nucleo/Fernan.h"
#include "Nucleo/Muretes.h"

#include "Nucleo/Claves.h"
#include "Nucleo/Malla.h"
#include "Nucleo/Indicios.h"
#include "Nucleo/Oficios.h"
#include "Nucleo/Ensayo.h"
#include "Nucleo/Caliza.h"
#include "Nucleo/Paramento.h"
#include "Nucleo/Relieve.h"
#include "Nucleo/Recorte.h"
#include "Nucleo/Borde.h"
#include "Nucleo/Llegada.h"
#include "Nucleo/Semillas.h"
#include "Nucleo/Ramal.h"
#include "Nucleo/Perfil.h"
#include "Nucleo/Recinto.h"
#include "Nucleo/Fueros.h"
#include "Nucleo/Soportal.h"
#include "CollisionShape.h"
#include "CollisionQueryParams.h"
#include "Nucleo/Encuentro.h"
#include "Nucleo/Camara.h"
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
        void Crear(UProceduralMeshComponent* M, UMaterialInterface* Mat, int32 Seccion=0, bool bColision=true, bool bAtlas=false)
        {
            if (Pos.IsEmpty()) return;
            M->bUseAsyncCooking = false;
            M->bUseComplexAsSimpleCollision = true;
            M->SetCollisionProfileName(TEXT("BlockAll"));
            M->SetCanEverAffectNavigation(false);
            if (bAtlas)
            {
                TArray<FVector2D> Gruesa,Fina,Vacia;
                for (const auto& Par:UV)
                {
                    const auto U=SepCaliza::Desdoblar(float(Par.X),true);
                    const auto V=SepCaliza::Desdoblar(float(Par.Y),true);
                    Gruesa.Emplace(U.Grueso,V.Grueso);
                    Fina.Emplace(U.Fino,V.Fino);
                }
                M->CreateMeshSection(Seccion, Pos, Tri, Norm, UV, Gruesa, Fina, Vacia, Col, Tang, bColision);
            }
            else M->CreateMeshSection(Seccion, Pos, Tri, Norm, UV, Col, Tang, bColision);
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

bool ACalle::CrearBorde(TArray<uint8>& Omitidas,const SepTabicas::Presentacion& Escalones)
{
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes,*RutaDatos(TEXT("Borde.spl")))) return false;
    SepGeo::Parche B;
    Omitidas.SetNumUninitialized(SepGeo::CeldasLab);
    if (!SepGeo::LeerBorde(Bytes.GetData(),Bytes.Num(),Omitidas.GetData(),Omitidas.Num(),B)) return false;
    if (!SondaLaboratorio.Preparar(B)) return false;
    if (!Escalones.Compatible(B) || !AlturasBota.Preparar(Escalones)) return false;
    FSeccionSep Partes[3],Talud,Perfil,FirmeTabicas[2];
    UMaterialInterface* Piedra=bSinCaliza ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Muro.M_Muro"),nullptr,LOAD_NoWarn);
    const bool bHayPared=Piedra && SepTalud::Resolver(B,[&](uint32,const SepTalud::Punto& Q){
        Talud.Tri.Add(Talud.Pos.Num());
        Talud.Pos.Emplace(Q.Pos.X,Q.Pos.Y,Q.Pos.Z);
        Talud.Norm.Emplace(Q.Normal.X,Q.Normal.Y,Q.Normal.Z);
        Talud.UV.Emplace(Q.U,Q.V);
        Talud.Col.Emplace(Q.R,Q.G,Q.B,255);
        auto& Tangente=Talud.Tang.AddDefaulted_GetRef();
        Tangente.TangentX=FVector(Q.Tangente.X,Q.Tangente.Y,Q.Tangente.Z);
        Tangente.bFlipTangentY=Q.Invertir;
    });
    const auto AnadirTriangulo=[](const SepGeo::Parche& Superficie,uint32 I,FSeccionSep& S)
    {
        FVector P[3];
        for (uint32 J=0; J<3; ++J)
        {
            const auto Q=Superficie.Vertice(Superficie.Indice(I,J));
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
        return true;
    };
    for (uint32 I=0; I<B.Tri; ++I)
    {
        if (bHayPared && SepTalud::EnPared(B,I)) continue;
        if (!AnadirTriangulo(B,I,Escalones.Sustituye(I)?Perfil:Partes[B.Indice(I,3)])) return false;
    }
    const auto& Malla=Escalones.Malla;
    for (uint32 I=0;I<Malla.Tri;++I)
        if (!AnadirTriangulo(Malla,I,FirmeTabicas[Malla.Indice(I,3)])) return false;
    Partes[0].Crear(BordeLab,Tinte(0x88867b),0);
    Partes[1].Crear(BordeLab,Tinte(0xb9ac94),1);
    Partes[2].Crear(BordeLab,Tinte(0xad9f85),2);
    if (bHayPared) Talud.Crear(BordeLab,Piedra,3,true,true);
    // Dejar solo el perfil continuo en Chaos. Las dos secciones nuevas
    // reciben y proyectan sombra, pero no intervienen en trazas ni barridos.
    Perfil.Crear(BordeLab,Tinte(0x88867b),4,true);
    FirmeTabicas[0].Crear(BordeLab,Tinte(0x88867b),5,false);
    FirmeTabicas[1].Crear(BordeLab,Tinte(0x968978),6,false);
    VerTabicas(true);
    return true;
}

void ACalle::VerTabicas(bool bDetalle)
{
    BordeLab->SetMeshSectionVisible(4,!bDetalle);
    BordeLab->SetMeshSectionVisible(5,bDetalle);
    BordeLab->SetMeshSectionVisible(6,bDetalle);
}

double ACalle::PisoVisible(SepGeo::Posicion Q) const
{
    double Z=0.;
    if (bLaboratorio && AlturasBota.Medir(Q,Z)) return Z;
    return Piso(FVector(Q.X,Q.Y,Q.Z)).Z;
}

bool ACalle::CrearRelieve()
{
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes,*RutaDatos(TEXT("Maqueta.spl")))) return false;
    FSeccionSep Suelo, Referencia, Laboratorio, Edificios, Azogue, Ensayo, Sustituidas, Fisica, Corte;
    TArray<uint8> Recorte, Separar;
    SepGeo::Recorte Limites;
    Separar.SetNumUninitialized(SepGeo::CarasLab);
    if (!FFileHelper::LoadFileToArray(Recorte,*RutaDatos(TEXT("Recorte.spl"))) ||
        !SepGeo::LeerRecorte(Recorte.GetData(),Recorte.Num(),Separar.GetData(),Separar.Num(),Limites)) return false;
    bool bIndices=true;
    TArray<uint8> SueloNube;
    if (!FFileHelper::LoadFileToArray(SueloNube,*RutaDatos(TEXT("Suelo2025.spl")))) return false;
    TArray<uint8> Omitidas;
    if (!CrearBorde(Omitidas,Limites.Escalones)) return false;
    bool bCentroLeido = false;
    bool bBaseLeida = false;
    TArray<TSharedPtr<FJsonValue>> Lista;
    if (!LeerJSON(TEXT("Sustituidas.json"),Lista)) return false;
    TSet<int32> EstudiosActivos;
    for (const auto& Valor : Lista)
    {
        const int32 Id=int32(Valor->AsNumber());
        if (Id<0 || Id>1122 || Id==591) return false;
        EstudiosActivos.Add(Id);
    }
    ParedesMula.Celdas.clear();
    const bool bLeida = SepGeo::Leer(Bytes.GetData(), Bytes.Num(), [&](const SepGeo::Bloque& B)
    {
        ParedesMula.Edificio(B);
        if (B.Id == -1)
        {
            SondaOriginal.Preparar(B);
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
                SondaLaboratorio.Anotar(P);
                Laboratorio.Pos.Emplace(P.X,P.Y,P.Z);
                Laboratorio.UV.Emplace(.5+P.Y/150000.,.5-P.X/150000.);
                Laboratorio.Norm.Add(FVector::ZeroVector);
            },[&](int32 A,int32 C,int32 D)
            {
                const FVector N=FVector::CrossProduct(Laboratorio.Pos[D]-Laboratorio.Pos[A],Laboratorio.Pos[C]-Laboratorio.Pos[A]);
                Laboratorio.Norm[A]+=N; Laboratorio.Norm[C]+=N; Laboratorio.Norm[D]+=N;
                const int32 Cara=SepGeo::IndiceSuelo(A,C,D);
                if (Cara<0) { bIndices=false; return; }
                auto& L=Separar[Cara] ? Fisica.Tri : Laboratorio.Tri;
                L.Add(A); L.Add(C); L.Add(D);
            },Omitidas.GetData());
            for (FVector& N : Laboratorio.Norm) N.Normalize();
        }
        else if (B.Id == -2)
        {
            bBaseLeida=ColisionPuerta.LeerBase(B);
            Ensayo.Agregar(B);
        }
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
    if (!bLeida || !bCentroLeido || !bBaseLeida || !bIndices || Fisica.Tri.Num()!=3*Limites.Originales) return false;
    // Secciones 1 y 2 de LiDAR2025. La primera mantiene la colisión, la segunda
    // solo dibuja las porciones exteriores en las caras que pasan bajo una cubierta.
    for (int32& I:Fisica.Tri)
    {
        Fisica.Norm.Add(Laboratorio.Norm[I]);
        Fisica.UV.Add(Laboratorio.UV[I]);
        I=Fisica.Pos.Add(Laboratorio.Pos[I]);
    }
    for (int32 I=0;I<Limites.Exteriores;++I) for (int32 J=0;J<3;++J)
    {
        const auto V=Limites.Vertice(I,J);
        FVector Normal=FVector::ZeroVector;
        FVector2D UV=FVector2D::ZeroVector;
        double Z=0.;
        SepGeo::Pesos(Limites.Indice(I),V,[&](int K,double Peso)
        {
            Normal+=Laboratorio.Norm[K]*Peso;
            UV+=Laboratorio.UV[K]*Peso;
            Z+=Laboratorio.Pos[K].Z*Peso;
        });
        if (FMath::Abs(Z-V.Z)>.10) return false;
        Corte.Tri.Add(Corte.Pos.Emplace(V.X,V.Y,V.Z));
        Corte.Norm.Add(Normal.GetSafeNormal());
        Corte.UV.Add(UV);
    }
    Suelo.Crear(Terreno,Tinte(0x88867b));
    Referencia.Crear(CentroRef,Tinte(0x88867b));
    Fisica.Crear(CentroLab,Tinte(0x88867b),1);
    Corte.Crear(CentroLab,Tinte(0x88867b),2,false);
    Laboratorio.Crear(CentroLab,Tinte(0x88867b),0);
    CentroLab->SetMeshSectionVisible(1,false);
    CentroLab->SetMeshSectionVisible(2,true);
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
    for (auto& P : PasoAzogue) P=Piso(P);
    for (auto& V : Gente) if (V.Raiz) V.PuestoInicial=Piso(V.PuestoInicial);
    for (auto& C : InicioClientes) C=Piso(C);
    for (auto* C : Fila) C->SetWorldLocation(Piso(C->GetComponentLocation()));
    for (auto& Postura:Posturas) Postura.bActualizada=false;
    for (auto* C : Rastro) C->SetWorldLocation(Piso(C->GetComponentLocation()));
    for (auto* C : {Puesto,Carro}) if (C) C->SetWorldLocation(Piso(C->GetComponentLocation()));
    AsentarObjetos();
}

bool ACalle::PuedeConmutar(FVector Pies,FVector Animal,int32 Modo) const
{
    if (!bHayVano || (!bLaboratorio && DentroDelCierre(Pies,Animal))) return false;
    const FBox Margen = Pieza->Bounds.GetBox().ExpandBy(FVector(120,120,350));
    if (Margen.IsInsideOrOn(Pies) || Margen.IsInsideOrOn(Animal)) return false;
    if (bLaboratorio) return true;
    // Una caja envolvente ampliada invadía los pasos junto al pórtico
    // incluso en ausencia del mueble. Medir sobre la capa de destino.
    FVector PieLab,MulaLab;
    if (!MedirPiso(Pies,PieLab,true) || !MedirPiso(Animal,MulaLab,true)) return false;
    if (SepGeo::OcupaMueble(HuellasMuebles,{PieLab.X,PieLab.Y,PieLab.Z},Control.Radio) ||
        SepGeo::OcupaMueble(HuellasMuebles,{MulaLab.X,MulaLab.Y,MulaLab.Z},Control.RadioMula)) return false;
    return PuedeMostrar(PieLab,MulaLab,0,Modo);
}

bool ACalle::AlternarVano(FVector Pies, const Sep::Estado& E)
{
    if (E.Escena!=Sep::Espacio::Calle || (!bLaboratorio && AfectaPretil(Pies,PuntoMula(),E.Ramal)) ||
        (!bLaboratorio && AfectaLevante(Pies,PuntoMula(),Vecino(Sep::Sitio::Mula).Raiz->GetComponentRotation().Yaw,E.Ramal)) ||
        (!bLaboratorio && AfectaFernan(Pies,PuntoMula(),Vecino(Sep::Sitio::Mula).Raiz->GetComponentRotation().Yaw,E.Ramal)) ||
        (!bLaboratorio && AfectaMuretes(Pies,PuntoMula(),Vecino(Sep::Sitio::Mula).Raiz->GetComponentRotation().Yaw,E.Ramal)) ||
        !PuedeConmutar(Pies,PuntoMula(),Referencias)) return false;
    MostrarCapa(!bLaboratorio);
    if (!bLaboratorio && bRondaActiva)
    {
        // El itinerario de Lope solo existe con el paso de ensayo. Reasignar
        // su puesto antes del autoguardado del mismo evento, sin pasar la hora.
        ActualizarPuesto(E,Pies);
        bRondaActiva=false;
    }
    return true;
}

bool ACalle::AjustarPuerta(FVector& Pies,double Radio,bool bAntigua) const
{
    if (!bLaboratorio) return true;
    SepGeo::Posicion P{Pies.X,Pies.Y,Pies.Z};
    if (!ColisionPuerta.Invade(P,Radio-.5)) return true;
    if (!bAntigua) return false;
    SepGeo::Guia Cruce;
    for (const auto& A:PasoAzogue)
        if (!Cruce.Incluir({A.X,A.Y,A.Z})) return false;
    if (!ColisionPuerta.Recuperar(P,Radio,Cruce)) return false;
    const FVector Nuevo=Piso(FVector(P.X,P.Y,P.Z));
    if (!Transitable(Nuevo,Radio)) return false;
    Pies=Nuevo;
    return true;
}

bool ACalle::DentroDelCierre(FVector Pies,FVector Animal) const
{
    return bFachadas && SepRescate::Necesita({Pies.X,Pies.Y,Pies.Z},{Animal.X,Animal.Y,Animal.Z},
                                           Control.Radio,Control.RadioMula);
}

bool ACalle::AjustarCierre(FVector& Pie,FVector& Animal,bool bRamal) const
{
    if (!bLaboratorio || !DentroDelCierre(Pie,Animal)) return true;
    using P=SepGeo::Posicion;
    P A{Pie.X,Pie.Y,Pie.Z},B{Animal.X,Animal.Y,Animal.Z};
    const auto Medir=[&](P& Lugar,double Radio,bool bEvitarEscalera)
    {
        const auto CercaDe=[&](const TArray<FVector>& Camino,double Margen)
        {
            for (int32 I=1;I<Camino.Num();++I)
            {
                const auto& U=Camino[I-1];
                const auto& V=Camino[I];
                if (SepRescate::Dist2(Lugar,SepRescate::Tramo{{U.X,U.Y,0.},{V.X,V.Y,0.}})<Margen*Margen)
                    return true;
            }
            return false;
        };
        if (!CercaDe(Cuesta,580.)) return false;
        if (bEvitarEscalera)
            for (const FEjeSep& Eje:Ejes) if (Eje.bEscalera && CercaDe(Eje.Puntos,112.)) return false;
        FVector Suelo;
        if (!MedirPiso(FVector(Lugar.X,Lugar.Y,0.),Suelo)) return false;
        Lugar.Z=Suelo.Z;
        for (const auto& H:HuellasMuebles) if (H.Invade(Lugar,Radio)) return false;
        for (const auto& R:Vuelo) if (R.Planta.Ocupa(Lugar.X,Lugar.Y,Radio)) return false;
        return Transitable(Suelo,Radio) &&
               LibreDeActores(Suelo,Radio,Vecino(Sep::Sitio::Mula).Volumen);
    };
    const auto Cuerda=[&](P Arriera,P Mula)
    {
        const FVector U(Arriera.X,Arriera.Y,Arriera.Z+90.),V(Mula.X,Mula.Y,Mula.Z+120.);
        return !GetWorld()->SweepTestByChannel(U,V,FQuat::Identity,ECC_Visibility,
                   FCollisionShape::MakeSphere(10.f),FCollisionQueryParams(NAME_None,true));
    };
    if (SepRescate::Recuperar(A,B,true,bRamal,Control.Radio,Control.RadioMula,Medir,Cuerda)
        !=SepRescate::Resultado::Reubicada) return false;
    Pie=FVector(A.X,A.Y,A.Z);
    Animal=FVector(B.X,B.Y,B.Z);
    return true;
}

bool ACalle::AfectaPretil(FVector Pies,FVector Animal,bool bRamal) const
{
    return bFachadas && SepFueros::Necesita({Pies.X,Pies.Y,Pies.Z},{Animal.X,Animal.Y,Animal.Z},
                                           bRamal,Control.Radio,Control.RadioMula);
}

bool ACalle::AjustarPretil(FVector& Pie,FVector& Animal,bool bRamal,int32 PlanoGuardado) const
{
    if (!bLaboratorio || !AfectaPretil(Pie,Animal,bRamal)) return true;
    using P=SepGeo::Posicion;
    P A{Pie.X,Pie.Y,Pie.Z},B{Animal.X,Animal.Y,Animal.Z};
    const auto Espacio=[&](P& Q,P Entrada,double Radio)
    {
        if (SepRescate::Dist2(Q,Entrada)<1.e-10) return true;
        FVector PisoActual;
        if (!MedirPiso(FVector(Q.X,Q.Y,0.),PisoActual) || FMath::Abs(PisoActual.Z-Q.Z)>2.) return false;
        Q.Z=PisoActual.Z;
        for (const auto& H:HuellasMuebles) if (H.Invade(Q,Radio)) return false;
        for (const auto& Objeto:Vuelo) if (Objeto.Planta.Ocupa(Q.X,Q.Y,Radio)) return false;
        return Transitable(PisoActual,Radio) && LibreDeActores(PisoActual,Radio,Vecino(Sep::Sitio::Mula).Volumen);
    };
    const auto Validar=[&](P& Persona,P& Acemila)
    {
        if (!Espacio(Persona,A,Control.Radio) || !Espacio(Acemila,B,Control.RadioMula)) return false;
        if (!bRamal) return true;
        const FVector U(Persona.X,Persona.Y,Persona.Z+90.),V(Acemila.X,Acemila.Y,Acemila.Z+120.);
        return !GetWorld()->SweepTestByChannel(U,V,FQuat::Identity,ECC_Visibility,
                   FCollisionShape::MakeSphere(10.f),FCollisionQueryParams(NAME_None,true));
    };
    if (SepFueros::Recuperar(A,B,PlanoGuardado,true,bRamal,Control.Radio,Control.RadioMula,Validar)
        !=SepFueros::Resultado::Reubicada) return false;
    Pie=FVector(A.X,A.Y,A.Z);
    Animal=FVector(B.X,B.Y,B.Z);
    return true;
}

bool ACalle::AjustarSoportal(FVector& Pie,FVector& Animal,double& Giro,bool bRamal,
                              int32 PlanoGuardado,bool& bCambio) const
{
    SepGeo::Posicion A{Pie.X,Pie.Y,Pie.Z},B{Animal.X,Animal.Y,Animal.Z};
    const auto Cota=[&](SepGeo::Posicion Q){return Piso(FVector(Q.X,Q.Y,Q.Z)).Z;};
    double Angulo=FMath::DegreesToRadians(Giro);
    const auto Resultado=SepPortal::Recuperar(A,B,Angulo,bRamal,PlanoGuardado,bLaboratorio,Cota);
    bCambio=Resultado==SepPortal::Resultado::Reubicada;
    if (!bCambio) return Resultado==SepPortal::Resultado::SinCambio;
    const FVector Apoyo(A.X,A.Y,A.Z),Bestia(B.X,B.Y,B.Z);
    if (!Transitable(Apoyo,Control.Radio-.05) || !Transitable(Bestia,Control.RadioMula-.05) ||
        (bRamal && !RamalLibre(Bestia,Apoyo))) return false;
    Pie=Apoyo;
    Animal=Bestia;
    Giro=FMath::RadiansToDegrees(Angulo);
    return true;
}

bool ACalle::AfectaLevante(FVector Pie,FVector Animal,double Giro,bool bRamal) const
{
    const auto Cota=[&](SepGeo::Posicion Q)
    {
        double Z=0.;
        return SondaLaboratorio.Medir(Q,Z) ? Z : Piso(FVector(Q.X,Q.Y,Q.Z),true).Z;
    };
    return bFachadas && SepLevante::Estorba({Pie.X,Pie.Y,Pie.Z},{Animal.X,Animal.Y,Animal.Z},
                                             FMath::DegreesToRadians(Giro),bRamal,Cota);
}

bool ACalle::AjustarLevante(FVector& Pie,FVector& Animal,double& Giro,bool bRamal,
                            int32 PlanoGuardado,bool& bCambio) const
{
    SepGeo::Posicion A{Pie.X,Pie.Y,Pie.Z},B{Animal.X,Animal.Y,Animal.Z};
    const auto Cota=[&](SepGeo::Posicion Q)
    {
        double Z=0.;
        return SondaLaboratorio.Medir(Q,Z) ? Z : Piso(FVector(Q.X,Q.Y,Q.Z)).Z;
    };
    double Angulo=FMath::DegreesToRadians(Giro);
    if (PlanoGuardado>=8) { bCambio=false; return PlanoGuardado<=SepFueros::Plano; }
    const auto Resultado=SepLevante::Recuperar(A,B,Angulo,bRamal,PlanoGuardado,bLaboratorio && bFachadas,Cota);
    bCambio=Resultado==SepLevante::Resultado::Reubicada;
    if (!bCambio) return Resultado==SepLevante::Resultado::SinCambio;
    return AplicarRescate(Pie,Animal,Giro,bRamal,A,B,Angulo);
}

bool ACalle::AfectaMuretes(FVector Pie,FVector Animal,double Giro,bool bRamal) const
{
    const auto Cota=[&](SepGeo::Posicion Q)
    {
        double Z=0.;
        return SondaLaboratorio.Medir(Q,Z) ? Z : Piso(FVector(Q.X,Q.Y,Q.Z),true).Z;
    };
    return bFachadas && SepMuretes::Estorba({Pie.X,Pie.Y,Pie.Z},{Animal.X,Animal.Y,Animal.Z},
                                             FMath::DegreesToRadians(Giro),bRamal,Cota);
}

bool ACalle::AjustarMuretes(FVector& Pie,FVector& Animal,double& Giro,bool bRamal,
                            int32 PlanoGuardado,bool& bCambio) const
{
    SepGeo::Posicion A{Pie.X,Pie.Y,Pie.Z},B{Animal.X,Animal.Y,Animal.Z};
    const auto Cota=[&](SepGeo::Posicion Q)
    {
        double Z=0.;
        return SondaLaboratorio.Medir(Q,Z) ? Z : Piso(FVector(Q.X,Q.Y,Q.Z)).Z;
    };
    double Angulo=FMath::DegreesToRadians(Giro);
    const auto Resultado=SepMuretes::Recuperar(A,B,Angulo,bRamal,PlanoGuardado,bLaboratorio && bFachadas,Cota);
    bCambio=Resultado==SepMuretes::Resultado::Reubicada;
    if (!bCambio) return Resultado==SepMuretes::Resultado::SinCambio;
    return AplicarRescate(Pie,Animal,Giro,bRamal,A,B,Angulo,!bRamal);
}

bool ACalle::AfectaFernan(FVector Pie,FVector Animal,double Giro,bool bRamal) const
{
    const auto Cota=[&](SepGeo::Posicion Q)
    {
        double Z=0.;
        return SondaLaboratorio.Medir(Q,Z) ? Z : Piso(FVector(Q.X,Q.Y,Q.Z),true).Z;
    };
    return bFachadas && SepFernan::Estorba({Pie.X,Pie.Y,Pie.Z},{Animal.X,Animal.Y,Animal.Z},
                                             FMath::DegreesToRadians(Giro),bRamal,Cota);
}

bool ACalle::AjustarFernan(FVector& Pie,FVector& Animal,double& Giro,bool bRamal,
                            int32 PlanoGuardado,bool& bCambio) const
{
    SepGeo::Posicion A{Pie.X,Pie.Y,Pie.Z},B{Animal.X,Animal.Y,Animal.Z};
    const auto Cota=[&](SepGeo::Posicion Q)
    {
        double Z=0.;
        return SondaLaboratorio.Medir(Q,Z) ? Z : Piso(FVector(Q.X,Q.Y,Q.Z)).Z;
    };
    double Angulo=FMath::DegreesToRadians(Giro);
    if (PlanoGuardado>=SepFernan::Revision) { bCambio=false; return PlanoGuardado<=SepFueros::Plano; }
    const auto Resultado=SepFernan::Recuperar(A,B,Angulo,bRamal,PlanoGuardado,bLaboratorio && bFachadas,Cota);
    bCambio=Resultado==SepFernan::Resultado::Reubicada;
    if (!bCambio) return Resultado==SepFernan::Resultado::SinCambio;
    return AplicarRescate(Pie,Animal,Giro,bRamal,A,B,Angulo);
}

bool ACalle::AplicarRescate(FVector& Pie,FVector& Animal,double& Giro,bool bRamal,
                             SepGeo::Posicion A,SepGeo::Posicion B,double Angulo,bool bPeldanos) const
{
    const auto Aceptar=[&](SepGeo::Posicion Q,FVector& AntesDe,double Radio,bool bEscaleraPermitida)
    {
        if (SepLevante::Dist2(Q,SepGeo::Posicion{AntesDe.X,AntesDe.Y,AntesDe.Z})<1.e-10) return true;
        FVector Apoyo;
        if (!MedirPiso(FVector(Q.X,Q.Y,Q.Z),Apoyo) || FMath::Abs(Apoyo.Z-Q.Z)>2.) return false;
        if (!Transitable(Apoyo,Radio-.05) || (!bEscaleraPermitida && EnEscalera(Apoyo)) ||
            !LibreDeActores(Apoyo,Radio,Vecino(Sep::Sitio::Mula).Volumen)) return false;
        AntesDe=Apoyo;
        return true;
    };
    FVector Nueva=Pie,NuevaMula=Animal;
    if (!Aceptar(A,Nueva,Control.Radio,bPeldanos && !bRamal) || !Aceptar(B,NuevaMula,Control.RadioMula,false) ||
        (bRamal && !RamalLibre(NuevaMula,Nueva))) return false;
    Pie=Nueva;
    Animal=NuevaMula;
    Giro=FMath::RadiansToDegrees(Angulo);
    return true;
}

bool ACalle::AjustarMuebles(FVector& Pie,FVector& Animal,bool bRamal) const
{
    if (!bLaboratorio) return true;
    if (HuellasMuebles.Num()!=Mobiliario.Num()) return false;
    const auto Intentar=[&](FVector& Donde,FVector Otro,bool bMula)
    {
        const double Radio=bMula ? Control.RadioMula : Control.Radio;
        SepGeo::Posicion P{Donde.X,Donde.Y,Donde.Z};
        FCollisionQueryParams Consulta(NAME_None,true);
        // Se ignora solo el mobiliario que ya encierra el pie, solo en el
        // barrido de salida. El destino se prueba con todas las colisiones.
        bool bDentro=false;
        for (int32 I=0;I<HuellasMuebles.Num();++I)
        {
            if (!HuellasMuebles[I].Invade(P,Radio)) continue;
            Consulta.AddIgnoredComponent(Mobiliario[I].Get());
            bDentro=bDentro || HuellasMuebles[I].Invade(P,Radio-.05);
        }
        if (!bDentro) return true;
        // Junto a una pared el centro guardado puede tener menos espacio
        // que el radio actual. El corredor de salida conserva como mínimo
        // el hueco disponible al inicio. El apoyo final exige el radio entero.
        const FVector Altura(0,0,85);
        const auto Cabe=[&](double R)
        {
            return !GetWorld()->OverlapBlockingTestByChannel(Donde+Altura,FQuat::Identity,ECC_Visibility,
                   FCollisionShape::MakeCapsule(float(R),67.f),Consulta);
        };
        double Paso=Radio-.5;
        if (!Cabe(Paso))
        {
            double Limite=Paso;
            Paso=4.;
            if (!Cabe(Paso)) return false;
            for (int32 I=0;I<8;++I)
            {
                const double Mitad=(Paso+Limite)*.5;
                if (Cabe(Mitad)) Paso=Mitad;
                else Limite=Mitad;
            }
        }
        const auto Admitir=[&](SepGeo::Posicion& Q)
        {
            const FVector Fin=Piso(FVector(Q.X,Q.Y,Q.Z));
            Q.Z=Fin.Z;
            const FVector Z(0,0,85);
            return (!bMula || !EnEscalera(Fin)) && Transitable(Fin,Radio) &&
                LibreDeActores(Fin,Radio,Vecino(Sep::Sitio::Mula).Volumen) &&
                !GetWorld()->SweepTestByChannel(Donde+Z,Fin+Z,FQuat::Identity,ECC_Visibility,
                   FCollisionShape::MakeCapsule(float(Paso),67.f),Consulta);
        };
        if (!SepGeo::ApartarDeMueble(HuellasMuebles,P,Radio,{Otro.X,Otro.Y,Otro.Z},
                                 Control.Radio+Control.RadioMula,Admitir)) return false;
        Donde=FVector(P.X,P.Y,P.Z);
        return true;
    };
    for (int32 Orden=0;Orden<2;++Orden)
    {
        FVector A=Pie,B=Animal;
        const bool bLibre=Orden==0 ? Intentar(A,B,false) && Intentar(B,A,true) :
                                     Intentar(B,A,true) && Intentar(A,B,false);
        if (!bLibre) continue;
        if (A.Equals(Pie,.01) && B.Equals(Animal,.01)) return true;
        if (bRamal && (FVector::Dist2D(A,B)>SepGeo::LongitudRamal || !RamalLibre(B,A))) continue;
        Pie=A;
        Animal=B;
        return true;
    }
    return false;
}

FVector ACalle::Piso(FVector Pos, bool bForzarEstudio) const
{
    FVector Apoyo;
    return MedirPiso(Pos,Apoyo,bForzarEstudio) ? Apoyo : Pos;
}

bool ACalle::MedirPiso(FVector Pos,FVector& Apoyo,bool bForzarEstudio) const
{
    if (bBanco) { Apoyo=FVector(Pos.X,Pos.Y,0); return true; }
    const FVector Desde(Pos.X,Pos.Y,27000), Hasta(Pos.X,Pos.Y,-27000);
    const auto Medir=[&](UPrimitiveComponent* Superficie)
    {
        FHitResult Hit;
        if (!Superficie || !Superficie->LineTraceComponent(Hit,Desde,Hasta,FCollisionQueryParams(NAME_None,true)))
            return false;
        Apoyo=Hit.ImpactPoint;
        return !Apoyo.ContainsNaN();
    };
    if (FMath::Abs(Pos.X)<=SepGeo::Semilado && FMath::Abs(Pos.Y)<=SepGeo::Semilado)
    {
        if (bForzarEstudio && !bLaboratorio)
        {
            Apoyo=Pos;
            return SondaLaboratorio.Medir({Pos.X,Pos.Y,Pos.Z},Apoyo.Z);
        }
        const bool bCorregida=bLaboratorio || bForzarEstudio;
        if (bCorregida && Medir(BordeLab.Get())) return true;
        if (Medir(bCorregida ? CentroLab.Get() : CentroRef.Get())) return true;
    }
    return Medir(Terreno.Get());
}

bool ACalle::Visible(FVector A, FVector B) const
{
    return !GetWorld()->LineTraceTestByChannel(A,B,ECC_Visibility,FCollisionQueryParams(NAME_None,true));
}

bool ACalle::Transitable(FVector Pos, double Radio) const
{
    if (!SepPerfil::EnMapa(Pos.X,Pos.Y)) return false;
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

void ACalle::AsentarObjetos(USceneComponent* Solo)
{
    // Se proyecta solo al cambiar la capa o el lugar de un indicio.
    const int32 Variante=!bLaboratorio ? 0 : (bOrto ? 1 : 2);
    for (auto& D:ObjetosDeSuelo)
    {
        if (Solo)
        {
            if (D.Malla->GetAttachParent()!=Solo) continue;
            // Un nuevo grupo o la carga de otro perfil cambian el origen de la proyección.
            for (int32 I=0;I<3;++I) {D.Pos[I].Reset();D.Normales[I].Reset();}
        }
        auto& Pos=D.Pos[Variante];
        auto& Norm=D.Normales[Variante];
        if (Pos.IsEmpty())
        {
            const auto& B=Modelos[D.Modelo];
            const auto* Padre=D.Malla->GetAttachParent();
            if (!Padre) continue;
            const FVector O=Padre->GetComponentLocation();
            const auto Angulo=FMath::DegreesToRadians(Padre->GetComponentRotation().Yaw);
            const SepGeo::PlanoIndicio Guia({O.X,O.Y,O.Z},Angulo);
            const auto Superficie=[&](SepGeo::Posicion P)
            {
                const FVector Pie=Piso(FVector(P.X,P.Y,0));
                const bool bPiedra=Variante==2 && bFachadas && TipoSuelo(Pie)!=SepAudio::Piso::Neutro;
                return Pie.Z+(bPiedra?1.:0.);
            };
            const bool bRuedas=SepOficio::Carro(D.Modelo);
            const auto Plano=bRuedas ? SepOficio::Asentar(Guia,B,Superficie) : SepOficio::Apoyo{};
            D.Altura[Variante]=FVector(0,0,Plano.Alzada);
            D.Giro[Variante]=FRotator(FMath::RadiansToDegrees(Plano.Cabeceo),0,FMath::RadiansToDegrees(Plano.Balanceo));
            Pos.Reserve(B.N);
            Norm.SetNumZeroed(B.N);
            for (uint32 I=0;I<B.N;++I)
            {
                const auto Local=B.Vertice(I).P;
                const auto Q=bRuedas ? Plano.Puntal(Guia,Local,Superficie) :
                    SepOficio::Mesa(D.Modelo) ? SepOficio::PataDeMesa(Guia,Local,Superficie) : Guia.Apoyar(Local,Superficie);
                Pos.Emplace(Q.X,Q.Y,Q.Z);
            }
            for (uint32 I=0;I<B.Tri*3;I+=3)
            {
                const auto A=B.Indice(I),U=B.Indice(I+1),V=B.Indice(I+2);
                const FVector Normal=FVector::CrossProduct(Pos[V]-Pos[A],Pos[U]-Pos[A]);
                Norm[A]+=Normal;
                Norm[U]+=Normal;
                Norm[V]+=Normal;
            }
            for (auto& N:Norm) if (!N.Normalize()) N=FVector::UpVector;
        }
        const TArray<FVector2D> UV;
        const TArray<FProcMeshTangent> Tang;
        D.Malla->SetRelativeLocationAndRotation(D.Altura[Variante],D.Giro[Variante]);
        D.Malla->UpdateMeshSection(0,Pos,Norm,D.UV,UV,UV,UV,D.Col,Tang);
    }
}

void ACalle::EscucharPisada(SepAudio::Mezcla& Sonido)
{
    if (Traslado.bActivo)
    {
        auto& T=Traslado;
        const double Antes=T.Escuchado;
        T.Escuchado=T.Ultimo;
        Sonido.ApoyarCascos(T.Paso.Golpes(Antes,T.Ultimo));
        for (std::size_t I=1;I<T.Camino.Pasos.size();++I)
        {
            const auto& Paso=T.Camino.Pasos[I];
            const double Pulso=T.Paso.Duracion()+T.Camino.Pisada(I);
            if (Pulso<=Antes || Pulso>T.Ultimo) continue;
            const int32 Lado=int32((I-1)%2);
            const auto& Pie=Paso.Botas[Lado].Pie;
            const auto& Anterior=T.Camino.Pasos[I-1].Botas[Lado].Pie;
            const FVector Apoyo(Pie.X,Pie.Y,CotaTraslado(Pie));
            const double Rapidez=SepPorte::Plano(Paso.Raiz.Pie,T.Camino.Pasos[I-1].Raiz.Pie)
                                 /FMath::Max(.001,Paso.T-T.Camino.Pasos[I-1].T);
            Sonido.Pisada(TipoSuelo(Apoyo),Lado,Rapidez,Apoyo.Z-CotaTraslado(Anterior));
        }
        return;
    }
    const unsigned Mascaras=Marcha.Pisadas.Consumir();
    for (int32 Lado=0;Lado<2;++Lado)
    {
        if (!(Mascaras&(1u<<Lado))) continue;
        const FVector P=Marcha.Impacto[Lado];
        auto PisoPisada=TipoSuelo(P);
        if (PisoPisada==SepAudio::Piso::Neutro && EnEscalera(P)) PisoPisada=SepAudio::Piso::Grada;
        Sonido.Pisada(PisoPisada,Lado,Marcha.Rapidez,Marcha.Desnivel[Lado]);
    }
    Sonido.ApoyarCascos(Trote.Pisadas.Consumir());
}

bool ACalle::CargarVoces(TArray<uint8>& DatosVoces)
{
    return FFileHelper::LoadFileToArray(DatosVoces,*RutaDatos(TEXT("Fauna.spl")));
}

SepAudio::Entorno ACalle::Escuchar(const Sep::Estado& E,FVector Pies) const
{
    SepAudio::Entorno Q;
    if (bAislada || bBanco || E.Escena!=Sep::Espacio::Calle) return Q;
    Q.Calle=true;
    Q.Noche=E.Minuto<360 || E.Minuto>=1200;
    Q.Busca=E.Hay(Sep::Hecho::Ayuda) && E.Ovejas!=7;
    Q.Carga=E.Cantidad(Sep::Ubicacion::Mula);
    Q.Reunidas=E.Ovejas;
    const FVector Oido=Pies+FVector(0,0,157);
    const FVector Mula=PuntoMula();
    Q.Mula=FVector::Dist2D(Pies,Mula)*.01;
    if (Q.Mula<11.) Q.Libre[3]=Visible(Oido,Mula+FVector(0,0,118));
    for (int I=0; I<3; ++I)
    {
        const auto* R=Gente[Sep::Id(Sep::Sitio::Oveja1)+I].Raiz;
        if (!R) continue;
        const FVector P=R->GetComponentLocation();
        Q.Ovejas[I]=FVector::Dist2D(Pies,P)*.01;
        if (Q.Ovejas[I]<20.) Q.Libre[I]=Visible(Oido,P+FVector(0,0,62));
    }
    return Q;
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

bool ACalle::LeerClientes()
{
    TSharedPtr<FJsonObject> Libro;
    if (!LeerJSON(TEXT("voces.json"),Libro) || !Libro.IsValid() ||
        !Libro->HasTypedField<EJson::Array>(TEXT("personas")) ||
        !Libro->HasTypedField<EJson::Object>(TEXT("hornadas"))) return false;
    const auto& Personas=Libro->GetArrayField(TEXT("personas"));
    if (Personas.Num()!=SepVoces::Vecinos) return false;
    for (int32 I=0;I<Personas.Num();++I)
    {
        if (Personas[I]->Type!=EJson::Object) return false;
        const auto& Persona=Personas[I]->AsObject();
        auto& Cliente=Clientes[I];
        if (!Persona || !Persona->TryGetStringField(TEXT("nombre"),Cliente.Nombre) ||
            !Persona->TryGetStringField(TEXT("oficio"),Cliente.Oficio) ||
            !Persona->TryGetStringField(TEXT("rasgo"),Cliente.Rasgo) ||
            Cliente.Nombre.IsEmpty() || Cliente.Oficio.IsEmpty() || Cliente.Rasgo.IsEmpty()) return false;
    }
    const auto& Turnos=Libro->GetObjectField(TEXT("hornadas"));
    for (int32 H=0;H<SepVoces::Turnos;++H)
    {
        const FString K=UTF8_TO_TCHAR(SepVoces::Clave[H]);
        if (!Turnos || !Turnos->HasTypedField<EJson::Array>(K)) return false;
        const auto& Frases=Turnos->GetArrayField(K);
        if (Frases.Num()!=SepVoces::Inicio[H+1]-SepVoces::Inicio[H]) return false;
        for (int32 I=0;I<Frases.Num();++I)
        {
            if (Frases[I]->Type!=EJson::Array) return false;
            const auto& Fragmentos=Frases[I]->AsArray();
            if (Fragmentos.Num()!=3) return false;
            for (const auto& Linea:Fragmentos)
                if (Linea->Type!=EJson::String || Linea->AsString().IsEmpty()) return false;
            Replicas[SepVoces::Inicio[H]+I]={Fragmentos[0]->AsString(),Fragmentos[1]->AsString(),Fragmentos[2]->AsString()};
        }
    }
    return true;
}

bool ACalle::LeerTablas()
{
    TSharedPtr<FJsonObject> Lugares, TextoMision, Movimiento;
    TArray<TSharedPtr<FJsonValue>> Trazas;
    if (!LeerJSON(TEXT("lugares.json"),Lugares) || !LeerJSON(TEXT("mision.json"),TextoMision)
        || !LeerJSON(TEXT("EjesOSM.json"),Trazas) || !Lugares.IsValid() || !TextoMision.IsValid()) return false;
    if (!LeerJSON(TEXT("control.json"),Movimiento) || !Movimiento.IsValid() || !LeerClientes()) return false;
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
    Control.GiroManual = Movimiento->GetNumberField(TEXT("giroManual"));
    Control.AceleracionGiro = Movimiento->GetNumberField(TEXT("aceleracionGiro"));
    Control.FOV = float(Movimiento->GetNumberField(TEXT("fovVertical")));
    if (Control.Aceleracion<=0 || Control.Frenada<=0 || Control.Correr<Control.Andar ||
        Control.GiroManual<=0. || Control.AceleracionGiro<=0.) return false;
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
    TSharedPtr<FJsonObject> Umbral;
    if (!LeerJSON(TEXT("PasoAzogue.json"),Umbral) || !Umbral.IsValid() ||
        Umbral->GetStringField(TEXT("eje"))!=TEXT("31729919") ||
        Umbral->GetNumberField(TEXT("indice"))!=2.) return false;
    const auto& Correccion=Umbral->GetArrayField(TEXT("umbrales"));
    const auto Nominal=Punto(Umbral->GetArrayField(TEXT("punto_osm")));
    if (Correccion.Num()!=2) return false;
    const int32 Sustituir=Recorrido.IndexOfByPredicate([&](const FVector& Q)
    {
        return FVector::Dist2D(Q,Nominal)<.01;
    });
    if (Sustituir<1 || Sustituir>=Recorrido.Num()-1) return false;
    PasoAzogue.Add(Recorrido[Sustituir-1]);
    for (const auto& K : Correccion) PasoAzogue.Add(Punto(K->AsArray()));
    PasoAzogue.Add(Recorrido[Sustituir+1]);
    RecorridoLab=Recorrido;
    RecorridoLab[Sustituir]=PasoAzogue[1];
    RecorridoLab.Insert(PasoAzogue[2],Sustituir+1);
    AbscisasLab.Add(0.);
    for (int32 I=1; I<RecorridoLab.Num(); ++I)
    {
        const double M=AbscisasLab.Last()+FVector::Dist2D(RecorridoLab[I-1],RecorridoLab[I])*.01;
        AbscisasLab.Add(M);
    }
    DesvioPaso=AbscisasLab.Last()-Abscisas.Last();
    if (FMath::Abs(DesvioPaso-Umbral->GetNumberField(TEXT("diferencia_m")))>.001 ||
        FMath::Abs(DesvioPaso)>.95) return false;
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
            V.Dialogo[4] = Dic->GetStringField(TEXT("devuelta"));
            V.Dialogo[5] = Dic->GetStringField(TEXT("recuperacion"));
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
    if (!bSinTejidos)
        MaterialTejido=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Materiales/M_Tejido.M_Tejido"),nullptr,LOAD_NoWarn);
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
        Error = TEXT("Revisar Datos/mision.json, voces.json, control.json, lugares.json y EjesOSM.json.");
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
    AsentarObjetos();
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

bool ACalle::Acomodar(FVector Origen,FVector Pies,UCapsuleComponent* Volumen,USceneComponent* Raiz,bool bReiniciar,FVector* SoloDestino)
{
    if (bBanco) return true;
    const FVector Actual=Raiz->GetComponentLocation();
    const FVector Previo=bReiniciar ? Origen : Actual;
    const FVector Animal=PuntoMula();
    const double Radio=Volumen->GetScaledCapsuleRadius();
    const auto Punto=[](FVector V){return SepGeo::Posicion{V.X,V.Y,V.Z};};
    SepGeo::Posicion Salida;
    const auto Admitir=[&](SepGeo::Posicion& C)
    {
        const FVector P=Piso(FVector(C.X,C.Y,C.Z));
        C.Z=P.Z;
        const double R=Radio+2.3;
        // Reservar los lugares que pueden abrirse después en el mismo cambio de turno.
        for (int32 I=0;I<Sep::Personas;++I)
            if (Gente[I].Volumen!=Volumen && FVector::Dist2D(P,Gente[I].PuestoInicial)<R+25.7) return false;
        for (int32 I=0;I<InicioClientes.Num();++I)
            if (CuerposFila[I]!=Volumen && FVector::Dist2D(P,InicioClientes[I])<R+25.7) return false;
        const FVector Z(0,0,85);
        return Transitable(P,R) && LibreDeActores(P,R,Volumen) &&
            !GetWorld()->SweepTestByChannel(Origen+Z,P+Z,FQuat::Identity,ECC_Visibility,
                   FCollisionShape::MakeSphere(12.f),FCollisionQueryParams(NAME_None,true));
    };
    if (!SepGeo::BuscarSitio(Punto(Origen),Punto(Previo),Punto(Pies),Punto(Animal),Radio,Control.Radio,
                          Control.RadioMula,Admitir,Salida,
                          bReiniciar && Volumen!=Vecino(Sep::Sitio::Ines).Volumen,
                          CuerposFila.Contains(Volumen),Punto(Puesto->GetComponentLocation()))) return false;
    const FVector Meta(Salida.X,Salida.Y,Salida.Z);
    if (SoloDestino) *SoloDestino=Meta;
    else if (!Actual.Equals(Meta,.01)) Raiz->SetWorldLocation(Meta);
    return true;
}

void ACalle::ActualizarPuesto(const Sep::Estado& E,FVector Pies)
{
    using S = Sep::Sitio;
    using H = Sep::Hecho;
    if (Gente.IsEmpty() || !Jugadora) return;
    for (int32 I=0; I<Sep::Personas; ++I)
    {
        FVecinoSep& V = Gente[I];
        bool bPresente = E.Presente(S(I),V.Abre,V.Cierra);
        const bool bLope=I==Sep::Id(S::Lope);
        const bool bEnRonda=bLope && bLaboratorio && bRondaActiva;
        if (bPresente && !bEnRonda)
        {
            bPresente=Acomodar(V.PuestoInicial,Pies,V.Volumen,V.Raiz,!V.bPresente || (bLope && bRondaActiva));
            V.Punto=V.Raiz->GetComponentLocation();
        }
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
        const bool bVisible = bAbierto && I < E.Cola() &&
            Acomodar(InicioClientes[I],Pies,CuerposFila[I],Fila[I],!Fila[I]->IsVisible());
        if (bVisible)
        {
            const auto Q=Fila[I]->GetComponentLocation();
            const auto Hacia=(I>0 && Fila[I-1]->IsVisible()) ? Fila[I-1]->GetComponentLocation() : Vecino(S::Ines).Punto;
            const double YawFila=SepEspera::Mirar(I,{Q.X,Q.Y,Q.Z},{Hacia.X,Hacia.Y,Hacia.Z});
            Fila[I]->SetWorldRotation(FRotator(0,YawFila,0));
            if (!Fila[I]->IsVisible()) Posturas[I].bActualizada=false;
        }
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

bool ACalle::RamalLibre(FVector Animal,FVector Pie,float Radio) const
{
    return !GetWorld()->SweepTestByChannel(Animal+FVector(0,0,120),Pie+FVector(0,0,90),FQuat::Identity,
        ECC_Visibility,FCollisionShape::MakeSphere(Radio),FCollisionQueryParams(NAME_None,true));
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

bool ACalle::PrepararGuia(SepGeo::Guia& Guia, bool bSubida)
{
    if (bBanco) return false;
    Guia.Subida=bSubida;
    if (bSubida)
    {
        if (Cuesta.Num()<2) return false;
        for (int32 I=Cuesta.Num()-1; I>=0; --I)
            if (!Guia.Incluir({Cuesta[I].X,Cuesta[I].Y,0.})) return false;
        return FMath::Abs(Guia.Total()-9283.)<1.;
    }
    const auto& Itinerario=bLaboratorio ? RecorridoLab : Recorrido;
    for (const FVector& P : Itinerario) if (!Guia.Incluir({P.X,P.Y,0.})) return false;
    if (FMath::Abs(Guia.Total()-18702.1-(bLaboratorio ? DesvioPaso*100. : 0.))>1.) return false;
    if (bLaboratorio && (PasoAzogue.Num()!=4 ||
        !Guia.MarcarPuerta({PasoAzogue[1].X,PasoAzogue[1].Y,0.},{PasoAzogue[2].X,PasoAzogue[2].Y,0.}))) return false;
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

bool ACalle::PrepararPorte(SepGeo::Guia& Guia,Sep::PuntoControl& DatosPunto,bool bRetorno,int SentidoCruce) const
{
    if (bBanco || !DatosPunto.Caso.Ramal || DatosPunto.Caso.Cantidad(Sep::Ubicacion::Mula)!=1) return false;
    SepGeo::Guia Eje;
    const auto& Itinerario=bLaboratorio ? RecorridoLab : Recorrido;
    for (const FVector& P : Itinerario) if (!Eje.Incluir({P.X,P.Y,0.})) return false;
    const auto& P=Vecino(Sep::Sitio::Ines).Punto;
    if (!bRetorno && !SentidoCruce) return SepGeo::PrepararPorte(Guia,Eje,DatosPunto.Pie,DatosPunto.Animal,{P.X,P.Y,0.});
    if (!bLaboratorio || PasoAzogue.Num()!=4 ||
        !Eje.MarcarPuerta({PasoAzogue[1].X,PasoAzogue[1].Y,0.},{PasoAzogue[2].X,PasoAzogue[2].Y,0.})) return false;
    auto Copia=DatosPunto;
    if (SentidoCruce)
    {
        if (!SepGeo::PrepararCruce(Guia,Eje,Copia.Pie,Copia.Animal,Copia.Rumbo,SentidoCruce)) return false;
    }
    else if (!SepGeo::PrepararRetorno(Guia,Eje,Copia.Pie,Copia.Animal,Copia.Rumbo,{P.X,P.Y,0.})) return false;
    Copia.GiroMula=Copia.Mirada=Copia.Rumbo;
    DatosPunto=Copia;
    return true;
}

void ACalle::SituarEjemplo(const Sep::PuntoControl& DatosPunto)
{
    ReponerMula(FVector(DatosPunto.Animal.X,DatosPunto.Animal.Y,0),false);
    auto& M=Gente[Sep::Id(Sep::Sitio::Mula)];
    M.Raiz->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(DatosPunto.GiroMula),0));
    Paseo=FMath::Fmod(DatosPunto.Tiempo*1.13,SepCalle::Vuelta*.01);
    FraccionMinuto=float(DatosPunto.Fraccion);
    const auto& Lope=DatosPunto.EnCalle[0];
    RestaurarRonda(Lope.Presente,FVector(Lope.Pos.X,Lope.Pos.Y,0),FMath::RadiansToDegrees(Lope.Giro));
    for (int32 I=0;I<2;++I)
        ReponerPaseante(I,DatosPunto.EnCalle[I+1],FVector(DatosPunto.Pie.X,DatosPunto.Pie.Y,0),M.Punto);
}

bool ACalle::IniciarEntrada(FVector& Pie)
{
    if (bBanco || bAislada) return false;
    const auto P=SepGeo::Esperando,A=SepGeo::Fueros[0];
    FVector M;
    if (!MedirPiso(FVector(P.X,P.Y,0.),Pie) || !MedirPiso(FVector(A.X,A.Y,0.),M) ||
        !Transitable(Pie,Control.Radio) || !Transitable(M,Control.RadioMula)) return false;
    SepTrigo::Rastro Nuevo;
    Nuevo.Comenzar();
    ReponerReguero(Nuevo);
    PasoLlegada=0.;
    ReponerMula(M,true);
    Gente[Sep::Id(Sep::Sitio::Mula)].Raiz->SetWorldRotation(FRotator(0.,FMath::RadiansToDegrees(SepGeo::DireccionMula()),0.));
    return true;
}

bool ACalle::LeerReguero(int32 Version,const TArray<double>& Datos,SepTrigo::Rastro& Resultado) const
{
    SepGeo::Guia Eje;
    if (!SepGeo::RutaLlegada(Eje,Trigo.Num(),[&](int I){
        return SepGeo::Posicion{Trigo[I].X,Trigo[I].Y,0.};
    },true)) return false;
    return Resultado.Leer(Version,Datos.GetData(),Datos.Num(),Eje,[&](SepGeo::Posicion P){
        FVector Suelo;
        return MedirPiso(FVector(P.X,P.Y,0.),Suelo) ? Suelo.Z : -1.e12;
    });
}

void ACalle::DisponerGrano(int32 I,FVector Pos)
{
    if (I==Rastro.Num())
    {
        auto* Nuevo=Grupo(Pos);
        Figura(Nuevo,8);
        Rastro.Add(Nuevo);
    }
    auto* G=Rastro[I];
    G->SetWorldLocationAndRotation(Pos,FRotator(0.,FMath::RadiansToDegrees(SepGeo::RumboRastro(I)),0.));
    AsentarObjetos(G);
}

void ACalle::ReponerReguero(const SepTrigo::Rastro& Nuevo)
{
    const bool bRecuperarFijo=Reguero.Libre && !Nuevo.Libre;
    Reguero=Nuevo;
    Depositados=0;
    auto& V=Gente[Sep::Id(Sep::Sitio::Grano)];
    V.Raiz->SetVisibility(!Reguero.Libre,true);
    V.Punto=V.PuestoInicial;
    V.bPresente=!Reguero.Libre;
    if (Semillas) Semillas->SetVisibility(false);
    if (bRecuperarFijo)
    {
        for (int32 I=0;I<24;++I)
            DisponerGrano(I,Piso(PuntoRuta(SepGeo::EstacionGrano(I)*.01)+FVector(SepGeo::DesvioGrano(I),0,0)));
    }
}

void ACalle::MostrarGrano(FVector Pie)
{
    if (Reguero.Libre)
    {
        while (Depositados<Reguero.Cantidad)
        {
            const auto A=Reguero.Posiciones[Depositados];
            DisponerGrano(Depositados,Piso(FVector(A.X,A.Y,0.)));
            ++Depositados;
        }
        auto& V=Gente[Sep::Id(Sep::Sitio::Grano)];
        const int32 Indice=Reguero.Cercano({Pie.X,Pie.Y,0.});
        V.bPresente=Indice>=0;
        if (V.bPresente) V.Punto=Rastro[Indice]->GetComponentLocation();
    }
    for (int32 I=0; I<Rastro.Num(); ++I)
    {
        const bool bYaPaso=Reguero.Libre ? I<Depositados : I<24 && (!bLlegando || PasoLlegada>=.75*I);
        if (Rastro[I]->IsVisible()!=bYaPaso) Rastro[I]->SetVisibility(bYaPaso,true);
    }
}

void ACalle::AnimarGranos()
{
    if (!Reguero.Vuelo.Activa())
    {
        if (Semillas && Semillas->IsVisible()) Semillas->SetVisibility(false);
        return;
    }
    if (!Trote.Malla) return;
    const auto Local=Trote.Ciclo.Pose(0,Trote.Fase,Trote.Peso).Aplicar(-25.5,35.3,113.,true);
    const auto Lomo=Trote.Malla->GetComponentTransform().TransformPosition(FVector(Local.X,Local.Y,Local.Z));
    FSeccionSep G;
    G.Pos.Reserve(SepTrigo::Semillas*SepTrigo::VerticesSemilla);
    G.Norm.Reserve(SepTrigo::Semillas*SepTrigo::VerticesSemilla);
    const auto Claro=FLinearColor::FromSRGBColor(FColor(255,223,147));
    const auto ColorA=(Claro*FLinearColor::FromSRGBColor(FColor(237,187,108))).ToFColor(false);
    const auto ColorB=(Claro*FLinearColor::FromSRGBColor(FColor(255,237,180))).ToFColor(false);
    const bool bCrear=!Semillas;
    SepTrigo::Dibujar(Reguero.Vuelo,{Lomo.X,Lomo.Y,Lomo.Z},
        [&](int I,SepGeo::Posicion P,SepGeo::Posicion N){
            G.Pos.Emplace(P.X,P.Y,P.Z);
            G.Norm.Emplace(N.X,N.Y,N.Z);
            if (bCrear) G.Col.Add(I%3 ? ColorB : ColorA);
        },
        [&](int A,int B,int C){
            if (!bCrear) return;
            G.Tri.Add(A);G.Tri.Add(B);G.Tri.Add(C);
        });
    if (bCrear)
    {
        Semillas=NewObject<UProceduralMeshComponent>(this);
        AddInstanceComponent(Semillas.Get());
        Semillas->SetupAttachment(GetRootComponent());
        Semillas->SetCastShadow(false);
        Semillas->RegisterComponent();
        G.Crear(Semillas.Get(),MaterialVertices ? MaterialVertices.Get() : Tinte(0xffdf93),0,false);
        Semillas->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    }
    else Semillas->UpdateMeshSection(0,G.Pos,G.Norm,G.UV,G.UV,G.UV,G.UV,G.Col,G.Tang);
    Semillas->SetVisibility(true);
}

void ACalle::ReponerMula(FVector Pos, bool bEnCamino)
{
    FVecinoSep& V = Gente[Sep::Id(Sep::Sitio::Mula)];
    V.Punto = Piso(Pos);
    V.Raiz->SetWorldLocation(V.Punto);
    bLlegando = bEnCamino;
    GestoRamal={};
    LadoMula=0;
}

bool ACalle::RecuperarMula(FVector Pies,double Giro,bool bCargada,FVector& Destino)
{
    if (!bCargada && EnEscalera(Pies)) return false;
    const auto& M=Vecino(Sep::Sitio::Mula);
    const SepGeo::MarchaAnimal Original{{M.Punto.X,M.Punto.Y,M.Punto.Z},
        FMath::DegreesToRadians(M.Raiz->GetComponentRotation().Yaw)};
    const auto Cota=[&](SepGeo::Posicion Q){return Piso(FVector(Q.X,Q.Y,Q.Z)).Z;};
    const auto Libre=[&](SepGeo::Posicion Inicial,SepGeo::Posicion Final,double Radio)
    {
        const FVector A(Inicial.X,Inicial.Y,Inicial.Z),B(Final.X,Final.Y,Final.Z);
        if (EnEscalera(B) || !Transitable(B,Radio) || !LibreDeActores(B,67.,M.Volumen)) return false;
        const FVector Z(0,0,85);
        return !GetWorld()->SweepTestByChannel(A+Z,B+Z,FQuat::Identity,ECC_Visibility,
            FCollisionShape::MakeSphere(25.5f),FCollisionQueryParams(NAME_None,true));
    };
    SepGeo::MarchaAnimal Salida;
    if (!SepGeo::BuscarAuxilio(Original,{Pies.X,Pies.Y,Pies.Z},Giro,bCargada,Cota,Libre,Salida))
        return false;
    Destino=FVector(Salida.Centro.X,Salida.Centro.Y,Salida.Centro.Z);
    if (!bCargada)
    {
        ReponerMula(Destino,false);
        M.Raiz->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(Salida.Giro),0));
    }
    return true;
}

SepGeo::Cuello ACalle::PerfilMula(FVector Pie) const
{
    const auto& M=Gente[Sep::Id(Sep::Sitio::Mula)];
    if (!M.Raiz || !M.Raiz->IsVisible() || FVector::Dist2D(Pie,M.Punto)>270.) return {};
    const SepGeo::MarchaAnimal EstadoMula{{M.Punto.X,M.Punto.Y,M.Punto.Z},
        FMath::DegreesToRadians(M.Raiz->GetComponentRotation().Yaw)};
    return SepGeo::Testera(EstadoMula,[&](SepGeo::Posicion Q){return Piso(FVector(Q.X,Q.Y,Q.Z)).Z;});
}

void ACalle::DibujarRamal(const Sep::Estado& E,float Dt,double Rapidez)
{
    const auto Posar=[](const FMarchaSep& M)
    {
        const auto& Matriz=M.Malla->GetComponentTransform();
        const FVector P=Matriz.GetLocation();
        const double A=FMath::DegreesToRadians(Matriz.Rotator().Yaw);
        return SepCordon::Postura{&M.Ciclo,{P.X,P.Y,P.Z},M.Fase,M.Peso,FMath::Cos(A),FMath::Sin(A)};
    };
    if (!Marcha.Malla || !Trote.Malla || (bLlegando && !E.Ramal) ||
        (!E.Ramal && FVector::DistSquared2D(Marcha.Malla->GetComponentLocation(),
                                           Trote.Malla->GetComponentLocation())>4400.*4400.))
    {
        GestoRamal={};
        for (auto* Parte:Ramal) Parte->SetVisibility(false);
        return;
    }
    const auto Arriera=Posar(Marcha),Animal=Posar(Trote);
    SepCordon::Escena Encuentro;
    Encuentro.Preparar(Arriera,Animal,E.Sacos[0]==Sep::Ubicacion::Mula,E.Sacos[1]==Sep::Ubicacion::Mula,
                       ParedesMula,bLaboratorio);
    const auto Altura=[&](SepGeo::Posicion Q)
    {
        double Z=0.;
        if (bLaboratorio && (AlturasBota.Medir(Q,Z) || SondaLaboratorio.Medir(Q,Z))) return Z;
        return Piso(FVector(Q.X,Q.Y,Q.Z)).Z;
    };
    GestoRamal.Avanzar(Encuentro,E.Ramal,Rapidez,Dt,Altura);
    const auto ComoVector=[](SepCordon::Punto Q){return FVector(Q.X,Q.Y,Q.Z);};
    for (int32 I=0;I<Ramal.Num();++I)
    {
        const bool bVisible=Jugadora->IsVisible() && I<GestoRamal.Tramos;
        Ramal[I]->SetVisibility(bVisible);
        if (!bVisible) continue;
        const auto A=ComoVector(GestoRamal.Puntos[I]);
        const auto B=ComoVector(GestoRamal.Puntos[I+1]);
        const double Largo=(B-A).Size();
        if (Largo<.01) { Ramal[I]->SetVisibility(false);continue; }
        Ramal[I]->SetWorldTransform(FTransform(FRotationMatrix::MakeFromZ(B-A).ToQuat(),(A+B)*.5,
                                              FVector(.024,.024,(Largo+.30)/100.)));
    }
}

void ACalle::ActualizarMula(Sep::Estado& E,float Dt,FVector Pies,double Rapidez)
{
    using S = Sep::Sitio;
    auto& M = Gente[Sep::Id(S::Mula)];
    const FVector Antes = M.Punto;
    const SepGeo::MarchaAnimal Original{{M.Punto.X,M.Punto.Y,M.Punto.Z},
        FMath::DegreesToRadians(M.Raiz->GetComponentRotation().Yaw)};
    const auto AlturaLocal=[&](SepGeo::Posicion Q){return Piso(FVector(Q.X,Q.Y,Q.Z)).Z;};
    const SepGeo::Posicion Pie{Pies.X,Pies.Y,Pies.Z};
    const bool bDeposita=Reguero.Libre && !E.Ramal && bLlegando && PasoLlegada>=0. && PasoLlegada<20.5;
    if (E.Ramal) bLlegando=false;

    if (bLlegando && Dt>0)
    {
        double Proximo=PasoLlegada,Previo=Reguero.Previo;
        const auto Objetivo=SepGeo::EntradaSegura(Proximo,Dt,Original,Trigo.Num(),[&](int I)
        {
            const FVector& Nodo=Trigo[I];
            return SepGeo::Posicion{Nodo.X,Nodo.Y,0};
        },Pie,LadoMula,Reguero.Libre?&Previo:nullptr,AlturaLocal);
        const FVector P=Piso(FVector(Objetivo.Centro.X,Objetivo.Centro.Y,0));
        if (FVector::Dist2D(M.Punto,P)<.001)
        {
            PasoLlegada=Proximo;
            Reguero.Previo=Previo;
            M.Raiz->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(Objetivo.Giro),0));
        }
        else if (FVector::Dist2D(P,Pies)>Control.RadioMula+Control.Radio && TramoMula(M.Punto,P))
        {
            M.Raiz->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(Objetivo.Giro),0));
            M.Raiz->SetWorldLocation(P);
            M.Punto=P;
            PasoLlegada=Proximo;
            Reguero.Previo=Previo;
        }
        if (PasoLlegada<0) bLlegando=false;
    }
    else if (E.Ramal)
    {
        const auto Centro=[&](int32 I)
        {
            if (!bLaboratorio || PasoAzogue.Num()!=4) return SepGeo::Posicion{};
            return SepGeo::Posicion{PasoAzogue[I].X,PasoAzogue[I].Y,0.};
        };
        const auto Paso=ParedesMula.Conducir(Original,Pie,Dt,bLaboratorio,
            E.Cantidad(Sep::Ubicacion::Mula)>0,AlturaLocal,
            [&](SepGeo::Posicion Delta)
        {
            const FVector Prueba=Piso(FVector(Delta.X,Delta.Y,Delta.Z));
            return TramoMula(M.Punto,Prueba) && RamalLibre(Prueba,Pies);
        },Centro(1),Centro(2),Rapidez,Control.Radio);
        M.Raiz->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(Paso.Giro),0));
        if (Paso.Centro.X!=M.Punto.X || Paso.Centro.Y!=M.Punto.Y)
        {
            M.Punto=Piso(FVector(Paso.Centro.X,Paso.Centro.Y,Paso.Centro.Z));
            M.Raiz->SetWorldLocation(M.Punto);
        }
    }
    Animar(Trote,Dt,Dt>0 ? FVector::Dist2D(Antes,M.Punto)/Dt : 0.);
    if (FVector::Dist2D(Pies,M.Punto)>4400.) Trote.Pisadas.Iniciar(0.);
    if (Reguero.Libre)
    {
        Reguero.Avanzar({Antes.X,Antes.Y,0.},{M.Punto.X,M.Punto.Y,0.},
            FMath::DegreesToRadians(M.Raiz->GetComponentRotation().Yaw),Dt,bDeposita,
            [&](SepGeo::Posicion Q){return Piso(FVector(Q.X,Q.Y,0.)).Z;},
            [&](SepGeo::Posicion Q,double R){return !Transitable(Piso(FVector(Q.X,Q.Y,0.)),R);});
        AnimarGranos();
    }
    MostrarGrano(Pies);
    DibujarRamal(E,Dt,Rapidez);
    for (int32 I=0; I<2; ++I)
    {
        FVector P, Escala(1);
        FRotator R = FRotator::ZeroRotator;
        Sacos[I]->SetVisibility(SepOficio::Visible(E,I));
        switch (E.Sacos[I])
        {
            case Sep::Ubicacion::Corral:
            {
                const auto Sitio=SepOficio::EnCarro(I);
                const auto* Carro=LonaRecogida->IsVisible()?LonaRecogida:Lona;
                P=Carro->GetComponentTransform().TransformPosition(FVector(Sitio.X,Sitio.Y,Sitio.Z));
                R=Carro->GetComponentRotation();
                break;
            }
            case Sep::Ubicacion::Mula:
            {
                const auto Carga=SepOficio::EnMula(I);
                const auto A=Carga.Anclaje;
                const auto B=Trote.Ciclo.Pose(0,Trote.Fase,Trote.Peso).Aplicar(A.X,A.Y,A.Z,true);
                P = M.Raiz->GetComponentTransform().TransformPosition({B.X,B.Y,B.Z});
                R = FRotator(Carga.Cabeceo,M.Raiz->GetComponentRotation().Yaw+Carga.Rumbo,Carga.Balanceo);
                Escala = FVector(Carga.Escala.X,Carga.Escala.Y,Carga.Escala.Z);
                break;
            }
            default:
            {
                const auto Sitio=SepOficio::EnPuesto(I);
                P=Puesto->GetComponentTransform().TransformPosition(FVector(Sitio.X,Sitio.Y,Sitio.Z));
                R=Puesto->GetComponentRotation();
                break;
            }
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
        ActualizarPuesto(E,Pies);
        AnimarFila(Dt,Pies);
        ActualizarMula(E,Dt,Pies,Rapidez);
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
            const int32 L=Sep::Id(Sep::Sitio::Lope),D=Sep::Id(Sep::Sitio::Domingo);
            if ((I==L && J==D) || (I==D && J==L)) continue;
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
        if (bLaboratorio)
            for (int32 I=1; I<PasoAzogue.Num(); ++I)
                DrawDebugLine(GetWorld(),PasoAzogue[I-1]+FVector(0,0,23),PasoAzogue[I]+FVector(0,0,23),
                              FColor::Green,false,0,0,6.f);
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

bool ACalle::NombreVisible(FVector Origen, Sep::Sitio Id, const AActor* Interprete,int32 Cliente) const
{
    if (Cliente>=0)
    {
        if (!Fila.IsValidIndex(Cliente) || !Fila[Cliente]->IsVisible()) return false;
        Id=Sep::Sitio::Ines; // Solo para el patrón de tres rayos a altura de persona.
    }
    if (Sep::Id(Id)<0 || Id>=Sep::Sitio::Descanso || !Gente.IsValidIndex(Sep::Id(Id))) return false;
    const auto* Volumen=Cliente>=0 ? CuerposFila[Cliente] : Vecino(Id).Volumen;
    const FVector Destino=Cliente>=0 ? Fila[Cliente]->GetComponentLocation() : Vecino(Id).Punto;
    FCollisionQueryParams Consulta(NAME_None,true,Interprete);
    if (Volumen) Consulta.AddIgnoredComponent(Volumen);
    const auto Pos=[](FVector V){return SepGeo::Posicion{V.X,V.Y,V.Z};};
    return SepRotulo::NombreVisible(Id,Pos(Origen),Pos(Destino),[&](SepRotulo::Rayo R){
        const FVector A(R.A.X,R.A.Y,R.A.Z),B(R.B.X,R.B.Y,R.B.Z);
        if (GetWorld()->LineTraceTestByChannel(A,B,ECC_Camera,Consulta)) return false;
        // La malla de lectura está en coordenadas de calle. Las hojas no añaden
        // volúmenes de colisión, pero sí pueden interponerse en la línea visual.
        if (bLaboratorio && bFachadas)
        {
            for (const auto& GrupoVisual:SectoresRotulos)
            {
                if (!GrupoVisual.Cruza(R)) continue;
                auto* Componente=Estudios[GrupoVisual.Componente].Get();
                if (!Componente || !Componente->IsVisible()) continue;
                const auto* Seccion=Componente->GetProcMeshSection(0);
                if (!Seccion || GrupoVisual.Fin>Seccion->ProcIndexBuffer.Num()) return false;
                if (GrupoVisual.PrimeraCara(R,[&](int I){
                    return Pos(Seccion->ProcVertexBuffer[Seccion->ProcIndexBuffer[I]].Position);
                })<1.) return false;
            }
        }
        return true;
    });
}

bool ACalle::AccesibleFila(const Sep::Estado& E,FVector Pies,int32 I) const
{
    if (SepVoces::Indice(E,I)<0 || !Fila.IsValidIndex(I) || !Fila[I]->IsVisible()) return false;
    const FVector Destino=Fila[I]->GetComponentLocation();
    const double Distancia=FVector::Dist2D(Pies,Destino);
    if (Distancia>=Control.Alcance) return false;
    return SepVoces::Cerca(FVector::Dist2D(Pies,Vecino(Sep::Sitio::Ines).Punto),Distancia,true,
                           RamalLibre(Pies,Destino,8.f));
}

TArray<int32> ACalle::Cercanos(const Sep::Estado& E,FVector Pies,FVector Frente) const
{
    TArray<int32> R;
    for (int32 I=0;I<Sep::Id(Sep::Sitio::Descanso);++I)
        if (Accesible(Pies,Sep::Sitio(I))) R.Add(I);
    const auto Peso = [&](int32 I)
    {
        const FVector D=Vecino(Sep::Sitio(I)).Punto-Pies;
        return D.Size2D()-115.*FVector::DotProduct(D.GetSafeNormal2D(),Frente);
    };
    R.Sort([&](int32 A,int32 B){return Peso(A)<Peso(B);});
    // La cola no desplaza a Inés ni a los otros personajes de la misión.
    // Tab permite recorrer todas las opciones desde el mismo punto de calle.
    if (E.HornoAbierto() && FVector::DistSquared2D(Pies,Vecino(Sep::Sitio::Ines).Punto)<=1200.*1200.)
    {
        const int32 Primero=R.Num();
        for (int32 I=0;I<E.Cola();++I)
        {
            if (!AccesibleFila(E,Pies,I)) continue;
            const auto D=FVector::DistSquared2D(Pies,Fila[I]->GetComponentLocation());
            int32 Pos=Primero;
            while (Pos<R.Num() && FVector::DistSquared2D(Pies,Fila[R[Pos]-Sep::Lugares]->GetComponentLocation())<=D) ++Pos;
            R.Insert(Sep::Lugares+I,Pos);
        }
    }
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
        if (E.DevueltaTarde()) T=V.Dialogo[E.RecuperacionParcial() ? 5 : 4];
        else if (E.Hay(H::Reparar))
        {
            if (Id==S::Martin) T=TEXT("Sol ha soltado la prenda. Lleva al Trigo lo que falta. Aquella hornada se perdió.");
            if (Id==S::Sol) T=TEXT("Queda apalabrado tu viaje. Haz llegar el trigo a Inés.");
            if (Id==S::Domingo) T=TEXT("Los seis primeros están molidos. Para la carga que venga ahora hará falta otra jornada.");
        }
        if (Id==S::Martin && E.Abierta() && E.Hay(H::Confesion))
            T = E.Pacto ? TEXT("Te debo el jornal, hermana. No descanses hasta que vuelva el trigo a manos de Inés.") :
                          TEXT("¿Has hablado con Sol? Si aún quiere su viaje, quizá acepte tu palabra.");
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
        if (Id==S::Sol && E.Abierta() && E.Pacto) T = TEXT("Mi parte está hecha. El trigo para Inés y el viaje para mí. Me diste tu palabra.");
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


bool ACalle::CargarVistas(TArray<SepVista::Toma>& Vistas)
{
    TArray<uint8> Bytes;
    Vistas.Reset();
    return FFileHelper::LoadFileToArray(Bytes,*RutaDatos(TEXT("Camaras.spl"))) &&
        SepVista::LeerTomas(Bytes.GetData(),Bytes.Num(),[&](const SepVista::Toma& T){Vistas.Add(T);});
}

void ACalle::Contraste(bool bDetalle,int32 Minuto)
{
    // Se comparan las dos capas con la misma rasante LiDAR. Esta vista de
    // inspección carece de tránsito. La referencia de juego mantiene su MDT05.
    if (!bAislada || !bLaboratorio) return;
    Iluminar(Minuto);
    OcultarFigura(true);
    Pieza->SetVisibility(!bDetalle);
    CentroLab->SetMeshSectionVisible(1,!bDetalle);
    CentroLab->SetMeshSectionVisible(2,bDetalle);
    VerTabicas(bDetalle);
    Originales->SetVisibility(!bDetalle);
    Vano->SetVisibility(false);
    MostrarReferencias(1);
    if (!bDetalle) for (const auto& C:Estudios) C->SetVisibility(false);
}

void ACalle::OcultarFigura(bool bOculta)
{
    if (Jugadora) Jugadora->SetVisibility(!bOculta,true);
}

void ACalle::ProtegerLente(FVector Ojo,const Sep::Estado& E)
{
    if (!Trote.Malla || bAislada) return;
    const auto& Raiz=Trote.Malla->GetComponentTransform();
    const auto Local=Trote.Ciclo.Testera(Trote.Fase,Trote.Peso);
    const auto Cabeza=Raiz.TransformPosition(FVector(Local.X,Local.Y,Local.Z));
    const auto Centro=Raiz.GetLocation();
    const bool bDentro=SepVista::OcultaMula(FVector::Dist2D(Ojo,Centro),Ojo.Z-Centro.Z,FVector::Dist(Ojo,Cabeza));
    // SetHiddenInGame deja la presencia, el bloqueo y las acciones intactos.
    Trote.Malla->SetHiddenInGame(bDentro);
    if (Semillas) Semillas->SetHiddenInGame(bDentro);
    for (auto* Tramo:Ramal) Tramo->SetHiddenInGame(bDentro);
    for (int I=0;I<2;++I)
        if (Sacos[I]) Sacos[I]->SetHiddenInGame(bDentro && E.Sacos[I]==Sep::Ubicacion::Mula);
}

bool ACalle::CrearEnsayos()
{
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes,*RutaDatos(TEXT("Ensayos.spl")))) return false;
    // El material de vértices se crea en el editor mediante Content/Python/crear_mapas.py.
    // Sin él se conserva la geometría y se utiliza un tono medio por sección.
    UMaterialInterface* Mat = MaterialVertices;
    UMaterialInterface* Caliza=bSinCaliza ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Caliza.M_Caliza"),nullptr,LOAD_NoWarn);
    UMaterialInterface* Enrasada=bSinCaliza ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Enrasada.M_Enrasada"),nullptr,LOAD_NoWarn);
    UMaterialInterface* AdoquinP01=bSinAdoquin ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Adoquin_P01.M_Adoquin_P01"),nullptr,LOAD_NoWarn);
    UMaterialInterface* AdoquinP05=bSinAdoquin ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Adoquin_P05.M_Adoquin_P05"),nullptr,LOAD_NoWarn);
    UMaterialInterface* LosasT01=bSinAtlas ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Losas_T01.M_Losas_T01"),nullptr,LOAD_NoWarn);
    UMaterialInterface* LosasT02=bSinAtlas ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Losas_T02.M_Losas_T02"),nullptr,LOAD_NoWarn);
    UMaterialInterface* SilleriaRegidor=bSinCaliza ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Regidor.M_Regidor"),nullptr,LOAD_NoWarn);
    UMaterialInterface* TorreonesCastillo=bSinCaliza ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Torreones.M_Torreones"),nullptr,LOAD_NoWarn);
    UMaterialInterface* AdoquinBA01=(bSinAtlas || bAsfalto) ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Adoquin_BA01.M_Adoquin_BA01"),nullptr,LOAD_NoWarn);
    UMaterialInterface* ParedAlta=bSinCaliza ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Muro.M_Muro"),nullptr,LOAD_NoWarn);
    UMaterialInterface* LosaClara=bSinAdoquin ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Adoquin_Losa.M_Adoquin_Losa"),nullptr,LOAD_NoWarn);
    UMaterialInterface* PortalAzogue=bSinAdoquin ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Adoquin_Azogue.M_Adoquin_Azogue"),nullptr,LOAD_NoWarn);
    UMaterialInterface* PlazaAdoquin=bSinAdoquin ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Adoquin_Plaza.M_Adoquin_Plaza"),nullptr,LOAD_NoWarn);
    UMaterialInterface* CanalES01=bSinAtlas ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Canal_ES01.M_Canal_ES01"),nullptr,LOAD_NoWarn);
    UMaterialInterface* Asfalto=bSinAtlas ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Calzada.M_Calzada"),nullptr,LOAD_NoWarn);
    UMaterialInterface* TonoLF02=bSinAtlas ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Tono_LF02.M_Tono_LF02"),nullptr,LOAD_NoWarn);
    UMaterialInterface* JardinJ01=bSinAtlas ? nullptr : LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/Materiales/M_Jardin.M_Jardin"),nullptr,LOAD_NoWarn);
    // Un componente por primitiva permite a la escena descartar fachadas y zonas de suelo
    // fuera del encuadre. Compartir instancias de material evita recrear acabados idénticos.
    TMap<FVector2D,UMaterialInstanceDynamic*> Acabados;
    const bool bCorrecto = SepGeo::LeerEnsayo(Bytes.GetData(),Bytes.Num(),[&](SepGeo::Visual B)
    {
        if (B.Barbacana()) B.ReponerAsfalto=AdoquinBA01==nullptr;
        FSeccionSep G;
        UMaterialInterface* Detalle=B.Muro() ? ParedAlta : B.Enrasada() ? Enrasada : B.Caliza() ? Caliza :
                                     B.Regidor() ? SilleriaRegidor : B.Torreones() ? TorreonesCastillo :
                                     B.Plaza()==1 ? AdoquinP01 :
                                     B.Plaza()==5 ? AdoquinP05 : B.Trigo() ? LosasT01 :
                                     B.Carcel() ? LosasT02 : B.Hiladas() ? AdoquinBA01 :
                                     B.Canal() ? CanalES01 : B.Jardin() ? JardinJ01 :
                                     B.Asfalto() ? Asfalto : B.Tono() ? TonoLF02 :
                                     B.Calzada()==9 ? PortalAzogue : B.Calzada()==10 ? PlazaAdoquin :
                                     B.Calzada() ? LosaClara : nullptr;
        if (Detalle)
        {
            TArray<SepCaliza::Derivadas> BaseUV;
            BaseUV.SetNum(int32(B.N));
            G.Tang.Reserve(int32(B.N));
            const bool bBaseValida=SepCaliza::Tangentes(B,BaseUV.GetData(),BaseUV.Num(),
                [&](uint32,SepGeo::Posicion U,bool bInvertir,bool)
            {
                auto& T=G.Tang.AddDefaulted_GetRef();
                T.TangentX=FVector(U.X,U.Y,U.Z);
                T.bFlipTangentY=bInvertir;
            });
            if (!bBaseValida) { G.Tang.Reset(); Detalle=nullptr; }
        }
        G.Norm.Reserve(B.N);
        G.Pos.Reserve(B.N);
        G.UV.Reserve(B.N);
        G.Col.Reserve(B.N);
        TArray<FVector2D> UvGruesa,UvResto,SinCuartoCanal;
        if (Detalle) { UvGruesa.Reserve(B.N); UvResto.Reserve(B.N); }
        const double Periodo=Detalle && B.Caliza() ? SepCaliza::Periodo : 1.;
        for (uint32 V=0; V<B.N; ++V)
        {
            const auto Q = B.Vertice(V);
            G.Pos.Emplace(Q.P.X,Q.P.Y,Q.P.Z);
            G.Norm.Emplace(Q.Normal.X,Q.Normal.Y,Q.Normal.Z);
            G.UV.Emplace(Q.U/Periodo,Q.V/Periodo);
            if (Detalle)
            {
                const auto DU=SepCaliza::Desdoblar(float(Q.U/Periodo),B.UVLimitada());
                const auto DV=SepCaliza::Desdoblar(float(Q.V/Periodo),B.UVLimitada());
                UvGruesa.Emplace(DU.Grueso,DV.Grueso);
                UvResto.Emplace(DU.Fino,DV.Fino);
            }
            if (B.Tono() && !Detalle)
            {
                // LF02, BA01 y BA02 conservan su transición al terreno en el perfil sin atlas.
                // Tinte y pigmento medio se mezclan siempre en el espacio lineal.
                const auto RasanteBase=FLinearColor::FromSRGBColor(FColor(136,134,123));
                const FColor Medio=(B.Asfalto() || B.Hiladas()) ? FColor(108,108,107) : FColor(157,153,146);
                const auto Pigmento=FLinearColor::FromSRGBColor(Medio)*(float(Q.R)/255.f);
                auto Difuso=FMath::Lerp(RasanteBase,Pigmento,float(Q.A)/255.f).ToFColor(false);
                Difuso.A=255;
                G.Col.Add(Difuso);
            }
            else if (B.Jardin() && !Detalle)
                G.Col.Emplace(uint8(Q.R*.184f),uint8(Q.G*.163f),uint8(Q.B*.071f),Q.A);
            else G.Col.Emplace(Q.R,Q.G,Q.B,Q.A);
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
        // Los balcones y detalles salientes pueden atravesar el brazo aunque esté libre la
        // huella catastral. En esta capa solo frenan la sonda de cámara, nunca al personaje.
        const bool bProtege=SepVista::ProtegeFachada(B.Parte);
        if (bProtege)
        {
            PiezaVisual->bUseAsyncCooking=false;
            PiezaVisual->bUseComplexAsSimpleCollision=true;
            PiezaVisual->SetCollisionResponseToAllChannels(ECR_Ignore);
            PiezaVisual->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
        }
        if (Detalle)
            PiezaVisual->CreateMeshSection(0,G.Pos,G.Tri,G.Norm,G.UV,UvGruesa,UvResto,SinCuartoCanal,G.Col,G.Tang,bProtege);
        else
            PiezaVisual->CreateMeshSection(0,G.Pos,G.Tri,G.Norm,G.UV,G.Col,G.Tang,bProtege);
        UMaterialInterface* Acabado=Detalle;
        if (Mat && !Detalle)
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
        PiezaVisual->SetMaterial(0,Acabado ? Acabado : Tinte(int32(B.ColorMedio())));
        PiezaVisual->RegisterComponent();
        if (!bProtege)
            SepRotulo::Agrupar(Estudios.Num(),G.Tri.Num(),[&](int I){
                const auto V=G.Pos[G.Tri[I]];
                return SepGeo::Posicion{V.X,V.Y,V.Z};
            },[&](const auto& Gpo){SectoresRotulos.Add(Gpo);});
        Estudios.Add(PiezaVisual);
        GruposVisuales.Add(B.Parte);
    });
    if (!bCorrecto)
    {
        for (auto& Componente : Estudios) Componente->DestroyComponent();
        Estudios.Reset();
        GruposVisuales.Reset();
        SectoresRotulos.Reset();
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
    TArray<double> Alturas, CotasBase;
    CotasBase.Init(-1.e6,3);
    Alturas.Add(75.);
    Alturas.Add(55.);
    Alturas.Add(120.);
    for (const auto& M : PlantaTrigo)
    {
        const auto Registro=M->AsObject();
        if (!Registro.IsValid()) return false;
        PlantaMuebles.Add(MakeShared<FJsonValueArray>(Registro->GetArrayField(TEXT("puntos"))));
        double Desde=0.,Hasta=0.;
        const bool bCota=Registro->TryGetNumberField(TEXT("Zinferior"),Desde);
        if (bCota!=Registro->TryGetNumberField(TEXT("Zsuperior"),Hasta)) return false;
        CotasBase.Add(bCota ? Desde*100. : -1.e6);
        Alturas.Add((bCota ? Hasta-Desde : Registro->GetNumberField(TEXT("alto")))*100.);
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
            const FVector Q=CotasBase[I]>-25000. ? FVector(A.X,A.Y,CotasBase[I]) : Piso(FVector(A.X,A.Y,0),true);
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
        const auto Vertice=[&](int32 J){return J<N ? V[J] : V[J-N]+Z;};
        if (!SepGeo::TriangularPrisma(N,[&](int A,int B,int C)
        {
            Cara(Vertice(A),Vertice(B),Vertice(C));
        })) return false;
        auto* Obstaculo=NewObject<UProceduralMeshComponent>(this);
        AddInstanceComponent(Obstaculo);
        Obstaculo->SetupAttachment(GetRootComponent());
        Obstaculo->SetVisibility(false);
        Obstaculo->SetCastShadow(false);
        Obstaculo->CanCharacterStepUpOn=ECB_No;
        Obstaculo->RegisterComponent();
        Malla.Crear(Obstaculo,Material);
        SepGeo::HuellaMueble Huella;
        if (CotasBase[I]>-25000. && !Huella.Acotar(CotasBase[I],CotasBase[I]+Alto)) return false;
        for (const auto& Q:V) if (!Huella.Incluir({Q.X,Q.Y,Q.Z})) return false;
        ParedesMula.Enser(Huella);
        HuellasMuebles.Add(Huella);
        Mobiliario.Add(Obstaculo);
        ++I;
    }
    // Comprobar la correspondencia geométrica antes de utilizar las normales
    // de salida. Los índices de lote pueden cambiar al añadir una fachada.
    for (std::size_t J=1;J<std::size(SepRescate::Frente);++J)
    {
        bool bEncontrado=false;
        for (const auto& H:HuellasMuebles)
            if (H.Cantidad==4 && SepRescate::Dist2(H.Vertices[0],SepRescate::Frente[J-1])<.0001 &&
                SepRescate::Dist2(H.Vertices[1],SepRescate::Frente[J])<.0001)
            {
                bEncontrado=true;
                break;
            }
        if (!bEncontrado) return false;
    }
    return true;
}

UProceduralMeshComponent* ACalle::Figura(USceneComponent* Padre, int32 Modelo, FMarchaSep* Movimiento)
{
    const auto& B = Modelos[Modelo];
    const bool bTejido=MaterialTejido && Tejidos.IsValidIndex(Modelo) && Tejidos[Modelo].N==B.N;
    TArray<FVector2D> Codigo,Trama,SinUso;
    if (bTejido) {Codigo.Reserve(B.N);Trama.Reserve(B.N);}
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
        if (bTejido)
        {
            const auto H=Tejidos[Modelo].Leer(V);
            const auto T=H.Trama();
            G.UV.Emplace(H.X,H.Y);
            Codigo.Emplace(H.Z,H.Codigo);
            Trama.Emplace(T.X,T.Y);
        }
        else G.UV.Emplace(Q.U,Q.V);
        G.Col.Emplace(Q.R,Q.G,Q.B,Q.A);
    }
    const auto Anillo=SepOficio::Molinero(Modelo);
    UStaticMesh* MallaAro=Modelo==10?AroCuenta.Get():Modelo==23?AroMolino.Get():nullptr;
    bool bSustituir=false;
    if (MallaAro && Anillo.EsCompatible(B))
    {
        auto* PiezaNueva=NewObject<UStaticMeshComponent>(this);
        if (PiezaNueva->SetStaticMesh(MallaAro))
        {
            AddInstanceComponent(PiezaNueva);
            PiezaNueva->SetupAttachment(M);
            PiezaNueva->SetRelativeLocation(FVector(Anillo.Centro.X,Anillo.Centro.Y,Anillo.Centro.Z));
            PiezaNueva->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            PiezaNueva->SetCanEverAffectNavigation(false);
            PiezaNueva->RegisterComponent();
            bSustituir=true;
        }
    }
    if (MallaAro && !bSustituir) UE_LOG(LogTemp,Warning,TEXT("Se conserva el aro provisional del recurso %d. Comprobar FIG1 y malla."),Modelo);
    G.Tri.Reserve(B.Tri*3);
    for (uint32 K=0; K<B.Tri*3; ++K) if (!bSustituir || !Anillo.Contiene(K/3)) G.Tri.Add(B.Indice(K));
    M->CreateMeshSection(0,G.Pos,G.Tri,G.Norm,G.UV,Codigo,Trama,SinUso,G.Col,G.Tang,false);
    M->SetMaterial(0,bTejido?MaterialTejido.Get():MaterialVertices?MaterialVertices.Get():Tinte(int32(B.ColorMedio())));
    if (!bBanco && (Modelo==8 || Modelo==14 || SepOficio::Carro(Modelo) || SepOficio::Mesa(Modelo)))
    {
        auto& Indicio=ObjetosDeSuelo.AddDefaulted_GetRef();
        Indicio.Malla=M;
        Indicio.Modelo=Modelo;
        Indicio.UV=G.UV;
        Indicio.Col=G.Col;
    }
    if (Movimiento)
    {
        Movimiento->Malla = M;
        Movimiento->Inicial = G.Pos;
        Movimiento->NormalInicial = G.Norm;
        Movimiento->Deformada = MoveTemp(G.Pos);
        Movimiento->Normales = MoveTemp(G.Norm);
        Movimiento->UV = MoveTemp(G.UV);
        Movimiento->PatronTela=MoveTemp(Codigo);
        Movimiento->TramaTela=MoveTemp(Trama);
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
    Componente->CanCharacterStepUpOn=ECB_No;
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
    if (MaterialTejido)
    {
        Tejidos.SetNum(Modelos.Num());
        if (!FFileHelper::LoadFileToArray(BytesHilos,*RutaDatos(TEXT("Hilos.spl"))) ||
            !SepTejido::LeerHilos(BytesHilos.GetData(),BytesHilos.Num(),[&](const SepTejido::Pieza& H)
            {
                if (!Modelos.IsValidIndex(int32(H.Modelo)) || Modelos[H.Modelo].N!=H.N) return false;
                Tejidos[H.Modelo]=H;
                return true;
            }))
        {
            MaterialTejido=nullptr;
            Tejidos.Reset();
            UE_LOG(LogTemp,Warning,TEXT("Revisar Datos/Hilos.spl. Se conserva el color de vértice de las figuras."));
        }
    }
    if (!SepGeo::LeerCiclos(BytesCiclos.GetData(),BytesCiclos.Num(),[&](const SepGeo::Ciclo& C)
        {
            if (C.Modelo==7) Trote.Ciclo=C;
            else if (C.Modelo==15) Marcha.Ciclo=C;
            else if (C.Modelo==5) MarchaLope.Ciclo=C;
            else if (C.Modelo==16 || C.Modelo==17) PasoVecino[C.Modelo-16].Ciclo=C;
            else if (C.EnEspera()) Posturas[C.Modelo-SepEspera::Primero].Ciclo=C;
        })) return false;
    if (Trote.Ciclo.N!=Modelos[7].N || Marcha.Ciclo.N!=Modelos[15].N || MarchaLope.Ciclo.N!=Modelos[5].N ||
        PasoVecino[0].Ciclo.N!=Modelos[16].N || PasoVecino[1].Ciclo.N!=Modelos[17].N) return false;

    for (int32 I=0;I<SepEspera::Total;++I)
        if (Posturas[I].Ciclo.N!=Modelos[SepEspera::Primero+I].N) return false;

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
        if (Recurso!=8 && Recurso!=14 && Recurso!=23 && Recurso!=24)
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
        V.PuestoInicial=V.Punto;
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
            else if (I==Sep::Id(S::Grano) || I==Sep::Id(S::Huellas))
            {
                const double Rumbo=I==Sep::Id(S::Grano)?SepGeo::RumboGrano:SepGeo::RumboHuellas;
                V.Raiz->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(Rumbo),0));
            }
            else if (I==Sep::Id(S::Cuenta))
            {
                V.Raiz->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(SepOficio::GiroCuenta),0));
                V.Volumen=Cuerpo(V.Raiz,46,73);
            }
            else if (I>=Sep::Id(S::Oveja1) && I<=Sep::Id(S::Oveja3)) V.Volumen = Cuerpo(V.Raiz,31.5f,42);
        }
    }
    const FVector P = Vecino(S::Martin).Punto;
    Carro = Grupo(Piso(bBanco ? P + FVector(50,150,0) : FVector(-2040,5680,0)));
    Figura(Carro,9);
    Cuerpo(Carro,94,94);
    for (int32 I=0; I<SepCordon::N; ++I)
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
        Cliente->SetWorldRotation(FRotator(0,SepEspera::Figuras[I].Orientacion,0));
        Figura(Cliente,SepEspera::Primero+I,&Posturas[I]);
        InicioClientes.Add(C);
        Fila.Add(Cliente);
        CuerposFila.Add(Cuerpo(Cliente,25.7f,80));
    }

    if (!bBanco)
    {
        SepGeo::Guia Principal;
        for (const FVector& NodoRuta : RecorridoLab)
            if (!Principal.Incluir({NodoRuta.X,NodoRuta.Y,0.})) return false;
        if (!IdaYVuelta.Preparar({BaseLope.X,BaseLope.Y,BaseLope.Z},Principal)) return false;
        PieAnterior=Inicio;
        for (int32 I=0; I<2; ++I)
        {
            Viandantes[I]=Grupo(PuntoRuta(144.-I*19.));
            Figura(Viandantes[I],16+I,&PasoVecino[I]);
            VolumenVecino[I]=Cuerpo(Viandantes[I],25.7f,80);
            VolumenVecino[I]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Viandantes[I]->SetVisibility(false,true);
        }
        for (int32 I=0; I<24; ++I)
        {
            auto* G=Grupo(Piso(PuntoRuta(SepGeo::EstacionGrano(I)*.01)+FVector(SepGeo::DesvioGrano(I),0,0)));
            G->SetWorldRotation(FRotator(0,FMath::RadiansToDegrees(SepGeo::RumboRastro(I)),0));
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

void ACalle::AnimarFila(float Dt,FVector Pies)
{
    for (int32 I=0;I<Fila.Num();++I)
    {
        auto& M=Posturas[I];
        const auto* Cliente=Fila[I];
        const FVector O=Cliente->GetComponentLocation();
        const double Rumbo=Cliente->GetComponentRotation().Yaw;
        const bool bMover=!M.bActualizada || !O.Equals(M.Anterior,.01) || FMath::Abs(Rumbo-M.Yaw)>.01;
        auto& Ritmo=RelojesFila[I];
        if (!Ritmo.Pulso(Dt,FVector::Dist2D(O,Pies),Cliente->IsVisible(),bMover)) continue;
        if (bMover)
        {
            const auto Referencia=[&](SepGeo::Posicion Q)
            {
                double Z=0.;
                return SondaLaboratorio.Medir(Q,Z)?Z:Piso(FVector(Q.X,Q.Y,Q.Z)).Z;
            };
            const auto Actual=[&](SepGeo::Posicion Q)
            {
                return bLaboratorio?Referencia(Q):Piso(FVector(Q.X,Q.Y,Q.Z)).Z;
            };
            for (int32 J=0;J<2;++J)
            {
                const auto Pie=SepEspera::Figuras[I].Zapato[J];
                FVector Centro=FVector::ZeroVector;
                const uint32 N=M.Ciclo.Cantidad(Pie);
                for (uint32 K=0;K<N;++K) Centro+=M.Inicial[M.Ciclo.Inicio(Pie)+K];
                Centro/=double(N);
                ApoyosFila[I][J]=SepEspera::Alinear({Centro.X,Centro.Y,Centro.Z},I,
                                      {O.X,O.Y,O.Z},Rumbo,Referencia,Actual);
            }
        }
        M.Fase=float(Ritmo.Tiempo/M.Ciclo.Duracion);
        Animar(M,Dt,0.);
    }
}

void ACalle::Animar(FMarchaSep& M, float Dt, double Velocidad)
{
    if (!M.Malla) return;
    const auto& Clip = M.Ciclo;
    const FTransform Raiz = M.Malla->GetComponentTransform();
    const auto Actual = Raiz.GetLocation();
    const double DistanciaRecorrida = FVector::Dist2D(Actual,M.Anterior);
    const bool bRecolocada=!M.bActualizada || DistanciaRecorrida>=100. || !(Dt>0.);
    M.Pisadas.Iniciar(Dt,bRecolocada);
    const float Yaw = float(Raiz.Rotator().Yaw);
    if (!Clip.EnEspera() && M.bActualizada && DistanciaRecorrida<.1 && Velocidad<.1 && M.Peso<.001f && FMath::Abs(Yaw-M.Yaw)<.05f) return;
    if (Clip.EnEspera()) M.Peso=1.f;
    else if (Clip.Modelo==15)
    {
        M.Paso.Avanzar(M.bActualizada?DistanciaRecorrida:0.,Velocidad,Dt,EnEscalera(Actual),Clip.Velocidad*Clip.Duracion);
        M.Fase=float(M.Paso.Fase);
    }
    else if (M.bActualizada && DistanciaRecorrida<100) M.Fase += float(DistanciaRecorrida)/(Clip.Velocidad*Clip.Duracion);
    M.Fase -= FMath::FloorToFloat(M.Fase);
    if (!Clip.EnEspera()) M.Peso = FMath::FInterpConstantTo(M.Peso,FMath::Clamp(float(Velocidad)/65.f,0.f,1.f),Dt,6.f);
    M.Anterior=Actual;
    M.Yaw=Yaw;
    M.bActualizada=true;
    const auto Punto = Clip.Ancla(M.Fase,M.Peso);
    M.Ancla = FVector(Punto.X,Punto.Y,Punto.Z);

    // El desplazamiento gobierna la marcha. La fila avanza por tiempo de espera.
    for (uint32 Parte=0; Parte<Clip.Partes; ++Parte)
    {
        const bool bPernera=Clip.Modelo==15 && Parte>=6 && Parte<=9;
        const float Fase=bPernera ? M.Paso.Momento(Parte<8 ? 0 : 1).Fase : M.Fase;
        const auto Delta = Clip.Pose(Parte,Fase,M.Peso);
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
    // Cinco consultas de rasante por zapato. Solo se corrige la figura,
    // sin mover ni la cápsula ni el terreno. No se suponen peldaños ausentes.
    if (Clip.Modelo==15)
    {
        const auto NEU=[](FVector V){return SepGeo::Posicion{V.X,V.Y,V.Z};};
        const auto Vector=[](SepGeo::Posicion Q){return FVector(Q.X,Q.Y,Q.Z);};
        SepPaso::Suela Suelas[2];
        for (int32 Lado=0;Lado<2;++Lado)
        {
            const uint32 Pie=Lado?9:7;
            const uint32 Primero=Clip.Inicio(Pie),Fin=Primero+Clip.Cantidad(Pie);
            FVector Centro=FVector::ZeroVector;
            double Base=0.;
            for (uint32 I=Primero;I<Fin;++I)
            {
                Centro+=M.Deformada[I];
                Base+=M.Inicial[I].X;
            }
            const double Cantidad=double(Fin-Primero);
            auto& Suela=Suelas[Lado];
            Suela=M.Paso.Alinear(Lado,NEU(Centro/Cantidad),Base/Cantidad,M.Peso,NEU(Actual),
                       FMath::DegreesToRadians(double(Yaw)),[&](SepPaso::Punto Q){return PisoVisible(Q);});
            if (bLaboratorio && SepTabicas::Presentacion::Cerca(NEU(Actual)) && Fin-Primero>=12)
            {
                SepTabicas::P Bota[12];
                for (uint32 I=0;I<12;++I)
                    Bota[I]=NEU(Raiz.TransformPosition(Vector(Suela.Aplicar(NEU(M.Deformada[Primero+I])))));
                Suela.Centro.Z+=AlturasBota.Despejar(Bota);
            }
            const double Alza=SepPaso::AlturaPie(Primero,Fin,[&](uint32 I){return M.Deformada[I].Z;},
                M.Peso*M.Paso.Momento(Lado).Elevar*Suela.N.Z);
            for (uint32 I=Primero;I<Fin;++I)
            {
                M.Deformada[I]=Vector(Suela.Aplicar(NEU(M.Deformada[I])));
                M.Normales[I]=Vector(Suela.Girar(NEU(M.Normales[I])));
            }
            for (uint32 I=Clip.Inicio(Pie-1);I<Primero;++I)
                M.Deformada[I]=Vector(Suela.AjustarPierna(NEU(M.Deformada[I]),M.Inicial[I].Z));
            if (M.Pisadas.Registrar(Lado,Alza,bRecolocada))
            {
                M.Rapidez=Velocidad;
                M.Desnivel[Lado]=Suela.Centro.Z;
                M.Impacto[Lado]=Raiz.TransformPosition(Vector(Suela.Centro));
            }
        }
        if (Clip.Partes>10)
            for (uint32 I=Clip.Inicio(10);I<Clip.N;++I)
                M.Deformada[I].Z+=M.Paso.Recoger(NEU(M.Deformada[I]),Suelas[0],Suelas[1]);
    }
    const auto Apoyo = [&](uint32 Pie)
    {
        const uint32 InicioPie=Clip.Inicio(Pie);
        const uint32 FinPie=InicioPie+Clip.Cantidad(Pie);
        if (Clip.Modelo==7)
        {
            const double Alza=SepPaso::AlturaPie(InicioPie,FinPie,[&](uint32 I){return M.Deformada[I].Z;});
            M.Pisadas.Registrar(int((Pie-7)/3),Alza,bRecolocada);
        }
        FVector Centro = FVector::ZeroVector;
        for (uint32 I=InicioPie; I<FinPie; ++I) Centro+=M.Deformada[I];
        Centro/=double(FinPie-InicioPie);
        const auto Global=Raiz.TransformPosition(Centro);
        const double Z = PisoVisible({Global.X,Global.Y,Global.Z}) - Actual.Z;
        for (uint32 I=InicioPie; I<FinPie; ++I) M.Deformada[I].Z+=Z;
        for (uint32 I=Clip.Inicio(Pie-1); I<InicioPie; ++I)
            M.Deformada[I].Z+=Z*FMath::Clamp((48.-M.Inicial[I].Z)/36.,0.,1.);
    };
    if (Clip.EnEspera())
    {
        const auto I=Clip.Modelo-SepEspera::Primero;
        for (int32 J=0;J<2;++J)
        {
            const auto Pie=SepEspera::Figuras[I].Zapato[J];
            const auto& Calce=ApoyosFila[I][J];
            const auto Fin=Clip.Inicio(Pie)+Clip.Cantidad(Pie);
            for (uint32 K=Clip.Inicio(Pie-1); K<Fin; ++K)
            {
                auto& Q=M.Deformada[K];
                const double Peso=K<Clip.Inicio(Pie)?FMath::Clamp((48.-M.Inicial[K].Z)/36.,0.,1.):1.;
                Q.Z+=Peso*Calce.Elevar({Q.X,Q.Y,Q.Z});
                auto& Normal=M.Normales[K];
                Normal=FVector(Normal.X-Peso*Calce.X*Normal.Z,Normal.Y-Peso*Calce.Y*Normal.Z,Normal.Z).GetSafeNormal();
            }
        }
    }
    else if (Clip.Modelo==7) { Apoyo(7); Apoyo(10); Apoyo(13); Apoyo(16); }
    else if (Clip.Modelo==16) { Apoyo(8); Apoyo(11); }
    else if (Clip.Modelo!=15) { Apoyo(7); Apoyo(9); }
    const TArray<FProcMeshTangent> SinTangentes;
    const TArray<FVector2D> SinUso;
    M.Malla->UpdateMeshSection(0,M.Deformada,M.Normales,M.UV,M.PatronTela,M.TramaTela,SinUso,M.Colores,SinTangentes);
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
        const bool bMostrar=SepVista::MostrarGrupo(GrupoVisual,bOrto,Referencias);
        const bool bActivo=bLaboratorio && bFachadas && bMostrar;
        Estudios[I]->SetVisibility(bActivo);
        if (SepVista::ProtegeFachada(GrupoVisual))
            Estudios[I]->SetCollisionEnabled(bActivo ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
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
    BordeLab->SetMaterial(4,M);
    BordeLab->SetMaterial(5,M);
    CentroLab->SetMaterial(1,M);
    CentroLab->SetMaterial(2,M);
    bOrto = !bOrto;
    MostrarReferencias(Referencias);
    AsentarObjetos();
    return true;
}

FVector ACalle::PuntoRuta(double Metros) const
{
    const auto& Itinerario=bLaboratorio ? RecorridoLab : Recorrido;
    const auto& Estaciones=bLaboratorio ? AbscisasLab : Abscisas;
    if (Itinerario.IsEmpty()) return Inicio;
    if (Metros<=0.) return Itinerario[0];
    for (int32 I=1; I<Estaciones.Num(); ++I)
    {
        if (Estaciones[I]<Metros) continue;
        const double L=Estaciones[I]-Estaciones[I-1];
        return L>0. ? FMath::Lerp(Itinerario[I-1],Itinerario[I],(Metros-Estaciones[I-1])/L) : Itinerario[I];
    }
    return Itinerario.Last();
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

bool ACalle::RondaValida(FVector Pos,double Giro,FVector Pies,FVector Animal)
{
    if (!bLaboratorio || Pos.ContainsNaN() ||
        !IdaYVuelta.Recuperable({Pos.X,Pos.Y,Pos.Z},Giro)) return false;
    FVector P;
    if (!MedirPiso(Pos,P)) return false;
    const double R=SepCalle::Radio-.05;
    return FMath::Abs(P.Z-Pos.Z)<200. && Transitable(P,R) &&
           FVector::Dist2D(P,Pies)>=R+Control.Radio && FVector::Dist2D(P,Animal)>=R+Control.RadioMula;
}

void ACalle::RestaurarRonda(bool bActiva,FVector Pos,double Giro)
{
    if (bBanco || bAislada) return;
    auto& Lope=Gente[Sep::Id(Sep::Sitio::Lope)];
    bRondaActiva=bActiva;
    Lope.Punto=bActiva ? Piso(Pos) : Piso(Lope.PuestoInicial);
    Lope.Raiz->SetWorldLocationAndRotation(Lope.Punto,FRotator(0,bActiva?Giro:88.81,0));
    // Si la partida contiene el paso de un vecino, se restaura tras recolocar a Lope.
    // Los dos cuerpos de la escena anterior dejan de intervenir antes de esa comprobación.
    for (auto* C:VolumenVecino) if (C) C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    UltimoMinuto=-1;
}

SepCalle::Caminante ACalle::Paseante(int32 I) const
{
    if (I<0 || I>=2 || !Viandantes[I] || !VolumenVecino[I] ||
        VolumenVecino[I]->GetCollisionEnabled()==ECollisionEnabled::NoCollision) return {};
    const FVector P=Viandantes[I]->GetComponentLocation();
    return {{P.X,P.Y,P.Z},FMath::DegreesToRadians(Viandantes[I]->GetComponentRotation().Yaw),0.,true};
}

void ACalle::ReponerPaseante(int32 I,SepCalle::Caminante Persona,FVector Pies,FVector Animal)
{
    if (I<0 || I>=2 || !Viandantes[I] || !VolumenVecino[I] || !Persona.Presente) return;
    const auto& Q=Persona.Pos;
    SepGeo::Guia Camino;
    for (const auto& Nodo:Recorrido)
        if (!Camino.Incluir({Nodo.X,Nodo.Y,0.})) return;
    Camino.Situar(Q);
    if (Camino.Desvio>450.) return;
    FVector Pos;
    if (!MedirPiso(FVector(Q.X,Q.Y,0.),Pos)) return;
    const double R=SepCalle::Radio-.05;
    if (!Transitable(Pos,R) || !LibreDeActores(Pos,R,VolumenVecino[I]) ||
        FVector::Dist2D(Pies,Pos)<R+Control.Radio || FVector::Dist2D(Animal,Pos)<R+Control.RadioMula) return;
    Viandantes[I]->SetWorldLocationAndRotation(Pos,FRotator(0,FMath::RadiansToDegrees(Persona.Giro),0));
    VolumenVecino[I]->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
}

void ACalle::Pasear(Sep::Estado& E, float Dt, FVector Pies)
{
    using S=Sep::Sitio;
    using P=SepCalle::Pie;
    const auto Local=[](FVector V){return P{V.X,V.Y,V.Z};};
    const auto Global=[&](P Q){return Piso(FVector(Q.X,Q.Y,Q.Z));};
    const FVector Vel=Dt>0.f && FVector::Dist2D(Pies,PieAnterior)<Dt*550. ?
                       (Pies-PieAnterior)/Dt : FVector::ZeroVector;
    PieAnterior=Pies;
    const SepCalle::Pareja Pareja{Local(Pies),Local(PuntoMula()),Local(Vel),Control.Radio,Control.RadioMula,E.Ramal};
    const auto Barrido=[&](P A,P B,double R)
    {
        const FVector Z(0,0,85);
        return !GetWorld()->SweepTestByChannel(Global(A)+Z,Global(B)+Z,FQuat::Identity,ECC_Visibility,
                   FCollisionShape::MakeCapsule(float(R),65.f),FCollisionQueryParams(NAME_None,true));
    };
    const auto Mover=[&](USceneComponent* Raiz,UCapsuleComponent* Volumen,FMarchaSep& Ciclo,
                          SepCalle::Destino Dest,double Maximo,bool bFijarMirada)
    {
        const SepCalle::Caminante Antes{Local(Raiz->GetComponentLocation()),
            FMath::DegreesToRadians(Raiz->GetComponentRotation().Yaw),0.,
            Volumen->GetCollisionEnabled()!=ECollisionEnabled::NoCollision};
        const auto Admitir=[&](P Q,double R)
        {
            const FVector A=Global(Q);
            return Transitable(A,R) && LibreDeActores(A,R,Volumen);
        };
        const auto Paso=SepCalle::Caminar(Antes,Dest,Pareja,double(Dt),Maximo,Admitir,Barrido);
        if (!Paso.Presente) return;
        const FVector Q=Global(Paso.Pos);
        Raiz->SetWorldLocationAndRotation(Q,FRotator(0,FMath::RadiansToDegrees(Paso.Giro),0));
        if (!Antes.Presente) Volumen->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        const bool bCerca=bFijarMirada || FVector::Dist2D(Q,Pies)<=4700.;
        if (Raiz->IsVisible()!=bCerca) Raiz->SetVisibility(bCerca,true);
        if (bCerca) Animar(Ciclo,Dt,Paso.Rapidez);
    };

    auto& Lope=Gente[Sep::Id(S::Lope)];
    const double Minutos=E.Minuto%60+FraccionMinuto;
    const bool bHorario=SepCalle::Ronda::Turno(Minutos);
    const bool bRonda=bLaboratorio && Lope.bPresente && (bHorario || bRondaActiva);
    if (bRonda)
    {
        bRondaActiva=true;
        const auto& Domingo=Vecino(S::Domingo);
        FVector Vuelta=BaseLope;
        if (!bHorario && FVector::Dist2D(Lope.Punto,BaseLope)<400.)
            Acomodar(Piso(BaseLope),Pies,Lope.Volumen,Lope.Raiz,true,&Vuelta);
        const P Pie=Local(Lope.Punto);
        auto Dest=IdaYVuelta.Objetivo(Pie,Minutos,Local(Vuelta));
        Dest=IdaYVuelta.Esperar(Dest,Pie,Pareja,[&](P Q,double R){return Transitable(Global(Q),R);});
        if (SepCalle::Ronda::Visita(Minutos) && Domingo.bPresente && FVector::Dist2D(Lope.Punto,Domingo.Punto)<290.)
            Dest.Giro=SepCalle::Eje(Pie,Local(Domingo.Punto));
        Mover(Lope.Raiz,Lope.Volumen,MarchaLope,Dest,295.,true);
        Lope.Punto=Lope.Raiz->GetComponentLocation();
        if (Dt>0.f && SepCalle::Ronda::Visita(Minutos) && Domingo.bPresente && FVector::Dist2D(Lope.Punto,Domingo.Punto)<290.)
        {
            const FVector Ojos(0,0,145);
            const bool bVista=!GetWorld()->SweepTestByChannel(Lope.Punto+Ojos,Domingo.Punto+Ojos,
                FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(8.f),FCollisionQueryParams(NAME_None,true));
            SepCalle::Ronda::Contacto(E,Minutos,Local(Lope.Punto),Local(Domingo.Punto),bVista);
        }
        if (Dest.Fin && FVector::Dist2D(Lope.Punto,Vuelta)<.1) bRondaActiva=false;
    }
    else bRondaActiva=false;
    if (!bRondaActiva) Animar(MarchaLope,Dt,0.);
    OrientarPersonas(Dt,Pies);

    // Dos recorridos en sentidos alternos. La posición física se conserva fuera de cámara.
    Paseo=FMath::Fmod(Paseo+Dt*1.13,SepCalle::Vuelta*.01);
    const auto Eje=[&](double M){return Local(PuntoRuta(M*.01));};
    for (int32 I=0; I<2; ++I)
    {
        USceneComponent* Raiz=Viandantes[I];
        auto* C=VolumenVecino[I];
        if (E.Minuto<370 || E.Minuto>=1200)
        {
            if (Raiz->IsVisible()) Raiz->SetVisibility(false,true);
            if (C->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            continue;
        }
        const bool bPrevio=C->GetCollisionEnabled()!=ECollisionEnabled::NoCollision;
        const auto Dest=SepCalle::Peaton(Paseo*100.+I*1900.+(bPrevio?17.:0.),Eje);
        const double D=SepCalle::Dist(Local(Raiz->GetComponentLocation()),Dest.Meta);
        const double Tope=bPrevio ? FMath::Clamp(113.+.7*(D-17.),82.,168.) : 113.;
        Mover(Raiz,C,PasoVecino[I],Dest,Tope,false);
    }
}
