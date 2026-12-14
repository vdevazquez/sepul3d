#include "Misc/AutomationTest.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "Nucleo/Guardar.h"
#include "Elvira.h"
#include "Calle.h"
#include "Kismet/GameplayStatics.h"
#include "Nucleo/Animacion.h"
#include "Nucleo/Borde.h"
#include "Nucleo/Auxilio.h"
#include "Nucleo/Flanco.h"
#include "Nucleo/Lectura.h"
#include "Nucleo/Fueros.h"
#include "Nucleo/Levante.h"
#include "Nucleo/Muestreo.h"
#include "Nucleo/Reguero.h"
#include "Nucleo/Soportal.h"
#include "Nucleo/Recorte.h"
#include "Nucleo/Recinto.h"
#include "Nucleo/Tomas.h"
#include "Nucleo/Ensayo.h"
#include "Nucleo/Caliza.h"
#include "Nucleo/Paramento.h"
#include "Nucleo/Oficios.h"
#include "Nucleo/Camara.h"
#include "Nucleo/Contactos.h"
#include "Nucleo/Manuscrito.h"
#include "Engine/Texture2D.h"
#include "ImageUtils.h"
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
    Actuar(Silencio,S::Martin,A::Reparar);
    Actuar(Silencio,S::Corral,A::CargarS1);
    Actuar(Silencio,S::Corral,A::CargarS2);
    Actuar(Silencio,S::Ines,A::DescargarS2);
    Actuar(Silencio,S::Ines,A::DescargarS1);
    TestTrue(TEXT("Se conserva la cola de la jornada"),Silencio.Cola()==7 && Silencio.DiaDevolucionTardia==2);
    Actuar(Silencio,S::Descanso,A::Amanecer);
    TestTrue(TEXT("Recuperación sin anticipo"),Silencio.Pan()==8 && Silencio.Cola()==4 &&
        Silencio.Adelanto()==Sep::Anticipo::Cancelado && Silencio.DeudaElvira==1);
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
    int32 ParedAlta=0,Asfalto=0,Intermedio=0,Piedras=0,Curvas=0;
    int32 Tangentes=0,Enrasadas=0,PlazaP01=0,PlazaP05=0,TrigoT01=0,CanalES01=0,JardinJ01=0;
    TestTrue(TEXT("VIS1"),SepGeo::LeerEnsayo(Bytes.GetData(),Bytes.Num(),[&](const SepGeo::Visual& B)
    {
        if (!B.Caliza() && !B.FirmeConMapa() && !B.Muro()) return;
        TArray<SepCaliza::Derivadas> Base;
        Base.SetNum(int32(B.N));
        TestTrue(TEXT("Tangentes de mampostería y pavimento"),SepCaliza::Tangentes(B,Base.GetData(),Base.Num(),
            [&](uint32,SepGeo::Posicion,bool bInvertir,bool bPlano)
            {
                if (B.Muro()) ++ParedAlta;
                else if (B.Enrasada()) ++Enrasadas;
                else if (B.Caliza()) ++Tangentes;
                else if (B.Canal() && bInvertir && !bPlano) ++CanalES01;
                else if (B.Jardin()) ++JardinJ01;
                else if (B.Calzada()==11) ++Curvas;
                else if (B.Calzada() && bInvertir && !bPlano) ++Piedras;
                else if (B.Asfalto() && !bInvertir && !bPlano) ++Asfalto;
                else if (B.Tono() && !bInvertir && !bPlano) ++Intermedio;
                else if (bInvertir || bPlano) AddError(TEXT("Orientación UV del pavimento incorrecta"));
                else if (B.Plaza()==1) ++PlazaP01;
                else if (B.Plaza()==5) ++PlazaP05;
                else if (B.Trigo()) ++TrigoT01;
            }));
    }));
    TestTrue(TEXT("Mampostería con UV"),Tangentes>0 && ParedAlta>0);
    TestTrue(TEXT("Teselas en planta y eje de Los Fueros"),Piedras>0 && Curvas>0);
    TestTrue(TEXT("Dos tonos difusos en la calzada"),Intermedio>0 && Asfalto>0);
    TestTrue(TEXT("Piedra de junta enrasada con UV"),Enrasadas>=120);
    TestTrue(TEXT("Dos paños con orientación validada"),PlazaP01>0 && PlazaP05>0);
    TestTrue(TEXT("Atlas del Trigo con UV"),TrigoT01>0);
    TestTrue(TEXT("Canaleta en subida y jardín de Santos Justo y Pastor"),CanalES01>0 && JardinJ01>0);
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
    TestEqual(TEXT("Celdas ajustadas en la villa"),B.Celdas,2073u);
    int32 VerticesMuro=0;
    TestTrue(TEXT("Paño único de la Barbacana"),SepTalud::Resolver(B,
        [&](uint32,const SepTalud::Punto&) {++VerticesMuro;}));
    TestEqual(TEXT("324 triángulos de muralla"),VerticesMuro,972);
    TestTrue(TEXT("Plaza. La mula queda detrás del hombro"),SepVista::PresenciaMula(0.,0.,-240.,0.,0.)==1.);
    TestTrue(TEXT("Azogue. Prevalece la guía del arco"),SepVista::PresenciaMula(7500.,0.,7300.,0.,0.)==0.);
    TestFalse(TEXT("El ramaje no mueve el brazo"),SepVista::ProtegeFachada(2009));
    TestTrue(TEXT("La vegetación se puede retirar"),!SepVista::MostrarGrupo(2009,false,0) && SepVista::MostrarGrupo(2009,true,1));
    SepGeo::Muestreo Sonda;
    if (!TestTrue(TEXT("Preparar cotas del laboratorio"),Sonda.Preparar(B))) return false;
    int32 Caras=int32(B.Tri);
    int32 Vertices=0;
    TestTrue(TEXT("LDR1"),Abrir(TEXT("Suelo2025.spl")) &&
        SepGeo::Interpolar(Bytes.GetData(),Bytes.Num(),[&](SepGeo::Posicion P){ Sonda.Anotar(P); ++Vertices; },
            [&](int,int,int){ ++Caras; },Mascara.GetData()));
    TestEqual(TEXT("Muestras del parche"),Vertices,611*611);
    TestEqual(TEXT("Superficie con el cambio de borde"),Caras,746906);
    const auto Cota=[&](SepGeo::Posicion P)
    {
        double Z=0.;
        TestTrue(TEXT("Apoyo medido en el área de la iglesia"),Sonda.Medir(P,Z));
        return Z;
    };
    SepGeo::Posicion Pie{4026.376421,-7436.22333,0.},Acemila{-4408.,872.,0.};
    double Giro=.4;
    TestTrue(TEXT("El apoyo este impide activar el laboratorio"),SepLevante::Estorba(Pie,Acemila,Giro,false,Cota));
    TestTrue(TEXT("Conservar la referencia"),SepLevante::Recuperar(Pie,Acemila,Giro,false,7,false,Cota)==SepRescate::Resultado::SinCambio);
    TestTrue(TEXT("Ajustar una partida del plano 7"),SepLevante::Recuperar(Pie,Acemila,Giro,false,7,true,Cota)==SepRescate::Resultado::Reubicada);
    TestTrue(TEXT("Mover a Elvira y conservar la mula suelta"),FMath::Abs(Pie.X-4012.6374)<.001 &&
             FMath::Abs(Pie.Y+7439.2264)<.001 && Acemila.X==-4408. && Acemila.Y==872.);
    TestFalse(TEXT("Libre al volver al laboratorio"),SepLevante::Estorba(Pie,Acemila,Giro,false,Cota));
    TestTrue(TEXT("No ajustar de nuevo"),SepLevante::Recuperar(Pie,Acemila,Giro,false,8,true,Cota)==SepRescate::Resultado::SinCambio);
    SepGeo::Recorte R;
    Mascara.SetNumZeroed(SepGeo::CarasLab);
    if (!TestTrue(TEXT("REC1"),Abrir(TEXT("Recorte.spl")) &&
        SepGeo::LeerRecorte(Bytes.GetData(),Bytes.Num(),Mascara.GetData(),Mascara.Num(),R))) return false;
    TestTrue(TEXT("Enmascarado de presentación"),R.Originales==942 && R.Exteriores==105);
    int32 Estaciones=0;
    bool bPlazaNorte=false,bFueros=false,bLadera=false,bAccesoEste=false;
    TestTrue(TEXT("CAM1"),Abrir(TEXT("Camaras.spl")) &&
        SepVista::LeerTomas(Bytes.GetData(),Bytes.Num(),[&](const SepVista::Toma& T)
        {
            TestTrue(TEXT("Óptica de la estación"),T.HorizontalGrados()>0. && T.HorizontalGrados()<180.);
            if (T.Numero==49)
                bFueros=T.Focal==25. && FMath::Abs(T.Pie.X+4010.)<.001 &&
                    FMath::Abs(T.Pie.Y+676.2)<.001 && FMath::Abs(T.Objetivo.Z-8498.6624)<.001;
            if (T.Numero==81)
                bPlazaNorte=T.Focal==21.5 && T.Pie.X==-2000. && T.Pie.Y==6500.
                    && FMath::Abs(T.Objetivo.Z-7455.2258)<.001;
            if (T.Numero==90)
                bLadera=FMath::Abs(T.Focal-9.8)<.00001 && T.HorizontalGrados()>120.;
            if (T.Numero==93)
                bAccesoEste=FMath::Abs(T.Pie.Y+6880.)<.001 && FMath::Abs(T.Pie.X-4130.)<.001;
            ++Estaciones;
        }));
    TestTrue(TEXT("Estaciones de a pie"),Estaciones>=90);
    TestTrue(TEXT("C90. Gran angular en la llegada"),bLadera);
    TestTrue(TEXT("C93. Acceso este del pórtico"),bAccesoEste);
    TestTrue(TEXT("C49. Lente libre de pretil"),bFueros);
    TestTrue(TEXT("C81. Focal y posición frente al adoquín norte"),bPlazaNorte);
    TArray<uint32> Cantidades;
    TestTrue(TEXT("FIG1"),Abrir(TEXT("Figuras.spl")) &&
        SepGeo::LeerEnsayo(Bytes.GetData(),Bytes.Num(),[&](const SepGeo::Visual& Figura)
        {
            Cantidades.Add(Figura.N);
            if (Figura.Parte==10 || Figura.Parte==23)
                TestTrue(TEXT("Aro sustituible"),SepOficio::Molinero(int32(Figura.Parte)).EsCompatible(Figura));
        },true));
    TestEqual(TEXT("Modelos en el banco"),Cantidades.Num(),25);
    TestTrue(TEXT("HIL1"),Abrir(TEXT("Hilos.spl")) &&
        SepTejido::LeerHilos(Bytes.GetData(),Bytes.Num(),[&](const SepTejido::Pieza& H)
        {
            return Cantidades.IsValidIndex(int32(H.Modelo)) && Cantidades[int32(H.Modelo)]==H.N;
        }));
    int32 Ciclos=0;
    TestTrue(TEXT("ANM1"),Abrir(TEXT("Movimientos.spl")) &&
        SepGeo::LeerCiclos(Bytes.GetData(),Bytes.Num(),[&](const SepGeo::Ciclo& C)
        {
            ++Ciclos;
            if (C.Modelo==7)
                TestTrue(TEXT("Remiendo del aparejo"),C.Partes==18 && C.Inicio(17)==4479 && C.Cantidad(17)==118);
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
    Antes->Mula=FVector(-3700.,2990.,7600.);
    Antes->Version=4;
    Antes->Plano=SepFueros::Plano;
    SepTrigo::Rastro Semillas;
    Semillas.Comenzar();
    Antes->Grano.SetNum(10);
    TestEqual(TEXT("Acumulador de la entrada"),Semillas.Escribir(Antes->Grano.GetData(),10),10);
    Antes->Impulso=FVector2D(65.,42.);
    Antes->bRondaLope=true;
    Antes->PieLope=FVector(7418.,18.,7640.);
    Antes->GiroLope=-68.30;
    Antes->Paseantes.SetNum(2);
    Antes->Paseantes[1].bPresente=true;
    Antes->Paseantes[1].Posicion=FVector(5500.,1500.,7700.);
    Antes->Paseantes[1].Rumbo=-1.85;
    Antes->GiroElvira=35.25;
    Antes->GiroMula=-92.5;
    Antes->bVistaOjos=true;
    Antes->bLaboratorio=true;
    TArray<uint8> Memoria;
    if (!TestTrue(TEXT("Serialización en memoria"),UGameplayStatics::SaveGameToMemory(Antes,Memoria))) return false;
    auto* Despues=Cast<USepPartida>(UGameplayStatics::LoadGameFromMemory(Memoria));
    if (!TestTrue(TEXT("USepPartida leída"),IsValid(Despues))) return false;
    TestTrue(TEXT("Estado de carga"),Despues->Registro==Antes->Registro);
    TestTrue(TEXT("Tiempo y capa"),Despues->Reloj==.25 && Despues->bLaboratorio);
    TestTrue(TEXT("Ubicaciones"),Despues->Pies.Equals(Antes->Pies) && Despues->Mula.Equals(Antes->Mula));
    TestTrue(TEXT("Conserva el lado del arco"),Despues->bRondaLope && Despues->PieLope.Equals(Antes->PieLope) &&
             Despues->GiroLope==Antes->GiroLope);
    TestTrue(TEXT("Recupera el paseo"),Despues->Paseantes.Num()==2 && Despues->Paseantes[1].bPresente &&
              !Despues->Paseantes[0].bPresente && Despues->Paseantes[1].Rumbo==Antes->Paseantes[1].Rumbo &&
              Despues->Paseantes[1].Posicion.Equals(Antes->Paseantes[1].Posicion));
    TestTrue(TEXT("Plano y siembra"),Despues->Grano==Antes->Grano && Despues->Plano==7 &&
             Despues->Impulso.Equals(Antes->Impulso));
    TestTrue(TEXT("Direcciones y cámara"),Despues->Version==4 && Despues->bVistaOjos &&
             Despues->GiroElvira==Antes->GiroElvira && Despues->GiroMula==Antes->GiroMula);
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSepHistorias,
    "Sepulveda.Mision.ReconstruirPuntos", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSepHistorias::RunTest(const FString& Parameters)
{
    const auto Pie=SepGeo::Unreal(-37.875,25.375,0.);
    const auto Animal=SepGeo::Unreal(31.,-36.8,0.);
    TestTrue(TEXT("Apoyo anterior dentro del cierre del giro"),SepRescate::Necesita(Pie,Animal,27.5,57.));
    TestFalse(TEXT("Salida de prueba en el lado de la calle"),
              SepRescate::Necesita(SepGeo::Unreal(-38.0625,25.39457,0.),Animal,27.5,57.));
    for (int32 I=1; I<=9; ++I)
    {
        Sep::PuntoControl P;
        if (!TestTrue(TEXT("PUN2"),ACalle::LeerEjemplo(I,P))) return false;
        TestFalse(TEXT("Partida de ensayo fuera del recinto del giro"),
                  SepRescate::Necesita(P.Pie,P.Animal,27.5,57.));
        if (I==1 || I==5) TestTrue(TEXT("Se conservó la ronda de Lope"),P.EnCalle[0].Presente);
        if (I==1) TestTrue(TEXT("Listo para la queja"),P.Caso.Atribucion() && !P.Caso.Pacto && P.Caso.Abierta());
        if (I==4)
        {
            TestTrue(TEXT("Segundo saco todavía pendiente"),P.Caso.Pacto && P.Caso.Cantidad(Sep::Ubicacion::Horno)==1);
            TestTrue(TEXT("S1 sobre el puesto"),SepOficio::Visible(P.Caso,0));
        }
        if (I>=7) TestEqual(TEXT("Resolución"),int32(P.Caso.Resolucion),I-6);
    }
    return true;
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSepFuero,
    "Sepulveda.Historia.LectorLocal", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSepFuero::RunTest(const FString& Parameters)
{
    SepFuero::Consulta Libro;
    Libro.Abrir();
    TestEqual(TEXT("Primer pasaje, el aro"),Libro.Actual().Numero,98);
    for (const auto& Hoja:SepFuero::Hojas)
    {
        const auto Ruta=FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Historia"),UTF8_TO_TCHAR(Hoja.Archivo));
        TArray<uint8> JPEG;
        if (!TestTrue(TEXT("Cargar folio"),FFileHelper::LoadFileToArray(JPEG,*Ruta))) return false;
        if (!TestTrue(TEXT("Integridad del folio"),Hoja.Integro(JPEG.GetData(),JPEG.Num()))) return false;
        auto* Imagen=FImageUtils::ImportBufferAsTexture2D(JPEG);
        if (!TestTrue(TEXT("Decodificar JPEG"),IsValid(Imagen))) return false;
        TestEqual(TEXT("Ancho de hoja"),Imagen->GetSizeX(),Hoja.Ancho);
        TestEqual(TEXT("Alto de hoja"),Imagen->GetSizeY(),Hoja.Alto);
    }
    for (int I=0;I<SepFuero::Total;++I)
    {
        const auto M=Libro.Ajustar(709.f,451.f);
        TestTrue(TEXT("Margen interior"),M.RX>=M.X && M.RY>=M.Y && M.RW>0.f && M.RH>0.f);
        Libro.Mover(1);
    }
    TestEqual(TEXT("Vuelta al primer texto"),Libro.Pagina(),1);
    Libro.Cerrar();
    TestFalse(TEXT("Lectura terminada"),Libro.Visible());
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSepPaso,
    "Sepulveda.Movimiento.Apoyos", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSepPaso::RunTest(const FString& Parameters)
{
    SepLectura::Indice Lectura;
    TestTrue(TEXT("El diario admite líneas de distinta longitud"),Lectura.Ajustar({0,4,6,10,12},24,6));
    Lectura.Ir(4);
    TestEqual(TEXT("La última pestaña abre el comienzo del Fuero"),Lectura.Inicio,12);
    Lectura.Pagina(1);
    TestEqual(TEXT("La página conserva una línea de contexto"),Lectura.Inicio,17);
    Lectura.Fin();
    TestEqual(TEXT("La última línea se puede alcanzar"),Lectura.Ultimo(),24);
    TestTrue(TEXT("El diario admite una fuente mayor"),Lectura.Ajustar({0,5,8,13,15},30,4));
    TestEqual(TEXT("Tras ampliar se conserva el final"),Lectura.Ultimo(),30);
    const auto Plano=[](SepGeo::Posicion){return 7600.;};
    const SepGeo::MarchaAnimal Animal{{0.,0.,7600.},0.};
    const auto Eje=SepGeo::Testera(Animal,Plano);
    TestTrue(TEXT("La testera ocupa el hueco delantero"),Eje.Hueco({165.,0.,7600.})<0.);
    TestTrue(TEXT("Se puede salir de un contacto antiguo"),SepGeo::FraccionPaso(Eje,{165.,0.,7600.},{230.,0.,7600.})==1.);
    TestTrue(TEXT("La grupa y el costado están protegidos"),
        Eje.Despeje({-122.,0.,7600.})<0. && Eje.Despeje({0.,86.,7600.})<0.);
    SepGeo::Linderos Muros;
    Muros.Incluir({{80.,-20.,7600.},{80.,20.,7600.},1});
    TestTrue(TEXT("Una arista corta el cuello solo en laboratorio"),
        Muros.Espacio(Eje,true,Plano).Holgura<0. && !Muros.Espacio(Eje,false,Plano).Hay);
    TestTrue(TEXT("La ayuda no mueve un ramal ya reunido"),SepGeo::Reunida(true,{210.,0.,7600.},Animal.Centro,true));
    SepGeo::MarchaAnimal Destino;
    TestTrue(TEXT("Auxilio con carga, conserva la posición de la mula"),
        SepGeo::BuscarAuxilio(Animal,{430.,0.,7600.},0.,true,Plano,
            [](SepGeo::Posicion,SepGeo::Posicion,double Radio){return Radio==30.;},Destino) &&
            Eje.Despeje(Destino.Centro)>=.5);
    SepPaso::Vuelos V;
    V.Iniciar(.02);
    V.Registrar(0,1.1999);
    V.Registrar(1,1.2);
    V.Iniciar(.02);
    V.Registrar(0,0.);
    V.Registrar(1,0.);
    TestEqual(TEXT("Suena solo el segundo pie"),V.Consumir(),2u);
    TestEqual(TEXT("Un único aviso"),V.Consumir(),0u);
    V.Iniciar(.016);
    V.Registrar(0,3.);
    V.Iniciar(.2);
    TestFalse(TEXT("Suprime el salto de tiempo"),V.Registrar(0,0.));
    TestFalse(TEXT("La cámara pasa sobre la mula"),SepVista::OcultaMula(112.,218.,114.));
    TestTrue(TEXT("Cabeza cerca de la cámara"),SepVista::OcultaMula(112.,218.,72.));
    return true;
}
#endif
