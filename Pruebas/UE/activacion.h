#pragma once
#include "Nucleo/Enseres.h"

// Sonda cargada sin cambiar la capa activa. La malla suministra la altura
// en el plano de destino. El ramal no se suelta para permitir el cambio.
static void Activacion(const SepGeo::Muestreo& M)
{
    std::ifstream G("Pruebas/UE/prismas.txt");
    int N=0;
    assert(G>>N && N>=460);
    std::vector<SepGeo::HuellaMueble> Objetos;
    for(int I=0;I<N;++I)
    {
        int Id=0,Clase=0,L=0;
        double Desde=0.,Alto=0.;
        G>>Id>>Clase>>L>>Desde>>Alto;
        assert(G && Id==10000+I && L>=3 && L<=32);
        SepGeo::HuellaMueble H;
        if(Desde>-250.)assert(H.Acotar(Desde*100.,(Desde+Alto)*100.));
        for(int J=0;J<L;++J)
        {
            double E=0.,S=0.;
            G>>E>>S;
            assert(G && H.Incluir(SepGeo::Unreal(E,S,0.)));
        }
        Objetos.push_back(H);
    }
    std::ifstream F("Pruebas/UE/activar.txt");
    const auto Cota=[&](P Q){double Z=0.;assert(M.Medir(Q,Z));return Z;};
    int Total=0,Divergencias=0,Reservas=0,Aptas=0,Falsos=0;
    assert(F>>Total && Total>=5000);
    for(int I=0;I<Total;++I)
    {
        bool Ramal=false,Reserva=false,Pie=false,Animal=false;
        double Giro=0.;
        P A{},B{};
        assert(F>>Ramal>>Giro>>A.X>>A.Y>>B.X>>B.Y>>Reserva>>Pie>>Animal);
        A.Z=Cota(A);B.Z=Cota(B);
        const bool Interfiere=SepLevante::Estorba(A,B,Giro,Ramal,Cota);
        const bool OcupaPie=SepGeo::OcupaMueble(Objetos,A,27.5);
        const bool OcupaMula=SepGeo::OcupaMueble(Objetos,B,57.);
        const bool Antes=Reserva || Pie || Animal;
        const bool Ahora=Interfiere || OcupaPie || OcupaMula;
        if (Interfiere!=Reserva || Antes!=Ahora)
        {
            if(++Divergencias<6)std::cout<<"   Diferencia de capa en caso "<<I<<" · "<<Reserva<<Pie<<Animal
                                          <<" frente a "<<Interfiere<<OcupaPie<<OcupaMula<<"\n";
        }
        if(Interfiere && !OcupaPie && !OcupaMula)++Reservas;
        if(Ahora)continue;
        const auto Caja=[](const SepGeo::HuellaMueble& H,P Q)
        {
            return Q.X>=H.X0-65. && Q.X<=H.X1+65. && Q.Y>=H.Y0-65. && Q.Y<=H.Y1+65. &&
                   Q.Z>=H.Z0-120. && Q.Z<=H.Z1+120.;
        };
        if(std::any_of(Objetos.begin(),Objetos.end(),[&](const auto& H){return Caja(H,A)||Caja(H,B);}))++Falsos;
        ++Aptas;
    }
    F>>std::ws;
    assert(F.eof());
    std::cout<<"   Pórtico · diferencias de conmutación respecto a Three.js "<<Divergencias<<".\n";
    assert(!Divergencias && Reservas>0 && Falsos>0 && Aptas>0 && Aptas<Total);
    std::cout<<"123 OK  Activación en planta · "<<Aptas<<" pares libres y "<<Total-Aptas
             <<" intersecciones. "<<Reservas<<" detectadas solo por la reserva, la cuerda o las cápsulas de la mula. "
             <<Falsos<<" puntos libres rechazados antes por las cajas de 65 cm.\n";
}
