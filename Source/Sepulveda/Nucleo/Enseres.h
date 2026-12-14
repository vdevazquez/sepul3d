#pragma once
#include "Malla.h"
#include <array>

namespace SepGeo
{
    // Vértices 0...N-1 en la base y N...2N-1 en la tapa. Misma partición
    // del prisma en el adaptador a Chaos y en el barrido portable de cámara.
    template<typename F>
    inline bool TriangularPrisma(int N,F Emitir)
    {
        if (N<3 || N>32) return false;
        for (int J=1;J<N-1;++J)
        {
            Emitir(0,J,J+1);
            Emitir(N,J+N,J+N+1);
        }
        for (int J=0;J<N;++J)
        {
            const int K=(J+1)%N;
            Emitir(J,K,J+N);
            Emitir(K,K+N,J+N);
        }
        return true;
    }

    // Proyección exacta de cada contorno. Comprobar también el interior evita
    // perder una posición totalmente encerrada entre las caras de un prisma.
    struct HuellaMueble
    {
        std::array<Posicion,32> Vertices{};
        int Cantidad=0;
        double X0=1.e7,X1=-1.e7,Y0=1.e7,Y1=-1.e7,Z0=-1.e7,Z1=1.e7;
        bool Acotar(double Desde,double Hasta)
        {
            if (!std::isfinite(Desde) || !std::isfinite(Hasta) || Desde>=Hasta) return false;
            Z0=Desde;
            Z1=Hasta;
            return true;
        }
        bool Incluir(Posicion P)
        {
            if (Cantidad>=int(Vertices.size()) || !std::isfinite(P.X) || !std::isfinite(P.Y)) return false;
            X0=std::fmin(X0,P.X); X1=std::fmax(X1,P.X);
            Y0=std::fmin(Y0,P.Y); Y1=std::fmax(Y1,P.Y);
            Vertices[Cantidad++]=P;
            return true;
        }
        bool Invade(Posicion P,double Radio) const
        {
            // Evita reubicar una partida por una moldura enteramente
            // por encima de la cápsula de Elvira o por debajo de sus pies.
            // El control de guardados del plano 7 toma el pie sobre la
            // rasante del propio actor y un gálibo común de 1,84 m.
            if (P.Z+184.<Z0 || P.Z>Z1) return false;
            if (Cantidad<3 || P.X<X0-Radio || P.X>X1+Radio || P.Y<Y0-Radio || P.Y>Y1+Radio) return false;
            bool Interior=false;
            for (int I=0,J=Cantidad-1;I<Cantidad;J=I++)
            {
                const auto A=Vertices[J],B=Vertices[I];
                const double X=B.X-A.X,Y=B.Y-A.Y,H=P.X-A.X,V=P.Y-A.Y;
                const double T=std::fmax(0.,std::fmin(1.,(X*H+Y*V)/std::fmax(.000001,X*X+Y*Y)));
                if (std::hypot(H-X*T,V-Y*T)<Radio) return true;
                if ((A.Y>P.Y)!=(B.Y>P.Y) && H<X*V/Y) Interior=!Interior;
            }
            return Interior;
        }
    };

    template<class Lista>
    inline bool OcupaMueble(const Lista& Huellas,Posicion Q,double Radio)
    {
        for (const auto& H:Huellas) if (H.Invade(Q,Radio)) return true;
        return false;
    }

    // Solo se inicia la búsqueda al abrir una partida sobre mobiliario.
    // El adaptador comprueba el trayecto y la altura sin omitir edificios.
    template<typename Lista,typename F>
    inline bool ApartarDeMueble(const Lista& Huellas,Posicion& P,double Radio,Posicion Otro,
                                double Minimo,F Aceptar)
    {
        if (Radio<1. || Radio>100.) return false;
        const auto Ocupado=[&](Posicion Q,double R)
        {
            return OcupaMueble(Huellas,Q,R);
        };
        if (!Ocupado(P,Radio-.05)) return true;
        constexpr double Paso=6.283185307179586/48.;
        const double Eje=std::atan2(P.Y-Otro.Y,P.X-Otro.X);
        for (int R=4;R<=220;R+=4)
        for (int K=0;K<48;++K)
        {
            const double Giro=Eje+((K+1)/2)*(K%2?-1:1)*Paso;
            Posicion Q{P.X+R*std::cos(Giro),P.Y+R*std::sin(Giro),P.Z};
            if (std::hypot(Q.X-Otro.X,Q.Y-Otro.Y)<Minimo || Ocupado(Q,Radio+1.5)) continue;
            if (!Aceptar(Q) || std::abs(Q.Z-P.Z)>35.) continue;
            P=Q;
            return true;
        }
        return false;
    }
}
