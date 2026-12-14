#include "Misc/AutomationTest.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "Nucleo/Guardar.h"
#include "Elvira.h"
#include "Calle.h"
#include "Kismet/GameplayStatics.h"
#include "Nucleo/Animacion.h"
#include "Nucleo/Borde.h"
#include "Nucleo/Ensayo.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSepCaso,
    "Sepulveda.Mision.TresMananas", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSepCaso::RunTest(const FString& Parameters)
{
    using S = Sep::Sitio;
    using A = Sep::Acto;
    Sep::Estado Publica;
    const auto Actuar = [&](Sep::Estado& E, S Lugar, A Accion)
    {
        TestTrue(TEXT("Acción ofrecida"), Sep::Aplicar(E,Lugar,Accion,{true,0,true}));
    };
    Actuar(Publica,S::Corral,A::Intrusion);
    Actuar(Publica,S::Corral,A::Marca);
    Actuar(Publica,S::Ines,A::Ocho);
    Actuar(Publica,S::Cuenta,A::Seis);
    for (S Id : {S::Oveja1,S::Oveja2,S::Oveja3}) Actuar(Publica,Id,A::Reunir);
    Actuar(Publica,S::Sancha,A::Testigo);
    Actuar(Publica,S::Lope,A::Queja);
    TestTrue(TEXT("Atribución sin confesión"),Publica.Atribucion() && !Publica.Hay(Sep::Hecho::Confesion));
    TestEqual(TEXT("Pan tras queja"),Publica.Pan(),14);
    Sep::Estado Privada;
    Actuar(Privada,S::Martin,A::Permiso);
    Actuar(Privada,S::Corral,A::Marca);
    Actuar(Privada,S::Martin,A::Confesion);
    Actuar(Privada,S::Sol,A::Pacto);
    Actuar(Privada,S::Corral,A::CargarS1);
    Actuar(Privada,S::Ines,A::DescargarS1);
    Sep::Estado Cargada;
    TestTrue(TEXT("Recuperar registro"),Sep::Recuperar(Sep::Guardar(Privada),Cargada));
    TestFalse(TEXT("Evitar doble entrega"),Sep::Aplicar(Cargada,S::Ines,A::DescargarS1,{true,0,true}));
    Actuar(Cargada,S::Corral,A::CargarS2);
    Actuar(Cargada,S::Ines,A::DescargarS2);
    TestEqual(TEXT("Pan tras pacto"),Cargada.Pan(),12);
    Sep::Estado Silencio;
    Actuar(Silencio,S::Cuenta,A::Aro);
    Actuar(Silencio,S::Lope,A::Acusar);
    TestFalse(TEXT("La acusación no demuestra el desvío"),Silencio.Atribucion());
    Actuar(Silencio,S::Descanso,A::Callar);
    TestEqual(TEXT("Pan tras callar"),Silencio.Pan(),3);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSepEjes,
    "Sepulveda.Territorio.Coordenadas", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSepEjes::RunTest(const FString& Parameters)
{
    const FString Carpeta=FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Datos"));
    TArray<uint8> Bytes;
    TestTrue(TEXT("Maqueta empaquetada"),FFileHelper::LoadFileToArray(Bytes,*FPaths::Combine(Carpeta,TEXT("Maqueta.spl"))));
    int32 Partes=0;
    TestTrue(TEXT("SPL1"),SepGeo::Leer(Bytes.GetData(),Bytes.Num(),[&](const SepGeo::Bloque& B)
    {
        if (B.Id>=0) ++Partes;
        if (B.Id==-1)
        {
            TestEqual(TEXT("Norte positivo"),B.Vertice(0).X,74750.);
            TestEqual(TEXT("Este negativo"),B.Vertice(0).Y,-74750.);
            TestEqual(TEXT("Paso 5 m"),B.Vertice(1).Y-B.Vertice(0).Y,500.);
        }
    }));
    TestEqual(TEXT("Partes catastrales"),Partes,1123);
    TestTrue(TEXT("Fachadas empaquetadas"),FFileHelper::LoadFileToArray(Bytes,*FPaths::Combine(Carpeta,TEXT("Ensayos.spl"))));
    TestTrue(TEXT("VIS1"),SepGeo::LeerEnsayo(Bytes.GetData(),Bytes.Num(),[](const SepGeo::Visual& B){}));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSepCapa,
    "Sepulveda.Territorio.EnsamblarEnsayo", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSepCapa::RunTest(const FString& Parameters)
{
    TArray<uint8> Bytes;
    const auto Abrir=[&](const TCHAR* Archivo)
    {
        Bytes.Reset();
        return FFileHelper::LoadFileToArray(Bytes,*FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Datos"),Archivo));
    };
    TArray<uint8> Mascara;
    Mascara.SetNumZeroed(SepGeo::CeldasLab);
    SepGeo::Parche B;
    if (!TestTrue(TEXT("BOR1"),Abrir(TEXT("Borde.spl")) &&
        SepGeo::LeerBorde(Bytes.GetData(),Bytes.Num(),Mascara.GetData(),Mascara.Num(),B))) return false;
    TestEqual(TEXT("Celdas de Barbacana"),B.Celdas,420u);
    int32 Caras=int32(B.Tri);
    int32 Vertices=0;
    TestTrue(TEXT("LDR1"),Abrir(TEXT("Suelo2025.spl")) &&
        SepGeo::Interpolar(Bytes.GetData(),Bytes.Num(),[&](SepGeo::Posicion){ ++Vertices; },
            [&](int,int,int){ ++Caras; },Mascara.GetData()));
    TestEqual(TEXT("Muestras del parche"),Vertices,611*611);
    TestEqual(TEXT("Superficie con el cambio de borde"),Caras,743718);
    TArray<uint32> Cantidades;
    TestTrue(TEXT("FIG1"),Abrir(TEXT("Figuras.spl")) &&
        SepGeo::LeerEnsayo(Bytes.GetData(),Bytes.Num(),[&](const SepGeo::Visual& Figura){ Cantidades.Add(Figura.N); },true));
    TestEqual(TEXT("Modelos en el banco"),Cantidades.Num(),25);
    int32 Ciclos=0;
    TestTrue(TEXT("ANM1"),Abrir(TEXT("Movimientos.spl")) &&
        SepGeo::LeerCiclos(Bytes.GetData(),Bytes.Num(),[&](const SepGeo::Ciclo& C)
        {
            ++Ciclos;
            TestTrue(TEXT("Rangos del modelo"),Cantidades.IsValidIndex(int32(C.Modelo)) && Cantidades[int32(C.Modelo)]==C.N);
        }));
    TestEqual(TEXT("Ciclos de marcha"),Ciclos,5);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSepPersistencia,
    "Sepulveda.Mision.RecuperarConCarga", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSepPersistencia::RunTest(const FString& Parameters)
{
    using S = Sep::Sitio;
    using A = Sep::Acto;
    Sep::Estado E;
    if (!Sep::Aplicar(E,S::Martin,A::Permiso) || !Sep::Aplicar(E,S::Corral,A::Marca) ||
        !Sep::Aplicar(E,S::Martin,A::Confesion) || !Sep::Aplicar(E,S::Sol,A::Pacto) ||
        !Sep::Aplicar(E,S::Corral,A::CargarS1,{true,0,true})) return false;
    auto* Antes=Cast<USepPartida>(UGameplayStatics::CreateSaveGameObject(USepPartida::StaticClass()));
    if (!Antes) return false;
    Sep::Reloj(E,Antes->Reloj,75.,false);
    const auto Datos=Sep::Guardar(E);
    Antes->Registro.Append(Datos.data(),int32(Datos.size()));
    Antes->Pies=FVector(-3680.,3100.,7600.);
    Antes->Mula=FVector(-3700.,3020.,7600.);
    Antes->bLaboratorio=true;
    TArray<uint8> Memoria;
    if (!TestTrue(TEXT("Serialización en memoria"),UGameplayStatics::SaveGameToMemory(Antes,Memoria))) return false;
    auto* Despues=Cast<USepPartida>(UGameplayStatics::LoadGameFromMemory(Memoria));
    if (!TestTrue(TEXT("USepPartida leída"),IsValid(Despues))) return false;
    TestTrue(TEXT("Estado de carga"),Despues->Registro==Antes->Registro);
    TestTrue(TEXT("Tiempo y capa"),Despues->Reloj==.25 && Despues->bLaboratorio);
    TestTrue(TEXT("Ubicaciones"),Despues->Pies.Equals(Antes->Pies) && Despues->Mula.Equals(Antes->Mula));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSepHistorias,
    "Sepulveda.Mision.ReconstruirPuntos", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSepHistorias::RunTest(const FString& Parameters)
{
    for (int32 I=1; I<=9; ++I)
    {
        Sep::PuntoControl P;
        if (!TestTrue(TEXT("PUN1"),ACalle::LeerEjemplo(I,P))) return false;
        if (I==1) TestTrue(TEXT("Listo para la queja"),P.Caso.Atribucion() && !P.Caso.Pacto && P.Caso.Abierta());
        if (I==4) TestTrue(TEXT("Segundo saco todavía pendiente"),P.Caso.Pacto && P.Caso.Cantidad(Sep::Ubicacion::Horno)==1);
        if (I>=7) TestEqual(TEXT("Resolución"),int32(P.Caso.Resolucion),I-6);
    }
    return true;
}
#endif
