#pragma once
#include "Mision.h"
#include <array>
#include <algorithm>

namespace SepLectura
{
    // Esta vista nunca modifica el caso. El turno confirmado con Sol acredita
    // la promesa y no cancela la deuda, a diferencia de un porte ya cumplido.
    enum class Aviso
    {
        Investigar,Demora,Transportar,SolPendiente,SolConfirmada,OfertaInes,
        Cobrado,Callar,Reparacion,Devuelta,Alivio
    };
    inline Aviso Compromiso(const Sep::Estado& E)
    {
        switch (E.Resolucion)
        {
            case Sep::Final::Publica:
                return E.Hay(Sep::Hecho::Trabajo) ? Aviso::Cobrado:Aviso::OfertaInes;
            case Sep::Final::Privada:
                return E.Hay(Sep::Hecho::Trabajo) ? Aviso::SolConfirmada:Aviso::SolPendiente;
            case Sep::Final::Silencio:
                if (E.RecuperacionParcial()) return Aviso::Alivio;
                if (E.DevueltaTarde()) return Aviso::Devuelta;
                return E.Liberados() ? Aviso::Reparacion:Aviso::Callar;
            case Sep::Final::Abierta:
                if (E.Pacto) return Aviso::Transportar;
                return E.Demora() ? Aviso::Demora:Aviso::Investigar;
        }
        return Aviso::Investigar;
    }

    struct Entorno
    {
        bool EnTrigo=false;
        bool EnPuesto=false;
        bool MulaCerca=false;
    };

    // Las distancias de calle están expresadas en centímetros de Unreal.
    // Entrar en la plaza no da por sí solo acceso a la acción de descargar.
    inline Entorno Situar(double Distancia, bool Vista, bool Oferta, bool MulaCerca)
    {
        return {Oferta || (Distancia<=1050. && Vista), Oferta, MulaCerca};
    }

    constexpr int Apartados=5;
    using Marcas=std::array<int,Apartados>;
    struct Indice
    {
        int Inicio=0,Actual=0,Total=0,Visibles=1;
        Marcas Cabeceras{};
        bool Anclado=true;
        int Maximo() const {return std::max(0,Total-Visibles);}
        int Ultimo() const {return std::min(Total,Inicio+Visibles);}
        void Ir(int N)
        {
            Actual=std::clamp(N,0,Apartados-1);
            Inicio=std::min(Maximo(),Cabeceras[Actual]);
            Anclado=true;
        }
        void Fin()
        {
            Actual=Apartados-1;
            Inicio=Maximo();
            Anclado=false;
        }
        void Desplazar(int N)
        {
            const int Siguiente=std::clamp(Inicio+N,0,Maximo());
            if (Siguiente==Inicio) return;
            Inicio=Siguiente;
            Anclado=false;
            Actual=0;
            if (Inicio==Maximo()) Actual=Apartados-1;
            else while (Actual<Apartados-1 && Cabeceras[Actual+1]<=Inicio) ++Actual;
        }
        void Pagina(int Sentido){Desplazar(Sentido*std::max(1,Visibles-1));}

        // Cuando crece la letra, conservar el apartado seleccionado y, si
        // se estaba leyendo por líneas, la posición relativa en ese apartado.
        bool Ajustar(Marcas Nuevas,int Filas,int Caben)
        {
            if (Nuevas[0]!=0 || Nuevas.back()>=Filas || Caben<1) return false;
            for (int I=1;I<Apartados;++I) if (Nuevas[I]<=Nuevas[I-1]) return false;
            if (Total==Filas && Visibles==Caben && Cabeceras==Nuevas) return true;
            const int ViejoIni=Cabeceras[Actual];
            const int ViejoFin=Actual==Apartados-1 ? Total:Cabeceras[Actual+1];
            const bool AlFinal=Maximo()>0 && Inicio==Maximo();
            const int Linea=Inicio-ViejoIni;
            Cabeceras=Nuevas;
            Visibles=Caben;
            Total=Filas;
            if (Anclado) Ir(Actual);
            else if (AlFinal) Fin();
            else
            {
                const int Fin=Actual==Apartados-1 ? Total:Cabeceras[Actual+1];
                const int Relativa=Linea*(Fin-Cabeceras[Actual])/std::max(1,ViejoFin-ViejoIni);
                Inicio=std::clamp(Cabeceras[Actual]+Relativa,0,Maximo());
            }
            return true;
        }
    };
}
