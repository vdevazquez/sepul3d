#pragma once
#include "Borde.h"
#include <algorithm>
#include <vector>

namespace SepTabicas
{
    using P=SepGeo::Posicion;

    // El índice y el número de caras se refieren al perfil continuo de BOR1,
    // que sigue gobernando la cápsula, el eje de marcha y el ojo de cámara.
    struct Presentacion
    {
        std::uint32_t Desde=0,Cantidad=0;
        SepGeo::Parche Malla{};
        bool Sustituye(std::uint32_t Cara) const
        {
            return Cara>=Desde && Cara-Desde<Cantidad;
        }
        bool Compatible(const SepGeo::Parche& Base) const
        {
            if (!Cantidad || Desde>Base.Tri || Cantidad>Base.Tri-Desde) return false;
            for (std::uint32_t I=Desde;I<Desde+Cantidad;++I)
                for (std::uint32_t J=0;J<3;++J)
                {
                    const auto Q=Base.Vertice(Base.Indice(I,J));
                    if (!Cerca(Q)) return false;
                }
            return true;
        }
        static bool Cerca(P Q)
        {
            return Q.Y>=-5700. && Q.Y<=-4500. && Q.X>=2900. && Q.X<=4000.;
        }
    };

    inline bool Leer(const std::uint8_t* Bytes,std::size_t N,Presentacion& Salida)
    {
        if (!Bytes || N<28 || std::memcmp(Bytes,"TAB1",4)!=0) return false;
        Presentacion Estudio;
        Estudio.Desde=SepGeo::Escalar<std::uint32_t>(Bytes+4);
        Estudio.Cantidad=SepGeo::Escalar<std::uint32_t>(Bytes+8);
        if (Estudio.Desde!=4464 || Estudio.Cantidad!=898) return false;
        std::vector<std::uint8_t> Celdas(SepGeo::CeldasLab);
        auto& M=Estudio.Malla;
        if (!SepGeo::LeerBorde(Bytes+12,N-12,Celdas.data(),Celdas.size(),M)) return false;
        if (M.Celdas!=121 || M.Tri!=5222 || M.N!=2647) return false;
        for (std::uint32_t I=0;I<M.N;++I) if (!Estudio.Cerca(M.Vertice(I))) return false;
        int Bordes=0;
        for (std::uint32_t I=0;I<M.Tri;++I)
        {
            const P A=M.Vertice(M.Indice(I,0)),B=M.Vertice(M.Indice(I,1)),C=M.Vertice(M.Indice(I,2));
            const double D=(B.Y-A.Y)*(C.X-A.X)-(B.X-A.X)*(C.Y-A.Y);
            if (M.Indice(I,3)==1)
            {
                if (std::abs(D)>1.e-8) return false;
                const double U=(B.Y-A.Y)*(C.Z-A.Z)-(B.Z-A.Z)*(C.Y-A.Y);
                const double V=(B.X-A.X)*(C.Z-A.Z)-(B.Z-A.Z)*(C.X-A.X);
                if (U*U+V*V<1.e-12) return false;
                ++Bordes;
            }
            else if (M.Indice(I,3)!=0 || D<=0.) return false;
        }
        if (Bordes!=220) return false;
        Salida=Estudio;
        return true;
    }

    // Índice acotado de las caras superiores. Se conservan las dos alturas de
    // un canto compartido. La cara vertical no puede ser una superficie de pie.
    class Contacto
    {
        static constexpr int Lado=26;
        struct Triangulo
        {
            P A,B,C;
            double BZ,CZ,U,V,R,S;
        };
        std::vector<Triangulo> Planos;
        std::vector<std::vector<std::uint32_t>> Celdas;
        static int Este(double X){ return std::clamp(int(std::floor((5700.+X)*.02)),0,Lado-1); }
        static int Norte(double X){ return std::clamp(int(std::floor((X-2900.)*.02)),0,Lado-1); }
    public:
        bool Preparar(const Presentacion& T)
        {
            const auto& M=T.Malla;
            Planos.clear();Celdas.clear();Celdas.resize(Lado*Lado);
            Planos.reserve(M.Tri);
            for (std::uint32_t I=0;I<M.Tri;++I)
            {
                if (M.Indice(I,3)!=0) continue;
                const auto A=M.Vertice(M.Indice(I,0)),B=M.Vertice(M.Indice(I,1)),C=M.Vertice(M.Indice(I,2));
                const double D=(B.Y-A.Y)*(C.X-A.X)-(B.X-A.X)*(C.Y-A.Y);
                if (!(D>0.)) return false;
                const int F0=Norte(std::min({A.X,B.X,C.X})-1.e-5),F1=Norte(std::max({A.X,B.X,C.X})+1.e-5);
                const int C0=Este(std::min({A.Y,B.Y,C.Y})-1.e-5),C1=Este(std::max({A.Y,B.Y,C.Y})+1.e-5);
                const auto Id=static_cast<std::uint32_t>(Planos.size());
                Planos.push_back({A,B,C,B.Z-A.Z,C.Z-A.Z,(C.X-A.X)/D,(A.Y-C.Y)/D,(A.X-B.X)/D,(B.Y-A.Y)/D});
                for (int J=F0;J<=F1;++J)
                    for (int K=C0;K<=C1;++K)
                        Celdas[J*Lado+K].push_back(Id);
            }
            return Planos.size()==5002;
        }
        template<typename F>
        bool PorPunto(P Q,double Tolerancia,F Evaluar,double MargenXY=0.) const
        {
            if (Celdas.empty() || !Presentacion::Cerca(Q)) return false;
            bool Dentro=false;
            for (auto I:Celdas[Norte(Q.X)*Lado+Este(Q.Y)])
            {
                const auto& T=Planos[I];
                const double X=Q.Y-T.A.Y,Y=Q.X-T.A.X;
                const double U=X*T.U+Y*T.V,V=X*T.R+Y*T.S;
                if (U< -Tolerancia || V< -Tolerancia || U+V>1.+Tolerancia)
                {
                    // Al recortar la capa de pavimento los vértices pasan por
                    // float32 otra vez. En el ensayo geométrico se permite una
                    // diferencia métrica en planta, independiente del espesor
                    // del triángulo. El juego siempre usa cero.
                    if (MargenXY<=0. || U< -Tolerancia-MargenXY*std::hypot(T.U,T.V) ||
                        V< -Tolerancia-MargenXY*std::hypot(T.R,T.S) ||
                        U+V>1.+Tolerancia+MargenXY*std::hypot(T.R+T.U,T.S+T.V)) continue;
                }
                Evaluar(T.A.Z+U*T.BZ+V*T.CZ);
                Dentro=true;
            }
            return Dentro;
        }
        // El aro inferior de la bota es un polígono convexo de doce puntos.
        // La distancia entre su plano y cada triángulo de suelo es afín. Por
        // tanto el máximo se alcanza en una esquina o en un cruce de aristas.
        // Se recorta cada triángulo por la suela sin alterar la posición XY.
        double Despejar(const P (&Bota)[12]) const
        {
            if (Celdas.empty()) return 0.;
            double X0=Bota[0].X,X1=X0,Y0=Bota[0].Y,Y1=Y0;
            for (const auto& Q:Bota)
            {
                X0=std::min(X0,Q.X);X1=std::max(X1,Q.X);
                Y0=std::min(Y0,Q.Y);Y1=std::max(Y1,Q.Y);
            }
            if (X1<2900. || X0>4000. || Y1< -5700. || Y0> -4500.) return 0.;
            const auto A=Bota[0],B=Bota[3],C=Bota[6];
            const double D=(B.X-A.X)*(C.Y-A.Y)-(B.Y-A.Y)*(C.X-A.X);
            if (std::abs(D)<1.e-6) return 0.;
            const double GX=((B.Z-A.Z)*(C.Y-A.Y)-(B.Y-A.Y)*(C.Z-A.Z))/D;
            const double GY=((B.X-A.X)*(C.Z-A.Z)-(B.Z-A.Z)*(C.X-A.X))/D;
            const double Orientacion=D>0.?1.:-1.;
            const auto LadoBota=[&](P Q,P Inicio,P Fin)
            {
                return Orientacion*((Fin.X-Inicio.X)*(Q.Y-Inicio.Y)-(Fin.Y-Inicio.Y)*(Q.X-Inicio.X));
            };
            double Necesario=0.;
            for (int F=Norte(X0);F<=Norte(X1);++F)
                for (int E=Este(Y0);E<=Este(Y1);++E)
                for (auto I:Celdas[F*Lado+E])
                {
                    const auto& T=Planos[I];
                    if (std::min({T.A.X,T.B.X,T.C.X})>X1 || std::max({T.A.X,T.B.X,T.C.X})<X0 ||
                        std::min({T.A.Y,T.B.Y,T.C.Y})>Y1 || std::max({T.A.Y,T.B.Y,T.C.Y})<Y0) continue;
                    P L[2][16];
                    L[0][0]=T.A;L[0][1]=T.B;L[0][2]=T.C;
                    int N=3;
                    for (int K=0;K<12 && N>0;++K)
                    {
                        const auto Inicio=Bota[K],Fin=Bota[(K+1)%12];
                        const auto* Entrada=L[K&1];
                        auto* Salida=L[(K+1)&1];
                        int M=0;
                        auto Previa=Entrada[N-1];
                        double Prev=LadoBota(Previa,Inicio,Fin);
                        for (int J=0;J<N;++J)
                        {
                            const auto Q=Entrada[J];
                            const double S=LadoBota(Q,Inicio,Fin);
                            if ((S>=0.)!=(Prev>=0.) && M<16)
                            {
                                const double V=Prev/(Prev-S);
                                Salida[M++]={Previa.X+(Q.X-Previa.X)*V,Previa.Y+(Q.Y-Previa.Y)*V,Previa.Z+(Q.Z-Previa.Z)*V};
                            }
                            if (S>=0. && M<16) Salida[M++]=Q;
                            Previa=Q;Prev=S;
                        }
                        N=M;
                    }
                    for (int K=0;K<N;++K)
                    {
                        const P Q=L[0][K];
                        const double Suela=A.Z+(Q.X-A.X)*GX+(Q.Y-A.Y)*GY;
                        Necesario=std::max(Necesario,Q.Z+.05-Suela);
                    }
                }
            return Necesario;
        }

        bool Medir(P Q,double& Z) const
        {
            double Mayor=-1.e20;
            if (!PorPunto(Q,1.e-7,[&](double H){Mayor=std::max(Mayor,H);})) return false;
            Z=Mayor;
            return true;
        }
    };
}
