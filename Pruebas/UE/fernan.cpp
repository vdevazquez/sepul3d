// Reproduce la recuperación en UE con las coordenadas exactas de la malla
// importada. El ensayo acepta una ruta a un parche para comparaciones A/B.
#include "Nucleo/Fernan.h"
#include "Nucleo/Levante.h"
#include "Nucleo/Muestreo.h"
#include <cassert>
#include <fstream>
#include <iterator>
#include <iostream>
#include <array>

static std::vector<std::uint8_t> Abrir(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return std::vector<std::uint8_t>(std::istreambuf_iterator<char>(F),{});
}

int main(int argc,char** argv)
{
    using namespace SepFernan;
    std::cout<<std::unitbuf;
    const auto N=Abrir("Content/Datos/Suelo2025.spl"),B=Abrir(argc>1?argv[1]:"Content/Datos/Borde.spl");
    SepGeo::Muestreo M;
    SepGeo::Parche Parche;
    std::vector<std::uint8_t> Ocultas(610*610);
    assert(SepGeo::LeerBorde(B.data(),B.size(),Ocultas.data(),Ocultas.size(),Parche));
    assert(M.Preparar(Parche));
    assert(SepGeo::Interpolar(N.data(),N.size(),[&](P Q){M.Anotar(Q);},[](int,int,int){}));
    const auto Altura=[&](P Q){double Z=0.;assert(M.Medir(Q,Z));return Z;};
    std::ifstream F("Pruebas/UE/fernan.txt");
    int Ncasos=0,Cambios=0,Atadas=0,Alternas=0,Incompatibles=0,Cuerdas=0,Reapoyos=0,EntreNiveles=0;
    double Desnivel=0.,Desplazamiento=0.,Error=0.,Desvio=0.,GiroMayor=0.;
    std::array<int,9> Versiones{};
    assert(F>>Ncasos && Ncasos>=3600);
    for (int I=0;I<Ncasos;++I)
    {
        bool Ramal=false,Ajuste=false;
        double Giro,Angulo;
        P Pie{},Mula{},NuevoPie{},NuevaMula{};
        assert(F>>Ramal>>Ajuste>>Giro>>Angulo>>Pie.X>>Pie.Y>>Mula.X>>Mula.Y
                >>NuevoPie.X>>NuevoPie.Y>>NuevaMula.X>>NuevaMula.Y>>Pie.Z>>Mula.Z);
        const int Plano=I%8+1;
        ++Versiones[Plano];
        const double Inicial=Giro;
        for (const auto& Q:{Pie,Mula}) if(Cerca(Q))
        {
            const double Cambio=std::abs(Altura(Q)-Q.Z);
            const P Actual{Q.X,Q.Y,Altura(Q)};
            if (Cambio>200.) ++Reapoyos;
            Desnivel=std::max(Desnivel,Cambio);
            Error=std::max(Error,std::abs(CotaAnterior(Q)-Q.Z));
            assert(ApoyoAnterior(Q,Actual,Plano,true));
            assert(!ApoyoAnterior(Q,Actual,Revision,true));
            assert(!ApoyoAnterior(Q,Actual,Plano,false));
            assert(!ApoyoAnterior({Q.X,Q.Y,Q.Z+15.},Actual,Plano,true));
        }
        EntreNiveles+=std::max(std::abs(Pie.Z-Altura(NuevoPie)),std::abs(Mula.Z-Altura(NuevaMula)))>200.;
        Pie.Z=Altura(Pie);Mula.Z=Altura(Mula);
        const auto A=Pie,B0=Mula;
        assert(Recuperar(Pie,Mula,Giro,Ramal,Plano,false,Altura)==Resultado::SinCambio);
        assert(Recuperar(Pie,Mula,Giro,Ramal,Revision,true,Altura)==Resultado::SinCambio);
        assert(Recuperar(Pie,Mula,Giro,Ramal,Revision+1,true,Altura)==Resultado::Imposible);
        assert(Recuperar(Pie,Mula,Giro,Ramal,0,true,Altura)==Resultado::Imposible);
        assert(!Dist2(Pie,A) && !Dist2(Mula,B0) && Giro==Inicial);
        const bool Conflicto=Estorba(Pie,Mula,Giro,Ramal,Altura);
        const auto Estado=Recuperar(Pie,Mula,Giro,Ramal,Plano,true,Altura);
        const double Dif=std::sqrt(std::max(Dist2(Pie,NuevoPie),Dist2(Mula,NuevaMula)));
        const double Rad=std::abs(std::remainder(Angulo-Giro,6.283185307179586));
        const auto Dist=std::sqrt(std::max(Dist2(Pie,A),Dist2(Mula,B0)));
        Desplazamiento=std::max(Desplazamiento,Dist);
        Desvio=std::max(Desvio,Dif);
        GiroMayor=std::max(GiroMayor,Rad);
        if (Dif>.001 || Rad>1.e-8 || Conflicto!=Ajuste || Estado!=(Ajuste?Resultado::Reubicada:Resultado::SinCambio))
        {
            if (++Alternas<10)std::cout<<"  Caso "<<I<<" cuerda "<<Ramal<<" conflicto "<<Conflicto
                <<" esperado "<<Ajuste<<" respuesta "<<int(Estado)<<" desvío "<<Dif<<" cm, "<<Rad<<" rad.\n";
        }
        if (Estado==Resultado::Reubicada)
        {
            ++Cambios;
            Atadas+=Ramal;
            assert(Dist<=490.001);
            const double L=std::sqrt(Dist2(Pie,Mula));
            if (Ramal)
            {
                assert(L>=183.9999 && L<=310.0001 && !Separa(Pie,Mula,6.));
                assert(std::abs(Pie.Z-Mula.Z)<=.46*L+.01);
                assert(Libre(Pie,Mula,9.3,true,Altura));
                Cuerdas+=!Dentro(A,RadioPie-Margen) && !Ocupa(B0,Inicial,Altura) && Separa(A,B0,6.);
            }
            assert(SepGeo::Testera({Mula,Giro},Altura).Despeje(Pie)>=.19999);
            if (Estorba(Pie,Mula,Giro,Ramal,Altura)) ++Incompatibles;
        }
        const auto PosFinal=Pie,MulaFinal=Mula;
        const auto GiroFinal=Giro;
        assert(Recuperar(Pie,Mula,Giro,Ramal,Revision,true,Altura)==Resultado::SinCambio);
        assert(!Dist2(PosFinal,Pie) && !Dist2(MulaFinal,Mula) && GiroFinal==Giro);
    }
    F>>std::ws;
    assert(F.eof());
    for (int K=1;K<=8;++K)assert(Versiones[K]>300);
    std::cout<<"   Variantes "<<Alternas<<", incompatibles "<<Incompatibles<<", diferencia máxima "
             <<Desvio<<" cm y "<<GiroMayor<<" rad.\n";
    assert(!Alternas && !Incompatibles && Error<1.e-6 && Cambios>2500 && Atadas>1500);
    std::cout<<"124 OK  Fernán González 12 · planos 1 a 8, "<<Ncasos<<" pares de referencia. "
             <<Cambios<<" recolocados, "<<Atadas<<" con ramal y "<<Cuerdas<<" solo por la cuerda. "
             <<Ncasos-Cambios<<" pares libres intactos. Relectura con el plano 9 sin cambios.\n";
    std::cout<<"125 OK  Apoyos de Fernán González · "<<Reapoyos<<" cotas distintas en más de 2 m en el mismo punto, máxima "
             <<Desnivel<<" cm. "<<EntreNiveles<<" partidas cambian más de 2 m entre origen y destino. "
             <<"Error máximo de cota antigua "<<Error<<" cm. Traslado máximo "<<Desplazamiento<<" cm.\n";
    std::ifstream G("Pruebas/UE/fernan_doble.txt");
    int Cantidad=0,Doble=0,Atados=0,Distintos=0;
    assert(G>>Cantidad && Cantidad>400);
    for (int I=0;I<Cantidad;++I)
    {
        bool Ramal;
        P Pie{},Animal{},NuevoPie{},NuevoAnimal{};
        double Giro,Angulo;
        assert(G>>Ramal>>Giro>>Angulo>>Pie.X>>Pie.Y>>Animal.X>>Animal.Y>>
               NuevoPie.X>>NuevoPie.Y>>NuevoAnimal.X>>NuevoAnimal.Y);
        Pie.Z=Altura(Pie);Animal.Z=Altura(Animal);
        assert(Estorba(Pie,Animal,Giro,Ramal,Altura));
        if (Ramal) assert(!Estorba(Pie,Animal,Giro,false,Altura));
        assert(SepLevante::Estorba(Pie,Animal,Giro,Ramal,Altura)==!Ramal);
        assert(Recuperar(Pie,Animal,Giro,Ramal,7,true,Altura)==Resultado::Reubicada);
        const auto Segundo=SepLevante::Recuperar(Pie,Animal,Giro,Ramal,7,true,Altura);
        assert(Segundo==(Ramal?Resultado::SinCambio:Resultado::Reubicada));
        if (Ramal) ++Atados;else ++Doble;
        assert(!Estorba(Pie,Animal,Giro,Ramal,Altura) && !SepLevante::Estorba(Pie,Animal,Giro,Ramal,Altura));
        const auto Dif=std::sqrt(std::max(Dist2(Pie,NuevoPie),Dist2(Animal,NuevoAnimal)));
        const double Rad=std::abs(std::remainder(Angulo-Giro,6.283185307179586));
        if (Dif>.001 || Rad>1.e-8)
            if (++Distintos<8)std::cout<<"    Divergencia en "<<I<<" · "<<Dif<<" cm y "<<Rad<<" rad.\n";
        assert(Recuperar(Pie,Animal,Giro,Ramal,Revision,true,Altura)==Resultado::SinCambio);
        assert(SepLevante::Recuperar(Pie,Animal,Giro,Ramal,Revision,true,Altura)==Resultado::SinCambio);
    }
    G>>std::ws;
    assert(G.eof() && Doble==396 && Atados>=32 && Distintos==0);
    std::cout<<"128 OK  Rescates suplementarios · "<<Doble<<" conflictos simultáneos en Fernán y Levante, "
             <<Atados<<" por el ramal con centros y cuerpo del animal libres, sin diferencias al reabrir.\n";
}
