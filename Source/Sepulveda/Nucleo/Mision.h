#pragma once
#include <array>
#include <cstddef>
#include <cstdint>

// Reducer portable. El motor localiza nombres, elige interlocutor y mide visibilidad y distancias.
// Nunca se escriben los bits de Hecho desde un actor. Cada orden se valida al aplicarla.
namespace Sep
{
    enum class Sitio : int {
        Ines, Domingo, Sancha, Martin, Yusuf, Lope, Sol,
        Mula, Grano, Corral, Cuenta, Oveja1, Oveja2, Oveja3, Huellas, Descanso, Escena, Total
    };
    constexpr int Personas = 7;
    constexpr int Lugares = static_cast<int>(Sitio::Total);
    constexpr int Id(Sitio S) { return static_cast<int>(S); }
    constexpr bool Persona(Sitio S) { return Id(S) >= 0 && Id(S) < Personas; }
    constexpr int Mascara(Sitio S) { return Persona(S) ? 1 << Id(S) : 0; }
    enum class Ubicacion : int { Corral, Mula, Horno };
    enum class Final : int { Abierta, Publica, Privada, Silencio };
    enum class Espacio : int { Calle, Molino, Horno };
    enum class Acto : int {
        Ocho, LeerOcho, Horno, DescargarS1, DescargarS2, Recuperar, Seis, LeerSeis,
        Molino, Admitir, Aro, Reparacion, Ayuda, Testigo, Reunir, Permiso, Confesion, Reparar,
        Intrusion, Marca, CargarS1, CargarS2, Rastro, Cubierta, Tomar, Soltar, Seguir,
        Trato, Pacto, Acusar, Queja, Callar, Noche, Amanecer, Volver, Comparar, PedirAyuda,
        Aceptar, Total
    };
    enum class Hecho : int {
        Ocho, Seis, MarcaCorral, Testigo, Confesion, AroAusente, Reparacion, InspeccionPrevia,
        Rastro, Cubierta, Huellas, Permiso, Intrusion, Ayuda, Trato, Comparacion, Admitir,
        CulpaRechazada, Reparar, Trabajo, VisitaNocturna, Total
    };
    constexpr int Bit(Hecho H) { return 1 << static_cast<int>(H); }
    struct Contexto {
        bool MulaCerca = false;
        int Testigos = 0;    // Bit por persona en el momento de la intrusión.
        bool Disponible = true;
    };
    enum class Anticipo : int { Ofrecido, Disponible, Cobrado, PortePerdido, Cancelado };
    struct Estado {
        int Dia = 1;
        int Minuto = 540;
        int Tiempo = 0;
        int Hechos = Bit(Hecho::InspeccionPrevia);
        int Leidos = 0;
        int Ovejas = 0;
        int Testigos = 0;
        int Saben = 0;
        int InstanteIntrusion = -1;
        int Noche = -1;
        int LugaresDeNoche = 0;
        std::array<int, Personas> Enterados{}; // Instante individual para evitar cadenas simultáneas.
        std::array<int, Personas> Origen{-1,-1,-1,-1,-1,-1,-1}; // -1 sin noticia, el propio ID para un testigo.
        int Revision = 0;
        // Fechas de jornada. 0 si no consta. −1 en desenlaces importados sin fecha de decisión.
        int DiaDesenlace = 0;
        int DiaDevolucionTardia = 0;
        int DeudaMartin = 1;
        int DeudaElvira = 0;
        bool Pacto = false;
        bool Ramal = false;
        bool Ayudante = false;
        Final Resolucion = Final::Abierta;
        Espacio Escena = Espacio::Calle;
        std::array<Ubicacion, 2> Sacos{Ubicacion::Corral, Ubicacion::Corral}; // S1, S2
        std::array<int, Personas> Confianza{};

        bool Hay(Hecho H) const { return (Hechos & Bit(H)) != 0; }
        bool Atribucion() const {
            return Hay(Hecho::Ocho) && Hay(Hecho::Seis) && Hay(Hecho::MarcaCorral)
                && (Hay(Hecho::Testigo) || Hay(Hecho::Confesion));
        }
        int Cantidad(Ubicacion Donde) const { return int(Sacos[0] == Donde) + int(Sacos[1] == Donde); }
        bool Abierta() const { return Resolucion == Final::Abierta; }
        bool EsNoche() const { return Minuto < 360 || Minuto >= 1200; }
        bool Liberados() const { return Pacto || Hay(Hecho::Reparar); }
        bool Permiso() const { return Hay(Hecho::Permiso) || Liberados(); }
        bool TrabajoMartin() const { return Resolucion != Final::Publica; }
        bool ClienteSancha() const { return Resolucion != Final::Publica || !Hay(Hecho::Testigo); }
        Anticipo Adelanto() const {
            if (Resolucion==Final::Silencio) return Anticipo::Cancelado;
            if (Resolucion==Final::Privada) return Anticipo::PortePerdido;
            if (Resolucion==Final::Publica) return Hay(Hecho::Trabajo) ? Anticipo::Cobrado : Anticipo::Disponible;
            return Anticipo::Ofrecido;
        }
        bool DevueltaTarde() const {
            return Resolucion==Final::Silencio && Hay(Hecho::Reparar) && Cantidad(Ubicacion::Horno)==2;
        }
        bool RecuperacionParcial() const {
            return DevueltaTarde() && DiaDevolucionTardia>0 && Dia>DiaDevolucionTardia;
        }
        bool Demora() const { return Dia>1 && Abierta() && !Pacto; }
        int Turno(int Columna) const {
            constexpr int T[4][4] = {{5,3,360,1140},{14,1,360,1080},{12,2,420,1020},{3,7,510,660}};
            constexpr int Recuperacion[4]={8,4,450,840};
            if (RecuperacionParcial()) return Recuperacion[Columna];
            if (Columna < 2 && Demora()) return 4;
            return T[int(Resolucion)][Columna];
        }
        bool HornoAbierto() const { return Minuto >= AbreHorno() && Minuto < CierraHorno(); }
        int Pan() const { return HornoAbierto() ? Turno(0) : 0; }
        int Cola() const { return HornoAbierto() ? Turno(1) : 0; }
        int AbreHorno() const { return Turno(2); }
        int CierraHorno() const { return Turno(3); }
        bool Presente(Sitio S, int Abre, int Cierra) const {
            if (S==Sitio::Ines) return HornoAbierto();
            if (S==Sitio::Martin && !TrabajoMartin()) return Minuto >= 480 && Minuto < 660;
            return Minuto >= Abre && Minuto < Cierra;
        }
        static int Zona(Sitio S) {
            switch (S) {
                case Sitio::Ines: case Sitio::Grano: case Sitio::Mula: return 1;
                case Sitio::Sol: case Sitio::Huellas: case Sitio::Martin: case Sitio::Corral: return 2;
                case Sitio::Domingo: case Sitio::Cuenta: case Sitio::Yusuf: return 4;
                case Sitio::Lope: return 8;
                default: return 16;
            }
        }
        bool RecuerdaNoche(Sitio S) const {
            return Noche+1 == Dia && Minuto<720 && (LugaresDeNoche & Zona(S));
        }
    };

    // El reloj continúa en la calle. El pacto, cargas y visitas se conservan hasta el alba.
    inline void Avanzar(Estado& E, int Minutos) {
        if (Minutos <= 0 || Minutos > 1440) return;
        E.Minuto += Minutos;
        if (E.Minuto >= 1440) { E.Minuto -= 1440; ++E.Dia; }
        if (E.Tiempo < 1000000000) E.Tiempo += Minutos;
    }
    inline constexpr double MinutosPorSegundo = .47;
    // La fracción se serializa con la posición de Elvira. El menú detiene las actualizaciones.
    inline void Reloj(Estado& E, double& Fraccion, double Segundos, bool EnMenu) {
        if (EnMenu || E.Escena != Espacio::Calle || !(Segundos > 0 && Segundos <= 1440)
            || !(Fraccion >= 0 && Fraccion < 1)) return;
        Fraccion += Segundos*MinutosPorSegundo;
        const int Pasan = static_cast<int>(Fraccion + 1.e-10);
        if (!Pasan) return;
        Fraccion = Fraccion < Pasan ? 0. : Fraccion-Pasan;
        Avanzar(E,Pasan);
    }
    inline void Amanecer(Estado& E) {
        Avanzar(E, 1440 - E.Minuto);
        Avanzar(E, 540);
        E.Escena = Espacio::Calle;
        E.Ramal = false;
    }
    inline bool Conversar(Estado& E, Sitio Emisor, Sitio Receptor, bool Contacto) {
        const int M = Mascara(Receptor);
        if (E.Escena!=Espacio::Calle || !Contacto || !M || !(E.Saben & Mascara(Emisor)) || (E.Saben & M)
            || E.InstanteIntrusion < 0 || E.Tiempo - E.Enterados[Id(Emisor)] < 15) return false;
        E.Saben |= M;
        E.Enterados[Id(Receptor)] = E.Tiempo;
        E.Origen[Id(Receptor)] = Id(Emisor);
        --E.Confianza[Id(Receptor)];
        ++E.Revision;
        return true;
    }

    inline bool Permite(const Estado& E, Sitio S, Acto A, Contexto C = {}) {
        using H = Hecho;
        using U = Ubicacion;
        const bool EnEscena = E.Escena != Espacio::Calle;
        if (EnEscena != (S == Sitio::Escena)) return false;
        if (!C.Disponible && Persona(S) && !(S == Sitio::Ines &&
            (A==Acto::Ocho || A==Acto::DescargarS1 || A==Acto::DescargarS2 || A==Acto::Recuperar ||
             A==Acto::PedirAyuda || A==Acto::Comparar))) return false;
        const bool Libre = E.Abierta() && !E.Pacto;
        const bool HayBultos = E.Cantidad(U::Corral)>0;
        const bool PuedeTransportar = E.Liberados() && ((S==Sitio::Ines && E.Cantidad(U::Mula)) ||
                                      (S==Sitio::Corral && HayBultos));
        switch (A) {
            case Acto::Ocho:
                return !E.Hay(H::Ocho) && (S == Sitio::Ines || E.Escena == Espacio::Horno);
            case Acto::LeerOcho: return S == Sitio::Ines && !E.Hay(H::Ocho);
            case Acto::Horno: return S == Sitio::Ines;
            case Acto::DescargarS1:
            case Acto::DescargarS2:
                return S == Sitio::Ines && C.MulaCerca && E.Liberados() && E.Sacos[A == Acto::DescargarS1 ? 0 : 1] == U::Mula;
            case Acto::Recuperar: return S == Sitio::Descanso ||
                        (PuedeTransportar && (!E.Ayudante || !C.MulaCerca) && (!E.Ramal || !C.MulaCerca));
            case Acto::Seis:
                return !E.Hay(H::Seis) && (S == Sitio::Domingo || S == Sitio::Cuenta || E.Escena == Espacio::Molino);
            case Acto::LeerSeis: return S == Sitio::Domingo && !E.Hay(H::Seis);
            case Acto::Molino: return S == Sitio::Cuenta || S == Sitio::Domingo;
            case Acto::Admitir: return S == Sitio::Domingo && E.Hay(H::AroAusente) && !E.Hay(H::Admitir);
            case Acto::Aro: return !E.Hay(H::AroAusente) && (S == Sitio::Cuenta || E.Escena == Espacio::Molino);
            case Acto::Reparacion: return (S == Sitio::Yusuf || E.Escena == Espacio::Molino) && !E.Hay(H::Reparacion);
            case Acto::Ayuda: return Libre && S == Sitio::Sancha && E.Ovejas!=7 && !E.Hay(H::Ayuda);
            case Acto::Testigo: return Libre && S == Sitio::Sancha && !E.Hay(H::Testigo) && E.Ovejas == 7;
            case Acto::Reunir:
                return Id(S) >= Id(Sitio::Oveja1) && Id(S) <= Id(Sitio::Oveja3)
                    && !(E.Ovejas & (1 << (Id(S)-Id(Sitio::Oveja1))));
            case Acto::Permiso: return S == Sitio::Martin && HayBultos && !E.Permiso() && !E.Hay(H::Intrusion);
            case Acto::Confesion:
                return Libre && S == Sitio::Martin && !E.Hay(H::Confesion) && (E.Hay(H::Testigo) || E.Hay(H::MarcaCorral));
            case Acto::Reparar:
                return S == Sitio::Martin && E.Resolucion == Final::Silencio && !E.Hay(H::Reparar);
            case Acto::Intrusion: return S == Sitio::Corral && HayBultos && !E.Permiso() && !E.Hay(H::Intrusion);
            case Acto::Marca:
                return S == Sitio::Corral && HayBultos && !E.Hay(H::MarcaCorral) && (E.Permiso() || E.Hay(H::Intrusion));
            case Acto::CargarS1:
            case Acto::CargarS2:
                return S == Sitio::Corral && C.MulaCerca && E.Liberados() && E.Sacos[A == Acto::CargarS1 ? 0 : 1] == U::Corral;
            case Acto::Rastro: return S == Sitio::Grano && !E.Hay(H::Rastro);
            case Acto::Cubierta: return S == Sitio::Mula && !E.Hay(H::Cubierta);
            case Acto::Tomar: return S == Sitio::Mula && !E.Ramal;
            case Acto::Soltar: return S == Sitio::Mula && E.Ramal;
            case Acto::Seguir: return S == Sitio::Huellas && !E.Hay(H::Huellas);
            case Acto::Trato: return Libre && S == Sitio::Sol && !E.Hay(H::Trato);
            case Acto::Pacto: return Libre && S == Sitio::Sol && E.Hay(H::Confesion);
            case Acto::Acusar: return Libre && S == Sitio::Lope && E.Hay(H::AroAusente) && !E.Hay(H::CulpaRechazada);
            case Acto::Queja:
                return S == Sitio::Lope && Libre && E.Atribucion() && E.Cantidad(U::Corral) == 2;
            case Acto::Callar: return (S == Sitio::Lope || S == Sitio::Descanso) && Libre;
            case Acto::Noche: return S == Sitio::Descanso && E.Minuto<1260;
            case Acto::Amanecer: return S == Sitio::Descanso;
            case Acto::Volver: return EnEscena;
            case Acto::Comparar:
                return (S == Sitio::Cuenta || S == Sitio::Ines || S == Sitio::Domingo || EnEscena)
                    && E.Hay(H::Ocho) && E.Hay(H::Seis) && !E.Hay(H::Comparacion);
            case Acto::PedirAyuda: return (S == Sitio::Descanso || PuedeTransportar) && E.Liberados() && !E.Ayudante && E.Cantidad(U::Horno) < 2;
            case Acto::Aceptar:
                return !E.Hay(H::Trabajo) && ((S == Sitio::Ines && E.Resolucion == Final::Publica)
                    || (S == Sitio::Sol && E.Resolucion == Final::Privada));
            default: return false;
        }
    }

    inline bool Aplicar(Estado& E, Sitio S, Acto A, Contexto C = {}) {
        using H = Hecho;
        using U = Ubicacion;
        if (!Permite(E, S, A, C)) return false;
        ++E.Revision;
        const auto Anotar = [&](H Hito) { E.Hechos |= Bit(Hito); };
        if (E.EsNoche() && S != Sitio::Descanso && E.Escena==Espacio::Calle) {
            Anotar(H::VisitaNocturna);
            const int DiaNoche = E.Dia - int(E.Minuto<360);
            if (E.Noche != DiaNoche) E.LugaresDeNoche = 0;
            E.Noche = DiaNoche;
            E.LugaresDeNoche |= Estado::Zona(S);
        }
        switch (A) {
            case Acto::Ocho: Anotar(H::Ocho); E.Leidos |= Bit(H::Ocho); break;
            case Acto::LeerOcho: Anotar(H::Ocho); break;
            case Acto::Horno: E.Escena = Espacio::Horno; break;
            case Acto::DescargarS1:
            case Acto::DescargarS2:
                E.Sacos[A == Acto::DescargarS1 ? 0 : 1] = U::Horno;
                if (E.DevueltaTarde()) E.DiaDevolucionTardia=E.Dia;
                if (E.Cantidad(U::Horno) == 2 && E.Abierta()) {
                    E.DiaDesenlace=E.Dia;
                    E.Resolucion = Final::Privada;
                    ++E.Confianza[Id(Sitio::Ines)];
                    Amanecer(E);
                }
                break;
            case Acto::Recuperar: E.Ramal = true; break;
            case Acto::Seis: Anotar(H::Seis); E.Leidos |= Bit(H::Seis); break;
            case Acto::LeerSeis: Anotar(H::Seis); break;
            case Acto::Molino: E.Escena = Espacio::Molino; break;
            case Acto::Admitir: Anotar(H::Admitir); break;
            case Acto::Aro: Anotar(H::AroAusente); break;
            case Acto::Reparacion: Anotar(H::Reparacion); break;
            case Acto::Ayuda: Anotar(H::Ayuda); break;
            case Acto::Testigo: Anotar(H::Testigo); ++E.Confianza[Id(Sitio::Sancha)]; break;
            case Acto::Reunir: E.Ovejas |= 1 << (Id(S) - Id(Sitio::Oveja1)); break;
            case Acto::Permiso: Anotar(H::Permiso); break;
            case Acto::Confesion: Anotar(H::Confesion); break;
            case Acto::Intrusion:
                Anotar(H::Intrusion);
                E.Testigos = E.Saben = C.Testigos & ((1 << Personas) - 1);
                E.InstanteIntrusion = E.Tiempo;
                for (int I = 0; I < Personas; ++I) if (E.Testigos & (1 << I)) {
                    --E.Confianza[I];
                    E.Enterados[I] = E.Tiempo;
                    E.Origen[I] = I;
                }
                break;
            case Acto::Marca: Anotar(H::MarcaCorral); break;
            case Acto::CargarS1:
            case Acto::CargarS2: Anotar(H::MarcaCorral); E.Sacos[A == Acto::CargarS1 ? 0 : 1] = U::Mula; break;
            case Acto::Rastro: Anotar(H::Rastro); break;
            case Acto::Cubierta: Anotar(H::Cubierta); break;
            case Acto::Tomar: E.Ramal = true; break;
            case Acto::Soltar: E.Ramal = false; break;
            case Acto::Seguir: Anotar(H::Huellas); break;
            case Acto::Trato: Anotar(H::Trato); break;
            case Acto::Reparar:
            case Acto::Pacto:
                if (A==Acto::Reparar) Anotar(H::Reparar);
                E.Pacto = A==Acto::Pacto;
                ++E.Confianza[Id(Sitio::Martin)];
                E.DeudaMartin = 0;
                E.DeudaElvira = 1;
                ++E.Confianza[Id(Sitio::Sol)];
                break;
            case Acto::Acusar: Anotar(H::CulpaRechazada); break;
            case Acto::Queja:
                E.Sacos = {U::Horno, U::Horno};
                E.DiaDesenlace=E.Dia;
                E.Resolucion = Final::Publica;
                ++E.Confianza[Id(Sitio::Ines)];
                E.Confianza[Id(Sitio::Martin)] -= 2;
                ++E.Confianza[Id(Sitio::Lope)];
                if (E.Hay(H::Testigo)) --E.Confianza[Id(Sitio::Sancha)];
                Amanecer(E);
                break;
            case Acto::Callar:
                E.DiaDesenlace=E.Dia;
                E.Resolucion = Final::Silencio;
                --E.Confianza[Id(Sitio::Ines)];
                ++E.Confianza[Id(Sitio::Martin)];
                Amanecer(E);
                break;
            case Acto::Noche: Avanzar(E, 1260 - E.Minuto); E.Ramal = false; break;
            case Acto::Amanecer:
                if (E.Minuto < 540) { Avanzar(E, 540-E.Minuto); E.Ramal = false; }
                else Amanecer(E);
                break;
            case Acto::Volver: E.Escena = Espacio::Calle; break;
            case Acto::Comparar: Anotar(H::Comparacion); break;
            case Acto::PedirAyuda: E.Ayudante = true; E.Ramal = true; break;
            case Acto::Aceptar: Anotar(H::Trabajo); break;
            default: return false;
        }
        return true;
    }
}
