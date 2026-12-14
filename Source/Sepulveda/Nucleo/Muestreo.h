#pragma once
#include "Borde.h"
#include <algorithm>
#include <unordered_map>
#include <vector>

namespace SepGeo
{
    // La capa de referencia usa el MDT05 original de la maqueta. Su malla
    // tiene otra diagonal y otro paso. Se conserva con independencia del
    // parche de estudio para consultar la cámara sin miles de trazas físicas.
    class MuestreoReferencia
    {
        std::vector<double> Cotas;
    public:
        bool Preparar(const Bloque& B)
        {
            Cotas.clear();
            if (B.Id!=-1 || B.N!=90000 || B.Tri!=178802) return false;
            Cotas.reserve(LadoRef*LadoRef);
            for (int I=0;I<LadoRef;++I) for (int J=0;J<LadoRef;++J)
            {
                const int Ind=(I+Borde)*300+J+Borde;
                const auto Q=B.Vertice(Ind);
                if (std::abs(Q.X-(Semilado-500.*I))>.001 || std::abs(Q.Y-(500.*J-Semilado))>.001) return false;
                if (I+1<LadoRef && J+1<LadoRef)
                {
                    const auto K=6*((I+Borde)*299+J+Borde);
                    int N=K;
                    for (int D:{0,300,301,0,301,1}) if (B.Indice(N++)!=std::uint32_t(Ind+D)) return false;
                }
                Cotas.push_back(Q.Z);
            }
            return true;
        }
        bool Medir(Posicion Q,double& Z) const
        {
            if (Cotas.size()!=LadoRef*LadoRef || !(std::abs(Q.X)<=Semilado && std::abs(Q.Y)<=Semilado)) return false;
            const double U=(Semilado-Q.X)/500.,V=(Semilado+Q.Y)/500.;
            const int I=std::min(LadoRef-2,int(U)),J=std::min(LadoRef-2,int(V));
            const int K=I*LadoRef+J;
            const double A=U-I,B=V-J;
            Z=(1.-std::max(A,B))*Cotas[K]+std::min(A,B)*Cotas[K+LadoRef+1]+
                std::abs(A-B)*Cotas[K+(A>B?LadoRef:1)];
            return true;
        }
    };

    // Consulta de suelo al anticipar un cambio a laboratorio. Los cuerpos de
    // Chaos de la capa oculta pueden carecer de un estado físico consultable.
    // Se copia la malla de colisión, conservando la diagonal SO-NE y los
    // remiendos topográficos, incluidos los triángulos ocultos por edificios.
    class Muestreo
    {
        struct Cara {Posicion A,B,C;};
        std::vector<float> Cotas;
        std::vector<Cara> Caras;
        std::unordered_map<int,std::vector<std::uint32_t>> Celdas;
        static int Indice(double T)
        {
            return std::clamp(int(T),0,LadoCelda-1);
        }
    public:
        bool Preparar(const Parche& R)
        {
            Cotas.clear();Caras.clear();Celdas.clear();
            Cotas.reserve(LadoLab*LadoLab);Caras.reserve(R.Tri);Celdas.reserve(R.Celdas);
            for (std::uint32_t I=0;I<R.Celdas;++I)
                Celdas.try_emplace(int(R.Fila(I)*LadoCelda+R.Columna(I)));
            std::size_t Asociaciones=0;
            for (std::uint32_t I=0;I<R.Tri;++I)
            {
                const auto A=R.Vertice(R.Indice(I,0)),B=R.Vertice(R.Indice(I,1)),C=R.Vertice(R.Indice(I,2));
                Caras.push_back({A,B,C});
                const int X0=Indice((Semilado-std::max({A.X,B.X,C.X}))*.02-.00001);
                const int X1=Indice((Semilado-std::min({A.X,B.X,C.X}))*.02+.00001);
                const int Y0=Indice((Semilado+std::min({A.Y,B.Y,C.Y}))*.02-.00001);
                const int Y1=Indice((Semilado+std::max({A.Y,B.Y,C.Y}))*.02+.00001);
                Asociaciones+=std::size_t(X1-X0+1)*std::size_t(Y1-Y0+1);
                if (Asociaciones>8000000) return false;
                for (int X=X0;X<=X1;++X)
                    for (int Y=Y0;Y<=Y1;++Y)
                    {
                        auto It=Celdas.find(X*LadoCelda+Y);
                        if (It!=Celdas.end()) It->second.push_back(I);
                    }
            }
            for (const auto& Grupo:Celdas) if (Grupo.second.empty()) return false;
            return true;
        }

        void Anotar(Posicion Q)
        {
            // El SPL original codifica metros en float32.
            Cotas.push_back(float(Q.Z*.01));
        }

        bool Medir(Posicion Q,double& Z) const
        {
            if (Cotas.size()!=LadoLab*LadoLab || !(std::abs(Q.X)<=Semilado && std::abs(Q.Y)<=Semilado)) return false;
            const double U=(Semilado-Q.X)/50.,V=(Semilado+Q.Y)/50.;
            const int I=Indice(U),J=Indice(V);
            const auto Grupo=Celdas.find(I*LadoCelda+J);
            if (Grupo==Celdas.end())
            {
                const int K=I*LadoLab+J;
                const double A=U-I,B=V-J;
                if (A+B<=1.) Z=100.*((1.-A-B)*Cotas[K]+A*Cotas[K+LadoLab]+B*Cotas[K+1]);
                else Z=100.*((A+B-1.)*Cotas[K+LadoLab+1]+(1.-B)*Cotas[K+LadoLab]+(1.-A)*Cotas[K+1]);
                return true;
            }
            bool Hallado=false;
            for (auto Id:Grupo->second)
            {
                const auto& T=Caras[Id];
                const auto A=T.A,B=T.B,C=T.C;
                const double D=(B.X-A.X)*(C.Y-A.Y)-(B.Y-A.Y)*(C.X-A.X);
                if (std::abs(D)<1.e-10) continue;
                const double S=((Q.X-A.X)*(C.Y-A.Y)-(Q.Y-A.Y)*(C.X-A.X))/D;
                const double W=((Q.Y-A.Y)*(B.X-A.X)-(Q.X-A.X)*(B.Y-A.Y))/D;
                if (S< -1.e-6 || W< -1.e-6 || S+W>1.000001) continue;
                const double Altura=A.Z+(B.Z-A.Z)*S+(C.Z-A.Z)*W;
                if (!Hallado || Altura>Z) Z=Altura;
                Hallado=true;
            }
            return Hallado;
        }
    };
}
