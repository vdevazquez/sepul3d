#pragma once
#include "Mision.h"
#include <array>
#include <cstdint>

namespace SepVoces
{
    // Los siete vecinos de la fila no cuentan como testigos del pleito.
    // Cada índice reúne una hornada y una persona. En el guardado van
    // los números de la conversación y la fecha, nunca texto arbitrario.
    inline constexpr int Vecinos=7,Turnos=6,Cantidad=21;
    inline constexpr const char* Clave[Turnos]={"abierta","demora","publica","privada","silencio","recuperacion"};
    inline constexpr int Inicio[Turnos+1]={0,3,7,8,10,17,Cantidad};
    inline int Hornada(const Sep::Estado& E)
    {
        if (E.Demora()) return 1;
        if (E.RecuperacionParcial()) return 5;
        return E.Abierta()?0:int(E.Resolucion)+1;
    }
    inline int Indice(const Sep::Estado& E,int Persona)
    {
        if (E.Escena!=Sep::Espacio::Calle || Persona<0 || Persona>=E.Cola()) return -1;
        const int H=Hornada(E);
        return Persona<Inicio[H+1]-Inicio[H]?Inicio[H]+Persona:-1;
    }
    inline int Persona(int K)
    {
        if (K>=0)
            for(int T=0; T<Turnos; ++T)
                if(K<Inicio[T+1]) return K-Inicio[T];
        return -1;
    }
    inline bool Cerca(double AlPuesto,double AlCliente,bool Presente,bool Vista)
    {
        return Presente && Vista && AlPuesto<=1200. && AlCliente<265.;
    }
    struct Historia
    {
        std::array<std::int32_t,Cantidad*3> Datos{};
        int Largo=0,Mascara=0;
        int ClaveEn(int I) const { return I<0 || I>=Largo?-1:Datos[I*3]; }
        bool Recuerda(int K) const {return K>=0 && K<Cantidad && (Mascara&(1<<K))!=0;}
        bool Oido(const Sep::Estado& E) const
        {
            const int H=Hornada(E);
            return (Mascara&((1<<Inicio[H+1])-(1<<Inicio[H])))!=0;
        }
        bool Incorporar(int K,int Dia,int Minuto)
        {
            if(K<0 || K>=Cantidad || Recuerda(K) || Largo>=Cantidad || Dia<1 || Dia>1000000 ||
               Minuto<0 || Minuto>=1440) return false;
            Datos[3*Largo]=K;
            Datos[3*Largo+1]=Dia;
            Datos[3*Largo+2]=Minuto;
            ++Largo;
            Mascara|=1<<K;
            return true;
        }
        bool Escuchar(Sep::Estado& E,int Cliente,int Oferta,int Revision,bool Accesible)
        {
            if(!Accesible || Revision!=E.Revision || Revision>=1000000000 || Oferta!=Indice(E,Cliente) ||
               !Incorporar(Oferta,E.Dia,E.Minuto)) return false;
            ++E.Revision;
            return true;
        }
        bool Leer(const std::int32_t* Tabla,int N,const Sep::Estado& E)
        {
            if(N<0 || N>3*Cantidad || N%3 || (!Tabla && N) || E.Revision<N/3) return false;
            Historia Temporal;
            for(int I=0;I<N;I+=3)
                if(Tabla[I+1]>E.Dia || !Temporal.Incorporar(Tabla[I],Tabla[I+1],Tabla[I+2])) return false;
            *this=Temporal;
            return true;
        }
    };
}
