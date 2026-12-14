#pragma once
#include <array>
#include <cmath>
#include <cstdint>

namespace SepAudio
{
    constexpr int Frecuencia = 24000;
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
        double Ritmo = 0., Cascos = 0.;
        double Paso = 1., Casco = 1., Campana = 9.;
        double Intensidad = .15, NivelMula = 0.;
        double UltimaCampana = -5.;
        std::uint32_t Semilla = 1300;
        bool Escalera = false, Molino = false;
        Piso Superficie = Piso::Neutro;
        double DistanciaOvejas = 100., Esquila = 4., UltimaEsquila = -3.;
        std::array<float,2016> Rebote{};
        std::size_t Cursor=0;
        bool ConMusica = true;
        int TotalPasos = 0, TotalCascos = 0;

        double Ruido() {
            Semilla = Semilla*1664525u+1013904223u;
            return double(Semilla>>8)/8388608. - 1.;
        }
        void Situar(double Z, double Avance, double Animal, double Distancia, bool EnEscalera, bool EnMolino,
                    Piso Firme=Piso::Neutro, double Rebano=100.) {
            Intensidad = .075 + .0013*(Z-75.);
            if (Intensidad < .03) Intensidad = .03;
            if (Intensidad > .19) Intensidad = .19;
            Escalera = EnEscalera;
            Molino = EnMolino;
            DistanciaOvejas=Rebano;
            if (Rebano<16 && Tiempo-UltimaEsquila>3.1)
            {
                Esquila=0.;
                UltimaEsquila=Tiempo;
            }
            Ritmo += Avance/(Escalera ? .44 : .68);
            if (Ritmo >= 1.)
            {
                Ritmo -= std::floor(Ritmo);
                Paso=0;
                Superficie=Escalera ? Piso::Grada : Firme;
                ++TotalPasos;
            }
            NivelMula = Distancia < 28 ? 1./(1.+Distancia*.24) : 0.;
            Cascos += Animal/.47;
            if (Cascos >= 1.) {
                Cascos -= std::floor(Cascos);
                Casco=0.;
                ++TotalCascos;
                if (Tiempo-UltimaCampana>2.65) { Campana=0.; UltimaCampana=Tiempo; }
            }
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
                if (Paso < .25) {
                    const double F = Superficie==Piso::Grada ? 146 : Superficie==Piso::Losa ? 168 :
                                     Superficie==Piso::Adoquin ? 129 : Superficie==Piso::Azogue ? 157 : 119;
                    Y += .21*std::exp(-Paso*32)*std::sin(K*(F*Paso-176*Paso*Paso));
                    Y += (.33*Lana+.063*Blanco)*std::exp(-Paso*21);
                    if (Paso>.045) Y += .047*Blanco*std::exp(-17*(Paso-.045));
                    if (Superficie==Piso::Losa || Superficie==Piso::Azogue)
                        Y+=.055*std::sin(K*812*Paso)*std::exp(-Paso*47);
                    if (Superficie==Piso::Adoquin || Superficie==Piso::Azogue)
                        Y+=.07*Blanco*std::exp(-Paso*29);
                }
                if (Casco < .2)
                    Y += NivelMula*.26*std::exp(-Casco*31)*(std::sin(K*236*Casco)+.54*Lana);
                if (Campana < 1.35)
                    Y += NivelMula*.087*std::exp(-Campana*5.7)*
                         (std::sin(K*783*Campana)+.4*std::sin(K*1576*Campana)+.23*std::sin(K*2458*Campana));
                if (Esquila<1.6)
                    Y+=.058*std::exp(-5.*Esquila)/(1.+DistanciaOvejas*.3)*
                       (std::sin(K*1012.*Esquila)+.32*std::sin(K*2037.*Esquila));
                const double Seco=Y;
                Y+=Rebote[Cursor]*(Superficie==Piso::Azogue || Molino ? .18 : Superficie==Piso::Grada ? .105 : .045);
                Rebote[Cursor]=float(Seco);
                Cursor=(Cursor+1)%Rebote.size();
                if (ConMusica) Y+=Tema(Tiempo);
                V = static_cast<std::int16_t>(Y >= 1 ? 32767 : Y <= -1 ? -32767 : std::round(Y*32767));
                Tiempo += Dt;
                Paso += Dt;
                Casco += Dt;
                Campana += Dt;
                Esquila += Dt;
            }
        }
    };
}
