#pragma once
#include "Reguero.h"

namespace SepTrigo
{
    // Granitos en vuelo entre el remiendo y la calzada. Cada instancia es una
    // elipsoide de seis meridianos, agrupadas en una sola sección sin colisión.
    inline constexpr int Semillas=48,VerticesSemilla=20,CarasSemilla=36;
    template<typename FV,typename FT>
    inline void Dibujar(const Caida& Q,P Lomo,FV Vertice,FT Triangulo)
    {
        if (!Q.Activa()) return;
        const double T=Q.Tiempo,U=Q.Proporcion(),F=std::fmax(0.,1.-T/.061);
        P O=Q.Centro();
        O.X+=F*(Lomo.X-O.X); O.Y+=F*(Lomo.Y-O.Y); O.Z+=F*(Lomo.Z-O.Z);
        for (int I=0;I<Semillas;++I)
        {
            const double A=I*2.39996323,R=std::sqrt((I+.5)/Semillas),E=.81+.18*std::cos(7.*A);
            const P C{O.X-12.4*R*std::sin(A)*U,O.Y+10.7*R*std::cos(A)*U,O.Z+6.*std::sin(19.*A)*U*(1.-U)};
            const double X=A*1.33+5.*T,Y=A*.72+17.*T,Z=A/3.-13.*T;
            const double CX=std::cos(X),SX=std::sin(X),CY=std::cos(Y),SY=std::sin(Y),CZ=std::cos(Z),SZ=std::sin(Z);
            // Euler XYZ de semillas.js, de ejes glTF en metros a NEU en cm.
            const auto Girar=[&](double H,double J,double K)
            {
                const double A1=H*CZ-J*SZ,A2=H*SZ+J*CZ;
                const double B1=A1*CY+K*SY,B3=K*CY-A1*SY;
                return P{-A2*SX-B3*CX,B1,A2*CX-B3*SX};
            };
            const auto Emitir=[&](double H,double J,double K)
            {
                const auto V=Girar(H*E*.26,J*E*.22,K*E*.47);
                const auto N=Girar(H/.26,J/.22,K/.47);
                const double D=std::hypot(N.X,N.Y,N.Z);
                Vertice(I,P{C.X+V.X,C.Y+V.Y,C.Z+V.Z},P{N.X/D,N.Y/D,N.Z/D});
            };
            const int Base=I*VerticesSemilla;
            Emitir(0.,1.,0.);
            for (int J=1;J<=3;++J)
            {
                const double B=J*.7853981633974483;
                for (int K=0;K<6;++K)
                {
                    const double L=K*1.0471975511965976;
                    Emitir(-std::cos(L)*std::sin(B),std::cos(B),std::sin(L)*std::sin(B));
                }
            }
            Emitir(0.,-1.,0.);
            for (int J=0;J<6;++J)
            {
                const int A0=Base+1+J,A1=Base+1+(J+1)%6;
                Triangulo(Base,A0,A1);
                for (int K=0;K<=6;K+=6)
                {
                    Triangulo(A0+K,A0+K+6,A1+K);
                    Triangulo(A1+K,A0+K+6,A1+K+6);
                }
                Triangulo(A0+12,Base+19,A1+12);
            }
        }
    }
}
