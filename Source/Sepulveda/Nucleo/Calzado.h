#pragma once
#include "Traslado.h"

namespace SepPorte
{
    // La planta se calcula desde el calzado o el casco del GLB. En el suelo
    // de 50 cm se examinan también los cruces con las diagonales de los triángulos.
    template<int Contorno,int Cantidad,typename F>
    inline Marco Calzar(const P (&Muestras)[Cantidad],const Apoyo& H,double RumboBase,F Suelo)
    {
        static_assert(Contorno>=3 && Contorno<=Cantidad);
        constexpr double Divisor=Cantidad+1.;
        P Pie=H.Pie;
        Pie.Z=Suelo(Pie);
        const double Paso=8.2;
        const P Av=Frente(RumboBase),Lat=Costado(RumboBase);
        const auto Cambio=[&](P E){return E*((Suelo(Pie+E*Paso)-Suelo(Pie-E*Paso))/(2.*Paso));};
        const auto RumboPie=Q::Azimut(H.Giro)*Q::Cabeceo(-H.Fondo*.0068);
        Q Giro=Q::Llevar(Vertical,Uni(Vertical-Cambio(Av)-Cambio(Lat)))*RumboPie;
        // Ajustar el plano por mínimos cuadrados sobre la suela y su centro.
        P Suma{};
        double XX=0.,YY=0.,XY=0.,XZ=0.,YZ=0.;
        for (P V:Muestras)
        {
            P R=Giro.Rotar(V);
            R.Z=Suelo(Pie+R)-Pie.Z;
            Suma=Suma+R;
            XX+=R.X*R.X; YY+=R.Y*R.Y; XY+=R.X*R.Y; XZ+=R.X*R.Z; YZ+=R.Y*R.Z;
        }
        XX-=Suma.X*Suma.X/Divisor; YY-=Suma.Y*Suma.Y/Divisor; XY-=Suma.X*Suma.Y/Divisor;
        XZ-=Suma.X*Suma.Z/Divisor; YZ-=Suma.Y*Suma.Z/Divisor;
        const double Det=XX*YY-XY*XY;
        if (Det>1.)
        {
            const P Normal=Uni({(YZ*XY-XZ*YY)/Det,(XZ*XY-YZ*XX)/Det,1.});
            Giro=Q::Llevar(Vertical,Normal)*RumboPie;
        }
        double Calce=0.;
        const auto Medir=[&](P R){Calce=std::max(Calce,Suelo(R)-R.Z);};
        for (P V:Muestras) Medir(Pie+Giro.Rotar(V));
        if (H.Fondo<2.)
        {
            // Las tres familias de aristas del MDT son X, Y e Y-X.
            // En cada cara triangular el desnivel es una función afín.
            const auto Eje=[](P R,int K){return K==0?R.X:K==1?R.Y:R.Y-R.X;};
            P R[Contorno]{};
            P Min{1.e9,1.e9,0.};
            for (int J=0;J<Contorno;++J)
            {
                R[J]=Pie+Giro.Rotar(Muestras[J]);
                Min.X=std::min(Min.X,R[J].X); Min.Y=std::min(Min.Y,R[J].Y);
            }
            P Nodo{50.*std::ceil(Min.X/50.),50.*std::ceil(Min.Y/50.),0.};
            int Signo=0;
            bool Dentro=true;
            for (int J=0;J<Contorno;++J)
            {
                const P A=R[J],B=R[(J+1)%Contorno];
                const double Valor=Cruz(B-A,Nodo-A).Z;
                const int Lado=(Valor>0.)-(Valor<0.);
                if (Lado && Signo && Lado!=Signo) Dentro=false;
                if (Lado) Signo=Lado;
                for (int K=0;K<3;++K)
                {
                    const double U=Eje(A,K),V=Eje(B,K),Corte=50.*std::ceil(std::min(U,V)/50.);
                    if (Corte>std::min(U,V) && Corte<std::max(U,V)) Medir(Mezclar(A,B,(Corte-U)/(V-U)));
                }
            }
            if (Dentro)
            {
                const auto N=Giro.Rotar(Vertical);
                Nodo.Z=Pie.Z-(N.X*(Nodo.X-Pie.X)+N.Y*(Nodo.Y-Pie.Y))/N.Z;
                Medir(Nodo);
            }
        }
        Pie.Z+=Calce+H.Fondo;
        return {Pie,Giro};
    }
}
