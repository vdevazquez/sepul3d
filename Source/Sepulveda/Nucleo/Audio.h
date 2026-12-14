#pragma once
#include "Fauna.h"
#include <array>
#include <cmath>
#include <cstdint>

namespace SepAudio
{
    constexpr int Frecuencia = Fauna::Hz;
    constexpr int Bloque = 1200;
    using Muestras = std::array<std::int16_t,Bloque>;
    enum class Piso { Neutro, Losa, Adoquin, Azogue, Grada };

    // Motivo de ocho notas compartido con el ensayo de sonido de la prueba de movimiento.
    // Se sintetizan tres parciales por cuerda sin muestras ni servicios externos.
    inline double Tema(double Segundos)
    {
        constexpr double K=6.283185307179586;
        constexpr double Frecuencias[8]={146.83,219.998,293.66,261.619,219.998,195.994,174.611,146.83};
        const double Ciclo=std::fmod(Segundos,72.);
        if (Ciclo>9.33) return 0.;
        double Y=0.;
        for (int I=0; I<8; ++I)
        {
            const double T=Ciclo-I*.81-(I/4)*1.56;
            if (T<0 || T>2.1) continue;
            const double F=K*Frecuencias[I]*T;
            Y+=.04*std::fmin(1.,T/.007)*std::fmin(1.,(2.1-T)*10.)*
                (std::exp(-T*3.1)*std::sin(F)+.31*std::exp(-T*8.)*std::sin(F*2.003)
                 +.14*std::exp(-T*21.)*std::sin(F*3.007));
        }
        return Y;
    }

    // Mezcla mono original de prueba. Se mantiene una cola corta de PCM sin dependencias externas.
    struct Mezcla {
        double Viento = 0., Lana = 0., Tiempo = 0.;
        double Paso = 1., Campana = 9.;
        double Cascos[4]{1.,1.,1.,1.}, NivelCasco[4]{};
        double Intensidad = .15, NivelMula = 0.;
        double Ataque=1., Tono=1., Punta=.071, Arrastre=.45, Tejido=0., Suela=0.;
        int UltimoPie=-1;
        double UltimoContacto=-20.;
        double UltimaCampana = -5.;
        std::uint32_t Semilla = 1300;
        bool Molino = false;
        Piso Superficie = Piso::Neutro;
        double DistanciaOvejas = 100., Esquila = 4., UltimaEsquila = -3.;
        std::array<float,2016> Rebote{};
        std::size_t Cursor=0;
        bool ConMusica = true;
        Fauna Voces;
        int TotalPasos = 0, TotalCascos = 0;

        double Ruido() {
            Semilla = Semilla*1664525u+1013904223u;
            return double(Semilla>>8)/8388608. - 1.;
        }
        // Cada contacto validado en los vértices abre una envolvente. El roce
        // y el golpe de la punta pertenecen a la misma pisada.
        void Pisada(Piso Firme,int Lado,double Velocidad,double Desnivel)
        {
            Superficie=Firme;
            Paso=0.;
            const double Pulso=std::fmin(1.7,std::fmax(.22,Velocidad/165.));
            const double Pendiente=std::fmin(1.,std::fmax(-1.,Desnivel/12.));
            const double Acento=std::sin((TotalPasos+1)*1.792);
            Ataque=(.66+.32*Pulso)*(1.-.097*Pendiente)*(1.+.037*Acento);
            Tono=(Lado==0?.983:1.021)*(1.+.029*Acento+.058*(Pulso-1.));
            Punta=.083-.021*Pulso+.011*Pendiente;
            Arrastre=.64+.17*Acento+.14*Pendiente;
            ++TotalPasos;
            UltimoContacto=Tiempo;
            UltimoPie=Lado;
        }
        void Situar(double Z, double Animal, double Distancia, bool EnMolino, double Rebano=100.) {
            Intensidad = .075 + .0013*(Z-75.);
            if (Intensidad < .03) Intensidad = .03;
            if (Intensidad > .19) Intensidad = .19;
            Molino = EnMolino;
            DistanciaOvejas=Rebano;
            if (Rebano<16 && Tiempo-UltimaEsquila>3.1)
            {
                Esquila=0.;
                UltimaEsquila=Tiempo;
            }
            NivelMula = Distancia < 28 ? 1./(1.+Distancia*.22) : 0.;
            Voces.Andar(Animal);
        }

        void ApoyarCascos(unsigned Mascara)
        {
            int Total=0;
            for (int I=0;I<4;++I) if (Mascara&(1u<<I)) ++Total;
            if (Total==0 || NivelMula<=0.) return;
            for (int I=0;I<4;++I)
            {
                if (!(Mascara&(1u<<I))) continue;
                Cascos[I]=0.;
                NivelCasco[I]=1./std::sqrt(double(Total));
                ++TotalCascos;
            }
            if (Tiempo-UltimaCampana>2.65) { Campana=0.; UltimaCampana=Tiempo; }
        }
        void Generar(Muestras& Destino) {
            constexpr double K = 6.283185307179586;
            constexpr double Dt = 1./Frecuencia;
            for (auto& V : Destino) {
                const double Blanco = Ruido();
                Viento += .052*(Blanco-Viento);
                Lana += .28*(Blanco-Lana);
                double Y = Viento*Intensidad*(1.+.26*std::sin(Tiempo*.63));
                if (Molino) Y += .08*Lana*(1.+.2*std::sin(Tiempo*1.41));
                // Golpe de talón, rodadura hasta la punta, grano del firme
                // y roce breve de la saya. El punto de contacto fija el timbre.
                Suela+=.64*(Blanco-Suela);
                Tejido+=.145*(Lana-Tejido);
                if (Paso < .29)
                {
                    const bool Grada=Superficie==Piso::Grada, Losa=Superficie==Piso::Losa;
                    const bool Canto=Superficie==Piso::Adoquin, Puerta=Superficie==Piso::Azogue;
                    const double F=Tono*(Grada?146.:Losa?168.:Canto?129.:Puerta?157.:119.);
                    const double G=Grada?.29:Canto?.26:Puerta?.23:Losa?.115:.16;
                    const double T=Paso-Punta;
                    const double Impulso=std::fmin(1.,Paso/.0022);
                    const double Rugoso=Suela-.76*Lana;
                    double Z=.191*std::exp(-Paso*34.)*std::sin(K*(F*Paso-164.*Paso*Paso));
                    Z+=(.277*Lana+G*Rugoso)*std::exp(-Paso*26.);
                    if (Losa || Puerta)
                        Z+=(.052*std::sin(K*795.*Tono*Paso)+.038*std::sin(K*1177.*Tono*Paso))*std::exp(-Paso*62.);
                    if (T>0.)
                    {
                        const double R=std::fmin(1.,T/.0028);
                        Z+=R*std::exp(-T*37.)*(.069*std::sin(K*F*1.41*T)+.127*Lana+G*Rugoso*.93);
                    }
                    Z+=.102*Arrastre*(Lana-Tejido)*std::exp(-std::pow((T-.046)*14.,2));
                    Z+=G*Arrastre*Rugoso*std::exp(-std::pow((T-.021)*28.,2))*.65;
                    Y+=Ataque*Impulso*Z;
                }
                for (int I=0;I<4;++I)
                {
                    if (Cascos[I]>=.2) continue;
                    const double F=261.*(1.+.026*(I-1.5));
                    const double T=Cascos[I];
                    Y+=NivelMula*NivelCasco[I]*.26*std::exp(-T*31)*(std::sin(K*F*T)+.54*Lana);
                    Cascos[I]+=Dt;
                }
                if (Campana < 1.35)
                    Y += NivelMula*.087*std::exp(-Campana*5.7)*
                         (std::sin(K*783*Campana)+.4*std::sin(K*1576*Campana)+.23*std::sin(K*2458*Campana));
                if (Esquila<1.6)
                    Y+=.058*std::exp(-5.*Esquila)/(1.+DistanciaOvejas*.3)*
                       (std::sin(K*1012.*Esquila)+.32*std::sin(K*2037.*Esquila));
                Y+=Voces.Proxima();
                const double Seco=Y;
                Y+=Rebote[Cursor]*(Superficie==Piso::Azogue || Molino ? .18 : Superficie==Piso::Grada ? .105 : .045);
                Rebote[Cursor]=float(Seco);
                Cursor=(Cursor+1)%Rebote.size();
                if (ConMusica) Y+=Tema(Tiempo);
                V = static_cast<std::int16_t>(Y >= 1 ? 32767 : Y <= -1 ? -32767 : std::round(Y*32767));
                Tiempo += Dt;
                Paso += Dt;
                Campana += Dt;
                Esquila += Dt;
            }
        }
    };
}
