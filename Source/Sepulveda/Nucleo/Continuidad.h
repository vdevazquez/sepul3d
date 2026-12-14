#pragma once
#include "Guardar.h"

namespace Sep
{
    // Datos de la primera mañana disponibles para otros capítulos. No avanzan la historia,
    // no cambian de mapa y no generan una segunda copia de los sacos o del dinero.
    enum class Porte { Ninguno, OfertaInes, AceptadoInes, PromesaSol, ConfirmadoSol };
    struct Consecuencias
    {
        Final Resolucion=Final::Abierta;
        Porte Encargo=Porte::Ninguno;
        Anticipo Adelanto=Anticipo::Ofrecido;
        int DeudaElvira=0, DeudaMartin=1, Entregas=0;
        int DiaDesenlace=0, DiaDevolucionTardia=0;
        bool TrabajoMartin=true, ClienteSancha=true, MolinoActivo=false, ReparacionTardia=false;
        bool operator==(const Consecuencias&) const = default;
    };

    inline Consecuencias Consultar(const Estado& E)
    {
        Porte Encargo=Porte::Ninguno;
        if (E.Resolucion==Final::Publica)
            Encargo=E.Hay(Hecho::Trabajo) ? Porte::AceptadoInes : Porte::OfertaInes;
        if (E.DeudaElvira)
            Encargo=E.Hay(Hecho::Trabajo) ? Porte::ConfirmadoSol : Porte::PromesaSol;
        return {E.Resolucion,Encargo,E.Adelanto(),E.DeudaElvira,E.DeudaMartin,E.Cantidad(Ubicacion::Horno),
                E.DiaDesenlace,E.DiaDevolucionTardia,E.TrabajoMartin(),E.ClienteSancha(),!E.Abierta(),E.Hay(Hecho::Reparar)};
    }

    // Adaptador de prueba para un futuro capítulo. Una investigación abierta o una reparación
    // en curso sigue perteneciendo a Los dos sacos. Se conserva íntegro el registro original.
    inline bool LeerAntecedentes(const Registro& R,Consecuencias& Destino)
    {
        Estado E;
        if (!Recuperar(R,E) || E.Abierta() || (E.Hay(Hecho::Reparar) && E.Cantidad(Ubicacion::Horno)<2)) return false;
        Destino=Consultar(E);
        return true;
    }
}
