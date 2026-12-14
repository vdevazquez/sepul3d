#pragma once
#include "EncuadrePorte.h"
#include "Flanco.h"
#include <array>

namespace SepPorte
{
    // Paso previo a levantar un saco. Cambiar la postura de la recua es una
    // opción del porte, nunca desplaza el puesto, un peatón o un edificio.
    struct Retirada
    {
        P Origen{},Destino{},Local{};
        int Trancos=0;
        double Duracion() const{return .87*Trancos;}
        bool Activa() const{return Trancos>0;}
        double Progreso(double T) const{return Activa()?Curva(T/Duracion()):1.;}
        P Centro(double T) const{return Mezclar(Origen,Destino,Progreso(T));}
        // Dos apoyos casi simultáneos producen un solo sonido en el centro.
        // Se compara el avance y no el índice de cuadro del dispositivo.
        unsigned Golpes(double Inicio,double Fin) const
        {
            if (!Activa() || Inicio>=Duracion() || Fin<=Inicio) return 0u;
            const double A=Trancos*Progreso(Inicio),B=Trancos*Progreso(Fin);
            unsigned Mascara=0u;
            for (int I=0;I<Trancos;++I)
            {
                if (A<I+.33 && B>=I+.33) Mascara|=1u;
                if (A<I+.665 && B>=I+.665) Mascara|=2u;
                if (A<I+1. && B>=I+1.) Mascara|=8u;
            }
            return Mascara;
        }
    };
    struct BordePatio
    {
        P Pie{};
        double Radio=0.,Largo=0.,Giro=0.;
        double Separacion(const SepGeo::EjeAnimal& E) const
        {
            if (!(Largo>0.)) return E.Hueco(Pie,Radio);
            // Los vehículos conservan su caja orientada. Se ensayan los
            // extremos y cuatro puntos interiores de cada eje del animal.
            double D=5.;
            for (int I=0;I<=5;++I)
            {
                const P W=Mezclar(E.Proximal,E.Distal,I/5.)-Pie;
                const double X=std::max(0.,std::abs(Producto(W,Frente(Giro)))-Largo);
                const double Y=std::max(0.,std::abs(Producto(W,Costado(Giro)))-Radio);
                D=std::min(D,std::hypot(X,Y)-E.Grosor);
            }
            return D;
        }
    };
    struct Patio
    {
        P Elvira{},Limite{};
        bool Laboratorio=true,Ramal=false,Auxilio=false;
        std::vector<BordePatio> Solidos;
    };
    template<typename F,typename G>
    inline bool Permitido(const Patio& R,P A,P B,double Giro,int N,const SepGeo::Linderos& Muros,F Suelo,G Escalera)
    {
        using E=SepGeo::EjeAnimal;
        const auto Tramo=[&](P V,P U,double H)
        {
            return Muros.Tramo({V,U,true,H},0.,R.Laboratorio,Suelo).Hay;
        };
        const auto Libre=[&](P V,double H)
        {
            const int K=int(std::ceil(Plano(B,V)/std::min(18.,H)));
            for (int J=1;J<=K;++J)
            {
                const P Pie=Mezclar(B,V,double(J)/K);
                if (Tramo(Pie,Pie,H)) return false;
            }
            return true;
        };
        if (N<1 || Plano(B,R.Limite)>=(R.Auxilio?597.5:439.) || !Libre(R.Limite,R.Auxilio?24.:9.)) return false;
        if (R.Ramal && (Plano(B,R.Elvira)>SepGeo::LongitudRamal || !Libre(R.Elvira,6.))) return false;
        // La mitad del paso más largo mide 82 cm. El índice de Linderos
        // admite tramos de hasta 1,4 m. Se barre todo el disco de la raíz.
        const P Mitad=Mezclar(A,B,.5);
        if (Tramo(A,Mitad,57.) || Tramo(Mitad,B,57.)) return false;
        const auto Cuerpo=[](const SepGeo::Cuello& PerfilMula,P O){
            return std::array<E,4>{PerfilMula,PerfilMula.Grupa,PerfilMula.Flanco,E{O,O,true,57.}};
        };
        const auto Pared=[&](const E& Parte)
        {
            const auto Tope=Muros.Tramo(Parte,7.5,R.Laboratorio,Suelo);
            return Tope.Hay?Tope.Holgura:7.5;
        };
        const auto Inicial=SepGeo::Testera({A,Giro},Suelo);
        const auto Partes=Cuerpo(Inicial,A);
        const double Paso=std::min(2.,Inicial.Despeje(R.Elvira));
        double Linde=1.6;
        for (const auto& Parte:Partes) Linde=std::min(Linde,Pared(Parte));
        struct Cercano {const BordePatio* Pieza;double Margen;};
        std::vector<Cercano> Piezas;
        for (const auto& O:R.Solidos) if (Plano(O.Pie,A)<540.)
        {
            double Margen=1.6;
            for (const auto& Parte:Partes) Margen=std::min(Margen,O.Separacion(Parte));
            Piezas.push_back({&O,Margen});
        }
        // Al deshacer un contacto previo se admite únicamente salir. El
        // último apoyo debe liberar completamente los cuatro volúmenes.
        for (int I=N;I>=1;--I)
        {
            const P O=Mezclar(A,B,double(I)/N);
            const auto PerfilMula=SepGeo::Testera({O,Giro},Suelo);
            if (Escalera(O) || PerfilMula.Despeje(R.Elvira)<(I==N?.8:Paso-.2)) return false;
            const auto Ejes=Cuerpo(PerfilMula,O);
            for (const auto& Eje:Ejes) if (Pared(Eje)<(I==N?0.:Linde-.2)) return false;
            for (const auto& J:Piezas)
            {
                const auto& K=*J.Pieza;
                if (Plano(K.Pie,O)>K.Largo+K.Radio+207.) continue;
                for (const auto& Eje:Ejes) if (K.Separacion(Eje)<(I==N?0.:J.Margen-.2)) return false;
            }
        }
        return true;
    }
    template<typename F,typename G>
    inline bool Holgado(const Disposicion& D,const Camino& M,F Suelo,G Muro)
    {
        const auto& R=D.Carga?M.Fin:M.Inicio;
        if (R.Fondo!=48.8 || std::abs(Suelo(R.Pie)-Suelo(D.Mula.Centro))>=29.3) return false;
        if (D.Carga) return !D.Ocupa(R.Pie,24.6) && !Muro(R.Pie,24.6);
        if (Plano(M.Fin.Pie,D.Mula.Centro)<=149.) return false;
        for (const auto& O:D.Gente) if (Plano(O.Pie,R.Pie)<=76.) return false;
        return true;
    }

    // Los candidatos se prueban sobre copias. No se toca la partida mientras
    // se buscan un nuevo apoyo de la mula y un recorrido válido de Elvira.
    struct DestinoLibre {bool operator()(P) const{return true;}};
    template<typename F,typename G,typename H,typename J=DestinoLibre>
    inline bool PrepararPatio(Disposicion& D,Camino& M,Retirada& SalidaMula,const Patio& R,
                              const SepGeo::Linderos& Muros,F Suelo,G Escalera,H Bloqueo,J Admitir={})
    {
        SalidaMula={};
        const bool Hay=Buscar(D,M,Bloqueo);
        const P Base=D.Mesa.Centro,A=D.Mula.Centro;
        if (Hay && !(D.Carga && Plano(A,Base)<206.) && M.Margen>=32.8 && Holgado(D,M,Suelo,Bloqueo)) return true;
        if (!D.Apoyo.Activo) return Hay;
        const double Lado=D.Lado(),Giro=D.Mula.Angulo;
        const P Puerta=Base+(D.Carga?P{-100.,-Lado*25.3,0.}:P{9.,-Lado*114.,0.});
        const double Radial=Rumbo(Base,A),Alejar=Rumbo(Puerta,A);
        struct Opcion {P Pie;double Precio;int Trancos;};
        std::vector<Opcion> Lista;
        for (int I=1;I<=4;++I)
        {
            for (double Angulo:{Radial,Alejar,Giro+Pi,Giro+Pi*.5,Giro-Pi*.5,Radial+.453,
                 Radial-.453,Alejar+.38,Alejar-.38,Giro,Radial+1.02,Radial-1.02})
            {
                const P Pie=Avance(A,Angulo,41.*I);
                const double Distancia=Plano(Base,Pie),Poste=Plano(Puerta,Pie);
                if (Distancia<(D.Carga?245.:175.) || Poste<(D.Carga?169.:154.)) continue;
                const double Precio=41.*I+6.*std::abs(std::sin(Angulo-Giro))
                   -.08*std::min(260.,Poste)-.04*std::min(269.,Distancia);
                Lista.push_back({Pie,Precio,I});
            }
        }
        std::stable_sort(Lista.begin(),Lista.end(),[](auto U,auto V){return U.Precio<V.Precio;});
        for (const auto& O:Lista)
        {
            const int N=int(std::ceil(O.Trancos*41./6.5));
            if (!Permitido(R,A,O.Pie,Giro,N,Muros,Suelo,Escalera)) continue;
            Disposicion Prueba=D;
            Camino Ruta;
            P B=O.Pie;
            B.Z=Suelo(B);
            if (!Admitir(B)) continue;
            Prueba.Apoyo.Preparar(B,Giro,D.Saco,D.Apoyo.CargaOtra,D.Apoyo.Reloj,Suelo);
            Prueba.Situar(D.Carga,D.Saco,B,Giro,Base,
                Prueba.Apoyo.Situar(D.Carga?0.:1.,0.,D.Saco),D.Carga?D.A:D.B);
            if (!Buscar(Prueba,Ruta,Bloqueo) || Ruta.Margen<32.8 || !Holgado(Prueba,Ruta,Suelo,Bloqueo)) continue;
            D=std::move(Prueba);
            M=std::move(Ruta);
            SalidaMula={A,B,{Producto(B-A,Frente(Giro)),Producto(B-A,Costado(Giro)),0.},O.Trancos};
            return true;
        }
        return Hay;
    }

    template<typename F,typename G,typename H>
    inline PlanoCamara PlanoRetirada(const Retirada& R,const Disposicion& D,double Aspecto,double RumboInicial,
                                    F Suelo,G Vista,H Muro)
    {
        const double Giro=D.Mula.Angulo;
        P Centro=Avance(Mezclar(R.Origen,R.Destino,.5),Giro,17.8);
        Centro.Z=Suelo(Centro)+108.5;
        const double Largo=std::max(343.,225./std::max(.36,Aspecto));
        double Mejor=1.e30;
        PlanoCamara TomaFija{};
        for (int I=0;I<24;++I)
        {
            const double Azimut=Giro+Pi*I/12.;
            const P Ideal=Avance(Centro,Azimut,Largo)+Vertical*124.6;
            const double U=Encuadre::PasoLibre(Centro,Ideal,Suelo,Vista);
            const P Ojo=Mezclar(Centro,Ideal,U);
            double Precio=std::abs(std::cos(Azimut-Giro))+.7*std::abs(Delta(Azimut-(RumboInicial+Pi)))+160.*(1.-U);
            if (Muro(Ojo,19.)) Precio+=200.;
            for (const P& Extremo:{R.Origen,R.Destino})
            {
                const double H0=Suelo(Extremo);
                for (P J:{P{0.,0.,104.},P{108.,0.,173.},P{-63.,0.,118.}})
                {
                    P Pie=Avance(Extremo,Giro,J.X);
                    Pie.Z=H0+J.Z;
                    if (Encuadre::PasoLibre(Pie,Ojo,Suelo,Vista)<.99) Precio+=18.;
                    for (double T=.16;T<1.;T+=.12)
                    {
                        const P K=Mezclar(Pie,Ojo,T);
                        const bool Mesa=K.Z<=D.Mesa.Centro.Z+D.Mesa.Alto && D.Mesa.Cerca(K,14.);
                        if (Mesa || std::any_of(D.Gente.begin(),D.Gente.end(),[&](auto& L){return Plano(L.Pie,K)<28.;}))
                        {
                            Precio+=3.;
                            break;
                        }
                    }
                }
            }
            if (Precio<Mejor) {TomaFija={Ojo,Centro,U};Mejor=Precio;}
        }
        return TomaFija;
    }
}
