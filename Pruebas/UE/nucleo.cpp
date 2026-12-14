#include "Nucleo/Guardar.h"
#include "Nucleo/Claves.h"
#include "Nucleo/Malla.h"
#include "Nucleo/Ensayo.h"
#include "Nucleo/Animacion.h"
#include "Nucleo/Relieve.h"
#include "Nucleo/Audio.h"
#include "Nucleo/Medicion.h"
#include "Nucleo/Camara.h"
#include "Nucleo/Obstaculo.h"
#include "Nucleo/Llegada.h"
#include "Nucleo/Ramal.h"
#include "Nucleo/Borde.h"
#include "Nucleo/Guia.h"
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
    if (E.Resolucion==Final::Silencio) assert(E.Turno(0)==3 && E.Turno(1)==7 && !E.Pacto);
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
    std::size_t Tris=0;
    const auto Revisar=[&](const SepGeo::Bloque& M)
    {
        if (M.Id>=0) ++Partes;
        if (M.Id==-2) ++Vano;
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
    std::size_t Secciones=0,Vertices=0,Caras=0,Firmes=0,Copas=0,Coches=0,Norte=0;
    const auto Comprobar=[&](const SepGeo::Visual& M)
    {
        ++Secciones;
        if (M.Parte==2002) ++Norte;
        if (M.Parte==2003) ++Firmes;
        if (M.Parte==2004) ++Copas;
        if (M.Parte==2005) ++Coches;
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
            if (M.Parte==2008) assert(P.X>-1300 && P.X<-900 && P.Y>7100 && P.Y<7900 && P.Z>7600 && P.Z<9300);
            if (M.Parte==2007) assert(P.X>-4100 && P.X<-1900 && P.Y>1200 && P.Y<3800 && P.Z>7000 && P.Z<10100);
            if (M.Parte==540) assert(P.X>-3000 && P.X<200 && P.Y>1500 && P.Y<5500 && P.Z>7500 && P.Z<11000);
            if (M.Parte==586) assert(P.X>9900 && P.X<13000 && P.Y>-3000 && P.Y<0 && P.Z>7000 && P.Z<10300);
            if (M.Parte==591) assert(P.X>7000 && P.X<8000 && P.Y>-550 && P.Y<450 && P.Z>7500 && P.Z<9200);
        }
    };
    assert(SepGeo::LeerEnsayo(B.data(),B.size(),Comprobar));
    assert(Norte==6 && Firmes>=9 && Copas==12 && Coches==3);
    const auto Ignorar=[](const SepGeo::Visual&){};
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
    assert(SepGeo::LeerEnsayo(B.data(),B.size(),Modelo,true) && Modelos.size()==25);
    std::cout<<"10 OK  FIG1 "<<Modelos.size()<<" figuras y objetos, "<<Total<<" triángulos. Frente local +X.\n";
    const auto Ciclo=[&](const SepGeo::Ciclo& C)
    {
        const auto& M=Modelos[C.Modelo];
        assert(C.N==M.N);
        const bool Mula=C.Modelo==7;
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
             <<(Rejilla+Parche.Tri)<<" caras del ensayo con la banda de Barbacana.\n";
    // Control independiente de la altura de juntas y piezas sobre sus triángulos de suelo.
    std::ifstream G("Content/Datos/Ensayos.spl",std::ios::binary);
    std::vector<std::uint8_t> Bfirmes(std::istreambuf_iterator<char>(G),{});
    double Desajuste=0.;
    std::size_t Muestras=0;
    const auto Comprobar=[&](double X,double Y,double Z)
    {
        const double R=(15250.-X)/50., C=(15250.+Y)/50.;
        const double FraccionE=C-int(C),W=R-int(R);
        const auto I=std::size_t(int(R)*611+int(C));
        const double J=V.at(I+1).Z, K=V.at(I+611).Z;
        const double Hlocal=(FraccionE+W<=1) ? V.at(I).Z*(1.-FraccionE-W)+J*FraccionE+K*W :
                              V.at(I+612).Z*(FraccionE+W-1.)+J*(1.-W)+K*(1.-FraccionE);
        const double Offset=Z-Hlocal;
        Desajuste=std::max(Desajuste,std::min(std::abs(Offset-.4),std::abs(Offset-1.)));
        ++Muestras;
    };
    assert(SepGeo::LeerEnsayo(Bfirmes.data(),Bfirmes.size(),[&](const SepGeo::Visual& M)
    {
        if (M.Parte!=2003) return;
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
    assert(Muestras>100000 && Desajuste<.01);
    std::cout<<"   Firmes · "<<Muestras<<" vértices y centros, diferencia máxima respecto al margen gráfico de 4 o 10 mm: "
             <<Desajuste*10<<" mm. Sin alterar la colisión.\n";
    std::cout<<"11 OK  LDR1 "<<V.size()<<" vértices, "<<Caras<<" triángulos. Paso 50 cm, caras hacia arriba, parche original 62 × 62 vértices.\n";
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
static void Audio()
{
    SepAudio::Mezcla Motor;
    SepAudio::Muestras PCM;
    double Pico=0.,Estructura=0.;
    std::size_t Saturaciones=0;
    for (int I=0; I<200; ++I)
    {
        Motor.Situar(79,I<150 ? .0825 : 0.,I<150 ? .074 : 0.,2.,I>95,I>150,
                     SepAudio::Piso((I/24)%4),I>85?3.:100.);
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
        Piso.Situar(79,.68,0.,30.,I==4,false,SepAudio::Piso(I));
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
    assert(F.eof() && CasosCompletos>=7 && Filas>=100);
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
        assert(std::abs(Base.Total()-(Subida?9283.:18702.1))<1.);
        const auto Inicio=Subida ? Base.Puntos[0] : SepGeo::Unreal(19.,-43.,0.);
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
        if (I==1) Hacer(E,S::Lope,A::Queja);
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
    B.back()^=1;
    assert(!LeerPunto(B.data(),B.size(),9,P) && Guardar(P.Caso)==Original);
    std::cout<<"21 OK  PUN1 · "<<Ordenes<<" acciones anteriores en 9 historias. Registro de 43 campos comprobado en cada punto. Futuros pasos de prueba y rechazo de alteración.\n";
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

int main(int argc, char** argv)
{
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
    Animal();
    Objetos();
    Llegada();
    Audio();
    for (double Aspecto : {4./3.,16./10.,16./9.,21./9.})
    {
        const double Campo=SepVista::Horizontal(56.,Aspecto);
        const double Vertical=2.*std::atan(std::tan(Campo*.5*SepVista::Radianes)/Aspecto)/SepVista::Radianes;
        assert(std::abs(Vertical-56.)<1.e-6);
    }
    for (int Hz : {30,60,120})
    {
        double Lado=0;
        for (int I=0; I<Hz; ++I) Lado=SepVista::Amortiguar(Lado,144.,1./Hz,10.);
        assert(std::abs(Lado-144.*(1.-std::exp(-10)))<1.e-6);
    }
    assert(SepVista::Oculta(false,47.) && SepVista::Oculta(true,60.) && !SepVista::Oculta(true,65.));
    std::cout<<"   Cámara · 56 grados de campo vertical en cuatro formatos y suavizado a 30, 60 y 120 Hz. Sin render.\n";
    double Muestra[]={40,10,15,20,30};
    const auto R=SepMedir::Resumir(Muestra,5);
    assert(R.Mediana==20 && std::abs(R.P95-38)<1.e-6 && std::abs(R.P99-39.6)<1.e-6);
    assert(R.Exceso60==60 && R.Exceso30==20 && R.Maximo==40);
    std::cout<<"13 OK  percentiles sobre cinco intervalos sintéticos. Rendimiento real UE sin medir.\n";
}
