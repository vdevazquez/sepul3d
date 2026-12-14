#pragma once
#include "Nucleo/Animacion.h"
#include "Nucleo/Oficios.h"

// Compara dos segmentos ópticos con las mallas FIG1 en movimiento. Prueba
// limitada a la silueta de la mula y la carga. No usa el búfer de imagen.
struct MulaEnVista
{
    Datos Figuras=Archivo("Content/Datos/Figuras.spl");
    Datos Movimientos=Archivo("Content/Datos/Movimientos.spl");
    std::vector<SepGeo::Visual> Modelos;
    SepGeo::Ciclo Ciclo{};
    std::array<std::vector<std::array<std::uint32_t,3>>,3> Indices;
    std::array<std::vector<P>,3> Vertices;
    float Fase=0.f,Peso=0.f;
    P Anterior{},Testera{};
    bool Iniciada=false;
    MulaEnVista()
    {
        assert(SepGeo::LeerEnsayo(Figuras.data(),Figuras.size(),[&](const auto& M){Modelos.push_back(M);},true));
        assert(SepGeo::LeerCiclos(Movimientos.data(),Movimientos.size(),[&](const auto& C){if (C.Modelo==7) Ciclo=C;}));
        assert(Ciclo.N==Modelos[7].N);
        for (int I=0;I<3;++I)
        {
            const auto& M=Modelos[I?19+I:7];
            for (std::uint32_t J=0;J<M.Tri*3;J+=3)
                Indices[I].push_back({M.Indice(J),M.Indice(J+1),M.Indice(J+2)});
            Vertices[I].resize(M.N);
        }
    }
    void Avanzar(P Animal,double Dt)
    {
        if (Iniciada)
        {
            const float Largo=float(std::hypot(Animal.X-Anterior.X,Animal.Y-Anterior.Y));
            Fase+=Largo/(Ciclo.Velocidad*Ciclo.Duracion);
            Fase-=std::floor(Fase);
            const float Objetivo=std::clamp(Largo/float(65.*Dt),0.f,1.f);
            Peso+=std::clamp(Objetivo-Peso,-6.f*float(Dt),6.f*float(Dt));
        }
        Anterior=Animal;
        Iniciada=true;
    }
    void Situar(double Rumbo,int Carga)
    {
        const double C=std::cos(Rumbo),S=std::sin(Rumbo);
        const auto Mundo=[&](P Q)
        {
            return Anterior+P{C*Q.X-S*Q.Y,S*Q.X+C*Q.Y,Q.Z};
        };
        Testera=Mundo(Ciclo.Testera(Fase,Peso));
        // El peso sigue la velocidad, incluido el arranque y la parada tras soltar el ramal.
        for (std::uint32_t T=0;T<Ciclo.Partes;++T)
        {
            const auto Delta=Ciclo.Pose(T,Fase,Peso);
            for (auto K=Ciclo.Inicio(T);K<Ciclo.Inicio(T)+Ciclo.Cantidad(T);++K)
            {
                const auto Q=Modelos[7].Vertice(K).P;
                Vertices[0][K]=Mundo(Delta.Aplicar(Q.X,Q.Y,Q.Z,true));
            }
        }
        for (int I=2-Carga;I<2;++I)
        {
            const auto A=SepOficio::EnMula(I);
            const auto T=A.Anclaje;
            const auto B=Ciclo.Pose(0,Fase,Peso).Aplicar(T.X,T.Y,T.Z,true);
            const auto& Saco=Modelos[20+I];
            const double Cos=std::cos(A.Rumbo*SepVista::Radianes),Sen=std::sin(A.Rumbo*SepVista::Radianes);
            SepOficio::Apoyo Giro;
            Giro.Cabeceo=A.Cabeceo*SepVista::Radianes;
            Giro.Balanceo=A.Balanceo*SepVista::Radianes;
            for (std::uint32_t K=0;K<Saco.N;++K)
            {
                const auto Q=Saco.Vertice(K).P;
                const auto Vector=Giro.Girar({Q.X*A.Escala.X,Q.Y*A.Escala.Y,Q.Z*A.Escala.Z});
                Vertices[I+1][K]=Mundo(B+P{Vector.X*Cos-Vector.Y*Sen,Vector.X*Sen+Vector.Y*Cos,Vector.Z});
            }
        }
    }
    bool Corta(P Origen,P Destino,int Carga) const
    {
        const P Dir=Destino-Origen;
        for (int I=0;I<3;++I)
        {
            if (I && I<3-Carga) continue;
            const auto& V=Vertices[I];
            const double MinZ=std::min(Origen.Z,Destino.Z);
            for (const auto& T:Indices[I])
            {
                const auto A=V[T[0]],B=V[T[1]],C=V[T[2]];
                if (std::max({A.Z,B.Z,C.Z})<MinZ) continue;
                const auto D=B-A,E=C-A,H=Cruz(Dir,E),Q=Origen-A;
                const double Den=Punto(D,H);
                if (std::abs(Den)<1.e-9) continue;
                const double U=Punto(Q,H)/Den;
                if (U<0. || U>1.) continue;
                const auto Vector=Cruz(Q,D);
                const double W=Punto(Dir,Vector)/Den;
                if (W<0. || W+U>1.) continue;
                const double L=Punto(E,Vector)/Den;
                if (L>0. && L<1.) return true;
            }
        }
        return false;
    }
};
