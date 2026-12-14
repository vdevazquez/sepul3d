// Mismos terrenos binarios y decisiones de reapoyo que usará ACalle.
// Se contrastan las posiciones sin redondearlas a la cuadrícula del dibujo.
#include "Nucleo/Muretes.h"
#include "Nucleo/Muestreo.h"
#include <cassert>
#include <chrono>
#include <fstream>
#include <iostream>

static std::vector<std::uint8_t> Abrir(const char* Ruta)
{
    std::ifstream F(Ruta,std::ios::binary);
    assert(F);
    return std::vector<std::uint8_t>(std::istreambuf_iterator<char>(F),{});
}

int main()
{
    using namespace SepMuretes;
    std::cout<<std::unitbuf;
    const auto N=Abrir("Content/Datos/Suelo2025.spl"),B=Abrir("Content/Datos/Borde.spl");
    SepGeo::Muestreo M;
    SepGeo::Parche Parche;
    std::vector<std::uint8_t> Ocultas(610*610);
    assert(SepGeo::LeerBorde(B.data(),B.size(),Ocultas.data(),Ocultas.size(),Parche));
    assert(M.Preparar(Parche));
    assert(SepGeo::Interpolar(N.data(),N.size(),[&](P Q){M.Anotar(Q);},[](int,int,int){}));
    const auto Altura=[&](P Q){double Z=0.;assert(M.Medir(Q,Z));return Z;};
    std::ifstream F("Pruebas/UE/muretes.txt");
    int Casos=0,Cambios=0,Atadas=0,Alternas=0,Incompatibles=0,Destinos=0,SoloCuerda=0,SoloCuello=0;
    double Desplazamiento=0.,Error=0.,Desvio=0.,GiroMayor=0.,ErrorBancos=0.;
    std::array<int,10> Versiones{};
    std::array<int,std::size(Lotes)> Zonas{};
    for (const auto& L:Lotes) for (int K=0;K<2;++K) for (int I=0;I<L.Opciones[K];++I)
    {
        const auto& D=L.Lista[K][I];
        ErrorBancos=std::max(ErrorBancos,std::abs(Altura(D.Q)-D.Q.Z));
        assert(!Toca(L,D.Q,D.Q,Radio[K]+3.6,Grupo::Todos));
        assert(!D.Escalera || K==0);
        ++Destinos;
    }
    const auto Inicio=std::chrono::steady_clock::now();
    assert(F>>Casos && Casos>=7000);
    for (int I=0;I<Casos;++I)
    {
        bool Ramal=false,Ajuste=false;
        double Giro,Angulo;
        P Pie{},Mula{},NuevoPie{},NuevaMula{};
        assert(F>>Ramal>>Ajuste>>Giro>>Angulo>>Pie.X>>Pie.Y>>Mula.X>>Mula.Y
                >>NuevoPie.X>>NuevoPie.Y>>NuevaMula.X>>NuevaMula.Y>>Pie.Z>>Mula.Z);
        const int Plano=I%9+1;
        ++Versiones[Plano];
        const double Inicial=Giro;
        for (const auto& Q:{Pie,Mula}) Error=std::max(Error,std::abs(Altura(Q)-Q.Z));
        Pie.Z=Altura(Pie); Mula.Z=Altura(Mula);
        const auto A=Pie,B0=Mula;
        assert(Recuperar(Pie,Mula,Giro,Ramal,Plano,false,Altura)==Resultado::SinCambio);
        assert(Recuperar(Pie,Mula,Giro,Ramal,Revision,true,Altura)==Resultado::SinCambio);
        assert(Recuperar(Pie,Mula,Giro,Ramal,Revision+1,true,Altura)==Resultado::Imposible);
        assert(Recuperar(Pie,Mula,Giro,Ramal,0,true,Altura)==Resultado::Imposible);
        assert(!Dist2(Pie,A) && !Dist2(Mula,B0) && Giro==Inicial);
        const bool HayRoce=Estorba(Pie,Mula,Giro,Ramal,Altura);
        for (std::size_t J=0;J<Zonas.size();++J)
        {
            const auto C=Roce(Lotes[J],Pie,Mula,Giro,Ramal,Altura);
            Zonas[J]+=C.Afecta();
            SoloCuerda+=C.Cordel && !C.Cuello && !C.Mula && !C.Pie;
            SoloCuello+=!C.Cordel && C.Cuello && !C.Mula && !C.Pie;
        }
        const auto Estado=Recuperar(Pie,Mula,Giro,Ramal,Plano,true,Altura);
        const double Dif=std::sqrt(std::max(Dist2(Pie,NuevoPie),Dist2(Mula,NuevaMula)));
        const double Rad=std::abs(std::remainder(Angulo-Giro,6.283185307179586));
        const auto Dist=std::sqrt(std::max(Dist2(Pie,A),Dist2(Mula,B0)));
        Desplazamiento=std::max(Desplazamiento,Dist);
        Desvio=std::max(Desvio,Dif);
        GiroMayor=std::max(GiroMayor,Rad);
        if (Dif>.001 || Rad>1.e-8 || HayRoce!=Ajuste || Estado!=(Ajuste?Resultado::Reubicada:Resultado::SinCambio))
        {
            if (++Alternas<10) std::cout<<"  Caso "<<I<<" cuerda "<<Ramal<<" conflicto "<<HayRoce
                <<" esperado "<<Ajuste<<" respuesta "<<int(Estado)<<" desvío "<<Dif<<" cm, "<<Rad<<" rad.\n";
        }
        if (Estado==Resultado::Reubicada)
        {
            ++Cambios;
            Atadas+=Ramal;
            assert(Dist<=490.001);
            const double D=std::sqrt(Dist2(Pie,Mula));
            if (Ramal)
            {
                assert(D>=183.9999 && D<=310.0001 && std::abs(Pie.Z-Mula.Z)<=.46*D+.01);
            }
            assert(SepGeo::Testera({Mula,Giro},Altura).Despeje(Pie)>=.19999);
            assert(std::abs(Pie.Z-Altura(Pie))<.1 && std::abs(Mula.Z-Altura(Mula))<.1);
        }
        else assert(!Dist2(Pie,A) && !Dist2(Mula,B0) && Giro==Inicial);
        const auto Antes=Pie,AntesMula=Mula;
        const double AntesGiro=Giro;
        if (Estorba(Pie,Mula,Giro,Ramal,Altura) ||
            Recuperar(Pie,Mula,Giro,Ramal,Plano,true,Altura)!=Resultado::SinCambio) ++Incompatibles;
        assert(!Dist2(Pie,Antes) && !Dist2(Mula,AntesMula) && Giro==AntesGiro);
    }
    const auto Fin=std::chrono::steady_clock::now();
    for (int J=1;J<=9;++J) assert(Versiones[J]>0);
    for (const int Veces:Zonas) assert(Veces>0);
    std::cout<<"   Plano 10 · "<<Casos<<" guardados. "<<Cambios<<" reajustados, "<<Atadas
        <<" con ramal. Solo cuerda "<<SoloCuerda<<", solo perfil "<<SoloCuello<<".\n";
    std::cout<<"   "<<Destinos<<" destinos, máximo error de cota "<<ErrorBancos*10.<<" mm en bancos y "
        <<Error*10.<<" mm en guardados. Desplazamiento máximo "<<Desplazamiento/100.<<" m.\n";
    std::cout<<"   Referencia web · "<<Alternas<<" diferencias, "<<Incompatibles<<" segundos ajustes. Desvío "
        <<Desvio*10.<<" mm y "<<GiroMayor<<" rad.\n";
    std::cout<<"   Tiempo total de prueba local de carga y segunda pasada "
        <<std::chrono::duration<double>(Fin-Inicio).count()<<" s. Sin ejecutar UE.\n";
    assert(!Alternas && !Incompatibles && Cambios>0 && Atadas>0 && Error<.1 && ErrorBancos<.1);
}
