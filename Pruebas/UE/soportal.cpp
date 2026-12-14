#include "Nucleo/Soportal.h"
#include "rasante.h"
#include <fstream>
#include <iostream>
#include <iterator>

using P=SepGeo::Posicion;
static Rasante::Datos Abrir(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Rasante::Datos(std::istreambuf_iterator<char>(F),{});
}

int main()
{
    using namespace SepPortal;
    Rasante Suelo;
    Suelo.Cargar(Abrir("Content/Datos/Suelo2025.spl"),Abrir("Content/Datos/Borde.spl"));
    const auto Cota=[&](P Q){return Suelo.Leer(Q).Altura;};
    std::ifstream F("Pruebas/UE/soportal.txt");
    int Total=0,Tangentes=0,Heredadas=0,Alternas=0,Fallos=0,Giradas=0;
    double Maxima=0.,Error=0.,Centro=1.e9,Hocico=1.e9;
    F>>Total;
    for(int I=0;I<Total;++I)
    {
        int Ramal=0,Modo=0;
        double Giro=0.,Objetivo=0.;
        P A{},B{},X{},Y{};
        F>>Ramal>>Modo>>Giro>>Objetivo>>A.X>>A.Y>>B.X>>B.Y>>X.X>>X.Y>>Y.X>>Y.Y;
        assert(F);
        A.Z=Cota(A);
        B.Z=Cota(B);
        const P Inicio=A,Animal=B;
        const double Original=Giro;
        Tangentes+=(Modo==1);
        Heredadas+=(Modo==2);
        assert(Recuperar(A,B,Giro,Ramal,6,false,Cota)==Resultado::SinCambio);
        assert(Recuperar(A,B,Giro,Ramal,6,true,Cota)==Resultado::Reubicada);
        const double Dist=std::max(std::sqrt(Dist2(Inicio,A)),std::sqrt(Dist2(Animal,B)));
        const double Dif=std::max(std::sqrt(Dist2(A,X)),std::sqrt(Dist2(B,Y)));
        Maxima=std::max(Maxima,Dist);
        Error=std::max(Error,Dif);
        if (Giro!=Original)++Giradas;
        if (Dif>.001 || std::abs(Objetivo-Giro)>1.e-8)
        {
            if(++Alternas<6)std::cout<<"   Variante "<<I<<" grupo "<<Modo<<" desplazamiento "<<Dif
                          <<" cm, giro "<<Objetivo-Giro<<" rad.\n";
        }
        const auto V=SepGeo::Testera({B,Giro},Cota);
        Centro=std::min(Centro,std::sqrt(Dist2(A,B)));
        Hocico=std::min(Hocico,V.Hueco(A));
        if (Modo<2 && Giro!=Original)++Fallos;
        if (Ramal && (Dist2(A,B)>315.*315. || !TramoLibre(A,B,6.,true,Cota)))++Fallos;
        if (V.Hueco(A)<-.050001 || !TramoLibre(V.Proximal,V.Distal,36.45,true,Cota))++Fallos;
        if (!Libre(A,27.45) || !Libre(B,56.95))++Fallos;
        if (Recuperar(A,B,Giro,Ramal,7,true,Cota)!=Resultado::SinCambio)++Fallos;
        if (Recuperar(A,B,Giro,Ramal,6,true,Cota)!=Resultado::SinCambio)++Fallos;
    }
    F>>std::ws;
    assert(F.eof() && Total>=9000 && Tangentes>=3500 && Heredadas>400);
    std::cout<<"   Portal · distancia mínima "<<Centro<<" cm, holgura de testera "<<Hocico
             <<" cm, desplazamiento máximo "<<Maxima<<" cm. Variantes "<<Alternas<<", diferencia máxima "
             <<Error<<" cm. Problemas "<<Fallos<<'.'<<std::endl;
    assert(Centro>84.49 && Maxima<=150.1 && Giradas>0 && !Fallos);
    assert(!Alternas && Error<.001);
    std::cout<<"110 OK  España 19 · "<<Total<<" parejas, "<<Tangentes<<" tangencias y "<<Heredadas
             <<" solapes heredados, "<<Giradas<<" giros necesarios. Segunda apertura estable.\n";
}
