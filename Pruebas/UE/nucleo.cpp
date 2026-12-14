#include "Nucleo/Guardar.h"
#include "Nucleo/Manuscrito.h"
#include "Nucleo/Perfil.h"
#include "Nucleo/Subida.h"
#include "Nucleo/Claves.h"
#include "Nucleo/Malla.h"
#include "Nucleo/Ensayo.h"
#include "Nucleo/Caliza.h"
#include "Nucleo/Paramento.h"
#include "adoquin.h"
#include "Nucleo/Animacion.h"
#include "Nucleo/Tejido.h"
#include "Nucleo/Relieve.h"
#include "rasante.h"
#include "Nucleo/Recorte.h"
#include "Nucleo/Audio.h"
#include "Nucleo/Contactos.h"
#include "Nucleo/Medicion.h"
#include "Nucleo/Camara.h"
#include "Nucleo/Obstaculo.h"
#include "Nucleo/Llegada.h"
#include "Nucleo/Ramal.h"
#include "Nucleo/Borde.h"
#include "Nucleo/Guia.h"
#include "Nucleo/Puerta.h"
#include "Nucleo/Continuidad.h"
#include "Nucleo/Puntos.h"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <string>
#include <cstdlib>
#include <vector>

using namespace Sep;
using S=Sitio; using A=Acto; using H=Hecho; using U=Ubicacion;
static void Invariantes(const Estado& E)
{
    assert(E.Hay(H::InspeccionPrevia));
    assert(E.Cantidad(U::Corral)+E.Cantidad(U::Mula)+E.Cantidad(U::Horno)==2);
    assert(E.DeudaElvira+E.DeudaMartin==1);
    assert(E.Atribucion()==(E.Hay(H::Ocho)&&E.Hay(H::Seis)&&E.Hay(H::MarcaCorral)&&
        (E.Hay(H::Testigo)||E.Hay(H::Confesion))));
    if (E.Resolucion==Final::Publica) assert(E.Atribucion()&&!E.Pacto&&E.Cantidad(U::Horno)==2);
    if (E.Resolucion==Final::Privada) assert(E.Pacto&&E.Cantidad(U::Horno)==2);
    if (E.Resolucion==Final::Silencio) {
        const bool Repone=E.Cantidad(U::Horno)==2 && E.Hay(H::Reparar) && E.DiaDevolucionTardia>0 && E.Dia>E.DiaDevolucionTardia;
        assert(E.Turno(0)==(Repone?8:3) && E.Turno(1)==(Repone?4:7) && !E.Pacto);
    }
    const auto D=Guardar(E);
    Estado R;
    assert(Recuperar(D,R));
    assert(D==Guardar(R));
}
static void Hacer(Estado& E,S Lugar,A Accion,Contexto C={})
{
    if (!Aplicar(E,Lugar,Accion,C)) {
        std::cerr<<"Acción rechazada "<<Sitios[Id(Lugar)]<<"."<<Acciones[int(Accion)]<<"\n";
        std::abort();
    }
    Invariantes(E);
}
static void Rechazo(Estado& E,S Lugar,A Accion,Contexto C={})
{
    const auto Antes=Guardar(E);
    assert(!Aplicar(E,Lugar,Accion,C));
    assert(Antes==Guardar(E));
}
static void Casos()
{
    const Contexto Cerca{true,0,true};
    const Contexto Cerrado{false,0,false};
    Estado Q;
    Rechazo(Q,S::Corral,A::Permiso);
    Hacer(Q,S::Corral,A::Intrusion);
    Hacer(Q,S::Corral,A::Marca);
    Hacer(Q,S::Cuenta,A::Seis);
    Hacer(Q,S::Oveja2,A::Reunir);
    Rechazo(Q,S::Oveja2,A::Reunir);
    Hacer(Q,S::Oveja3,A::Reunir);
    Rechazo(Q,S::Sancha,A::Testigo);
    Hacer(Q,S::Oveja1,A::Reunir);
    Hacer(Q,S::Sancha,A::Testigo);
    Rechazo(Q,S::Lope,A::Queja);
    Hacer(Q,S::Ines,A::LeerOcho);
    assert(!(Q.Leidos&Bit(H::Ocho)) && (Q.Leidos&Bit(H::Seis)));
    Hacer(Q,S::Ines,A::Comparar);
    assert(Q.Atribucion() && !Q.Hay(H::Confesion) && !Q.Hay(H::AroAusente));
    Hacer(Q,S::Lope,A::Queja);
    Rechazo(Q,S::Lope,A::Queja);
    Rechazo(Q,S::Descanso,A::Callar);
    Hacer(Q,S::Ines,A::Aceptar);
    Rechazo(Q,S::Ines,A::Aceptar);
    assert(Q.Dia==2 && Q.Minuto==540 && Q.Pan()==14 && Q.Cola()==1);
    std::cout<<"1 OK  corral antes de Inés, testigo sin confesión, restitución y cobro único\n";

    Estado P;
    Hacer(P,S::Martin,A::Permiso);
    Hacer(P,S::Corral,A::Marca);
    Hacer(P,S::Martin,A::Confesion);
    Hacer(P,S::Sol,A::Pacto);
    Rechazo(P,S::Sol,A::Pacto);
    Rechazo(P,S::Descanso,A::Callar);
    Rechazo(P,S::Corral,A::CargarS1);
    Hacer(P,S::Mula,A::Tomar);
    Hacer(P,S::Corral,A::CargarS1,Cerca);
    Rechazo(P,S::Corral,A::CargarS1,Cerca);
    Hacer(P,S::Ines,A::DescargarS1,Cerca);
    const auto D=Guardar(P);
    Estado R;
    assert(Recuperar(D,R));
    Rechazo(R,S::Ines,A::DescargarS1,Cerca);
    Hacer(R,S::Mula,A::Soltar);
    Hacer(R,S::Descanso,A::Noche);
    Hacer(R,S::Descanso,A::PedirAyuda);
    assert(R.Ramal && R.Ayudante && R.Cantidad(U::Horno)==1);
    Hacer(R,S::Corral,A::CargarS2,Cerca);
    Hacer(R,S::Ines,A::DescargarS2,{true,0,false});
    Rechazo(R,S::Ines,A::DescargarS2,Cerca);
    Hacer(R,S::Sol,A::Aceptar);
    Rechazo(R,S::Sol,A::Aceptar);
    assert(R.Dia==2 && R.Resolucion==Final::Privada && R.DeudaElvira==1 && R.Pan()==12 && R.Cola()==2);
    std::cout<<"2 OK  pacto, S1, vuelta al registro, abandono nocturno, ayuda, S2 y deuda única\n";

    Estado C;
    Hacer(C,S::Cuenta,A::Molino);
    Rechazo(C,S::Corral,A::Intrusion);
    Hacer(C,S::Escena,A::Aro);
    Hacer(C,S::Escena,A::Volver);
    Hacer(C,S::Lope,A::Acusar);
    Rechazo(C,S::Lope,A::Queja);
    assert(C.Abierta());
    Hacer(C,S::Descanso,A::Callar);
    Hacer(C,S::Martin,A::Reparar);
    for (A Ac : {A::CargarS2,A::CargarS1}) Hacer(C,S::Corral,Ac,Cerca);
    for (A Ac : {A::DescargarS2,A::DescargarS1}) Hacer(C,S::Ines,Ac,Cerca);
    assert(C.Resolucion==Final::Silencio && C.DeudaElvira==1 && C.Dia==2 && C.Cola()==7);
    std::cout<<"3 OK  aro aislado rechazado, silencio, reparación sin borrar la cola\n";
    assert(C.DiaDesenlace==1 && C.DiaDevolucionTardia==2 && !C.RecuperacionParcial());
    const auto Actual=Guardar(C);
    auto Anterior=Actual;
    Anterior[0]=2;
    Estado Ayer;
    assert(Recuperar(Anterior.data(),43,Ayer));
    assert(Ayer.DiaDesenlace==-1 && Ayer.DiaDevolucionTardia==0 && Ayer.DevueltaTarde());
    assert(!Recuperar(Anterior.data(),Anterior.size(),Ayer) && !Recuperar(Actual.data(),43,Ayer));
    assert(!Recuperar(nullptr,43,Ayer) && !Recuperar(Anterior.data(),0,Ayer));
    Hacer(Ayer,S::Descanso,A::Amanecer);
    assert(Ayer.Dia==3 && Ayer.Pan()==3 && Ayer.Cola()==7 && !Ayer.RecuperacionParcial());
    assert(Recuperar(Actual.data(),Actual.size(),C));
    Avanzar(C,899);
    assert(C.Minuto==1439 && !C.RecuperacionParcial() && C.Pan()==0);
    Avanzar(C,1);
    assert(C.Dia==3 && C.Minuto==0 && C.RecuperacionParcial() && C.Pan()==0);
    Avanzar(C,449);
    assert(!C.HornoAbierto() && C.Cola()==0);
    Avanzar(C,1);
    assert(C.HornoAbierto() && C.Pan()==8 && C.Cola()==4);
    Avanzar(C,389);
    assert(C.HornoAbierto() && C.Minuto==839);
    Avanzar(C,1);
    assert(!C.HornoAbierto() && C.Minuto==840);
    Hacer(C,S::Descanso,A::Amanecer);
    assert(C.Pan()==8 && C.Cola()==4 && C.Adelanto()==Anticipo::Cancelado && C.DeudaElvira==1);
    Rechazo(C,S::Sol,A::Aceptar);
    Rechazo(C,S::Ines,A::Aceptar);
    Rechazo(C,S::Ines,A::DescargarS2,Cerca);
    for (int Invalida:{-1,1,3})
    {
        auto Mal=Actual;
        Mal[44]=Invalida;
        assert(!Recuperar(Mal,Ayer));
    }
    std::cout<<"26 OK  devolución tardía fechada, cambio de turno a las 07:30 y cierre a las 14:00, deuda conservada. Registro v2 sin fecha preservado.\n";

    Estado X;
    Hacer(X,S::Corral,A::Intrusion);
    Avanzar(X,100);
    assert(!Conversar(X,S::Lope,S::Ines,true) && X.Saben==0);
    Estado V;
    Hacer(V,S::Corral,A::Intrusion,{false,Mascara(S::Lope),true});
    Avanzar(V,14);
    assert(!Conversar(V,S::Lope,S::Ines,true));
    Avanzar(V,1);
    assert(!Conversar(V,S::Lope,S::Ines,false));
    assert(Conversar(V,S::Lope,S::Ines,true));
    assert(!Conversar(V,S::Ines,S::Sol,true));
    Avanzar(V,15);
    assert(Conversar(V,S::Ines,S::Sol,true));
    assert(!Conversar(V,S::Ines,S::Sol,true));
    Invariantes(V);
    assert(V.Origen[Id(S::Ines)]==Id(S::Lope) && V.Origen[Id(S::Sol)]==Id(S::Ines));
    for (const int I : {Id(S::Sol),Id(S::Ines),Id(S::Lope)})
    {
        auto RumorFalso=Guardar(V);
        RumorFalso[36+I]=Id(S::Sol);
        Estado Antes;
        assert(!Recuperar(RumorFalso,Antes));
    }
    auto SinEspera=Guardar(V);
    SinEspera[27+Id(S::Sol)]=29;
    Estado AntesContacto;
    assert(!Recuperar(SinEspera,AntesContacto));
    std::cout<<"4 OK  testigos directos, 15 minutos por contacto, tres orígenes falsos y un rumor prematuro rechazados\n";

    Estado N;
    Hacer(N,S::Descanso,A::Noche);
    Hacer(N,S::Ines,A::Ocho,Cerrado);
    Rechazo(N,S::Ines,A::LeerOcho,Cerrado);
    Hacer(N,S::Cuenta,A::Molino);
    Hacer(N,S::Escena,A::Reparacion);
    Estado Z;
    assert(Recuperar(Guardar(N),Z));
    Hacer(Z,S::Escena,A::Seis);
    Hacer(Z,S::Escena,A::Volver);
    Hacer(Z,S::Descanso,A::Amanecer);
    assert(Z.RecuerdaNoche(S::Ines) && Z.RecuerdaNoche(S::Domingo) && !Z.RecuerdaNoche(S::Sancha));
    Hacer(Z,S::Martin,A::Permiso);
    Hacer(Z,S::Corral,A::Marca);
    Hacer(Z,S::Martin,A::Confesion);
    Hacer(Z,S::Lope,A::Queja);
    assert(!Z.RecuerdaNoche(S::Ines));
    std::cout<<"5 OK  retorno desde el relato, visita nocturna local, resolución por confesión sin Sancha\n";

    for (int I : {0,1,2,4,7,10,11,15,16,17,18,19,20,29,34,35})
    {
        auto Mal=Guardar(Z);
        Mal[I]=2147483647;
        Estado Seguro;
        const auto Antes=Guardar(Seguro);
        assert(!Recuperar(Mal,Seguro) && Antes==Guardar(Seguro));
    }
    for (int I=0; I<128; ++I)
    {
        Estado E;
        E.Hechos|=I;
        const bool Base=E.Atribucion();
        E.Hechos^=Bit(H::AroAusente)|Bit(H::Reparacion);
        assert(Base==E.Atribucion());
    }
    std::cout<<"6 OK  16 registros inválidos, 128 combinaciones de evidencias independientes del aro\n";
}

static void Aleatorio()
{
    std::mt19937 R(1300);
    std::size_t Total=0;
    for (int I=0; I<1000; ++I)
    {
        Estado E;
        for (int J=0; J<80; ++J)
        {
            if (R()%5==0) Avanzar(E,int(R()%90));
            Contexto C{bool(R()%2),int(R()%128),true};
            std::vector<std::pair<S,A>> Opciones;
            for (int K=0; K<Lugares; ++K)
            for (int L=0; L<int(A::Total); ++L)
                if (Permite(E,S(K),A(L),C)) Opciones.emplace_back(S(K),A(L));
            assert(!Opciones.empty());
            const auto [Lugar,Orden]=Opciones[R()%Opciones.size()];
            Hacer(E,Lugar,Orden,C);
            ++Total;
        }
    }
    std::cout<<"7 OK  "<<Total<<" transiciones elegidas entre todas las permitidas, semilla 1300 y persistencia tras cada una\n";
}

static void Geometria(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    std::vector<std::uint8_t> B(std::istreambuf_iterator<char>(F),{});
    int Partes=0,Vano=0,Suelo=0;
    SepGeo::Puerta Puerta;
    std::size_t Tris=0;
    const auto Revisar=[&](const SepGeo::Bloque& M)
    {
        if (M.Id>=0) ++Partes;
        if (M.Id==-2) { ++Vano; assert(Puerta.LeerBase(M)); }
        if (M.Id==-1)
        {
            ++Suelo;
            const auto Origen=M.Vertice(0),C=M.Vertice(1),D=M.Vertice(300);
            assert(Origen.X==74750 && Origen.Y==-74750 && Origen.Z==1100);
            assert(C.Y-Origen.Y==500 && C.X==Origen.X && D.X-Origen.X==-500 && D.Y==Origen.Y);
            for (std::uint32_t I=0; I<M.Tri*3; I+=3)
            {
                const auto P=M.Vertice(M.Indice(I)),Q=M.Vertice(M.Indice(I+1)),R=M.Vertice(M.Indice(I+2));
                const auto NormalZ=(R.X-P.X)*(Q.Y-P.Y)-(R.Y-P.Y)*(Q.X-P.X);
                assert(NormalZ>0);
            }
        }
        Tris+=M.Tri;
    };
    assert(SepGeo::Leer(B.data(),B.size(),Revisar));
    assert(Suelo==1 && Partes==1123 && Vano==1);
    assert(Puerta.Cantidad==5);
    std::ifstream Itinerario("Pruebas/UE/guia.txt");
    int N=0;
    assert(Itinerario>>N && N==44);
    SepGeo::Guia Paso,Antiguo;
    for (int I=0;I<N;++I)
    {
        double Este=0,Norte=0;
        assert(Itinerario>>Este>>Norte);
        if (I<N-6 || I>N-3) continue;
        assert(Paso.Incluir(SepGeo::Unreal(Este,Norte,0.)));
    }
    assert(Paso.Cantidad==4);
    assert(Antiguo.Incluir(Paso.Puntos[0]));
    assert(Antiguo.Incluir(SepGeo::Unreal(-3.83,76.62,0.)));
    assert(Antiguo.Incluir(Paso.Puntos[3]));
    int Migradas=0;
    double Desplazamiento=0.;
    for (double Radio : {27.5,57.})
    {
        for (int I=0; I<=1000; ++I)
        {
            auto Actual=Paso.Punto(Paso.Total()*I/1000.);
            const auto Libre=Actual;
            assert(Puerta.Recuperar(Actual,Radio,Paso));
            assert(Actual.X==Libre.X && Actual.Y==Libre.Y && !Puerta.Invade(Actual,Radio));
            auto Vieja=Antiguo.Punto(Antiguo.Total()*I/1000.);
            const auto Anterior=Vieja;
            assert(Puerta.Recuperar(Vieja,Radio,Paso));
            assert(!Puerta.Invade(Vieja,Radio));
            const double Salto=std::hypot(Vieja.X-Anterior.X,Vieja.Y-Anterior.Y);
            if (Salto>0.) ++Migradas;
            Desplazamiento=std::fmax(Desplazamiento,Salto);
        }
    }
    assert(Migradas>0 && Desplazamiento<=205.);
    std::cout<<"   Azogue · 2002 posiciones actuales preservadas. En 2002 puntos sobre el eje anterior se corrigen "
             <<Migradas<<" apoyos en conflicto. Cambio máximo "<<Desplazamiento<<" cm.\n";
    const auto Vacia=[](const SepGeo::Bloque&){};
    assert(!SepGeo::Leer(B.data(),B.size()-1,Vacia));
    B[0]=0;
    assert(!SepGeo::Leer(B.data(),B.size(),Vacia));
    std::cout<<"8 OK  SPL1 "<<Partes<<" partes, "<<Suelo<<" terreno, "<<Vano<<" sección de laboratorio, "<<Tris
             <<" triángulos totales. Paso 500 cm, 178802 caras del terreno hacia arriba, rechazo de truncado y firma inválida\n";
}
static void Ensayos()
{
    std::ifstream F("Content/Datos/Ensayos.spl",std::ios::binary);
    assert(F);
    std::vector<std::uint8_t> B(std::istreambuf_iterator<char>(F),{});
    std::size_t Secciones=0,Vertices=0,Caras=0,Firmes=0,Copas=0,Coches=0,Norte=0,Ramaje=0,CarasRamaje=0,Frondas=0,CarasMargen=0;
    std::size_t Caliza=0,Planos=0,Invertidos=0,Enrasada=0;
    ControlPlaza Plaza;
    double ErrorPiedra=0.,ErrorDirecto=0.;
    const auto Comprobar=[&](const SepGeo::Visual& M)
    {
        ++Secciones;
        Plaza.Leer(M);
        if (M.Caliza())
        {
            std::vector<SepCaliza::Derivadas> Datos(M.N);
            const auto Ensayar=[&](std::uint32_t I,SepGeo::Posicion T,bool Invertir,bool Plano)
            {
                using namespace SepCaliza;
                const auto N=M.Vertice(I).Normal;
                assert(std::abs(Producto(T,T)-1.)<1.e-6 && std::abs(Producto(T,N))<1.e-6);
                if (!Plano)
                {
                    assert(Producto(T,Datos[I].U)>0.);
                    const double Signo=Producto(Cruz(N,T),Datos[I].V);
                    assert((Invertir?-Signo:Signo)>=-1.e-7);
                }
                const auto V=M.Vertice(I);
                const auto Error=[&](double X,double Y)
                {
                    return 1000.*std::hypot(Periodo*X-V.U,Periodo*Y-V.V);
                };
                const auto U0=float(V.U/Periodo),V0=float(V.V/Periodo);
                ErrorDirecto=std::max(ErrorDirecto,Error(ControlPlaza::Mitad(U0),ControlPlaza::Mitad(V0)));
                ErrorPiedra=std::max(ErrorPiedra,Error(ControlPlaza::Reunir(U0,false),ControlPlaza::Reunir(V0,false)));
                ++Caliza;
                Enrasada+=M.Enrasada();
                Planos+=Plano;
                Invertidos+=Invertir;
            };
            assert(!SepCaliza::Tangentes(M,Datos.data(),Datos.size()-1,Ensayar));
            assert(SepCaliza::Tangentes(M,Datos.data(),Datos.size(),Ensayar));
        }
        if (M.Parte==2002) ++Norte;
        if (M.Parte==2003) ++Firmes;
        if (M.Parte==2004) ++Copas;
        if (M.Parte==2005) ++Coches;
        if (M.Parte==2009) { ++Ramaje; CarasRamaje+=M.Tri; }
        if (M.Parte==2010) { ++Frondas; CarasMargen+=M.Tri; }
        Vertices+=M.N;
        Caras+=M.Tri;
        for (std::uint32_t I=0; I<M.N; ++I)
        {
            const auto P=M.Vertice(I).P;
            if (M.Parte>=2001 && M.Parte<2006) assert(std::abs(P.X)<18000 && std::abs(P.Y)<18000);
            if (M.Parte==2002) assert(P.X>-1100 && P.X<900 && P.Y>5200 && P.Y<6700 && P.Z>7300 && P.Z<9500);
            if (M.Parte==821) assert(P.X>-1300 && P.X<600 && P.Y>6200 && P.Y<7500 && P.Z>7200 && P.Z<9600);
            if (M.Parte==2003) assert(P.Z>7000 && P.Z<11300 && M.Vertice(I).Normal.Z>0);
            if (M.Parte==2005) assert(P.X>-4100 && P.X<-3200 && P.Y>7400 && P.Y<8400);
            if (M.Parte==394) assert(P.X>2000 && P.X<9000 && P.Y>-12500 && P.Y<-5000 && P.Z>9000 && P.Z<15000);
            if (M.Parte==551) assert(P.X>-6500 && P.X<-3900 && P.Y>2600 && P.Y<4900 && P.Z>6400 && P.Z<9500);
            if (M.Parte==2010) assert(P.X>2380 && P.X<4690 && P.Y> -6130 && P.Y< -3780 && P.Z>10260 && P.Z<11490);
            if (M.Parte==2009) assert(P.X>2100 && P.X<2900 && P.Y>-3600 && P.Y< -1400 && P.Z>9700 && P.Z<10600);
            if (M.Parte==2008) assert(P.X>-1300 && P.X<-900 && P.Y>7100 && P.Y<7900 && P.Z>7600 && P.Z<9300);
            if (M.Parte==2007) assert(P.X>-4100 && P.X<-1900 && P.Y>1200 && P.Y<3800 && P.Z>7000 && P.Z<10100);
            if (M.Parte==540) assert(P.X>-3000 && P.X<200 && P.Y>1500 && P.Y<5500 && P.Z>7500 && P.Z<11000);
            if (M.Parte==586) assert(P.X>9900 && P.X<13000 && P.Y>-3000 && P.Y<0 && P.Z>7000 && P.Z<10300);
            if (M.Parte==591) assert(P.X>7000 && P.X<8000 && P.Y>-550 && P.Y<450 && P.Z>7500 && P.Z<9200);
        }
    };
    assert(SepGeo::LeerEnsayo(B.data(),B.size(),Comprobar));
    Plaza.Resumen();
    assert(Norte==6 && Firmes>=9 && Copas==12 && Coches==3);
    assert(Ramaje==3 && CarasRamaje==51792 && Frondas==3 && CarasMargen==174564);
    for (unsigned Id:{591u,2003u,2004u,2005u,2009u,2010u})
    {
        assert(SepVista::ProtegeFachada(Id)==(Id==591));
        for (int Vuelo=0;Vuelo<=2;++Vuelo) for (bool Orto:{false,true})
        {
            const bool Mostrar=Id==591 || (Id==2003 && !Orto) || (Id==2005 && Vuelo==2) ||
                               ((Id==2004 || Id==2009 || Id==2010) && Vuelo!=0);
            assert(SepVista::MostrarGrupo(Id,Orto,Vuelo)==Mostrar);
        }
    }
    std::cout<<"82 OK  Ramaje de la Subida · "<<CarasRamaje<<" y "<<CarasMargen<<" triángulos, seis grupos sin colisión. "
             <<"36 combinaciones de capa y ortofoto.\n";
    assert(Caliza>Enrasada && Enrasada>=120 && Planos<Caliza);
    assert(ErrorPiedra<=.009 && ErrorPiedra<ErrorDirecto);
    std::cout<<"78 OK  UV de piedra · la conversión simulada a FP16 sobre todos los vértices tiene máximos de "
              <<ErrorDirecto<<" mm en un canal y "<<ErrorPiedra<<" mm con UV1 + UV2.\n";
    std::cout<<"40 OK  Mampostería · "<<Caliza<<" tangentes unitarias y ortogonales, "<<Invertidos
             <<" orientaciones invertidas y "<<Planos<<" bases auxiliares por UV degeneradas. "
             <<Enrasada<<" vértices enrasados. Periodo de 3 m.\n";
    const auto Ignorar=[](const SepGeo::Visual&){};
    // La primera sección es una fachada. Solo las secciones 2003 pueden
    // asignar los materiales de adoquín y no se admiten códigos desconocidos.
    assert(SepGeo::Escalar<std::uint32_t>(B.data()+8)!=2003);
    const auto Anterior=B[23];
    for (std::uint8_t Tipo:{2,3,4,6,7,8,9,10,11,12,13,14,255})
    {
        B[23]=Tipo;
        assert(!SepGeo::LeerEnsayo(B.data(),B.size(),Ignorar));
    }
    B[23]=5;
    bool Primera=true;
    assert(SepGeo::LeerEnsayo(B.data(),B.size(),[&](const SepGeo::Visual& M)
    {
        if (Primera) assert(M.Caliza() && M.Enrasada() && !M.FirmeConMapa());
        Primera=false;
    }));
    B[23]=Anterior;
    assert(!SepGeo::LeerEnsayo(B.data(),B.size()-1,Ignorar));
    B[0]=0;
    assert(!SepGeo::LeerEnsayo(B.data(),B.size(),Ignorar));
    std::cout<<"9 OK  VIS1 "<<Secciones<<" secciones, "<<Vertices<<" vértices, "<<Caras
             <<" triángulos. Límites NEU en cm y atributos de los estudios GLB verificados.\n";
}
static void Animaciones()
{
    std::ifstream F("Content/Datos/Figuras.spl",std::ios::binary);
    std::ifstream G("Content/Datos/Movimientos.spl",std::ios::binary);
    assert(F && G);
    std::vector<std::uint8_t> B(std::istreambuf_iterator<char>(F),{}), Abytes(std::istreambuf_iterator<char>(G),{});
    std::vector<SepGeo::Visual> Modelos;
    std::size_t Total=0;
    const auto Modelo=[&](const SepGeo::Visual& M)
    {
        Modelos.push_back(M);
        Total+=M.Tri;
    };
    assert(SepGeo::LeerEnsayo(B.data(),B.size(),Modelo,true) && Modelos.size()==32);
    std::cout<<"10 OK  FIG1 "<<Modelos.size()<<" figuras y objetos, "<<Total<<" triángulos. Frente local +X.\n";
    std::ifstream Muestras("Content/Datos/Hilos.spl",std::ios::binary);
    std::vector<std::uint8_t> Hilos(std::istreambuf_iterator<char>(Muestras),{});
    std::size_t Nombres=0,Coordenadas=0,Fronteras=0;
    assert(SepTejido::LeerHilos(Hilos.data(),Hilos.size(),[&](const SepTejido::Pieza& Tela)
    {
        const auto& Figura=Modelos.at(Tela.Modelo);
        assert(Figura.N==Tela.N);
        ++Nombres;
        Coordenadas+=Tela.N;
        for (std::uint32_t I=0;I<Tela.N;++I)
        {
            const auto UV=Tela.Leer(I).Trama();
            assert(std::abs(UV.X)<25. && std::abs(UV.Y)<25.);
        }
        for (std::uint32_t I=0;I<Figura.Tri*3;I+=3)
        {
            const auto T=[&](int K){return Tela.Leer(Figura.Indice(I+K)).Tipo();};
            if (T(0)==T(1) && T(1)==T(2)) continue;
            // Solo la transición cuero-paño entre dos niveles de Elvira
            // mezcla clases en un triángulo. Son códigos consecutivos.
            assert(Tela.Modelo==15 && std::max({T(0),T(1),T(2)})==1);
            ++Fronteras;
        }
        return true;
    }));
    assert(Nombres==23 && Coordenadas==71329 && Fronteras==96);
    assert(!SepTejido::LeerHilos(Hilos.data(),Hilos.size()-1,[](const SepTejido::Pieza&){return true;}));
    std::cout<<"32 OK  HIL1 · "<<Coordenadas<<" muestras textiles, "<<Nombres<<" figuras, "<<Fronteras<<" caras de transición.\n";
    const auto Ciclo=[&](const SepGeo::Ciclo& C)
    {
        const auto& M=Modelos[C.Modelo];
        assert(C.N==M.N);
        if (C.EnEspera()) return; // La batería de la cola recorre los 120 cuadros de cada ciclo.
        const bool Mula=C.Modelo==7;
        if (Mula) assert(C.Partes==18 && C.Inicio(17)==4479 && C.Cantidad(17)==118);
        double Alto=0.,Error=0.,MinZ=1e9,MaxZ=-1e9,Deslizamiento=0.;
        for (std::uint32_t I=0; I<C.N; ++I) Alto=std::max(Alto,M.Vertice(I).P.Z);
        assert(Mula ? (Alto>180 && Alto<200) : (Alto>149 && Alto<193));
        const auto R=C.Ancla(0.f,0.f);
        int Apoyos=0;
        double Suma=0.;
        for (std::uint32_t J=0; J<C.Partes; ++J)
        {
            double UltimoX=0.,UltimoZ=1e9;
            const bool Pie=Mula ? (J==7 || J==10 || J==13 || J==16) : (C.Modelo==16 ? (J==8 || J==11) : (J==7 || J==9));
            const int Pasos=Pie?240:int(C.Cuadros);
            for (int K=0; K<Pasos; ++K)
            {
                const float Fase=float(K)/float(Pasos);
                const auto T=C.Pose(J,Fase,1);
                const auto Punto=C.Ancla(Fase,1);
                if (J==(Mula?1U:3U))
                {
                    const auto Q=T.Aplicar(R.X,R.Y,R.Z,true);
                    Error=std::max(Error,std::hypot(Q.X-Punto.X,Q.Y-Punto.Y,Q.Z-Punto.Z));
                }
                double CentroX=0.,Altura=1e9;
                for (std::uint32_t I=C.Inicio(J); I<C.Inicio(J)+C.Cantidad(J); ++I)
                {
                    const auto V=M.Vertice(I).P;
                    const auto Q=T.Aplicar(V.X,V.Y,V.Z,true);
                    assert(std::isfinite(Q.X) && std::isfinite(Q.Y) && std::isfinite(Q.Z));
                    assert(std::abs(Q.X)<400 && std::abs(Q.Y)<400 && std::abs(Q.Z)<400);
                    if (Mula && J==17)
                    {
                        // La rotura es hija rígida del lomo aunque se almacena al final del GLB.
                        const auto Bordado=C.Pose(0,Fase,1).Aplicar(V.X,V.Y,V.Z,true);
                        assert(Bordado.X==Q.X && Bordado.Y==Q.Y && Bordado.Z==Q.Z);
                    }
                    CentroX+=Q.X;
                    Altura=std::min(Altura,Q.Z);
                }
                if (!Pie) continue;
                CentroX=CentroX/C.Cantidad(J)+Fase*C.Velocidad*C.Duracion;
                if (Altura<.7 && UltimoZ<.7)
                {
                    const double Delta=std::abs(CentroX-UltimoX);
                    Suma+=Delta;
                    ++Apoyos;
                    Deslizamiento=std::max(Deslizamiento,Delta);
                }
                UltimoX=CentroX;
                UltimoZ=Altura;
                MinZ=std::min(MinZ,Altura);
                MaxZ=std::max(MaxZ,Altura);
            }
        }
        assert(Apoyos>0 && Error<.05);
        std::cout<<"   ANM1 "<<(Mula?"Mula":C.Modelo==5?"Lope":C.Modelo==15?"Elvira":C.Modelo==16?"Vecino":"Vecina")<<" altura "<<Alto<<" cm, "<<C.Cuadros<<" cuadros, "
                 <<C.Partes<<" grupos, error máximo ancla "<<Error*10<<" mm. Suela mínima "<<MinZ
                 <<" cm, máxima "<<MaxZ<<" cm. Apoyo z<7 mm, "<<Apoyos
                 <<" pares, |dx| medio "<<10*Suma/Apoyos<<" mm y máximo "<<10*Deslizamiento
                 <<" mm por 1/240 de ciclo en plano.\n";
    };
    assert(SepGeo::LeerCiclos(Abytes.data(),Abytes.size(),Ciclo));
    assert(!SepGeo::LeerCiclos(Abytes.data(),Abytes.size()-1,[](const SepGeo::Ciclo&){}));
}
static void ProbarParamento(const SepGeo::Parche& M)
{
    using namespace SepCaliza;
    struct Fila {double E,N,Z,U,V; bool Usada=false;};
    std::array<Fila,370> Tabla{};
    std::ifstream Datos("Pruebas/UE/muro.txt");
    std::size_t Id=0,Distintos=0;
    while (Datos>>Id)
    {
        assert(Id<Tabla.size() && Tabla[Id].U==0.);
        auto& Q=Tabla[Id];
        assert(Datos>>Q.E>>Q.N>>Q.Z>>Q.U>>Q.V);
        ++Distintos;
    }
    assert(Distintos==186);
    std::uint32_t I=0,J=0,Total=0;
    double Distancia=0.,Cuantizado=0.;
    assert(SepTalud::Resolver(M,[&](std::uint32_t V,const SepTalud::Punto& Q) {
        while (I<M.Tri && !M.Indice(I,3)) ++I;
        assert(I<598 && V==M.Indice(I,J));
        auto& D=Tabla[V];
        assert(D.U>0.);
        D.Usada=true;
        assert(Q.Pos.X==float(D.N)*100. && Q.Pos.Y==float(D.E)*100. && Q.Pos.Z==float(D.Z)*100.);
        const auto T=Q.Tangente,N=Q.Normal,F=Escalar(Cruz(N,T),Q.Invertir?-1.:1.);
        assert(Producto(T,SepTalud::Eje)>0. && std::abs(T.Z)<1.e-11 && F.Z<0.);
        assert(std::abs(Producto(N,T))<1.e-11 && std::abs(Producto(N,N)-1.)<1.e-11);
        assert(std::abs(Producto(F,F)-1.)<1.e-11);
        const auto Ue=ControlPlaza::Reunir(float(Q.U),true),Ve=ControlPlaza::Reunir(float(Q.V),true);
        Cuantizado=std::max(Cuantizado,std::hypot((88000./3.)*(Q.U-Ue),(44000./3.)*(Q.V-Ve)));
        Distancia=std::max(Distancia,std::hypot((88000./3.)*(D.U-Ue),(44000./3.)*(D.V-Ve)));
        assert(Q.R==116 && Q.G==107 && Q.B==88);
        ++Total;
        if (++J==3) {J=0; ++I;}
    }));
    for (const auto& Q:Tabla) assert(Q.Usada==(Q.U>0.));
    assert(Total==972 && Distancia<.01 && Cuantizado<.003);
    auto Breve=M;
    Breve.Tri=597;
    assert(!SepTalud::Resolver(Breve,[](std::uint32_t,const SepTalud::Punto&){}));
    std::cout<<"87 OK  Barbacana · "<<Total/3<<" caras sin desplazamiento y "<<Distintos
             <<" proyecciones. Error UV máximo FP16 "<<Cuantizado<<" mm. Incluido el paso a BOR1, "
             <<Distancia<<" mm frente a Three.js.\n";
}

static void Relieve()
{
    std::ifstream F("Content/Datos/Suelo2025.spl",std::ios::binary);
    assert(F);
    std::vector<std::uint8_t> B(std::istreambuf_iterator<char>(F),{});
    std::vector<SepGeo::Posicion> V;
    int Caras=0;
    const auto Punto=[&](SepGeo::Posicion P) { V.push_back(P); };
    const auto Tri=[&](int I,int J,int K)
    {
        auto O=V.at(I),Q=V.at(J),R=V.at(K);
        assert((R.X-O.X)*(Q.Y-O.Y)-(R.Y-O.Y)*(Q.X-O.X)==2500.);
        ++Caras;
    };
    assert(SepGeo::Interpolar(B.data(),B.size(),Punto,Tri));
    assert(!SepGeo::Interpolar(B.data(),B.size()-1,Punto,Tri));
    assert(Caras==744200 && V.size()==373321);
    std::ifstream ArchivoRecorte("Content/Datos/Recorte.spl",std::ios::binary);
    std::vector<std::uint8_t> Cortes(std::istreambuf_iterator<char>(ArchivoRecorte),{});
    std::vector<std::uint8_t> Seleccion(SepGeo::CarasLab);
    SepGeo::Recorte Recorte;
    assert(SepGeo::LeerRecorte(Cortes.data(),Cortes.size(),Seleccion.data(),Seleccion.size(),Recorte));
    int Numero=0,Separadas=0;
    assert(SepGeo::Interpolar(B.data(),B.size(),[](SepGeo::Posicion){},[&](int I,int J,int K)
    {
        const int Cara=SepGeo::IndiceSuelo(I,J,K);
        assert(Cara==Numero);
        ++Numero;
        if (Seleccion[Cara]) ++Separadas;
    }));
    assert(Separadas==Recorte.Originales && Numero==744200);
    double AlturaMaxima=0.,Area=0.;
    for (int I=0;I<Recorte.Exteriores;++I)
    {
        const auto P=Recorte.Vertice(I,0),Q=Recorte.Vertice(I,1),T=Recorte.Vertice(I,2);
        Area+=((Q.Y-P.Y)*(T.X-P.X)-(Q.X-P.X)*(T.Y-P.Y))*.00005;
        for (auto Exterior:{P,Q,T})
        {
            double Z=0.;
            SepGeo::Pesos(Recorte.Indice(I),Exterior,[&](int N,double Peso){Z+=V[N].Z*Peso;});
            AlturaMaxima=std::fmax(AlturaMaxima,std::abs(Z-Exterior.Z));
        }
    }
    assert(AlturaMaxima<.1 && Area>0.);
    assert(!SepGeo::LeerRecorte(Cortes.data(),Cortes.size()-1,Seleccion.data(),Seleccion.size(),Recorte));
    std::cout<<"28 OK  REC1 · "<<Separadas<<" caras conservadas en la colisión, "<<Recorte.Exteriores
             <<" caras exteriores en pantalla, "<<Area<<" m², error máximo frente al plano fuente "
             <<AlturaMaxima*10<<" mm.\n";
    assert(V.front().X==15250 && V.front().Y==-15250 && V.back().X==-15250 && V.back().Y==15250);
    std::size_t Centrales=0;
    for (int I=0; I<90000; ++I) if (SepGeo::Central(I)) assert(std::size_t(SepGeo::Local(I))==Centrales++);
    assert(Centrales==3844);
    std::ifstream ArchivoBorde("Content/Datos/Borde.spl",std::ios::binary);
    std::vector<std::uint8_t> Borde(std::istreambuf_iterator<char>(ArchivoBorde),{});
    std::vector<std::uint8_t> Mascara(SepGeo::CeldasLab);
    SepGeo::Parche Parche;
    assert(!SepGeo::LeerBorde(Borde.data(),Borde.size()-1,Mascara.data(),Mascara.size(),Parche));
    assert(SepGeo::LeerBorde(Borde.data(),Borde.size(),Mascara.data(),Mascara.size(),Parche));
    ProbarParamento(Parche);
    int Rejilla=0;
    assert(SepGeo::Interpolar(B.data(),B.size(),[](SepGeo::Posicion){},[&](int,int,int){++Rejilla;},Mascara.data()));
    assert(Rejilla+2*Parche.Celdas==744200);
    std::uint32_t Grupos[3]{};
    for (std::uint32_t I=0; I<Parche.Tri; ++I)
    {
        const auto P=Parche.Vertice(Parche.Indice(I,0)),Q=Parche.Vertice(Parche.Indice(I,1)),R=Parche.Vertice(Parche.Indice(I,2));
        const auto Mat=Parche.Indice(I,3);
        ++Grupos[Mat];
        const double X=(R.Y-P.Y)*(Q.Z-P.Z)-(R.Z-P.Z)*(Q.Y-P.Y);
        const double Y=(R.Z-P.Z)*(Q.X-P.X)-(R.X-P.X)*(Q.Z-P.Z);
        const double Z=(R.X-P.X)*(Q.Y-P.Y)-(R.Y-P.Y)*(Q.X-P.X);
        assert(std::hypot(X,Y,Z)>1.e-4);
        if (Mat==0) assert(Z>0);
    }
    std::cout<<"   BOR1 · "<<Parche.Celdas<<" celdas retiradas y "<<Parche.Tri<<" triángulos añadidos ("<<Grupos[0]<<"/"<<Grupos[1]<<"/"<<Grupos[2]<<"). "
             <<(Rejilla+Parche.Tri)<<" caras del ensayo con Barbacana, Los Fueros, pies de 0583, 0584, 0591, 0530, 0551, 0817, 0571, 0556, 0762, desembarco, lateral y pretil de El Salvador, Ortigales y ambas aceras de Alfonso VI.\n";
    // Control independiente de la altura de juntas y piezas sobre sus triángulos de suelo.
    std::ifstream G("Content/Datos/Ensayos.spl",std::ios::binary);
    std::vector<std::uint8_t> Bfirmes(std::istreambuf_iterator<char>(G),{});
    Rasante SueloFisico;
    SueloFisico.Cargar(B,Borde);
    double Desajuste=0.;
    std::size_t Muestras=0;
    SepTabicas::Contacto Superficie;
    assert(Recorte.Escalones.Compatible(Parche));
    assert(Superficie.Preparar(Recorte.Escalones));
    std::size_t Huellas=0;
    bool Canal=false;
    const auto Comprobar=[&](double X,double Y,double Z)
    {
        const double Hlocal=SueloFisico.Leer({X,Y,0.}).Altura;
        const double Offset=Z-Hlocal;
        double Error=std::min(std::abs(Offset-.4),std::abs(Offset-1.));
        if (Canal)
        {
            // Los dos bordes de la discontinuidad comparten XY. El acabado
            // puede tocar cualquiera de los dos. Las botas solo toman el alto.
            double Menor=1.e20;
            const bool EnTabica=Superficie.PorPunto({X,Y,0.},1.e-7,[&](double Altitud)
                {Menor=std::min(Menor,std::abs(Z-Altitud-.05));},.0006);
            if (EnTabica) ++Huellas;
            Error=EnTabica?Menor:std::abs(Offset-.05);
        }
        Desajuste=std::max(Desajuste,Error);
        ++Muestras;
    };
    assert(SepGeo::LeerEnsayo(Bfirmes.data(),Bfirmes.size(),[&](const SepGeo::Visual& M)
    {
        if (M.Parte!=2003) return;
        Canal=M.Canal();
        for (std::uint32_t I=0; I<M.N; ++I)
        {
            const auto P=M.Vertice(I).P;
            Comprobar(P.X,P.Y,P.Z);
        }
        for (std::uint32_t I=0; I<M.Tri*3; I+=3)
        {
            const auto P=M.Vertice(M.Indice(I)).P,Q=M.Vertice(M.Indice(I+1)).P,R=M.Vertice(M.Indice(I+2)).P;
            Comprobar((P.X+Q.X+R.X)/3,(P.Y+Q.Y+R.Y)/3,(P.Z+Q.Z+R.Z)/3);
        }
    }));
    std::cout<<"   TAB1 · "<<Huellas<<" apoyos de ES01 y desajuste global "<<Desajuste<<" cm.\n";
    assert(Muestras>100000 && Desajuste<.01 && Huellas>1000);
    std::cout<<"   Firmes · "<<Muestras<<" vértices y centros, diferencia máxima respecto al margen gráfico de 0,5, 4 o 10 mm de "
             <<Desajuste*10<<" mm. Sin alterar la colisión.\n";
    std::cout<<"11 OK  LDR1 "<<V.size()<<" vértices, "<<Caras<<" triángulos. Paso 50 cm, caras hacia arriba, parche original 62 × 62 vértices.\n";
}
static void ProbarProximidad()
{
    using namespace SepVista;
    std::ifstream F("Pruebas/UE/proximidad.txt");
    std::string Cabecera;
    assert(std::getline(F,Cabecera));
    double E,N,EM,NM,Rumbo,Objetivo,Referencia,Inicial,Avance,Giro;
    int Hz,Ramal,Inicio,Total=0,Leve=0,Reanudar=0,Retenido=0;
    double ErrorGiro=0.,ErrorPresencia=0.,ErrorAvance=0.;
    while (F>>E>>N>>EM>>NM>>Rumbo>>Objetivo>>Hz>>Ramal>>Inicio>>Referencia>>Inicial>>Avance>>Giro)
    {
        const double M=PresenciaMula(N*100.,E*100.,NM*100.,EM*100.,Rumbo);
        const double Angulo=OrientarGuia(Rumbo,Objetivo,1./Hz,Ramal,M)-Rumbo;
        const double Delta=std::abs(std::atan2(std::sin(Objetivo-Rumbo),std::cos(Objetivo-Rumbo)));
        double Lado=Inicio?0.:26.;
        Acompanar(Inicial,Lado,1./Hz,Ramal,Inicio,M);
        if (Inicio && M>0. && !Ramal)
        {
            assert(std::abs(Lado-98.*M)<1.e-9);
            ++Reanudar;
        }
        else assert(Lado==(Inicio?0.:26.));
        ErrorPresencia=std::max(ErrorPresencia,std::abs(Referencia-M));
        ErrorGiro=std::max(ErrorGiro,std::abs(Angulo-Giro));
        ErrorAvance=std::max(ErrorAvance,std::abs(Inicial-Avance));
        if (M>1.e-7 && M<.9999999) ++Leve;
        if (std::abs(Angulo)+1.e-7<std::min(2.3/Hz,Delta)) ++Retenido;
        ++Total;
    }
    std::cout<<"   Giro de cámara · errores máximos frente al módulo web. Presencia "<<ErrorPresencia
             <<", avance "<<ErrorAvance<<", orientación "<<ErrorGiro<<" rad. "<<Retenido<<" giros moderados.\n";
    assert(F.eof() && Total==2160 && Leve>0 && Reanudar>0 && Retenido>0);
    assert(ErrorGiro<1.e-8 && ErrorAvance<1.e-8 && ErrorPresencia<1.e-8);
    assert(PresenciaMula(7500.,0.,7300.,0.,0.)==0.);
    assert(PresenciaMula(0.,0.,-240.,0.,0.)==1.);
    assert(PresenciaMula(0.,0.,240.,0.,0.)==0.);
    assert(PresenciaMula(0.,0.,-83.,0.,0.)==0.);
    assert(PresenciaMula(0.,0.,-83.0001,0.,0.)>0.);
    assert(PresenciaMula(0.,0.,-82.9999,0.,0.)==0.);
    std::cout<<"84 OK  Cámara y mula · "<<Total<<" combinaciones con y sin ramal a 30, 60 y 120 Hz. "
             <<Reanudar<<" reanudaciones con encuadre inicial ajustado.\n";
}

static void Llegada()
{
    using SepGeo::Unreal;
    const SepGeo::Posicion Eje[]={Unreal(8.72,-44.08,0),Unreal(11.95,-44.22,0),Unreal(18.55,-43.51,0),
        Unreal(22.49,-42.42,0),Unreal(23.88,-41.77,0),Unreal(27.4,-40.11,0),Unreal(36.4,-35.22,0)};
    const auto Punto=[&](int I) { return Eje[I]; };
    for (int Hz : {30,60,120})
    {
        auto P=Eje[0];
        double Paso=0.,T=0.;
        while (Paso>=0 && T<50)
        {
            const auto Q=SepGeo::Siguiente(Paso,1./Hz,P,7,Punto);
            const double D=std::hypot(P.X-Q.X,P.Y-Q.Y);
            if (T>16 && T<35) assert(D<.0001);
            assert(D<=(T>35 ? 127. : 132.)/Hz+.0001);
            P=Q;
            T+=1./Hz;
        }
        assert(Paso<0 && T>37 && T<40 && std::abs(P.X+3680)<1.e-6 && std::abs(P.Y-3100)<1.e-6);
    }
    double Minima=1.e6;
    for (int Hz : {30,60,120})
    {
        const auto Pie=Unreal(19.,-43.,0.);
        auto P=Eje[0];
        double Paso=0.,T=0.;
        int Lado=0;
        bool Desvio=false;
        while (Paso>=0 && T<50)
        {
            const auto Q=SepGeo::Siguiente(Paso,1./Hz,P,7,Punto,&Pie,&Lado);
            const double D=std::hypot(P.X-Q.X,P.Y-Q.Y);
            if (Lado!=0) Desvio=true;
            Minima=std::min(Minima,std::hypot(Pie.X-Q.X,Pie.Y-Q.Y));
            assert(D<=132./Hz+.0001 && Minima>89.);
            T+=1./Hz;
            P=Q;
        }
        assert(Desvio && Paso<0 && T>37 && T<41);
    }
    std::cout<<"   Mula · rodeo de Elvira inmóvil, separación mínima entre centros "<<Minima<<" cm a 30, 60 y 120 Hz.\n";
    std::cout<<"   Mula · eje del Trigo, pausa y marcha a patio a 30, 60 y 120 Hz sin obstáculos.\n";
}
static void VocesDeAnimales()
{
    using namespace SepAudio;
    std::ifstream F("Content/Datos/Fauna.spl",std::ios::binary);
    assert(F);
    std::vector<std::uint8_t> B(std::istreambuf_iterator<char>(F),{});
    Fauna Voz;
    assert(!Voz.Cargar(B.data(),B.size()-1));
    assert(Voz.Cargar(B.data(),B.size()));
    assert(std::abs(Fauna::Atenuar(4.6,true,false)-.5)<.00001);
    assert(std::abs(Fauna::Atenuar(0.,false,true)-.24*.57)<.00001);
    Entorno Campo;
    Campo.Calle=true;
    Campo.Mula=0.;
    Campo.Ovejas.fill(0.);
    Voz.IniciarBloque(Campo);
    for (int I=0;I<9;++I)
    {
        Voz.Tocar(I,.021);
        double Pico=0.;
        for (std::uint32_t J=0;J<Voz.N[I];++J)
            Pico=std::fmax(Pico,std::abs(Voz.Proxima()));
        assert(Voz.Toma<0 && Pico>.10 && Pico<.101);
    }
    assert(Voz.Cargar(B.data(),B.size()));
    Campo.Calle=false;
    Voz.Avisar(Gesto::Cargar);
    Voz.IniciarBloque(Campo);
    for (int I=0;I<24000;++I) assert(Voz.Proxima()==0.);
    Campo.Calle=true;
    Campo.Reunidas=7;
    Voz.IniciarBloque(Campo);
    Voz.Avisar(Gesto::Cargar);
    for (int I=0;I<8;++I)
    {
        Voz.IniciarBloque(Campo);
        if (I<7) assert(Voz.Toma<0);
        else assert(Voz.Toma>=6);
        for (int J=0;J<Bloque;++J) Voz.Proxima();
    }
    B[0]=0;
    assert(!Voz.Cargar(B.data(),B.size()));
    std::cout<<"25 OK  FAU1 · 9 tomas PCM16, silencio de interiores, desfase tras cargar, atenuación por distancia, pared y noche.\n";
}
static void Animal()
{
    using namespace SepGeo;
    const Posicion P{200.,0.,0.};
    const Posicion M{};
    assert(PermitirPaso(P,{315.,0.,0.},M,false,true));
    assert(!PermitirPaso(P,{315.1,0.,0.},M,false,true));
    assert(!PermitirPaso(P,{180.,0.,0.},M,true,true));
    assert(!PermitirPaso(P,{210.,0.,0.},M,false,false));
    assert(PermitirPaso(P,{185.,0.,0.},M,false,false));
    const auto Via=[](Posicion){return true;};
    const auto Tope=[](Posicion){return false;};
    const auto Esquina=[](Posicion Q){return Q.Y>0.;};
    const Posicion Lejos{300.,0.,0.};
    const auto Desvio=SeguirRamal(M,Lejos,0.,1./60.,false,Esquina);
    assert(Desvio.Centro.X>0 && Desvio.Centro.Y>0);
    assert(SeguirRamal(M,Lejos,0.,1./60.,false,Tope).Centro.X==0.);
    assert(SeguirRamal(M,Lejos,3.,1./60.,false,Via).Centro.X==0.);
    for (int Hz : {30,60,120})
    for (bool Carga : {true,false})
    {
        MarchaAnimal B{{-186.,0.,0.},0.};
        double TopeVel=0.;
        for (int I=0; I<Hz*12; ++I)
        {
            const double X=(Carga ? 148. : 190.)*(I+1)/Hz;
            auto Q=SeguirRamal(B.Centro,{X,0.,0.},B.Giro,1./Hz,Carga,Via);
            TopeVel=std::fmax(TopeVel,(Q.Centro.X-B.Centro.X)*Hz);
            assert(X-Q.Centro.X>=186. && X-Q.Centro.X<235.);
            B=Q;
        }
        assert(std::abs(TopeVel-(Carga ? 148. : 190.))<.001);
    }
    std::cout<<"   Ramal · cede al acercarse, retiene ante escalones, rodea esquinas, gira antes de avanzar. Con y sin carga a 30, 60 y 120 Hz.\n";
}
static void Objetos()
{
    const SepGeo::Obstaculo Arbol{false,4425.,850.,127.,750.,625.,592.};
    const SepGeo::Obstaculo Coche{true,-3475.,7675.,19.,400.,175.,144.};
    assert(Arbol.Ocupa(4425.,896.9,27.5) && !Arbol.Ocupa(4425.,897.1,27.5));
    assert(Arbol.Ocupa(4425.,926.4,57.) && !Arbol.Ocupa(4425.,926.6,57.));
    assert(Coche.Capa()==2 && Arbol.Capa()==1);
    assert(Coche.Valido() && Arbol.Valido());
    auto Caso=Coche;
    Caso.Alto=0.;
    assert(!Caso.Valido());
    Caso.Alto=592.;
    assert(!Caso.Valido());
    for (int I=0; I<360; ++I)
    {
        auto O=Coche;
        O.Azimut=I;
        const double Angulo=I*.017453292519943295769;
        auto Col=[&](double X,double Y) {
            return O.Ocupa(O.X+X*std::cos(Angulo)-Y*std::sin(Angulo),O.Y+X*std::sin(Angulo)+Y*std::cos(Angulo),27.5);
        };
        assert(Col(0,0) && Col(227.4,0) && !Col(227.6,0));
        assert(Col(0,114.9) && !Col(0,115.1));
        assert(Col(219,106.5) && !Col(220,107.5));
    }
    std::cout<<"   PNOA · radio de tronco y caja orientada a 360 azimuts. Cápsulas de Elvira y mula en planta.\n";
}
static void ProbarUmbrales()
{
    SepPaso::Vuelos V;
    const auto Comprobar=[&](double Pico,double Dt,bool Forzado,bool Espera)
    {
        V.Iniciar(.02);
        assert(!V.Registrar(0,Pico));
        V.Iniciar(Dt);
        assert(V.Registrar(0,.0001,Forzado)==Espera);
        assert(V.Consumir()==unsigned(Espera) && V.Consumir()==0);
        V.Iniciar(.02);
        assert(!V.Registrar(0,0.));
    };
    Comprobar(1.199999,.02,false,false);
    Comprobar(1.200000,.02,false,true);
    Comprobar(1.200001,.099999,false,true);
    Comprobar(8.,.1,false,false);
    Comprobar(8.,-.02,false,false);
    Comprobar(8.,0.,false,false);
    Comprobar(8.,.02,true,false);
    V.Iniciar(.02);
    for (int I=0;I<4;++I) assert(!V.Registrar(I,3.+I));
    V.Iniciar(.02);
    for (int I=0;I<4;++I) assert(!V.Registrar(I,.000101));
    V.Iniciar(.02);
    for (int I=0;I<4;++I) assert(V.Registrar(I,0.));
    const auto Grupo=V.Consumir();
    assert(Grupo==15);
    SepAudio::Mezcla M;
    M.Situar(76.,.748,28.,false);
    M.ApoyarCascos(Grupo);
    assert(M.TotalCascos==0 && M.TotalPasos==0);
    M.Situar(76.,.748,27.999,false);
    M.ApoyarCascos(Grupo);
    assert(M.TotalCascos==4 && M.TotalPasos==0);
    for (const double Q:M.NivelCasco) assert(Q==.5);
    std::cout<<"52 OK  Umbrales de 12 mm y 0,001 mm, pausa de 100 ms, reinicio, cuatro apoyos simultáneos y corte acústico a 28 m.\n";
}

static void Audio()
{
    ProbarUmbrales();
    SepAudio::Mezcla Motor;
    SepAudio::Muestras PCM;
    double Pico=0.,Estructura=0.;
    std::size_t Saturaciones=0;
    for (int I=0; I<200; ++I)
    {
        Motor.Situar(79,I<150 ? .074 : 0.,2.,I>150,I>85?3.:100.);
        if (I<150 && I%8==0)
            Motor.Pisada(I>95?SepAudio::Piso::Grada:SepAudio::Piso((I/24)%4),(I/8)%2,165.,0.);
        if (I<150 && I%5==0) Motor.ApoyarCascos(1u<<((I/5)%4));
        Motor.Generar(PCM);
        for (auto M : PCM)
        {
            double Volumen=std::abs(double(M)/32767.);
            if (Volumen>=1) ++Saturaciones;
            Estructura+=Volumen*Volumen;
            Pico=std::max(Pico,Volumen);
        }
    }
    assert(Pico>.15 && Saturaciones==0 && Motor.TotalPasos>=10 && Motor.TotalCascos>=10);
    assert(Motor.UltimaEsquila>0.);
    std::array<SepAudio::Muestras,5> Bancos{};
    for (int I=0; I<5; ++I)
    {
        SepAudio::Mezcla Piso;
        Piso.ConMusica=false;
        Piso.Situar(79,0.,30.,false);
        Piso.Pisada(SepAudio::Piso(I),0,165.,0.);
        Piso.Generar(Bancos[I]);
        for (int J=0; J<I; ++J) assert(Bancos[I]!=Bancos[J]);
    }
    std::cout<<"   Cinco timbres distintos de pisada, motivo de ocho notas y esquila de rebaño.\n";
    std::cout<<"12 OK  10 s de síntesis PCM a "<<SepAudio::Frecuencia<<" Hz, pico "<<Pico<<", RMS "
             <<std::sqrt(Estructura/(200*SepAudio::Bloque))<<", saturaciones "<<Saturaciones
             <<". No valida escucha, motor ni reproducción en dispositivo.\n";
}
static void Paridad()
{
    for (int Hz : {30,60,120})
    {
        Estado E;
        double Fraccion=0.;
        for (int I=0; I<75*Hz; ++I) Reloj(E,Fraccion,1./Hz,false);
        assert(E.Minuto==575 && std::abs(Fraccion-.25)<1.e-8);
        Reloj(E,Fraccion,300.,true);
        Hacer(E,S::Cuenta,A::Molino);
        Reloj(E,Fraccion,90.,false);
        assert(E.Minuto==575 && std::abs(Fraccion-.25)<1.e-8);
        Hacer(E,S::Escena,A::Volver);
        for (int I=0; I<25*Hz; ++I) Reloj(E,Fraccion,1./Hz,false);
        assert(E.Minuto==587 && Fraccion<1.e-8);
    }
    std::ifstream F("Pruebas/UE/paridad.txt");
    assert(F);
    int Inicios[Personas]{},Fines[Personas]{};
    for (int I=0; I<Personas; ++I) assert(F>>Inicios[I]>>Fines[I]);
    auto Lugar=[](const std::string& Clave)
    {
        const auto It=std::find(std::begin(Sitios),std::end(Sitios),Clave);
        assert(It!=std::end(Sitios));
        return S(It-std::begin(Sitios));
    };
    Estado E;
    std::string Guion,Quien,Orden;
    int Filas=0,Menus=0,Valores=0,CasosCompletos=0;
    while (F>>Guion>>Quien>>Orden)
    {
        ++Filas;
        const auto Presente=[&](S IdLocal)
        {
            return !Persona(IdLocal) || E.Presente(IdLocal,Inicios[Id(IdLocal)],Fines[Id(IdLocal)]);
        };
        if (Quien=="inicio") { E=Estado{}; ++CasosCompletos; }
        else if (Quien=="avanzar") Avanzar(E,std::atoi(Orden.c_str()));
        else if (Quien=="contacto")
        {
            const auto I=Orden.find('-');
            assert(I!=std::string::npos);
            const auto Emisor=Lugar(Orden.substr(0,I)),Receptor=Lugar(Orden.substr(I+1));
            assert(Conversar(E,Emisor,Receptor,Presente(Emisor)&&Presente(Receptor)));
        }
        else
        {
            const S Donde=Lugar(Quien);
            const auto It=std::find(std::begin(Acciones),std::end(Acciones),Orden);
            assert(It!=std::end(Acciones));
            Hacer(E,Donde,A(It-std::begin(Acciones)),{true,Presente(S::Lope)?Mascara(S::Lope):0,Presente(Donde)});
        }
        Invariantes(E);
        int Activas=0;
        for (int I=0; I<Personas; ++I) if (Presente(S(I))) Activas |= 1<<I;
        const int Campos[] = {E.Dia,E.Minuto,E.Revision,int(E.Resolucion),E.Pan(),E.Cola(),E.AbreHorno(),
            E.CierraHorno(),E.HornoAbierto(),Activas,E.TrabajoMartin(),E.ClienteSancha(),!E.Abierta(),
            E.DeudaElvira,E.DeudaMartin,int(E.Adelanto()),E.Hay(H::Trabajo),int(E.Sacos[0]),int(E.Sacos[1]),
            E.Ramal,E.Ayudante,E.Pacto,E.Hay(H::Reparar),E.Permiso(),E.Hay(H::Intrusion),E.Testigos,E.Saben,
            E.Atribucion(),int(E.Escena),int(bool(E.Ovejas&1))+int(bool(E.Ovejas&2))+int(bool(E.Ovejas&4))};
        int Columna=0;
        auto Comprobar=[&](int Valor)
        {
            ++Columna;
            ++Valores;
            int Esperado=0;
            assert(F>>Esperado);
            if (Esperado!=Valor) std::cerr<<Guion<<" "<<Quien<<"."<<Orden<<" campo "<<Columna<<" C++ "<<Valor<<" JS "<<Esperado<<"\n";
            assert(Esperado==Valor);
        };
        for (auto RegistroCampo:Campos) Comprobar(RegistroCampo);
        for (auto Valor:E.Confianza) Comprobar(Valor);
        for (auto Origen:E.Origen) Comprobar(Origen);
        Comprobar(E.DiaDesenlace);
        Comprobar(E.DiaDevolucionTardia);
        for (bool Cerca : {true,false})
        for (int I=0; I<Lugares; ++I)
        {
            std::uint64_t Esperada=0,Calculada=0;
            assert(F>>Esperada);
            for (int J=0; J<int(A::Total); ++J)
            {
                if (Permite(E,S(I),A(J),{Cerca,0,Presente(S(I))})) Calculada |= std::uint64_t(1)<<J;
                if (((Calculada^Esperada)>>J)&1)
                    std::cerr<<Guion<<" "<<Quien<<"."<<Orden<<" en "<<Sitios[I]<<" difiere "<<Acciones[J]<<"\n";
            }
            assert(Calculada==Esperada);
            ++Menus;
        }
    }
    assert(F.eof() && CasosCompletos>=9 && Filas>=130);
    std::cout<<"19 OK  Reloj 0,47 min/s a 30, 60 y 120 Hz, pausas, "<<CasosCompletos<<" guiones, "<<Filas
             <<" estados, "<<Valores<<" valores y "<<Menus<<" menús coincidentes entre JS y C++\n";
}

static void Guiado()
{
    using R=SepGeo::ResultadoRuta;
    std::ifstream F("Pruebas/UE/guia.txt");
    assert(F);
    for (bool Subida : {false,true})
    {
        SepGeo::Guia Base;
        Base.Subida=Subida;
        int N=0;
        assert(F>>N);
        for (int I=0; I<N; ++I)
        {
            double Este=0,Norte=0;
            assert(F>>Este>>Norte);
            assert(Base.Incluir(SepGeo::Unreal(Este,Norte,0.)));
        }
        assert(std::abs(Base.Total()-(Subida?9283.:18764.8))<1.);
        const auto Inicio=Subida ? SepGeo::Unreal(21.21,1.8867,0.) : SepGeo::Unreal(19.,-43.,0.);
        for (int Hz : {30,60,120})
        {
            auto G=Base;
            auto P=Inicio;
            const double Dt=1./Hz;
            double X=0.,Y=0.;
            int Toma=0,Suelta=0,Lado=0;
            double Tramo=8.24,SeparacionMax=0.,SeparacionMin=10000.;
            SepGeo::MarchaAnimal M{Base.Punto(824.),1.28};
            const auto Andar=[&]()
            {
                const auto O=G.Avanzar(P,Dt);
                Toma+=int(O.Recoger);
                Suelta+=int(O.Soltar);
                assert(std::isfinite(O.Rumbo) && std::isfinite(O.Mirada));
                const double V=O.Intensidad*(Subida?(G.Regreso?136.:115.):165.);
                const double DX=std::cos(O.Rumbo)*V-X, DY=std::sin(O.Rumbo)*V-Y;
                const double Cambio=std::fmin(1.,Dt*520./std::fmax(.001,std::hypot(DX,DY)));
                X+=Cambio*DX;
                Y+=Cambio*DY;
                P.X+=Dt*X;
                P.Y+=Dt*Y;
                if (!Subida && !Toma)
                {
                    M.Centro=SepGeo::Siguiente(Tramo,Dt,M.Centro,Base.Cantidad,
                        [&](int I){return Base.Puntos[I];},&P,&Lado);
                }
                else if (!Subida && !Suelta)
                {
                    const double D=std::hypot(M.Centro.X-P.X,M.Centro.Y-P.Y);
                    SeparacionMin=std::fmin(SeparacionMin,D);
                    SeparacionMax=std::fmax(SeparacionMax,D);
                    if (O.Recoger && D>320.) std::cerr<<"Recogida fuera de alcance por "<<D-320.<<" cm\n";
                    assert(!O.Recoger || D<=320.);
                    M=SepGeo::SeguirRamal(M.Centro,P,M.Giro,Dt,false,[](SepGeo::Posicion){return true;});
                }
            };
            for (int I=0; I<Hz*210 && G.Resultado==R::EnCurso; ++I) Andar();
            assert(G.Resultado==R::Meta && G.Regreso==Subida);
            assert(Toma==int(!Subida) && Suelta==Toma);
            assert(G.MayorDesvio<50.);
            if (!Subida)
            {
                assert(std::abs(G.Recogida-55./60.)<Dt+.0001 && std::abs(G.Suelta-47.)<Dt+.0001);
                assert(G.Tiempo>100.);
                std::cout<<"   Ramal · separación con movimiento guiado "<<SeparacionMin<<"–"<<SeparacionMax<<" cm.\n";
                assert(SeparacionMin>84.5 && SeparacionMax<=315.);
            }
            else assert(G.Tiempo>145.);
            std::cout<<"   "<<(Subida?"Subida y regreso":"Trigo al Museo")<<" a "<<Hz<<" Hz, modelo cinemático en planta, "
                     <<G.Tiempo<<" s, desvío máximo "<<G.MayorDesvio<<" cm.\n";
            auto SinPaso=Base;
            for (int I=0; I<Hz*2; ++I) SinPaso.Avanzar(Inicio,Dt);
            assert(SinPaso.Resultado==R::Detenido);
            auto Lejos=Base;
            Lejos.Avanzar({-30000.,-30000.,0.},Dt);
            assert(Lejos.Resultado==R::Desviado);
        }
    }
    std::cout<<"20 OK  Guiado en planta, toma y suelta previstas, parada por falta de avance y desvío. Sin colisiones ni motor.\n";
}

static void Puntos()
{
    std::ifstream F("Content/Datos/Puntos.spl",std::ios::binary);
    std::vector<std::uint8_t> B(std::istreambuf_iterator<char>(F),{});
    assert(F && !B.empty());
    PuntoControl P;
    int Ordenes=0;
    for (int I=1; I<=9; ++I)
    {
        assert(LeerPunto(B.data(),B.size(),I,P));
        Invariantes(P.Caso);
        Estado E=P.Caso;
        Ordenes+=E.Revision;
        assert(P.EnCalle[0].Presente==(I==1 || I==5));
        if (I==1)
        {
            assert(SepCalle::Dist(P.EnCalle[0].Pos,P.Pie)<=265.);
            Hacer(E,S::Lope,A::Queja);
        }
        if (I==2) Hacer(E,S::Sol,A::Pacto);
        if (I==3) Hacer(E,S::Lope,A::Callar);
        if (I==4)
        {
            Rechazo(E,S::Ines,A::DescargarS1,{true,0,true});
            Hacer(E,S::Corral,A::CargarS2,{true,0,true});
            Hacer(E,S::Ines,A::DescargarS2,{true,0,true});
        }
        if (I==5 || I==6)
        {
            assert(E.Cantidad(U::Mula)==1 && E.Cantidad(U::Horno)==1);
            Hacer(E,S::Ines,A::DescargarS2,{true,0,true});
        }
        if (I==7) Hacer(E,S::Ines,A::Aceptar);
        if (I==8) Hacer(E,S::Sol,A::Aceptar);
        if (I==9) Hacer(E,S::Martin,A::Reparar);
    }
    const auto Original=Guardar(P.Caso);
    assert(!LeerPunto(B.data(),B.size(),0,P) && !LeerPunto(B.data(),B.size(),10,P));
    assert(!LeerPunto(B.data(),B.size()-1,2,P));
    const auto OriginalRonda=B.at(12+56);
    B.at(12+56)=2;
    assert(!LeerPunto(B.data(),B.size(),1,P));
    B.at(12+56)=OriginalRonda;
    B.back()^=1;
    assert(!LeerPunto(B.data(),B.size(),9,P) && Guardar(P.Caso)==Original);
    std::cout<<"21 OK  PUN2 · Lope y viandantes, "<<Ordenes<<" acciones anteriores en 9 historias. Registro de 45 campos comprobado en cada punto. Futuros pasos de prueba y rechazo de alteración.\n";
}

static void Continuidad()
{
    std::ifstream F("Content/Datos/Puntos.spl",std::ios::binary);
    std::vector<std::uint8_t> B(std::istreambuf_iterator<char>(F),{});
    Consecuencias Previa;
    for (int I=1; I<=9; ++I)
    {
        PuntoControl P;
        assert(LeerPunto(B.data(),B.size(),I,P));
        auto E=P.Caso;
        const auto RegistroAntes=Guardar(E);
        const auto Anterior=Previa;
        assert(LeerAntecedentes(RegistroAntes,Previa)==(I>=7));
        if (I<7)
        {
            assert(Anterior==Previa);
            continue;
        }
        assert(Consultar(E)==Previa && Guardar(E)==RegistroAntes);
        if (I==7)
        {
            assert(!Previa.ClienteSancha && !Previa.TrabajoMartin && Previa.Encargo==Porte::OfertaInes);
            assert(Previa.Adelanto==Anticipo::Disponible);
            Hacer(E,S::Ines,A::Aceptar);
            assert(LeerAntecedentes(Guardar(E),Previa));
            assert(Previa.Adelanto==Anticipo::Cobrado && Previa.Encargo==Porte::AceptadoInes);
            Rechazo(E,S::Ines,A::Aceptar);
        }
        if (I==8)
        {
            assert(Previa.ClienteSancha && Previa.TrabajoMartin && Previa.Encargo==Porte::PromesaSol);
            assert(Previa.DeudaElvira==1 && !Previa.DeudaMartin && Previa.Entregas==2);
            Hacer(E,S::Sol,A::Aceptar);
            assert(LeerAntecedentes(Guardar(E),Previa));
            assert(Previa.Encargo==Porte::ConfirmadoSol && Previa.DeudaElvira==1);
            Rechazo(E,S::Sol,A::Aceptar);
        }
        if (I==9)
        {
            assert(Previa.Adelanto==Anticipo::Cancelado && Previa.DeudaMartin==1 && Previa.Entregas==0);
            Hacer(E,S::Martin,A::Reparar);
            assert(!LeerAntecedentes(Guardar(E),Previa));
            Hacer(E,S::Corral,A::CargarS1,{true,0,true});
            Hacer(E,S::Corral,A::CargarS2,{true,0,true});
            Hacer(E,S::Ines,A::DescargarS2,{true,0,true});
            assert(!LeerAntecedentes(Guardar(E),Previa));
            Hacer(E,S::Ines,A::DescargarS1,{true,0,true});
            assert(LeerAntecedentes(Guardar(E),Previa));
            assert(Previa.ReparacionTardia && Previa.Entregas==2 && Previa.Resolucion==Final::Silencio);
            assert(Previa.DeudaElvira==1 && Previa.Adelanto==Anticipo::Cancelado);
        }
        Hacer(E,S::Descanso,A::Amanecer);
        Hacer(E,S::Descanso,A::Amanecer);
        Consecuencias DiasDespues;
        assert(LeerAntecedentes(Guardar(E),DiasDespues) && DiasDespues==Previa);
    }
    std::cout<<"22 OK  Consulta de los antecedentes de Elvira sin activar un segundo capítulo. Tres mañanas, cobro único, turno de Sol y reparación tardía tras dos noches.\n";
}

static void ProbarLente()
{
    assert(SepVista::OcultaMula(127.99,211.99,123.));
    assert(SepVista::OcultaMula(127.99,220.,73.99));
    assert(!SepVista::OcultaMula(127.99,212.,74.));
    assert(!SepVista::OcultaMula(128.,160.,38.));
    constexpr double Pi=3.141592653589793;
    int Casos=0;
    for (int Hz:{30,60,120})
    for (double Giro:{-Pi,-1.5,0.,1.5,Pi})
    for (bool Carga:{false,true})
    {
        const auto Libre=[](SepGeo::Posicion){return true;};
        const auto Q=SepGeo::SeguirRamal({0.,0.,0.},{0.,-210.,0.},Giro,0.,Carga,Libre);
        assert(Q.Centro.X==0. && Q.Centro.Y==0. && Q.Giro==Giro);
        const auto R=SepGeo::SeguirRamal(Q.Centro,{0.,-210.,0.},Q.Giro,1./Hz,Carga,Libre);
        assert(std::abs(R.Giro-Giro)<=2.9/Hz+1.e-6);
        ++Casos;
    }
    std::cout<<"54 OK  Protección de la lente a 128, 212 y 74 cm. "<<Casos<<" tomas de ramal sin giro inicial, después hasta 2,9 rad/s.\n";
}

static void ProbarLateral()
{
    std::ifstream R("Pruebas/UE/lateral.txt");
    std::string Cabecera;
    assert(std::getline(R,Cabecera));
    int Filas=0,Cambios=0;
    double Este,Norte,Rumbo,Objetivo,Tope;
    while (R>>Este>>Norte>>Rumbo>>Objetivo>>Tope)
    {
        const double V=SepSubida::PasoLateral(100.*Norte,100.*Este,2.*std::cos(Rumbo),2.*std::sin(Rumbo),Objetivo,165.,420.);
        assert(std::abs(V-Tope)<1.e-6);
        ++Filas;
        if (Objetivo-V>1.e-6) ++Cambios;
        assert(V>=165.-1.e-6 && V<=Objetivo);
    }
    assert(R.eof() && Filas==1120 && Cambios==160);
    for (int I=0;I<32;++I)
        assert(SepSubida::Procede(I&1,I&2,I&4,I&8,I&16)==(I==3));
    assert(SepSubida::PasoLateral(3450.,-5250.,0.,0.,420.,165.,420.)==420.);
    std::cout<<"56 OK  Subida · "<<Filas<<" orientaciones y objetivos contrastados con la función JS. "<<Cambios
             <<" límites activos. Solo carrera manual longitudinal en la franja lateral de laboratorio.\n";
}

static void ProbarPerfil()
{
    using Vector=SepGeo::Posicion;
    Vector Pie{};
    const auto Tramo=[](Vector Entrada,Vector& P){P=Entrada;P.Z=8150.;return true;};
    const auto Hueco=[](Vector Entrada,Vector& P){P=Entrada;return false;};
    assert(!SepPerfil::Apoyo(Vector{1.,2.,8150.},Pie,Hueco));
    assert(!SepPerfil::Apoyo(Vector{74450.,1.,8150.},Pie,Tramo));
    assert(!SepPerfil::Apoyo(Vector{1.,-74400.001,8150.},Pie,Tramo));
    assert(SepPerfil::Apoyo(Vector{74400.,-74400.,8150.},Pie,Tramo));
    assert(SepPerfil::Apoyo(Vector{1.,2.,8350.},Pie,Tramo));
    assert(!SepPerfil::Apoyo(Vector{1.,2.,8350.01},Pie,Tramo));
    assert(!SepPerfil::Separados(0.,84.5,false,false));
    assert(!SepPerfil::Separados(84.4,84.5,false,true));
    assert(!SepPerfil::Separados(541.,84.5,true,false));
    assert(SepPerfil::Separados(540.,84.5,true,true));
    const Vector PersonaEnPie{30.,80.,8150.},Animal{120.,80.,8150.},Remoto{571.,80.,8150.};
    assert(SepPerfil::PuedeGuardar(PersonaEnPie,Animal,84.5,true,Tramo));
    assert(!SepPerfil::PuedeGuardar(PersonaEnPie,Animal,84.5,true,Hueco));
    assert(!SepPerfil::PuedeGuardar(PersonaEnPie,PersonaEnPie,84.5,false,Tramo));
    assert(!SepPerfil::PuedeGuardar(PersonaEnPie,Remoto,84.5,true,Tramo));
    assert(SepPerfil::PuedeGuardar(PersonaEnPie,Remoto,84.5,false,Tramo));
    assert(!SepPerfil::PuedeGuardar(PersonaEnPie,Vector{74450.,1.,8150.},84.5,false,Tramo));
    for (int I=0;I<4;++I)
    {
        const bool Lab=I&1,EnRonda=I&2;
        const bool Copia=SepPerfil::GuardarRonda(Lab,EnRonda);
        assert(Copia==(I==3) && SepPerfil::RondaValida(3,Lab,Copia));
    }
    assert(!SepPerfil::RondaValida(3,false,true) && !SepPerfil::RondaValida(2,true,true));
    std::cout<<"57 OK  Guardado y carga · mismo límite del mapa en marcha y al recuperar, suelo ausente, diferencia de cota, solape, ramal y coherencia de versión y capa de Lope.\n";
}

static void ProbarFuente()
{
    Estado E;
    const auto Antes=Guardar(E);
    SepFuero::Consulta Libro;
    assert(!Libro.Visible());
    Libro.Abrir();
    assert(Libro.Visible() && Libro.Nivel()==1 && Libro.Actual().Numero==98);
    const int Articulos[]={98,49,35,99};
    const int Margen[]={97,49,35,98};
    int N=0;
    for (int I=0;I<4;++I)
    {
        const auto& F=Libro.Imagen();
        std::ifstream JPG(std::string("Content/Historia/")+F.Archivo,std::ios::binary);
        std::vector<std::uint8_t> B((std::istreambuf_iterator<char>(JPG)),{});
        assert(!B.empty() && F.Integro(B.data(),B.size()));
        assert(!F.Integro(B.data(),B.size()-1));
        B[B.size()/2]^=1;
        assert(!F.Integro(B.data(),B.size()));
        const auto& Articulo=Libro.Actual();
        assert(Libro.Pagina()==I+1 && Articulo.Numero==Articulos[I] && std::atoi(Articulo.Margen)==Margen[I]);
        Libro.Enfocar(-1);
        Libro.Enfocar(-1);
        assert(Libro.Nivel()==0);
        for (int J=0;J<3;++J)
        {
            assert(Libro.Nivel()==J);
            for (float W : {480.f,720.f,1280.f,1600.f,2560.f})
            {
                const float Alto=494.f;
                const auto M=Libro.Ajustar(W,Alto);
                assert(M.U0>=0 && M.V0>=0 && M.U0+M.DU<=1.0001f && M.V0+M.DV<=1.0001f);
                assert(M.X>-.01f && M.Y>-.01f && M.Ancho+M.X<W+.01f && M.Alto+M.Y<Alto+.01f);
                assert(std::abs(M.Ancho/M.Alto-(M.DU*F.Ancho)/(M.DV*F.Alto))<.0001f);
                assert(M.RX>=M.X && M.RY>=M.Y && M.RX+M.RW<=M.X+M.Ancho && M.RY+M.RH<=M.Y+M.Alto);
                assert(std::abs((M.U0+(M.RX-M.X)*M.DU/M.Ancho)*F.Ancho-Articulo.Renglon.X)<.001f);
                assert(std::abs((M.V0+(M.RY-M.Y)*M.DV/M.Alto)*F.Alto-Articulo.Renglon.Y)<.001f);
                ++N;
            }
            Libro.Enfocar(1);
        }
        assert(Libro.Nivel()==2 && !Libro.Referencias());
        Libro.Alternar();
        assert(Libro.Nivel()==1 && Libro.Referencias());
        Libro.Alternar();
        Libro.Mover(1);
    }
    assert(Libro.Pagina()==1);
    Libro.Mover(-1);
    assert(Libro.Pagina()==4);
    Libro.Enfocar(0);
    assert(Libro.Nivel()==2);
    Libro.Enfocar(0);
    assert(Libro.Nivel()==0);
    Libro.Cerrar();
    assert(!Libro.Visible() && Libro.Pagina()==1 && Guardar(E)==Antes);
    std::cout<<"51 OK  Fuero · "<<N<<" encuadres con proporción original. Comprobados números del margen, CRC, copias alteradas y retorno a lectura. Sin render.\n";
}

int main(int argc, char** argv)
{
    ProbarFuente();
    ProbarLateral();
    ProbarPerfil();
    ProbarLente();
    ProbarProximidad();
    assert(argc==2);
    Casos();
    Aleatorio();
    Paridad();
    Guiado();
    Puntos();
    Continuidad();
    Geometria(argv[1]);
    Ensayos();
    Animaciones();
    Relieve();
    VocesDeAnimales();
    Animal();
    Objetos();
    Llegada();
    Audio();
    for (double Aspecto : {9./16.,4./3.,16./10.,16./9.,21./9.})
    {
        const double Campo=SepVista::Horizontal(56.,Aspecto);
        const double Vertical=2.*std::atan(std::tan(Campo*.5*SepVista::Radianes)/Aspecto)/SepVista::Radianes;
        assert(std::abs(Vertical-56.)<1.e-6);
        for (double Largo:{110.,365.,467.,540.}) for (bool Caminando:{false,true})
        {
            const double M=SepVista::MargenOptico(Largo,Campo);
            auto Pared=[&](double Q,double T)
            {
                assert(std::abs(Q)<=M && T>=0. && T<=.3);
                return T>0. && Q<85.?.18:1.;
            };
            const double Q=SepVista::AnticiparHombro(0.,false,M,Caminando,Pared);
            assert(std::abs(Q)<=M);
            if (Caminando && M>=90.) assert(Q==90.);
        }
    }
    for (int Hz : {30,60,120})
    {
        double Lado=0;
        for (int I=0; I<Hz; ++I) Lado=SepVista::Amortiguar(Lado,144.,1./Hz,10.);
        assert(std::abs(Lado-144.*(1.-std::exp(-10)))<1.e-6);
    }
    {
        int Ensayos=0;
        for (int Hz:{24,30,60,90,120,144,240})
        {
            const double Dt=1./Hz;
            double MargenLateral=0.,Vel=0.;
            for(int I=0;I<2*Hz;++I)
            {
                const double Antes=Vel;
                const double L=SepVista::Retomar(MargenLateral,144.,Dt,Vel,true);
                assert(Vel<=220. && Vel-Antes<=1000.*Dt+1.e-8 && std::abs(L-MargenLateral-Vel*Dt)<1.e-8);
                assert(L>=MargenLateral && L<=144.);
                MargenLateral=L;
            }
            assert(MargenLateral>143.99);
            const double SinFreno=SepVista::Amortiguar(MargenLateral,0.,Dt,10.);
            assert(SepVista::Retomar(MargenLateral,0.,Dt,Vel,true)==SinFreno && Vel==0.);
            assert(SepVista::Retomar(0.,144.,Dt,Vel,false)==SepVista::Amortiguar(0.,144.,Dt,10.));
            assert(SepVista::Retomar(0.,144.,0.,Vel,true)==0.);
            assert(SepVista::Retomar(-50.,144.,Dt,Vel,true)==SepVista::Amortiguar(-50.,144.,Dt,10.));
            assert(SepVista::FueraDelVano({}) && !SepVista::FueraDelVano({.1,0.,0.,0}));
            for (int Q=44;Q<=143;++Q)
            {
                const auto Esquina=[&](double L){return L<=Q ? 1.:.45;};
                const double Fino=SepVista::Hombro(1.,false,Esquina,true);
                assert(Fino<=Q && Q-Fino<=1.800000001 && Fino>=SepVista::Hombro(1.,false,Esquina));
                ++Ensayos;
            }
        }
        std::cout<<"132 OK  Hombro · "<<Ensayos<<" márgenes de esquina, salida limitada a 220 cm/s y 1.000 cm/s², de 24 a 240 Hz.\n";
    }
    assert(SepVista::Oculta(false,78.) && SepVista::Oculta(true,104.) && !SepVista::Oculta(true,106.));
    for (bool Reducir:{false,true})
    {
        double Brazo=-1.;
        for (int I=0;I<300;++I)
        {
            const double T=double(I)/60.;
            auto Sonda=[&](double Futuro){return (T+Futuro>=2. && T+Futuro<3.) ? .44 : 1.;};
            Brazo=SepVista::Longitud(Brazo,365.,1./60.,Reducir,Sonda);
            assert(Brazo>=0. && Brazo<=365.*Sonda(0.)+.001);
        }
        assert(Brazo>364.);
    }
    std::cout<<"   Cámara · 56 grados de campo vertical en cinco formatos, límite horizontal, hombro previsto y suavizado a 30, 60 y 120 Hz. Sin render.\n";
    double Muestra[]={40,10,15,20,30};
    const auto R=SepMedir::Resumir(Muestra,5);
    assert(R.Mediana==20 && std::abs(R.P95-38)<1.e-6 && std::abs(R.P99-39.6)<1.e-6);
    assert(R.Exceso60==60 && R.Exceso30==20 && R.Maximo==40);
    std::cout<<"13 OK  percentiles sobre cinco intervalos sintéticos. Rendimiento real UE sin medir.\n";
}
