#include "Misc/AutomationTest.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "Tests/EnsayoManiobra.h"
#include "Elvira.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Nucleo/Fueros.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSepEntrega,
    "Sepulveda.Mision.EntregaYRegreso",EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSepEntrega::RunTest(const FString& Parameters)
{
    const auto Abrir=[](const TCHAR* Archivo,TArray<uint8>& Datos)
    {
        return FFileHelper::LoadFileToArray(Datos,*FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Datos"),Archivo));
    };
    SepGeo::Muestreo Terreno;
    SepGeo::Linderos Lindes;
    SepGeo::Visual Elvira,Saco;
    SepGeo::Ciclo Paso;
    TArray<uint8> Modelos,Movimiento,Borde,Suelo,Centro,Mascara;
    Mascara.SetNumZeroed(SepGeo::CeldasLab);
    SepGeo::Parche Parche;
    if (!TestTrue(TEXT("MDT, triángulos y paredes"),
        Abrir(TEXT("Borde.spl"),Borde) && Abrir(TEXT("Suelo2025.spl"),Suelo) && Abrir(TEXT("Maqueta.spl"),Centro) &&
        SepGeo::LeerBorde(Borde.GetData(),Borde.Num(),Mascara.GetData(),Mascara.Num(),Parche) &&
        Terreno.Preparar(Parche) && SepGeo::Interpolar(Suelo.GetData(),Suelo.Num(),
            [&](SepGeo::Posicion P){Terreno.Anotar(P);},[](int,int,int){}) &&
        SepGeo::Leer(Centro.GetData(),Centro.Num(),[&](const SepGeo::Bloque& B){Lindes.Edificio(B);}))) return false;
    if (!TestTrue(TEXT("Figura, saco y movimientos"),
        Abrir(TEXT("Figuras.spl"),Modelos) && Abrir(TEXT("Movimientos.spl"),Movimiento) &&
        SepGeo::LeerEnsayo(Modelos.GetData(),Modelos.Num(),[&](const SepGeo::Visual& V)
        {
            if (V.Parte==15) Elvira=V;
            if (V.Parte==21) Saco=V;
        },true) &&
        SepGeo::LeerCiclos(Movimiento.GetData(),Movimiento.Num(),[&](const SepGeo::Ciclo& C)
        {
            if (C.Modelo==15) Paso=C;
        }))) return false;
    Sep::Estado E;
    if (!TestTrue(TEXT("Cargar dos veces y entregar S1"),SepEnsayoManiobra::Preparar(E))) return false;
    SepVoces::Historia Oidas;
    const int K=SepVoces::Indice(E,0);
    if (!TestTrue(TEXT("Conversar en la fila antes de descargar"),Oidas.Escuchar(E,0,K,E.Revision,true))) return false;
    const auto Reabrir=[&]()
    {
        auto* Guardado=Cast<USepPartida>(UGameplayStatics::CreateSaveGameObject(USepPartida::StaticClass()));
        if (!IsValid(Guardado)) return false;
        Guardado->Version=4;
        Guardado->Plano=SepFueros::Plano;
        const auto Registro=Sep::Guardar(E);
        Guardado->Registro.Append(Registro.data(),int32(Registro.size()));
        Guardado->OidoEnElTrigo.Append(Oidas.Datos.data(),Oidas.Largo*3);
        TArray<uint8> Datos;
        if (!UGameplayStatics::SaveGameToMemory(Guardado,Datos)) return false;
        const auto* Cargado=Cast<USepPartida>(UGameplayStatics::LoadGameFromMemory(Datos));
        if (!IsValid(Cargado) || Cargado->Plano!=SepFueros::Plano) return false;
        Sep::Estado Nuevo;
        SepVoces::Historia Voces;
        if (!Sep::Recuperar(Cargado->Registro.GetData(),Cargado->Registro.Num(),Nuevo) ||
            !Voces.Leer(Cargado->OidoEnElTrigo.GetData(),Cargado->OidoEnElTrigo.Num(),Nuevo) ||
            !Voces.Recuerda(K) || Sep::Guardar(Nuevo)!=Registro) return false;
        E=Nuevo;
        Oidas=Voces;
        return true;
    };
    if (!TestTrue(TEXT("Recuperar desde USaveGame con S2 y voz de cola"),Reabrir())) return false;
    SepEnsayoManiobra::Registro Ensayo;
    if (!TestTrue(TEXT("Cancelar, reanudar, ver y entregar S2 una sola vez"),
                SepEnsayoManiobra::Ensayar(Terreno,Lindes,Paso,Elvira,Saco,E,Ensayo))) return false;
    TestEqual(TEXT("Cuadros de ambas cámaras a 60 Hz"),Ensayo.Cuadros,796);
    TestTrue(TEXT("Confirmación única del compromiso con Sol"),
        Sep::Aplicar(E,Sep::Sitio::Sol,Sep::Acto::Aceptar) && !Sep::Aplicar(E,Sep::Sitio::Sol,Sep::Acto::Aceptar));
    TestTrue(TEXT("Reabrir al alba con el relato y la voz anterior"),Reabrir() && E.Dia==2 &&
             E.DeudaElvira==1 && E.Pan()==12 && E.Cola()==2 && Oidas.Recuerda(K));
    return true;
}
#endif
