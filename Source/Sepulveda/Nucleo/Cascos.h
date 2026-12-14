#pragma once
#include "Animacion.h"
#include "Calzado.h"
#include "Retirada.h"

namespace SepPorte
{
    #include "Bestia.inl"

    struct Cascos
    {
        P Huella[4][10]{};
        bool Preparar(const SepGeo::Ciclo& Ciclo,const SepGeo::Visual& Modelo)
        {
            if (Modelo.Parte!=7 || Ciclo.Modelo!=7 || Ciclo.N!=Modelo.N || Ciclo.Partes!=18) return false;
            for (unsigned I=0;I<18;++I) if (Ciclo.Cantidad(I)!=CantidadesMula[I]) return false;
            for (unsigned I=0;I<4;++I)
            {
                const unsigned K=I*3+7;
                for (unsigned J=0;J<10;++J)
                {
                    Huella[I][J]=ReposoMula[K].Local(Modelo.Vertice(Ciclo.Inicio(K)+J).P);
                    if (std::abs(Huella[I][J].Z)>.01) return false;
                }
            }
            return true;
        }
    };

    // Las 18 piezas del animal y los sacos se evalúan respecto al mismo
    // reloj. En el paso lateral las huellas son función de la distancia
    // recorrida. Adelantar o rebobinar el reloj produce la misma postura.
    struct GestoMula
    {
        Marco Raiz{},Grupo[18]{},Transformar[18]{};
        double Vuelo[4]{};
        Bulto EnSilla(int Numero) const
        {
            const double S=Numero?1.:-1.;
            const auto Asiento=SepOficio::EnMula(Numero);
            return {Raiz.Componer(Grupo[0]).Componer({Asiento.Anclaje,
                Q::Cabeceo(.041)*Q::Azimut(S*Pi*.5)*Q::Inclinar(-.13*S)}),Asiento.Escala};
        }
        template<typename AlturaSuelo>
        void Muestra(const Cascos& H,const Retirada& R,const Disposicion& D,const Camino& M,double T,bool Ramal,AlturaSuelo Suelo)
        {
            const bool Paso=R.Activa() && T<0.;
            const double Avanzado=R.Duracion()+T;
            const double Giro=D.Mula.Angulo;
            P Pie=Paso?R.Centro(Avanzado):D.Mula.Centro;
            Pie.Z=Suelo(Pie);
            Raiz={Pie,Q::Azimut(Giro)};
            Lomo Base=D.Apoyo;
            if (Paso) Base.Preparar(Pie,Giro,D.Saco,D.Apoyo.CargaOtra,D.Apoyo.Reloj,Suelo);
            const double Tiempo=Base.Reloj+(Paso?T:D.Respira(M,T));
            const double Cantidad=D.Peso(M,T),Otra=Base.CargaOtra?1.:0.,Peso=(Cantidad+Otra)*.5;
            // Un residuo de redondeo de un paso puramente axial no debe
            // cambiar la mano que se adelanta. El límite se expresa en cm.
            const double Lado=R.Local.Y< -1.e-6?-1.:1.,Empuje=R.Local.X< -1.e-6?-1.:1.;
            const double Progreso=Paso?R.Trancos*R.Progreso(Avanzado):0.;
            const double F=Progreso-std::floor(Progreso);
            const double Amplitud=Paso?Sat(Norma(R.Local)/(29.*R.Trancos)):0.;
            const double Onda=std::sin(2.*Pi*F),Balance=Onda*Amplitud;
            const double Flexion=Amplitud*Curva(2.*std::min(Progreso,R.Trancos-Progreso));
            const double Inclinacion=Base.Pendiente+.012*Empuje*Balance;
            const double Torsion=.0255*(D.Saco?Otra-Cantidad:Cantidad-Otra)+.018*Lado*Balance;
            const double Subir=(Base.Base.Pos.Z-Pie.Z)+.6*std::sin(2.7*Tiempo)-3.6*Peso-1.2*Balance*Onda;
            Grupo[0]={{0.,0.,Subir},Q::Cabeceo(Inclinacion)*Q::Inclinar(Torsion)};
            const double CabezaX=-.032*std::cos(Tiempo*1.85)+.025*Balance*Onda;
            const double CabezaY=(Ramal?.091:.145*std::sin(Tiempo*.872))-.035*Lado*Balance;
            Grupo[1]=Grupo[0].Componer({{83.,0.,148.1+1.2*std::sin(Tiempo*1.43)-1.6*Peso},
                Q::Cabeceo(CabezaX)*Q::Azimut(-CabezaY)});
            for (int I=0;I<2;++I)
            {
                const double S=I?1.:-1.;
                const double Z=-S*(.29+.32*Sat(std::sin(Tiempo*2.11+S*3.72)*4.-3.1));
                const double X=-.13+.084*std::cos(Tiempo*2.02+S);
                Grupo[2+I]=Grupo[1].Componer({{4.7,S*7.6,14.1},Q::Cabeceo(X)*Q::Inclinar(Z)});
            }
            const double ColaZ=.05+.17*std::sin(Tiempo*3.4)*.57+.35*Sat(std::sin(Tiempo*1.02)*3.-2.1);
            const double ColaX=-.118+.07*std::cos(Tiempo*3.2);
            Grupo[4]=Grupo[0].Componer({{-71.,0.,127.6},Q::Cabeceo(ColaX)*Q::Inclinar(ColaZ)});
            Grupo[17]=Grupo[0];
            constexpr double Largo=43.4;
            for (int I=0;I<4;++I)
            {
                const double S=I<2?-1.:1.;
                const bool Delante=I%2==0;
                const int K=5+I*3;
                P Inicio{Delante?42.8:-42.8,S*14.9,0.};
                P Punto=Inicio;
                Vuelo[I]=0.;
                if (Paso)
                {
                    const bool Primera=Delante==(Empuje>0.);
                    const double Desde=S==Lado?(Primera?0.:.33):(Primera?.34:.67);
                    double U=Sat((F-Desde)/.33);
                    const double Seno=std::sin(Pi*U);
                    Vuelo[I]=6.*Amplitud*Seno*Seno;
                    if (Vuelo[I]<.0001) U=U<.5?0.:1.;
                    const double V=Curva(U);
                    Punto=Punto+R.Local*((V+.35*V*(1.-V)*(1.-2.*V)-F)/R.Trancos);
                }
                const Apoyo Huella{Raiz.Mundo(Punto),Giro,Vuelo[I]};
                Grupo[K+2]=Raiz.Inverso().Componer(Calzar<10>(H.Huella[I],Huella,Giro,Suelo));
                const P Casco=Grupo[K+2].Pos;
                const double U=Delante?Sat(Vuelo[I]/11.9):0.;
                const double Altura=(Delante?96.8+3.3*Peso-3.8*U:89.1)+Subir+Inicio.X*std::sin(Inclinacion);
                const double DX=Inicio.X-Casco.X,DY=Inicio.Y-Casco.Y;
                const double Tope=Casco.Z+10.4+std::sqrt(std::max(500.,4.*Largo*Largo-DX*DX-DY*DY))
                                   -(Delante?.48+5.6*U*U:2.)-2.5*Flexion;
                const double Ajuste=std::max(0.,9.5-std::abs(Altura-Tope));
                Inicio.Z=std::min(Altura,Tope)-Ajuste*Ajuste*Flexion/38.;
                const P DeltaPie=Casco+Vertical*10.4-Inicio;
                const double A=std::atan2(DeltaPie.X,std::hypot(DeltaPie.Y,DeltaPie.Z));
                const double B=std::acos(Sat(Norma(DeltaPie)/(2.*Largo)))*(Delante?1.:-1.);
                const double Lateral=std::atan2(DeltaPie.Y,-DeltaPie.Z);
                Grupo[K]={Inicio,Q::Inclinar(Lateral)*Q::Cabeceo(A+B)};
                Grupo[K+1]={Grupo[K].Mundo({0.,0.,-Largo}),Q::Inclinar(Lateral)*Q::Cabeceo(A-B)};
            }
            for (int I=0;I<18;++I) Transformar[I]=Grupo[I].Componer(ReposoMula[I].Inverso());
        }
    };
}
