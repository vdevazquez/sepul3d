#pragma once
#include "Nucleo/Borde.h"
#include <cassert>
#include <vector>

// Altura del primer contacto de una vertical descendente contra la geometría
// de colisión, en cm. No evalúa la cápsula de Chaos ni las respuestas del motor.
struct Rasante
{
    using Pos=SepGeo::Posicion;
    using Datos=std::vector<std::uint8_t>;
    struct Medida { double Altura=0., Angulo=0.; };
    std::vector<Pos> Vertices;
    Datos Ocultas;
    struct Cara { Pos A,B,C; };
    std::vector<Cara> Parches;
    void Cargar(const Datos& Nube,const Datos& Borde)
    {
        Ocultas.resize(SepGeo::CeldasLab);
        SepGeo::Parche R;
        assert(SepGeo::LeerBorde(Borde.data(),Borde.size(),Ocultas.data(),Ocultas.size(),R));
        for (std::uint32_t I=0;I<R.Tri;++I)
            Parches.push_back({R.Vertice(R.Indice(I,0)),R.Vertice(R.Indice(I,1)),R.Vertice(R.Indice(I,2))});
        assert(SepGeo::Interpolar(Nube.data(),Nube.size(),[&](Pos V){Vertices.push_back(V);},[](int,int,int){}));
    }
    Medida Leer(Pos Q) const
    {
        const double U=(15250.-Q.X)/50.,W=(15250.+Q.Y)/50.;
        const int I=int(U),J=int(W);
        assert(I>=0 && J>=0 && I<610 && J<610);
        const auto Resultado=[](double Z,double X,double Y){return Medida{Z,std::atan(std::hypot(X,Y))*57.29577951308232};};
        if (!Ocultas[I*610+J])
        {
            const int K=611*I+J;
            const double T=U-I+W-J;
            const Pos& A=Vertices[T<1.?K:K+612];
            const Pos& B=Vertices[K+611];
            const Pos& C=Vertices[K+1];
            const double DX=(B.Z-A.Z)/50.,DY=(C.Z-A.Z)/50.;
            return Resultado(A.Z+(T<1. ? DX*(A.X-Q.X)+DY*(Q.Y-A.Y) : DX*(A.Y-Q.Y)+DY*(Q.X-A.X)),DX,DY);
        }
        Medida Alta{-1.e6,0.};
        for (const auto& H:Parches)
        {
            const Pos A=H.A,B=H.B,C=H.C;
            const double D=(B.X-A.X)*(C.Y-A.Y)-(B.Y-A.Y)*(C.X-A.X);
            if (std::abs(D)<1.e-10) continue;
            const double U1=((Q.X-A.X)*(C.Y-A.Y)-(Q.Y-A.Y)*(C.X-A.X))/D;
            const double W1=((Q.Y-A.Y)*(B.X-A.X)-(Q.X-A.X)*(B.Y-A.Y))/D;
            if (U1< -1.e-6 || W1< -1.e-6 || U1+W1>1.000001) continue;
            const double Z=A.Z+(B.Z-A.Z)*U1+(C.Z-A.Z)*W1;
            if (Z>Alta.Altura)
                Alta=Resultado(Z,((B.Z-A.Z)*(C.Y-A.Y)-(B.Y-A.Y)*(C.Z-A.Z))/D,
                                  ((B.X-A.X)*(C.Z-A.Z)-(B.Z-A.Z)*(C.X-A.X))/D);
        }
        assert(Alta.Altura>0.);
        return Alta;
    }
};
