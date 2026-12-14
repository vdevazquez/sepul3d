#pragma once
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>

namespace SepAudio
{
    // Los datos de FAU1 pertenecen al adaptador. No se almacenan referencias en la partida.
    enum class Gesto { Tomar, Cargar, Descargar, Reunir };
    struct Entorno
    {
        bool Calle=false,Noche=false,Busca=false;
        int Carga=0,Reunidas=0;
        double Mula=100.;
        std::array<double,3> Ovejas{{100.,100.,100.}};
        std::array<bool,4> Libre{{true,true,true,true}};
    };

    struct Fauna
    {
        static constexpr int Hz=24000;
        std::array<const std::uint8_t*,9> Datos{};
        std::array<std::uint32_t,9> N{};
        std::array<int,9> Veces{};
        Entorno Medio;
        std::uint32_t Cursor=0,Semilla=1300;
        int Toma=-1,Turno=0,Orden=-1;
        double Ganancia=0.,Reloj=0.,Llamada=1.5,Reposo=3.4,Evento=0.,Faltan=9.,Silencio=0.;

        bool Cargar(const std::uint8_t* P,std::size_t Bytes)
        {
            if (!P || Bytes<44 || std::memcmp(P,"FAU1",4)!=0) return false;
            const auto Cuenta=[&](int I){
                std::uint32_t V=0;
                std::memcpy(&V,P+4+4*I,4);
                return V;
            };
            if (Cuenta(0)!=Hz) return false;
            std::size_t Inicio=44;
            Fauna Nueva;
            for (int I=0;I<9;++I)
            {
                const auto M=Cuenta(I+1);
                if (M<1200 || M>Hz*3 || Inicio+2*M>Bytes) return false;
                Nueva.Datos[I]=P+Inicio;
                Nueva.N[I]=M;
                Inicio+=2*M;
            }
            if (Inicio!=Bytes) return false;
            *this=Nueva;
            return true;
        }

        double Variar()
        {
            Semilla=Semilla*1664525u+1013904223u;
            return double(Semilla>>8)/8388608. - 1.;
        }
        void Avisar(Gesto Accion)
        {
            if (Accion==Gesto::Reunir) {Llamada=Reloj+1.23;return;}
            Orden=Accion==Gesto::Cargar ? 6 : 3;
            Evento=Reloj+(Accion==Gesto::Tomar ? .38 : .31);
        }
        void Andar(double Metros)
        {
            if (Metros<=0.00001 || Metros>=1.) return;
            Faltan-=Metros;
            Reposo=Reloj+3.4;
        }
        static double Atenuar(double D,bool Libre,bool Noche)
        {
            return (Libre?1.:.24)*(Noche?.57:1.)/(1.+std::pow(std::fmax(0.,D)/4.6,1.55));
        }
        void Tocar(int Clip,double Nivel)
        {
            Toma=Clip;
            Cursor=0;
            Ganancia=4.8*Nivel;
            ++Veces[Clip];
        }
        void IniciarBloque(const Entorno& Actual)
        {
            Medio=Actual;
            if (!Datos[0] || !Medio.Calle)
            {
                Toma=Orden=-1;
                return;
            }
            if (Toma>=0 || Reloj<Silencio) return;
            if (Orden>=0 && Reloj>=Evento)
            {
                const int Tipo=Orden;
                Orden=-1;
                if (Medio.Mula<11.)
                {
                    Tocar(Tipo+int(Semilla%3),.019);
                    Variar();
                    return;
                }
            }
            if (Reloj>=Llamada)
            {
                for (int I=0;I<3;++I)
                {
                    const int J=(Turno+I)%3;
                    if ((Medio.Reunidas & (1<<J)) || Medio.Ovejas[J]>=20.) continue;
                    Tocar(J,.021);
                    Turno=(J+1)%3;
                    Llamada=Reloj+(Medio.Busca?10.:19.)+1.1*Variar();
                    return;
                }
            }
            if (Medio.Mula>=11. || (Reloj<Reposo && Faltan>0.)) return;
            const bool Marcha=Faltan<=0.;
            Tocar(3+int(Semilla%3),Marcha?.012+.0019*Medio.Carga:.015);
            Reposo=Reloj+20.+2.*Variar();
            Faltan=(Medio.Carga>0?7.4:10.9)+1.55*Variar();
        }
        double Proxima()
        {
            Reloj+=1./Hz;
            if (Toma<0) return 0.;
            const int Indice=Toma<3 ? Toma : 3;
            const double D=Indice<3 ? Medio.Ovejas[Indice]:Medio.Mula;
            const double Nivel=Ganancia*Atenuar(D,Medio.Libre[Indice],Medio.Noche);
            std::int16_t V=0;
            std::memcpy(&V,Datos[Toma]+2*Cursor,2);
            if (++Cursor>=N[Toma])
            {
                Toma=-1;
                Silencio=Reloj+.19;
            }
            return Nivel*double(V)/32768.;
        }
    };
}
