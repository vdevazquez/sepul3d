#pragma once
#include "Malla.h"
#include "Testera.h"
#include <algorithm>

namespace SepGeo
{
    // Coordenadas locales NEU, en centímetros. El paso manual usa las propias
    // colisiones. Este desvío solo corrige el rumbo de la ayuda de marcha.
    template<typename F>
    inline double Bordear(Posicion Pie,Posicion Animal,double Rumbo,double Separacion,int& Lado,F Libre,Cuello Testa={})
    {
        constexpr double Recto=1.5707963267948966;
        const double X=Animal.X-Pie.X,Y=Animal.Y-Pie.Y;
        const double Radio=std::hypot(X,Y), Eje=std::atan2(Y,X);
        const double Diferencia=std::atan2(std::sin(Rumbo-Eje),std::cos(Rumbo-Eje));
        if (Radio>265.) { Lado=0; return Rumbo; }
        const double Limite=std::asin(std::fmin(1.,(Separacion+6.5)/std::fmax(.01,Radio)))+.023;
        double Izquierda=-Limite,Derecha=Limite;
        if (Testa.Presente)
        {
            for (const auto Q : {Testa.Proximal,Testa.Distal,Testa.Grupa.Presente?Testa.Grupa.Distal:Testa.Proximal})
            {
                const auto A=Q.X-Pie.X,B=Q.Y-Pie.Y;
                const double G=std::remainder(std::atan2(B,A)-Eje,6.283185307179586);
                const double H=std::asin(std::fmin(1.,(RadioTestera+27.5+5.)/std::fmax(1.,std::hypot(A,B))))+.023;
                Izquierda=std::fmin(Izquierda,G-H);
                Derecha=std::fmax(Derecha,G+H);
            }
        }
        if (Diferencia<=Izquierda || Diferencia>=Derecha)
        {
            if (std::abs(Diferencia)>2.05) Lado=0;
            return Rumbo;
        }
        if (!Lado)
        {
            double Mejor=-100.;
            for (int Signo=-1;Signo<=1;Signo+=2)
            {
                double Nota=-std::abs((Signo==1?Derecha:Izquierda)-Diferencia);
                for (int I=-2;I<=2;++I)
                {
                    const double Giro=Eje+Signo*(Recto+I*.4);
                    const double D=Separacion+11.;
                    if (!Libre(Posicion{Animal.X+D*std::cos(Giro),Animal.Y+D*std::sin(Giro),Pie.Z}))
                        Nota-=2.;
                }
                if (Nota>Mejor) {Mejor=Nota;Lado=Signo;}
            }
        }
        return Eje+(Lado==1?Derecha:Izquierda);
    }

    // Al abrir un puesto, una persona puede tener ocupado su sitio. Se conserva
    // el apoyo cercano mientras el jugador lo ve y sigue libre, incluso al cargar.
    // La función del escenario rechaza muros, objetos y saltos de altura.
    inline bool OcupaCabecera(Posicion Lugar,Posicion Puesto)
    {
        // Dejar libres ambos laterales donde Elvira necesita los brazos.
        return std::abs(std::abs(Lugar.Y-Puesto.Y)-117.)<76. && std::abs(Lugar.X-Puesto.X-16.)<86.;
    }
    template<typename F>
    inline bool BuscarSitio(Posicion Nominal,Posicion Anterior,Posicion Pie,Posicion Animal,double Radio,
                            double RadioPie,double RadioMula,F Disponible,Posicion& Salida,bool VerificarSitio=false,bool Cola=false,Posicion Puesto={})
    {
        const auto Dist=[](Posicion A,Posicion B){return std::hypot(A.X-B.X,A.Y-B.Y);};
        const double RadioAnimal=Cola?std::max(98.2,Radio+RadioMula-.01):Radio+RadioMula-.01;
        const auto Libre=[&](Posicion Q)
        {
            return Dist(Q,Pie)>=Radio+RadioPie-.01 && Dist(Q,Animal)>=RadioAnimal;
        };
        const double D=Dist(Nominal,Pie), Reserva=Dist(Anterior,Nominal);
        if (D<4350. && Reserva<=181.01 && Libre(Anterior) && (!VerificarSitio || Disponible(Anterior)))
        {
            Salida=Anterior;
            return true;
        }
        if (Libre(Nominal) && ((Reserva<.01 && !VerificarSitio) || Disponible(Nominal)))
        {
            Salida=Nominal;
            return true;
        }
        const auto Cerca=D<Dist(Nominal,Animal)?Pie:Animal;
        const double Eje=std::atan2(Nominal.Y-Cerca.Y,Nominal.X-Cerca.X);
        constexpr double Pasos[]={63.,91.,122.,151.,181.};
        // Al abrir el horno dar primero espacio a Elvira entre la fila y la
        // albarda. Si la calle no lo permite se conserva el radio de paso.
        const double Espacio[]={169.,130.,Radio+RadioMula-.01};
        for (int J=Cola && Dist(Nominal,Animal)<136.?0:2;J<3;++J)
        for (const double R:Pasos)
        for (int I=0;I<20;++I)
        {
            const double Giro=Eje+((I+1)/2)*(I%2?-1:1)*.3141592653589793;
            Posicion Q{Nominal.X+R*std::cos(Giro),Nominal.Y+R*std::sin(Giro),Nominal.Z};
            if (Cola && OcupaCabecera(Q,Puesto)) continue;
            if (Dist(Q,Animal)<Espacio[J] || !Libre(Q) || !Disponible(Q) || std::abs(Q.Z-Nominal.Z)>31.) continue;
            Salida=Q;
            return true;
        }
        return false;
    }
}
