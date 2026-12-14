#include "Nucleo/Cordon.h"
#include "Nucleo/Muestreo.h"
#include "linderos.h"
#include <iostream>
#include <iomanip>
#include <fstream>
#include <cassert>

using Datos=std::vector<std::uint8_t>;
static Datos Abrir(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return Datos(std::istreambuf_iterator<char>(F),{});
}
int main(int Argc,char** Argv)
{
    using namespace SepCordon;
    const auto M=Abrir("Content/Datos/Movimientos.spl");
    SepGeo::Ciclo Elvira,Mula;
    assert(SepGeo::LeerCiclos(M.data(),M.size(),[&](const SepGeo::Ciclo& C)
    {
        if (C.Modelo==15) Elvira=C;
        if (C.Modelo==7) Mula=C;
    }));
    assert(Elvira.Partes==55 && Mula.Partes==18);
    const auto Nube=Abrir("Content/Datos/Suelo2025.spl"),DatosBorde=Abrir("Content/Datos/Borde.spl");
    Datos Ocultas(610*610);
    SepGeo::Parche Borde;
    SepGeo::Muestreo Suelo;
    assert(SepGeo::LeerBorde(DatosBorde.data(),DatosBorde.size(),Ocultas.data(),Ocultas.size(),Borde));
    assert(Suelo.Preparar(Borde));
    assert(SepGeo::Interpolar(Nube.data(),Nube.size(),[&](auto P){Suelo.Anotar(P);},[](int,int,int){}));
    const auto Cota=[&](SepGeo::Posicion X){double Z=0.;assert(Suelo.Medir(X,Z));return Z;};
    SepGeo::Linderos Muros;
    CargarLinderos(Muros);
    int Casos=0,EnMano=0,Cayendo=0;
    const auto Llano=[](SepGeo::Posicion){return 7600.;};
    std::cout<<std::fixed<<std::setprecision(4)<<std::unitbuf;
    double Divergencia=0.,Libre=0.;
    for (int Hz:{24,30,60,120,144})
    for (int Modo:{0,1,2,3,4})
    for (int Sacos=0;Sacos<4;++Sacos)
    {
        const double Dt=1./Hz;
        Cabo C;
        SepGeo::Linderos Pared;
        if(Modo==3) Pared.Incluir({{-500.,-91.,0.},{500.,-78.,0.},0});
        double Vuelo=-1.,Anterior=0.;
        for(int I=0;I<3*Hz;++I)
        {
            const bool Cogido=I<Hz || (Modo==4 && I>=Hz+Hz/5);
            const double Vel=Modo==0?0.:148.;
            const double T=I*Dt;
            const auto Pie=Postura{&Elvira,{0.,0.,7600.},float(T*1.8),float(std::min(1.,Vel/65.))};
            const auto Animal=Postura{&Mula,{Modo==2?210.:-210.,-14.,7600.},float(T*1.4),.65f,
                                      Modo==2?-1.:1.,0.};
            Escena E;
            E.Preparar(Pie,Animal,Sacos&1,Sacos&2,Pared,true);
            assert(E.Activos==13+int((Sacos&1)!=0)+int((Sacos&2)!=0));
            C.Avanzar(E,Cogido,Vel,Dt,Llano);
            if(Cogido)
            {
                assert(C.Tramos==10 && (C.Puntos[0]-E.Mano).Largo()<1.e-6);
                ++EnMano;
            }
            if(C.Suelto)
            {
                assert(!Cogido && C.Tramos==9);
                if (Vuelo<0.) Vuelo=T-1.;
                ++Cayendo;
            }
            assert((C.Puntos[C.Tramos]-E.Anilla).Largo()<1.e-6);
            for(int J=0;J<C.Tramos;++J)
            {
                assert(C.Puntos[J].Z>=7602.199 && C.Puntos[J].Z<8000.);
                const double L=(C.Puntos[J+1]-C.Puntos[J]).Largo();
                assert(std::isfinite(L) && L<125.);
                if(C.Suelto) Divergencia=std::max(Divergencia,std::abs(L-C.Largos[J]));
            }
            if(I==Hz) Anterior=C.Puntos[0].Z;
            if(T>1.5 && C.Suelto) Libre=std::max(Libre,Anterior-C.Puntos[0].Z);
        }
        if(Modo==1) assert(Vuelo>=.36-1.e-8 && Vuelo<=.36+Dt+1.e-8);
        else if(Modo==4) assert(Vuelo<0. && C.Anclado);
        else assert(std::abs(Vuelo)<1.e-8);
        ++Casos;
    }
    assert(Libre>30.);
    std::cout<<"135 OK  Ramal · "<<Casos<<" maniobras de 24 a 144 Hz. "<<EnMano<<" poses sujetas y "
             <<Cayendo<<" libres, caída y retoma antes de 0,36 s. Mayor desviación local en tramo suelto "
             <<Divergencia<<" cm.\n";
    if(Argc==1) return 0;

    std::ifstream F(Argv[1]);
    int Ruta,Hz,Carga,Total=0,Series=0,Debajo=0,Cortes=0;
    double Distancia,Guiado,Elevacion,Minimo=1.e8,Largo=0.;
    while (F>>Ruta>>Hz>>Carga>>Distancia>>Guiado>>Elevacion)
    {
        Cabo C;
        double T,FaseP=0.,FaseM=0.,Rumbo=Guiado;
        Punto Previa{};
        int Pasos=0;
        while(F>>T && T>0.)
        {
            double PX,PY,VX,VY,Mirada,Zona,PK,MX,MY,Giro,Fase,Inicio;
            bool Atada,Estrecha;
            assert(F>>PX>>PY>>VX>>VY>>Mirada>>Atada>>Estrecha>>Zona>>PK>>MX>>MY>>Giro>>Fase>>Inicio);
            if(Ruta==1 || (!C.Anclado && !C.Suelto && !Atada)) continue;
            const auto Animal=Punto{MX,MY,Cota({MX,MY,0.})};
            const auto Pie=Punto{PX,PY,Cota({PX,PY,0.})};
            if(!Atada && (Animal-Pie).Largo()>4400.) continue;
            const double Vel=std::hypot(VX,VY);
            if(Vel>.01) Rumbo=std::atan2(VY,VX);
            const double Avance=Pasos?std::hypot(MX-Previa.X,MY-Previa.Y):0.;
            FaseP+=Vel/(Hz*Elvira.Velocidad*Elvira.Duracion);
            FaseM+=Avance/(Mula.Velocidad*Mula.Duracion);
            auto A=Postura{&Elvira,Pie,float(FaseP),float(std::min(1.,Vel/65.)),std::cos(Rumbo),std::sin(Rumbo)};
            auto B=Postura{&Mula,Animal,float(FaseM),float(std::min(1.,Avance*Hz/65.)),std::cos(Giro),std::sin(Giro)};
            Escena E;
            E.Preparar(A,B,Carga==2,Carga>=1,Muros,true);
            C.Avanzar(E,Atada,Vel,1./Hz,Cota);
            assert((C.Puntos[C.Tramos]-E.Anilla).Largo()<.00001 && (!Atada || (C.Puntos[0]-E.Mano).Largo()<.00001));
            for(int I=0;I<C.Tramos;++I)
            {
                const auto X=C.Puntos[I],Y=C.Puntos[I+1];
                Largo=std::max(Largo,(X-Y).Largo());
                const auto Pared=Muros.Tramo({X.NEU(),Y.NEU(),true,1.2},0.,true,Cota);
                if(Pared.Hay) ++Cortes;
                for(int K=0;K<5;++K)
                {
                    const auto Q=Entre(X,Y,K*.2);
                    const double H=Q.Z-Cota(Q.NEU());
                    Minimo=std::min(Minimo,H);
                    if(H<1.2) ++Debajo;
                }
            }
            Previa=Animal;
            ++Pasos;
        }
        Total+=Pasos;
        Series+=int(Pasos>0);
    }
    assert(Series==27 && Total>60000 && Largo<150. && Debajo==0 && Cortes==0);
    std::cout<<"136 OK  Ramal sobre rasante · "<<Series<<" secuencias y "<<Total<<" poses. Anclajes y finitud. "
             <<"Altura mínima "<<Minimo<<" cm, muestras bajo el umbral de 12 mm "<<Debajo
             <<", segmentos a menos de 12 mm de un lindero "<<Cortes<<", tramo máximo "<<Largo<<" cm.\n";
}
