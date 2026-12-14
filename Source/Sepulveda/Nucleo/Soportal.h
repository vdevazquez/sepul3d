#pragma once
#include "Recinto.h"
#include "Testera.h"

// Carga de partidas anteriores a los diez recercados de España 19.
// Los anillos reproducen el contorno local. Los ejes son norte y este en cm.
namespace SepPortal
{
    using SepRescate::P;
    using SepRescate::Tramo;
    using SepRescate::Resultado;
    using SepRescate::Dist2;
    struct Prisma {P Anillo[4];double Desde;};
#include "Soportal.inl"

    inline bool Toca(P Q,const Prisma& Forma,double R)
    {
        return Q.Z+184.>=Forma.Desde && SepRescate::Toca(Q,Forma.Anillo,R);
    }

    inline bool Afecta(P Q,double R)
    {
        if (Q.Y<7190. || Q.Y>7990. || Q.X< -4780. || Q.X> -4240.) return false;
        for (const auto& L:Fondo) if (Toca(Q,L,R)) return true;
        return false;
    }

    inline bool Libre(P Q,double R,bool Ensayo=true)
    {
        if (Q.Y<6400. || Q.Y>8800. || Q.X< -5600. || Q.X> -3400.) return false;
        for (const auto& L:Casas) if (Dist2(Q,L)<R*R) return false;
        if (!Ensayo) return true;
        for (const auto& L:Pilares) if (Toca(Q,L,R)) return false;
        for (const auto& L:Fondo) if (Toca(Q,L,R)) return false;
        return true;
    }

    template<typename F>
    inline bool TramoLibre(P Inicio,P Fin,double R,bool Ensayo,F Altura)
    {
        const int N=int(std::ceil(std::sqrt(Dist2(Inicio,Fin))/std::fmin(18.,R)));
        for (int I=1;I<=N;++I)
        {
            const double S=double(I)/N;
            P Q{Inicio.X+(Fin.X-Inicio.X)*S,Inicio.Y+(Fin.Y-Inicio.Y)*S,Inicio.Z};
            if (Ensayo) Q.Z=Altura(Q);
            if (!Libre(Q,R,Ensayo)) return false;
        }
        return true;
    }

    template<typename F>
    inline bool Ajustar(P Antes,double Radio,F Altura,P& Salida)
    {
        if (Libre(Antes,Radio)) {Salida=Antes;return true;}
        for (int K=1;K<=30;++K) for (int I=0;I<32;++I)
        {
            const double A=I*3.141592653589793/16.;
            P Q{Antes.X+5.*K*std::sin(A),Antes.Y+5.*K*std::cos(A),Antes.Z};
            Q.Z=Altura(Q);
            if (Libre(Q,Radio) && std::abs(Q.Z-Antes.Z)<75. && TramoLibre(Antes,Q,4.5,false,Altura))
            {
                Salida=Q;
                return true;
            }
        }
        return false;
    }

    template<typename F>
    inline Resultado Recuperar(P& Pie,P& Mula,double& Giro,bool Ramal,int Plano,bool Ensayo,F Altura)
    {
        constexpr double RE=27.45,RM=56.95,RT=36.45;
        if (!Ensayo || Plano>=7 || (!Afecta(Pie,RE) && !Afecta(Mula,RM))) return Resultado::SinCambio;
        if (!Ramal && Dist2(Pie,Mula)>365.*365.) return Resultado::SinCambio;
        const double Antes=SepGeo::Testera({Mula,Giro},Altura).Hueco(Pie);
        const auto Minimo=std::clamp(Antes-1.e-7,-.05,0.);
        const auto Distancia=std::clamp(std::sqrt(Dist2(Pie,Mula))-1.e-7,84.45,84.5);
        const auto CuelloLibre=[&](P A,P B,double Angulo)
        {
            auto V=SepGeo::Testera({B,Angulo},Altura);
            if (V.Hueco(A)<Minimo) return false;
            V.Proximal.Z=Altura(V.Proximal);
            V.Distal.Z=Altura(V.Distal);
            return Libre(V.Proximal,RT) && Libre(V.Distal,RT) &&
                   TramoLibre(V.Proximal,V.Distal,RT,true,Altura);
        };
        const auto Intentar=[&](P A,P B)
        {
            const double D2=Dist2(A,B);
            if (D2<Distancia*Distancia || (Ramal && D2>315.*315.)) return false;
            A.Z=Altura(A);
            B.Z=Altura(B);
            if (!Libre(A,RE) || !Libre(B,RM) || std::abs(A.Z-Pie.Z)>=75. || std::abs(B.Z-Mula.Z)>=75.) return false;
            if (Ramal && !TramoLibre(A,B,6.,true,Altura)) return false;
            // Un solape que ya existía en la partida antigua se puede
            // resolver con el menor giro libre. Una pose válida no se gira.
            double Rumbo=Giro;
            if (!CuelloLibre(A,B,Rumbo))
            {
                if (Antes>=-.05) return false;
                bool Valido=false;
                for (int I=1;I<=64 && !Valido;++I)
                {
                    Rumbo=Giro+(I%2?1.:-1.)*((I+1)/2)*(3.141592653589793/32.);
                    Valido=CuelloLibre(A,B,Rumbo);
                }
                if (!Valido) return false;
            }
            if (!TramoLibre(Pie,A,4.5,false,Altura) || !TramoLibre(Mula,B,4.5,false,Altura)) return false;
            Pie=A;
            Mula=B;
            Giro=Rumbo;
            return true;
        };
        P A{},B{};
        if (!Ajustar(Pie,RE,Altura,A) || !Ajustar(Mula,RM,Altura,B)) return Resultado::Imposible;
        if (Intentar(A,B)) return Resultado::Reubicada;
        const auto& O=Fondo[0].Anillo[0];
        const auto& U=Fondo[0].Anillo[1];
        const double D=std::sqrt(Dist2(O,U)),N=(U.X-O.X)/D,E=(U.Y-O.Y)/D;
        const auto Mover=[&](P Q,double H,double T)
        {
            return P{Q.X-H*E+T*N,Q.Y+H*N+T*E,Q.Z};
        };
        // Si la cuerda o la cabeza quedan encajadas, buscar un punto común
        // primero sobre la normal a la pared y después a lo largo de ella.
        for (int I=1;I<=42;++I)
            if (Intentar(Mover(Pie,I,0.),Mover(Mula,I,0.))) return Resultado::Reubicada;
        for (int K=0;K<=48;++K)
        {
            const double T=2.5*((K+1)/2)*(K%2?1.:-1.);
            for (int I=0;I<=18;++I)
            {
                const P X=Mover(Pie,I*2.5,T),Y=Mover(Mula,I*2.5,T);
                if (Intentar(X,Y) || Intentar(X,B) || Intentar(A,Y)) return Resultado::Reubicada;
            }
        }
        return Resultado::Imposible;
    }
}
