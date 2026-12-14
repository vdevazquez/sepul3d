#pragma once
#include <cmath>

namespace SepGeo
{
    // Proyección horizontal en cm. X es norte, Y es este. El azimut se mide desde el norte.
    struct Obstaculo
    {
        bool Vehiculo = false;
        double X = 0, Y = 0, Azimut = 0, Largo = 0, Ancho = 0, Alto = 0;
        static constexpr double RadioTronco = 19.5;
        int Capa() const { return Vehiculo ? 2 : 1; }
        bool Valido() const { return std::abs(X)<=15250 && std::abs(Y)<=15250 && Largo>=60 && Ancho>=30
                                      && Alto>=100 && Alto<=(Vehiculo ? 300. : 3000.); }

        bool Ocupa(double Norte,double Este,double Radio) const
        {
            const double Dx=Norte-X, Dy=Este-Y;
            if (!Vehiculo) return Dx*Dx+Dy*Dy < (RadioTronco+Radio)*(RadioTronco+Radio);
            const double R=Azimut*.017453292519943295769;
            const double C=std::cos(R),S=std::sin(R);
            const double U=std::fmax(0.,std::abs(C*Dx+S*Dy)-Largo*.5);
            const double V=std::fmax(0.,std::abs(C*Dy-S*Dx)-Ancho*.5);
            return U*U+V*V<Radio*Radio;
        }
    };
}
