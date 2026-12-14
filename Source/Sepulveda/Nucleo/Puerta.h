#pragma once
#include "Guia.h"

namespace SepGeo
{
    // Proyección de los dos pies de la puerta, obtenida de SPL1. Comprueba también
    // el interior de cada triángulo. Un barrido de superficie puede omitir un punto
    // guardado que quede por completo en el interior de un pie tras revisar la malla.
    struct Puerta
    {
        struct Cara { Posicion A,B,C; };
        std::array<Cara,32> Base{};
        int Cantidad=0;

        static double Producto(Posicion A,Posicion B,Posicion P)
        {
            return (B.X-A.X)*(P.Y-A.Y)-(B.Y-A.Y)*(P.X-A.X);
        }
        bool LeerBase(const Bloque& B)
        {
            if (B.Id!=-2 || !B.N || !B.Tri) return false;
            double Fondo=B.Vertice(0).Z;
            for (std::uint32_t I=1;I<B.N;++I) Fondo=std::fmin(Fondo,B.Vertice(I).Z);
            Cantidad=0;
            for (std::uint32_t I=0;I<B.Tri*3;I+=3)
            {
                const auto P=B.Vertice(B.Indice(I)), Q=B.Vertice(B.Indice(I+1)), R=B.Vertice(B.Indice(I+2));
                if (P.Z!=Fondo || Q.Z!=Fondo || R.Z!=Fondo) continue;
                // La base tiene normal hacia abajo en ENU. El cambio a NEU invierte su signo.
                if (Cantidad>=int(Base.size()) || Producto(P,Q,R)<=0.) return false;
                Base[Cantidad++]={P,Q,R};
            }
            return Cantidad>=2;
        }
        bool Invade(Posicion P,double Radio) const
        {
            const auto Dentro=[&](Posicion A,Posicion B)
            {
                const double X=B.X-A.X,Y=B.Y-A.Y;
                const double T=std::fmax(0.,std::fmin(1.,((P.X-A.X)*X+(P.Y-A.Y)*Y)/(X*X+Y*Y)));
                return std::hypot(P.X-A.X-T*X,P.Y-A.Y-T*Y)<Radio;
            };
            for (int I=0;I<Cantidad;++I)
            {
                const auto& T=Base[I];
                if (Producto(T.A,T.B,P)>=0. && Producto(T.B,T.C,P)>=0. && Producto(T.C,T.A,P)>=0.) return true;
                if (Dentro(T.A,T.B) || Dentro(T.B,T.C) || Dentro(T.C,T.A)) return true;
            }
            return false;
        }
        // Solo migra una partida anterior al desplazamiento de las bocas si el pie
        // queda dentro de la colisión. No se toca la posición de las demás partidas.
        bool Recuperar(Posicion& P,double Radio,const Guia& Cruce) const
        {
            if (!Cantidad || Cruce.Cantidad!=4 || !(Radio>0. && Radio<80.)) return false;
            if (!Invade(P,Radio)) return true;
            auto Eje=Cruce;
            Eje.Situar(P);
            if (Eje.Desvio>205.) return false;
            const auto Nuevo=Eje.Punto(Eje.Estacion);
            if (Invade(Nuevo,Radio)) return false;
            P.X=Nuevo.X;
            P.Y=Nuevo.Y;
            return true;
        }
    };
}
