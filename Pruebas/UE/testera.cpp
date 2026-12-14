// Contraste de la pose de la mula y el espacio de contacto con Three.js.
// Se mide el pie contra BOR1 y el disco de la cabeza contra la cápsula en planta.
#include "rasante.h"
#include "Nucleo/Testera.h"
#include "Nucleo/Auxilio.h"
#include <string>
#include <array>
#include <fstream>
#include <iterator>
#include <iostream>
#include <limits>

using P=SepGeo::Posicion;
static Rasante::Datos Leer(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Rasante::Datos(std::istreambuf_iterator<char>(F),{});
}

static int Barrido()
{
    int Casos=0;
    const SepGeo::Cuello Eje{{45.,0.,0.},{111.,0.,0.},true};
    for (int I=0;I<256;++I)
    {
        const double Angulo=I*.0108-1.38;
        const P N{std::cos(Angulo),std::sin(Angulo),0.};
        const double T=2.9+.25*std::sin(I);
        for (const double Fondo:{63.99999,63.997,63.95,63.98,64.001})
        {
            const auto Punto=[&](double K){return P{111.+N.X*Fondo-N.Y*K,N.Y*Fondo+N.X*K,0.};};
            const P Inicio=Punto(-T),Fin=Punto(5.8-T);
            const auto U=SepGeo::FraccionPaso(Eje,Inicio,Fin);
            if (Fondo>=64.) assert(U==1.);
            else
            {
                const auto Exacta=(T-std::sqrt(64.*64.-Fondo*Fondo))/5.8;
                assert(U>=0. && U<1. && std::abs(U-Exacta)<.00004);
            }
            ++Casos;
        }
    }
    assert(!SepGeo::FraccionPaso(Eje,{70.,-64.,0.},{70.,72.,0.}));
    const auto U=SepGeo::FraccionPaso(Eje,{70.,-110.,0.},{70.,110.,0.});
    assert(std::abs(U-46./220.)<1.e-6);
    assert(SepGeo::FraccionPaso(Eje,{100.,54.,0.},{100.,140.,0.})==1.);
    assert(SepGeo::FraccionPaso({}, {100.,100.,0.},{100.,-100.,0.})==1.);
    return Casos+4;
}

static void Auxilio(const Rasante& Suelo)
{
    using namespace SepGeo;
    const auto Cota=[&](P Q){return Suelo.Leer(Q).Altura;};
    std::ifstream F("Pruebas/UE/auxilio.txt");
    int N=0,Sin=0,Traslados=0,Cancelados=0;
    F>>N;
    double Maximo=0.,Holgura=1.e9;
    for(int I=0;I<N;++I)
    {
        bool Cargada=false,EnMano=false,Ayuda=false,Visible=false,SinTraslado=false,Posible=false,Escalera=false;
        P Pie{},Animal{},Previsto{},Mula{};
        double Giro=0.,Mirada=0.,Rumbo=0.,Camara=0.;
        std::string Mascara;
        F>>Cargada>>EnMano>>Ayuda>>Visible>>SinTraslado>>Posible>>Escalera
         >>Pie.X>>Pie.Y>>Animal.X>>Animal.Y>>Giro>>Mirada>>Previsto.X>>Previsto.Y>>Mula.X>>Mula.Y
         >>Rumbo>>Camara>>Mascara;
        assert(F && Mascara.size()==64);
        const bool SinCambio=Ayuda && Reunida(EnMano,Pie,Animal,Visible);
        assert(SinCambio==SinTraslado);
        if (SinCambio)
        {
            ++Sin;
            assert(Posible && Pie.X==Previsto.X && Pie.Y==Previsto.Y && Animal.X==Mula.X && Animal.Y==Mula.Y);
            continue;
        }
        const auto Libre=[&](P A,P B,double Radio)
        {
            assert(Radio==(Cargada?30.:65.));
            for (int K=0;K<64;++K)
            {
                const double R=Mirada+3.141592653589793+K*2.4;
                const double D=std::array<double,4>{205.,154.,222.,188.}[K/16];
                if (std::hypot(A.X+D*std::cos(R)-B.X,A.Y+D*std::sin(R)-B.Y)<.0001) return Mascara[K]=='1';
            }
            assert(false);
            return false;
        };
        MarchaAnimal Salida{};
        const bool Valido=(Cargada||!Escalera) && BuscarAuxilio({Animal,Giro},Pie,Mirada,Cargada,Cota,Libre,Salida);
        assert(Valido==Posible);
        if (!Valido) {++Cancelados;continue;}
        ++Traslados;
        const P Meta=Cargada?Previsto:Mula;
        Maximo=std::max(Maximo,std::hypot(Salida.Centro.X-Meta.X,Salida.Centro.Y-Meta.Y));
        const double R=Salida.Giro-(Cargada?Camara:Rumbo);
        assert(std::abs(std::remainder(R,6.283185307179586))<.00001);
        Holgura=std::min(Holgura,Testera({Mula,Rumbo},Cota).Despeje(Previsto));
    }
    assert(N==168 && Sin>=24 && Traslados>=136 && Cancelados>0 && Maximo<.0001 && Holgura>=.49);
    std::cout<<"112 OK  Auxilio · "<<N<<" casos sobre máscaras de paso de Three. "
             <<Sin<<" sin traslado, "<<Traslados<<" reuniones y "<<Cancelados<<" denegaciones. "
             <<"Margen mínimo "<<Holgura<<" cm, desvío XY máximo "<<Maximo*10<<" mm.\n";
}

int main()
{
    using namespace SepGeo;
    Rasante Suelo;
    Suelo.Cargar(Leer("Content/Datos/Suelo2025.spl"),Leer("Content/Datos/Borde.spl"));
    Auxilio(Suelo);
    const auto Altura=[&](P A){return Suelo.Leer(A).Altura;};
    const auto Distancia=[](P A,P B){return std::hypot(A.X-B.X,A.Y-B.Y);};
    std::ifstream F("Pruebas/UE/testera.txt");
    const auto Punto=[&]()
    {
        double Este=0.,Norte=0.;
        F>>Este>>Norte;
        return P{100.*Norte,100.*Este,0.};
    };
    int Total=0,Giros=0,Herencias=0;
    double EjeMax=0.,Error=0.,Rumbo=0.,Dist=0.;
    F>>Total;
    assert(Total==1024);
    for (int I=0;I<Total;++I)
    {
        MarchaAnimal M{},Propuesta{},Resultado{};
        M.Centro=Punto();F>>M.Giro;
        const P Pie=Punto();
        Propuesta.Centro=Punto();F>>Propuesta.Giro;
        const P A=Punto(),B=Punto();
        double Antes=0.,Despues=0.;
        F>>Antes;
        Resultado.Centro=Punto();F>>Resultado.Giro>>Despues;
        assert(F);
        const auto Perfil=Testera(M,Altura);
        EjeMax=std::max({EjeMax,Distancia(A,Perfil.Proximal),Distancia(B,Perfil.Distal)});
        const auto Q=Admitir(M,Propuesta,Pie,Altura);
        const auto Final=Testera(Q,Altura);
        if (Q.Giro!=Propuesta.Giro)++Giros;
        if (Perfil.Despeje(Pie)<0.)++Herencias;
        assert(Final.Despeje(Pie)>=std::min(.01,Perfil.Despeje(Pie))-1.e-8);
        Error=std::max(Error,Distancia(Q.Centro,Resultado.Centro));
        Rumbo=std::max(Rumbo,std::abs(Q.Giro-Resultado.Giro));
        Dist=std::max({Dist,std::abs(Perfil.Despeje(Pie)-100.*Antes),std::abs(Final.Despeje(Pie)-100.*Despues)});
    }
    F>>std::ws;
    assert(F.eof());
    std::cout<<"107 OK  Contacto sobre rasante · "<<Total<<" propuestas, "<<Giros<<" giros limitados y "
             <<Herencias<<" solapes de partida. Errores máximos de eje "<<EjeMax*10<<" mm, posición "
             <<Error*10<<" mm, rumbo "<<Rumbo<<" rad y distancia "<<Dist*10<<" mm."<<std::endl;
    assert(Giros>200 && Herencias>80);
    assert(EjeMax<.025 && Error<.002 && Rumbo<.00015 && Dist<.025);
    std::cout<<"108 OK  Testera · "<<Barrido()<<" barridos, con cruces rasantes, movimientos paralelos y salida de un solape.\n";
}
