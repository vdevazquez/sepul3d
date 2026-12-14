#pragma once
#include "Malla.h"
#include "Camara.h"

namespace SepVista
{
    // Sensor horizontal de 36 mm. El punto de apoyo se calcula en la geometría
    // activa. El objetivo siempre conserva su XYZ local de la ficha compartida.
    struct Toma
    {
        int Numero=0;
        SepGeo::Posicion Pie{}, Objetivo{};
        double Focal=26.;
        double HorizontalGrados() const { return 2.*std::atan(18./Focal)/Radianes; }
        double VerticalGrados(double Aspecto) const { return 2.*std::atan(18./(Focal*Aspecto))/Radianes; }
        double RumboGrados() const { return std::atan2(Objetivo.Y-Pie.Y,Objetivo.X-Pie.X)/Radianes; }
        double InclinarGrados(double Z) const
        {
            return std::atan2(Objetivo.Z-Z,std::hypot(Objetivo.X-Pie.X,Objetivo.Y-Pie.Y))/Radianes;
        }
    };
    template<typename F>
    inline bool LeerTomas(const std::uint8_t* P,std::size_t Bytes,F Visitar)
    {
        if (!P || Bytes<8 || std::memcmp(P,"CAM1",4)!=0) return false;
        const int N=SepGeo::Escalar<std::int32_t>(P+4);
        if (N<16 || N>256 || Bytes!=8+std::size_t(N)*28) return false;
        int Anterior=0;
        for (int I=0;I<N;++I)
        {
            const auto* V=P+8+28*I;
            Toma T;
            T.Numero=SepGeo::Escalar<std::int32_t>(V);
            if (T.Numero<=Anterior || T.Numero==17 || T.Numero==48 || T.Numero==76 || T.Numero>999) return false;
            Anterior=T.Numero;
            if (I<16 && T.Numero!=I+1) return false;
            double Q[6]{};
            for (int J=0;J<6;++J)
            {
                Q[J]=SepGeo::Escalar<float>(V+4+4*J);
                if (!std::isfinite(Q[J]) || std::abs(Q[J])>152.5) return false;
            }
            if (Q[5]<9. || Q[5]>120. || std::hypot(Q[2]-Q[0],Q[3]-Q[1])<.25) return false;
            T.Pie=SepGeo::Unreal(Q[0],Q[1],0.);
            T.Objetivo=SepGeo::Unreal(Q[2],Q[3],Q[4]);
            T.Focal=Q[5];
            Visitar(T);
        }
        return true;
    }
}
