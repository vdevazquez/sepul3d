#include "Nucleo/Audio.h"
#include "caidas.h"
#include <cstdint>
#include <fstream>
#include <cassert>
#include <algorithm>
#include <iostream>
#include <vector>
#include <iterator>

// Demostración determinista de la misma síntesis que alimenta USoundWaveProcedural.
// Es un banco de mezcla, no una captura del videojuego.
int main(int argc, char** argv)
{
    assert(argc==2);
    using namespace SepAudio;
    std::ofstream F(argv[1],std::ios::binary);
    assert(F);
    constexpr int Segundos=18;
    constexpr int Datos=Segundos*Frecuencia*2;
    const auto U16=[&](unsigned int Valor) {
        F.put(char(Valor&255)); F.put(char((Valor>>8)&255));
    };
    const auto U32=[&](unsigned int Valor) { U16(Valor); U16(Valor>>16); };
    F.write("RIFF",4);
    U32(Datos+36);
    F.write("WAVEfmt ",8);
    U32(16);
    U16(1); U16(1);
    U32(Frecuencia); U32(Frecuencia*2);
    U16(2); U16(16);
    F.write("data",4);
    U32(Datos);
    std::ifstream Banco("Content/Datos/Fauna.spl",std::ios::binary);
    assert(Banco);
    std::vector<std::uint8_t> B(std::istreambuf_iterator<char>(Banco),{});
    Mezcla M;
    const auto Figuras=DatosDePasos("Content/Datos/Figuras.spl");
    const auto Ciclos=DatosDePasos("Content/Datos/Movimientos.spl");
    ModeloSonoro Elvira,Mula;
    Elvira.Cargar(Figuras,Ciclos,15);
    Mula.Cargar(Figuras,Ciclos,7);
    assert(M.Voces.Cargar(B.data(),B.size()));
    Muestras PCM;
    int Maximo=0;
    for (int I=0; I<Segundos*Frecuencia/Bloque; ++I)
    {
        const double T=double(I)*Bloque/Frecuencia;
        const double Dist=std::fmin(36.,2.+std::abs(5.-T)*2.8);
        const auto Suelo=Piso(int(T/3.)%4);
        const bool Escalera=T>=12. && T<15.;
        const double Vel=T>=15.?0.:Escalera?115.:T>=9.?315.:165.;
        const double Dt=double(Bloque)/Frecuencia;
        const double Animal=T<11?148.*Dt:0.;
        M.Situar(80.+std::fmax(0.,T-12.),Animal*.01,Dist,T>=15,T>=12&&T<15?4.:100.);
        const auto Suelas=Elvira.Apoyos(Vel*Dt,Dt,Escalera);
        for (int Lado=0;Lado<2;++Lado) if (Suelas&(1u<<Lado))
            M.Pisada(Escalera ? Piso::Grada : Suelo,Lado,Vel,Escalera?7.:0.);
        M.ApoyarCascos(Mula.Apoyos(Animal,Dt,false,Dist));
        Entorno Campo;
        Campo.Calle=T<15;
        Campo.Mula=Dist;
        Campo.Ovejas[0]=T>=12 ? 3.5 : 100.;
        Campo.Carga=T>=4 && T<7 ? 1:0;
        if (I==40) M.Voces.Avisar(Gesto::Tomar);
        if (I==80) M.Voces.Avisar(Gesto::Cargar);
        if (I==140) M.Voces.Avisar(Gesto::Descargar);
        M.Voces.IniciarBloque(Campo);
        M.Generar(PCM);
        for (const auto X : PCM)
        {
            Maximo=std::max(Maximo,std::abs(int(X)));
            unsigned int Salida=static_cast<std::uint16_t>(X);
            U16(Salida);
        }
    }
    assert(F.good() && Maximo<32767);
    std::cout<<"Apoyos de la marcha · "<<M.TotalPasos<<" de Elvira y "<<M.TotalCascos<<" cascos de la mula.\n";
    int Voces=0;
    for (int Repeticiones:M.Voces.Veces) Voces+=Repeticiones;
    assert(Voces>=4 && M.Voces.Veces[0]==1);
    std::cout<<"Voces en la escucha · "<<Voces<<".\n";
    std::cout<<"Mezcla de banco · "<<Segundos<<" s mono, "<<Frecuencia<<" Hz, pico "<<Maximo<<"/32767.\n";
}
