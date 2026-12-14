#pragma once
#include "Traslado.h"
#include "Oficios.h"

// Maniobra local alrededor de la albarda y del carro o mesa del pan.
// Nunca abre un recorrido urbano ni mueve la huella de un edificio.
namespace SepPorte
{
    struct Persona
    {
        P Pie{};
        double Radio=22.6;
        bool Primero=false;
        double Giro=0.;
    };
    // La carga sobre la albarda modifica tanto la altura del lomo como su
    // inclinación lateral. Se transfiere un solo saco y se conserva el otro.
    struct Lomo
    {
        Marco Base{};
        double Reloj=0.,Pendiente=0.;
        bool CargaOtra=false;
        int Saco=0;
        bool Activo=false;
        template<typename F>
        void Preparar(P Centro,double Giro,int I,bool Otra,double Instante,F Suelo)
        {
            const double M=Suelo(Avance(Centro,Giro,-35.)),D=Suelo(Avance(Centro,Giro,35.));
            Base={P{Centro.X,Centro.Y,.5*(M+D)},Q::Azimut(Giro)};
            Pendiente=std::atan2(D-M,70.);
            CargaOtra=Otra;
            Saco=I;
            Reloj=Instante;
            Activo=true;
        }
        Marco Pose(double Peso,double Dt) const
        {
            const double K=CargaOtra?1.:0.,DeltaPeso=(Saco?K-Peso:Peso-K);
            const double Altura=.6*std::sin((Reloj+Dt)*2.7)-1.8*(K+Peso);
            return Base.Componer({{0.,0.,Altura},Q::Cabeceo(Pendiente)*Q::Inclinar(.0255*DeltaPeso)});
        }
        Bulto Situar(double Peso,double Dt,int Numero) const
        {
            const double S=Numero?1.:-1.;
            const auto Asiento=SepOficio::EnMula(Numero);
            return {Pose(Peso,Dt).Componer({Asiento.Anclaje,
                Q::Cabeceo(.041)*Q::Azimut(S*Pi*.5)*Q::Inclinar(-.13*S)}),Asiento.Escala};
        }
    };
    struct Disposicion
    {
        bool Carga=false,OtroEnCorral=false;
        int Saco=0;
        Perfil Mula{},Mesa{};
        Bulto A{},B{};
        Lomo Apoyo{};
        std::vector<Persona> Gente;
        double Lado() const{return Saco?1.:-1.;}
        double Peso(const Camino& M,double T) const
        {
            return Carga?Fase(T,M.Deja-.227,M.Deja+.065):1.-Fase(T,Levantar,Levantar+.17);
        }
        double Respira(const Camino& M,double T) const{return .47*std::sin(Pi*T/M.Duracion);}
        Bulto EnSilla(const Camino& M,double T) const
        {
            const auto& Fija=Carga?B:A;
            if (!Apoyo.Activo) return Fija;
            const auto Inicial=Apoyo.Pose(Carga?0.:1.,0.);
            const auto Actual=Apoyo.Pose(Peso(M,T),Respira(M,T));
            return {Actual.Componer(Inicial.Inverso()).Componer(Fija.Base),Fija.Escala};
        }
        void Situar(bool Subir,int I,P Animal,double Yaw,P Puesto,Bulto EnAnimal,Bulto EnBase)
        {
            Carga=Subir;
            Saco=I;
            A=Carga?EnBase:EnAnimal;
            B=Carga?EnAnimal:EnBase;
            Mula={Animal,Yaw,39.,131.,93.1,179.};
            Mesa=Carga?Perfil{Puesto,Pi,75.,56.8,56.8,163.}:Perfil{Puesto,Pi,94.,52.,52.,218.};
        }
        bool Ocupa(P Punto,double R,bool IgnorarPrimero=false) const
        {
            if (Mula.Cerca(Punto,R) || Mesa.Cerca(Punto,R)) return true;
            for (const auto& O:Gente)
                if ((!O.Primero || !IgnorarPrimero) && Plano(Punto,O.Pie)<R+O.Radio) return true;
            return false;
        }
    };
    template<typename F>
    inline bool Trazar(const Disposicion& D,Camino& M,F Muros,bool Ancho)
    {
        M={};
        const auto Ocupa=[&](P V,double R){return D.Ocupa(V,R) || Muros(V,std::min(R,29.));};
        const auto Apoyar=[](P V,double Giro,double R)
        {
            return Apoyo{Avance(V,Giro,-R),Giro,R};
        };
        if (D.Saco<0 || D.Saco>1 || !(Plano(D.Mula.Centro,D.Mesa.Centro)<1100.)) return false;
        const double Perpendicular=D.Mula.Angulo-D.Lado()*.5*Pi;
        const P Albarda=D.Carga?D.B.Base.Pos:D.A.Base.Pos;
        const P Mesa=D.Carga?D.A.Base.Pos:D.B.Base.Pos;
        Apoyo EnMula=Apoyar(Albarda,Perpendicular,48.8);
        if (Ocupa(EnMula.Pie,25.))
        {
            const auto CostadoLibre=[&]()
            {
                for (double Radio:{26.7,24.1,21.6})
                for (double Angulo:{0.,.28,-.28,.51,-.51,.75,-.75})
                for (double Fondo:{47.8,43.2,39.,53.8})
                {
                    const auto Opcion=Apoyar(Albarda,Perpendicular+Angulo,Fondo);
                    if (!Ocupa(Opcion.Pie,Radio)) {EnMula=Opcion;return true;}
                }
                return false;
            };
            if (!CostadoLibre()) return false;
        }
        Apoyo EnMesa;
        if (D.Carga)
        {
            EnMesa=Apoyar(Mesa,0.,85.8);
            if (Ocupa(EnMesa.Pie,21.5)) EnMesa=Apoyar(Mesa,Pi,85.8);
        }
        else EnMesa=Apoyar(Mesa,D.Lado()*.5*Pi,55.9);
        if (Ocupa(EnMesa.Pie,21.3)) return false;
        M.Inicio=D.Carga?EnMesa:EnMula;
        M.Fin=D.Carga?EnMula:EnMesa;
        const P A=M.Inicio.Pie,B=M.Fin.Pie;
        if (!(Plano(A,B)<1400.)) return false;
        std::vector<P> Puntos={A,B};
        for (const auto& ApoyoBase:{M.Inicio,M.Fin})
        {
            const P V=Avance(ApoyoBase.Pie,ApoyoBase.Giro,-43.);
            Puntos.push_back(V);
            for (double L:{34.,-34.}) Puntos.push_back(V+Costado(ApoyoBase.Giro)*L);
        }
        // El saco requiere rodear la llanta antes del primer giro. En la
        // entrega se permite ampliar únicamente el arco por el puesto y la fila.
        for (const auto* Caja:{&D.Mula,&D.Mesa})
        {
            const auto& O=*Caja;
            for (double S:{-1.,1.}) for (double U:{-O.Trasera,O.Frente})
            {
                const double Sentido=U>0.?1.:-1.;
                const auto Esquina=[&](double X,double Y)
                {
                    Puntos.push_back(Avance(O.Centro,O.Angulo,U+Y*Sentido)+Costado(O.Angulo)*(S*(O.Ancho+X)));
                };
                if (Caja==&D.Mesa && D.Carga)
                {
                    Esquina(80.8,30.5);Esquina(65.1,63.8);Esquina(53.1,76.9);Esquina(9.3,79.);
                }
                else if (Caja==&D.Mesa && Ancho)
                {
                    Esquina(68.,35.);Esquina(53.,54.);Esquina(14.,69.4);
                }
                else
                {
                    Esquina(60.,26.);Esquina(40.,51.);Esquina(4.,66.);
                }
            }
        }
        for (const auto& V:D.Gente)
        {
            if (Plano(A,V.Pie)+Plano(B,V.Pie)>Plano(A,B)+360.) continue;
            for (int I=0;I<6;++I) Puntos.push_back(Avance(V.Pie,Pi*I/3.,Ancho?95.:88.));
        }
        if (Ancho) for (const auto& V:D.Gente)
        {
            if (Plano(A,V.Pie)+Plano(B,V.Pie)>Plano(A,B)+360.) continue;
            for (int I=0;I<8;++I) Puntos.push_back(Avance(V.Pie,Pi*(I+.5)/4.,112.5));
        }
        const int N=int(Puntos.size());
        for (const double Radio:{46.,32.8,23.9})
        {
            auto Tramo=[&](P Origen,P Meta)
            {
                const int Pasos=int(std::ceil(Plano(Origen,Meta)/11.2));
                for (int I=1;I<Pasos;++I)
                {
                    const P V=Mezclar(Origen,Meta,double(I)/Pasos);
                    const double R=std::min(Radio,21.3+.58*std::min(Plano(V,A),Plano(V,B)));
                    if (Ocupa(V,R)) return false;
                    if (D.Carga && D.Mesa.Cerca(V,std::min(67.4,R+24.8))) return false;
                    for (const auto& Vecino:D.Gente)
                        if (Plano(Vecino.Pie,V)<std::min(Ancho?86.4:66.3,(Ancho?39.5:33.3)+R)) return false;
                }
                return true;
            };
            constexpr double Inf=std::numeric_limits<double>::infinity();
            std::vector<double> Costes(N,Inf);
            std::vector<int> Prev(N,-1),Listo(N,0);
            Costes[0]=0.;
            for (int I=2;I<N;++I) Listo[I]=Ocupa(Puntos[I],Radio);
            for (int I=0;I<N;++I)
            {
                int K=-1;
                double Minimo=Inf;
                for (int J=0;J<N;++J)
                    if (!Listo[J] && Costes[J]<Minimo) {Minimo=Costes[J];K=J;}
                if (K<0 || K==1) break;
                Listo[K]=1;
                const double Anterior=Prev[K]<0?M.Inicio.Giro:Rumbo(Puntos[Prev[K]],Puntos[K]);
                for (int J=1;J<N;++J)
                {
                    if (Listo[J]) continue;
                    const double Giro=Rumbo(Puntos[K],Puntos[J]);
                    const double Coste=Minimo+Plano(Puntos[K],Puntos[J])+19.*std::abs(Delta(Giro-Anterior))+
                         (J==1?19.*std::abs(Delta(M.Fin.Giro-Giro)):0.)+7.;
                    if (Coste<Costes[J] && Tramo(Puntos[K],Puntos[J])) {Costes[J]=Coste;Prev[J]=K;}
                }
            }
            if (Prev[1]<0) continue;
            std::vector<P> Ruta;
            double Largo=0.;
            for (int J=1;J>=0;J=Prev[J])
            {
                if (!Ruta.empty()) Largo+=Plano(Ruta.back(),Puntos[J]);
                Ruta.push_back(Puntos[J]);
            }
            const double Precio=Costes[1]+(Radio>45.?0.:Radio>30.?126.:316.);
            if (M.Ruta.empty() || M.Coste>Precio)
            {
                std::reverse(Ruta.begin(),Ruta.end());
                M.Ruta=std::move(Ruta);
                M.Coste=Precio;
                M.Margen=Radio;
            }
            if (Largo<1.46*Plano(A,B)+45.) break;
        }
        // Un fallo de planificación no autoriza a atravesar la mesa o un muro.
        if (M.Ruta.empty()) return false;
        M.Pisar();
        return M.Duracion<=45.;
    }

    struct PasoLateral
    {
        double Inicio=0.,Fin=0.,Largo=0.,Atras=0.,Margen=0.;
        P A{},B{};
        static constexpr double Intervalo=1.28;
        bool Activo() const{return Largo>0.;}
        double Avanzar(double T) const
        {
            return Fase(T,Inicio,Inicio+Intervalo)*Fase(T,Fin,Fin-Intervalo);
        }
        P Ubicar(double T) const{return Mezclar(A,B,Avanzar(T));}
        P Bota(double T,int K) const
        {
            const double U=Avanzar(T);
            double H=0.,V=0.;
            for (int I=1-K;I<4;I+=2)
            {
                const double S=4.*U-I;
                V+=.5*Curva(S);
                if (S>0. && S<1.)
                {
                    const double W=std::sin(Pi*S);
                    H=6.4*W*W;
                }
            }
            return {-(V-U)*Atras,(V-U)*Largo,H};
        }
    };
    // Se mide el hueco disponible a partir de las posiciones efectivas. Si el
    // jugador ocupaba el sitio de un cliente, éste ya puede estar desplazado.
    template<typename F>
    inline PasoLateral Ceder(const Disposicion& D,const Camino& M,F Muros)
    {
        auto O=std::find_if(D.Gente.begin(),D.Gente.end(),[](auto K){return K.Primero;});
        if (D.Carga || O==D.Gente.end()) return {};
        const P A=O->Pie;
        const double Giro=O->Giro;
        struct Referencia {double T;P Pie,Saco;};
        std::vector<Referencia> Serie;
        const int N=int(std::ceil(24.*M.Marcha));
        double L=1.e7,H=-1.e7;
        for (int I=0;I<=N;++I)
        {
            const double T=Salida+I*M.Marcha/N;
            const auto K=M.Leer(T).Raiz;
            const P Pie=K.Pie,Saco=Avance(Pie,K.Giro,39.2);
            Serie.push_back({T,Pie,Saco});
            if (Plano(Pie,A)<83.5 || Plano(Saco,A)<76.) {L=std::min(L,T);H=T;}
        }
        PasoLateral R;
        R.A=A;
        R.Inicio=std::max(.07,L-R.Intervalo-.28);
        R.Fin=std::min(M.Duracion-.08,H+R.Intervalo+.25);
        if (R.Fin-R.Inicio<2.*R.Intervalo+.12) return {};
        for (const auto& U:{P{51.,7.,0.},P{57.,11.5,0.},P{46.,13.,0.},P{45.,0.,0.},P{37.,14.,0.}})
        {
            R.Largo=U.X;
            R.Atras=U.Y;
            R.B=Avance(A,Giro,-R.Atras)+Costado(Giro)*R.Largo;
            bool Libre=true;
            for (int I=0;I<=10;++I)
            {
                const P Pie=Mezclar(A,R.B,I*.1);
                if (Plano(Pie,D.Mula.Centro)<162. || Muros(Pie,34.5) || D.Ocupa(Pie,35.,true)) {Libre=false;break;}
            }
            if (!Libre) continue;
            R.Margen=1.e8;
            for (const auto& J:Serie)
            {
                const P Pos=R.Ubicar(J.T);
                R.Margen=std::min({R.Margen,Plano(Pos,J.Pie)-81.,Plano(Pos,J.Saco)-68.6});
            }
            if (R.Margen>=0.) return R;
        }
        return {};
    }
    template<typename F>
    inline bool Buscar(const Disposicion& D,Camino& M,F Muros)
    {
        const bool Hay=Trazar(D,M,Muros,false);
        if (!D.Carga && (!Hay || M.Margen<46.))
        {
            bool JuntoAFila=false;
            if (Hay) for (const auto& Punto:M.Ruta) for (const auto& Vecino:D.Gente)
                if (!Vecino.Primero && Plano(Punto,Vecino.Pie)<77.) JuntoAFila=true;
            if (!Hay || JuntoAFila || !Ceder(D,M,Muros).Activo())
            {
                Camino Amplio;
                if (Trazar(D,Amplio,Muros,true))
                {
                    M=std::move(Amplio);
                    return true;
                }
            }
        }
        return Hay;
    }
}
