// Reproducción numérica de la llegada. Las trayectorias de referencia proceden
// de World.step sin controles. El C++ usa el terreno triangulado enviado a UE.
#include "rasante.h"
#include "Nucleo/Semillas.h"
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <iterator>
#include <limits>

using P=SepGeo::Posicion;
static Rasante::Datos Abrir(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Rasante::Datos(std::istreambuf_iterator<char>(F),{});
}

static void ProbarMalla(SepTrigo::Caida V)
{
    using namespace SepTrigo;
    V.Tiempo=.37*V.Duracion;
    std::array<P,VerticesSemilla*Semillas> Pos{},Norm{};
    int K=0,Caras=0;
    Dibujar(V,V.Salida,[&](int I,P Q,P N){
        assert(I==K/VerticesSemilla);
        assert(std::abs(std::hypot(N.X,N.Y,N.Z)-1.)<1.e-12);
        Pos[K]=Q;Norm[K++]=N;
    },[&](int A,int B,int C){
        assert(A>=0 && B>=0 && C>=0 && A<K && B<K && C<K);
        const auto D=[&](int I){return P{Pos[I].X-Pos[A].X,Pos[I].Y-Pos[A].Y,Pos[I].Z-Pos[A].Z};};
        const P U=D(C),W=D(B),N=Norm[A];
        assert(N.X*(U.Y*W.Z-U.Z*W.Y)+N.Y*(U.Z*W.X-U.X*W.Z)+N.Z*(U.X*W.Y-U.Y*W.X)>1.e-8);
        ++Caras;
    });
    assert(K==Semillas*VerticesSemilla && Caras==Semillas*CarasSemilla);
}

static void ProbarImpulso()
{
    using SepTrigo::Impulso;
    std::ifstream Muestras("Pruebas/UE/impulso.txt");
    assert(Muestras);
    int Hz=0,Correr=0,Casos=0;
    double Este=0.,Norte=0.,Maxima=0.;
    while (Muestras>>Hz>>Correr>>Este>>Norte)
    {
        assert((Hz==30 || Hz==60 || Hz==120) && (Correr==0 || Correr==1));
        const Impulso V{Norte*100.,Este*100.};
        assert(V.Valido(4,true,420.) && !V.Valido(4,false,420.));
        Maxima=std::max(Maxima,std::hypot(V.X,V.Y));
        if (!Correr) assert(std::hypot(V.X,V.Y)<=165.001);
        for (int K=1;K<4;++K) assert(!V.Valido(K,true,420.));
        for (bool Avanza:{true,false})
        for (bool Reubicada:{true,false})
        {
            auto W=V;
            const auto Leido=W.Tomar(Avanza,Reubicada);
            const auto Otra=W.Tomar(true);
            assert(Leido.Z==0. && Otra.X==0. && Otra.Y==0.);
            if (Avanza && !Reubicada) assert(Leido.X==V.X && Leido.Y==V.Y);
            else assert(Leido.X==0. && Leido.Y==0.);
        }
        ++Casos;
    }
    assert(Muestras.eof() && Casos>150 && Maxima>410. && Maxima<=420.001);
    const double Inf=std::numeric_limits<double>::infinity(),Nan=std::numeric_limits<double>::quiet_NaN();
    for (const auto V: {Impulso{420.01,0.},Impulso{221.,-372.},Impulso{Inf,0.},Impulso{0.,Nan},Impulso{Nan,Inf}})
        assert(!V.Valido(4,true,420.));
    for (int K=1;K<=4;++K) assert(Impulso{}.Valido(K,false,420.));
    std::cout<<"96 OK  Impulso · "<<Casos<<" velocidades de World restauradas en "<<Casos*4
             <<" combinaciones de entrada y ajuste de posición. Máximo "<<Maxima*.01<<" m/s.\n";
}

int main()
{
    using namespace SepTrigo;
    std::ifstream F("Pruebas/UE/entrada.txt");
    int N=0,Casos=0;
    double Longitud=0.;
    assert(F>>N>>Longitud);
    assert(std::abs(Longitud-SepGeo::LongitudPrevia())<1.e-9);
    std::vector<P> Puntos;
    for (int I=0;I<N;++I)
    {
        double X,Y;
        assert(F>>X>>Y);
        const P Q=SepGeo::Unreal(X,Y,0.);
        if (I<3) assert(Distancia(Q,SepGeo::Fueros[I])<1.e-9);
        if (I>=2) Puntos.push_back(Q);
    }
    SepGeo::Guia Eje;
    const auto Trigo=[&](int I){return Puntos[I];};
    assert(SepGeo::RutaLlegada(Eje,N-2,Trigo,true));
    Rasante Suelo;
    Suelo.Cargar(Abrir("Content/Datos/Suelo2025.spl"),Abrir("Content/Datos/Borde.spl"));
    const auto Altura=[&](P A){return Suelo.Leer(A).Altura;};
    const auto Libre=[](P,double){return false;};
    int Verificaciones=0,EnVuelo=0,Cuadros=0,Malas=0;
    double Error=0.,ErrorCaida=0.,DiferenciaT=0.,Minima=1.e6;
    Rastro Control,Mayor;
    assert(F>>Casos);
    for (int Caso=0;Caso<Casos;++Caso)
    {
        int Hz,Modo,L;
        assert(F>>Hz>>Modo>>L);
        const double Dt=1./Hz;
        double Paso=0.,Giro=SepGeo::DireccionMula();
        int Lado=0,Frame=0;
        Rastro S;
        S.Comenzar();
        P M=SepGeo::Fueros[0];
        for (int J=0;J<L;++J)
        {
            int Fotograma,Parar,Lateral,Total,Indice;
            double E,Y,X,Ym,A,PK,Prev,Rec,Gx,Gy,OX,OY,FX,FY,H,T,D;
            assert(F>>Fotograma>>Parar>>E>>Y>>X>>Ym>>A>>PK>>Lateral>>Prev>>Rec>>Total>>Indice>>
                   Gx>>Gy>>OX>>OY>>FX>>FY>>H>>T>>D);
            const P Pie=SepGeo::Unreal(E,Y,0.);
            if (!Modo) assert(Distancia(Pie,SepGeo::Esperando)<1.e-8);
            while (Frame<Fotograma)
            {
                ++Frame;
                if (Parar && Frame==Fotograma)
                {
                    assert(S.Vuelo.Activa());
                    Paso=-1.;
                }
                const P Antes=M;
                const bool Entrando=Paso>=0. && Paso<20.5;
                if (Paso>=0.)
                {
                    const auto Actual=SepGeo::EntradaSegura(Paso,Dt,{M,Giro},N-2,Trigo,Pie,Lado,&S.Previo,Altura);
                    Giro=Actual.Giro;
                    M=Actual.Centro;
                }
                const double Avance=Distancia(Antes,M);
                assert(Avance<=132.*Dt+.0001);
                S.Avanzar(Antes,M,Giro,Dt,Entrando,Altura,Libre);
                Minima=std::min(Minima,Distancia(Pie,M));
                ++Cuadros;
            }
            Error=std::max(Error,Distancia(M,SepGeo::Unreal(X,Ym,0.)));
            if (std::abs(Giro-A)>1.e-7 || Error>.001 || S.Cantidad!=Total || std::abs(PK-Paso)>1.e-6)
                std::cerr<<"Divergencia en caso "<<Caso<<" a "<<Fotograma<<", m "<<Error*.01
                         <<", ángulo "<<Giro-A<<", depósitos "<<S.Cantidad<<"/"<<Total<<", PK "<<Paso<<"/"<<PK<<"\n";
            assert(std::abs(Giro-A)<1.e-7 && Error<.001 && S.Cantidad==Total && std::abs(PK-Paso)<1.e-6);
            assert(std::abs(S.Previo-Prev)<1.e-7 && std::abs(S.Acumulado-100.*Rec)<1.e-5);
            assert(S.Cercano(Pie)==Indice && Lado==Lateral);
            if (Total) ErrorCaida=std::max(ErrorCaida,Distancia(S.Posiciones[Total-1],SepGeo::Unreal(Gx,Gy,0.)));
            if (S.Vuelo.Activa())
            {
                ++EnVuelo;
                Control=S;
                const auto& V=S.Vuelo;
                ErrorCaida=std::max(ErrorCaida,Distancia(V.Final,SepGeo::Unreal(FX,FY,0.)));
                assert(Distancia(V.Salida,SepGeo::Unreal(OX,OY,0.))<1.e-6);
                assert(std::abs(V.Salida.Z-100.*H)<.0005 && std::abs(V.Tiempo-T)<1.e-8);
                DiferenciaT=std::max(DiferenciaT,std::abs(V.Duracion-D));
                ProbarMalla(V);
            }
            else assert(D==0.);
            double B[Capacidad]{};
            const int Largo=S.Escribir(B,Capacidad);
            Rastro Nueva;
            assert(Largo==10+2*Total && Nueva.Leer(4,B,Largo,Eje,Altura));
            S=Nueva;
            ++Verificaciones;
        }
        if (!Modo) assert(S.Cantidad==34);
        if (Modo==1) {assert(S.Cantidad==35);Mayor=S;}
        if (Modo==2) assert(!S.Vuelo.Activa() && S.Cantidad==6);
    }
    assert(ErrorCaida<.005 && DiferenciaT<.00001 && Minima>89.);
    assert(Casos==5 && Control.Vuelo.Activa());
    double B[Capacidad]{};
    const int L=Control.Escribir(B,Capacidad);
    assert(Control.Escribir(B,L-1)==-1 && L>=12);
    Rastro V;
    for (int Version=1;Version<=4;++Version)
    {
        V.Comenzar();
        assert(V.Leer(Version,nullptr,0,Eje,Altura) && !V.Libre);
        if (Version<4) {assert(!V.Leer(Version,B,L,Eje,Altura));++Malas;}
    }
    const auto Rechazar=[&](int I,double X)
    {
        const double Anterior=B[I];
        B[I]=X;
        assert(!V.Leer(4,B,L,Eje,Altura) && !V.Libre);
        B[I]=Anterior;
        ++Malas;
    };
    for (int I=0;I<L;++I) Rechazar(I,std::numeric_limits<double>::quiet_NaN());
    Rechazar(0,37);Rechazar(0,-1);Rechazar(0,.1);Rechazar(1,7.21);Rechazar(1,-.01);Rechazar(2,84);
    Rechazar(2,-1);Rechazar(3,77777);Rechazar(4,-99999);Rechazar(5,0);Rechazar(6,B[3]+96);
    Rechazar(7,36000);Rechazar(8,-1);Rechazar(8,B[9]);Rechazar(9,.23);Rechazar(9,.75);
    Rechazar(9,0.);Rechazar(10,10000);Rechazar(11,-80000);
    assert(!V.Leer(4,B,L-1,Eje,Altura) && !V.Leer(5,B,L,Eje,Altura));
    Malas+=2;
    const P A=Mayor.Posiciones[0];
    Mayor.Avanzar(A,{A.X+100,A.Y,0.},.6,1.,true,Altura,[](P,double R){assert(R==21.);return true;});
    assert(Mayor.Vuelo.Activa());
    assert(std::abs(Distancia(Mayor.Vuelo.Salida,Mayor.Vuelo.Final)-.32*std::hypot(35.3,25.5))<1.e-8);
    Mayor.Avanzar(A,A,.6,1.,true,Altura,Libre);
    assert(Mayor.Cantidad==36 && !Mayor.Vuelo.Activa() && Mayor.Escribir(B,Capacidad)==Capacidad);
    ProbarImpulso();
    std::cout<<"89 OK  Los Fueros · "<<Cuadros<<" pasos en cinco series, 30, 60 y 120 Hz. "
             <<Verificaciones<<" estados frente a Three.js. Diferencia máxima de posición "<<Error*10.
             <<" mm y de depósito "<<ErrorCaida*10.<<" mm. Separación mínima "<<Minima*.01<<" m.\n";
    std::cout<<"90 OK  Reguero · "<<EnVuelo<<" reanudaciones con la caída en curso. 48 semillas, 1728 caras."
             <<" Desfase máximo de vuelo "<<DiferenciaT*1.e6<<" µs. "<<Malas<<" registros anómalos rechazados.\n";
}
