#include "Nucleo/Audio.h"
#include <cstdint>
#include <fstream>
#include <cassert>
#include <algorithm>
#include <iostream>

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
    Mezcla M;
    Muestras PCM;
    int Maximo=0;
    for (int I=0; I<Segundos*Frecuencia/Bloque; ++I)
    {
        const double T=double(I)*Bloque/Frecuencia;
        const double Dist=std::fmin(36.,2.+std::abs(5.-T)*2.8);
        const auto Suelo=Piso(int(T/3.)%4);
        M.Situar(80.+std::fmax(0.,T-12.),T<15?.0825:0.,T<11?.074:0.,Dist,
                 T>=12&&T<15,T>=15,Suelo,T>=12&&T<15?4.:100.);
        M.Generar(PCM);
        for (const auto X : PCM)
        {
            Maximo=std::max(Maximo,std::abs(int(X)));
            unsigned int Salida=static_cast<std::uint16_t>(X);
            U16(Salida);
        }
    }
    assert(F.good() && Maximo<32767);
    std::cout<<"Mezcla de banco · "<<Segundos<<" s mono, "<<Frecuencia<<" Hz, pico "<<Maximo<<"/32767.\n";
}
