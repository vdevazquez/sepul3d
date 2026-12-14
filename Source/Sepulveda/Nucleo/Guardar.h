#pragma once
#include "Mision.h"

namespace Sep
{
    constexpr int VersionPartida = 3;
    using Registro = std::array<std::int32_t, 38 + Personas>;
    inline Registro Guardar(const Estado& E) {
        Registro Datos{VersionPartida, E.Dia, E.Minuto, E.Tiempo, E.Hechos, E.Leidos, E.Ovejas,
            E.Testigos, E.Saben, E.InstanteIntrusion, E.Revision, E.DeudaMartin, E.DeudaElvira,
            int(E.Pacto), int(E.Ramal), int(E.Ayudante), int(E.Resolucion), int(E.Escena),
            int(E.Sacos[0]), int(E.Sacos[1])};
        for (int I = 0; I < Personas; ++I) {
            Datos[20 + I] = E.Confianza[I];
            Datos[27 + I] = E.Enterados[I];
            Datos[36 + I] = E.Origen[I];
        }
        Datos[34] = E.Noche;
        Datos[35] = E.LugaresDeNoche;
        Datos[43] = E.DiaDesenlace;
        Datos[44] = E.DiaDevolucionTardia;
        return Datos;
    }

    // Valida en un temporal y sustituye el estado solo tras comprobar todos los campos.
    inline bool Recuperar(const Registro& D, Estado& Destino) {
        constexpr int PersonasMask = (1 << Personas) - 1;
        if (D[0] != VersionPartida || D[1] < 1 || D[1] > 1000000 || D[2] < 0 || D[2] >= 1440 ||
            D[3] < 0 || D[3] > 1000001440 || D[4] < 0 || D[4] >= Bit(Hecho::Total) ||
            (D[5] & ~(Bit(Hecho::Ocho) | Bit(Hecho::Seis))) || (D[5] & ~D[4]) ||
            (D[6] & ~7) || (D[7] & ~PersonasMask) || (D[8] & ~PersonasMask) || (D[7] & ~D[8]) ||
            D[9] < -1 || D[9] > D[3] || D[10] < 0 || D[10] > 1000000000) return false;
        for (int I = 11; I <= 15; ++I) if (D[I] != 0 && D[I] != 1) return false;
        if (D[16] < 0 || D[16] > int(Final::Silencio) || D[17] < 0 || D[17] > int(Espacio::Horno)) return false;
        for (int I = 18; I <= 19; ++I) if (D[I] < 0 || D[I] > int(Ubicacion::Horno)) return false;
        Estado E;
        E.Dia = D[1]; E.Minuto = D[2]; E.Tiempo = D[3]; E.Hechos = D[4]; E.Leidos = D[5];
        E.Ovejas = D[6]; E.Testigos = D[7]; E.Saben = D[8]; E.InstanteIntrusion = D[9];
        E.Revision = D[10]; E.DeudaMartin = D[11]; E.DeudaElvira = D[12]; E.Pacto = D[13] != 0;
        E.Ramal = D[14] != 0; E.Ayudante = D[15] != 0; E.Resolucion = Final(D[16]);
        E.Escena = Espacio(D[17]); E.Sacos = {Ubicacion(D[18]), Ubicacion(D[19])};
        for (int I = 0; I < Personas; ++I) {
            E.Confianza[I] = D[20 + I];
            E.Enterados[I] = D[27 + I];
            E.Origen[I] = D[36 + I];
            if (E.Enterados[I] < 0 || E.Enterados[I] > E.Tiempo) return false;
            if (E.Confianza[I] < -10 || E.Confianza[I] > 10) return false;
        }
        // Cada eslabón remite a un contacto anterior por al menos 15 minutos. El descenso
        // estricto del instante excluye un ciclo y obliga a remontarse a un testigo directo.
        for (int I=0; I<Personas; ++I) {
            const int J=E.Origen[I];
            const bool Sabe=bool(E.Saben & (1<<I)), Vio=bool(E.Testigos & (1<<I));
            if (J < -1 || J >= Personas || Sabe!=(J>=0) || Vio!=(J==I)) return false;
            if (Vio && E.Enterados[I]!=E.InstanteIntrusion) return false;
            if (!Sabe && E.Enterados[I]!=0) return false;
            if (Sabe && !Vio && (!(E.Saben & (1<<J)) || E.Enterados[I]-E.Enterados[J]<15)) return false;
        }
        E.DiaDesenlace = D[43];
        E.DiaDevolucionTardia = D[44];
        if (E.Abierta() ? (E.DiaDesenlace!=0) :
            (E.DiaDesenlace< -1 || E.DiaDesenlace==0 || E.DiaDesenlace>=E.Dia)) return false;
        if (E.DiaDevolucionTardia<0 || E.DiaDevolucionTardia>E.Dia ||
            (E.DiaDevolucionTardia && (!E.DevueltaTarde() || E.DiaDevolucionTardia<2 ||
                                       E.DiaDevolucionTardia<=E.DiaDesenlace))) return false;
        E.Noche = D[34];
        E.LugaresDeNoche = D[35];
        if (E.Noche < -1 || E.Noche > E.Dia || (E.LugaresDeNoche & ~31)) return false;
        if (!E.Hay(Hecho::InspeccionPrevia) || E.Hay(Hecho::Intrusion) != (E.InstanteIntrusion >= 0)
            || (!E.Hay(Hecho::Intrusion) && E.Saben) || (E.Hay(Hecho::Permiso) && E.Hay(Hecho::Intrusion))
            || (E.Hay(Hecho::Testigo) && E.Ovejas != 7)
            || (E.Pacto && (!E.Hay(Hecho::Confesion) || E.Hay(Hecho::Reparar)))
            || (E.Ayudante && !E.Liberados()) || E.DeudaElvira != int(E.Liberados()) || E.DeudaMartin != int(!E.Liberados())
            || (E.Hay(Hecho::Reparar) && E.Resolucion != Final::Silencio)
            || (E.Hay(Hecho::Trabajo) && E.Resolucion!=Final::Publica && E.Resolucion!=Final::Privada)
            || (E.Cantidad(Ubicacion::Mula)>0 && !E.Hay(Hecho::MarcaCorral))
            || (!E.Abierta() && E.Dia < 2)) return false;
        if (E.Resolucion == Final::Publica) {
            if (E.Pacto || !E.Atribucion() || E.Cantidad(Ubicacion::Horno) != 2) return false;
        } else if (E.Resolucion == Final::Privada) {
            if (!E.Pacto || E.Cantidad(Ubicacion::Horno) != 2) return false;
        } else if ((!E.Liberados() && E.Cantidad(Ubicacion::Corral) != 2) ||
                   (E.Abierta() && E.Cantidad(Ubicacion::Horno) == 2)) return false;
        Destino = E;
        return true;
    }

    inline bool Recuperar(const std::int32_t* Datos,std::size_t Cantidad,Estado& Destino)
    {
        if (!Datos || !Cantidad) return false;
        Registro D{};
        const bool Anterior=Datos[0]==2 && Cantidad==43;
        if (!Anterior && (Datos[0]!=VersionPartida || Cantidad!=D.size())) return false;
        for (std::size_t I=0;I<Cantidad;++I) D[I]=Datos[I];
        if (Anterior)
        {
            // El registro anterior no fechaba la entrega. Aunque ambos sacos estén en
            // el horno, no se presume la recuperación ni se infiere una fecha.
            D[0]=VersionPartida;
            D[43]=D[16]==int(Final::Abierta) ? 0 : -1;
        }
        return Recuperar(D,Destino);
    }
}
