#pragma once
#include "Calzado.h"
#include "Rodeo.h"
#include "Animacion.h"
#include "MangasPorte.h"

// Pose del porte. Pivotes originales de las mallas, en centímetros locales.
// La pierna se calcula desde la huella plantada hacia la cadera. Los brazos
// alcanzan la tela con dos segmentos rígidos y el codo hacia fuera y atrás.
namespace SepPorte
{
    #include "Reposo.inl"
    constexpr double Femur=40.1;
    constexpr P InteriorMano{.8,0.,-28.7};

    struct Cara {P A{},B{},C{};};
    struct Superficie
    {
        std::vector<Cara> Caras;
        bool Incluir(const SepGeo::Visual& M,unsigned Inicio,unsigned N)
        {
            if (Inicio>=M.N || !N || N>M.N-Inicio) return false;
            Caras.clear();
            const auto Dentro=[&](unsigned I){return I>=Inicio && I<Inicio+N;};
            for (unsigned I=0;I<M.Tri;++I)
            {
                const auto A=M.Indice(3*I),B=M.Indice(3*I+1),C=M.Indice(3*I+2);
                if (!Dentro(A)) continue;
                if (!Dentro(B) || !Dentro(C)) return false;
                Caras.push_back({M.Vertice(A).P,M.Vertice(B).P,M.Vertice(C).P});
            }
            return !Caras.empty();
        }
        // El parámetro de la semirrecta se mide en cm en el mundo. Al
        // consultar una malla escalada no se renormaliza la dirección local.
        double Cortar(P A,P B) const
        {
            double T=1.e7;
            for (const auto& K:Caras)
            {
                const P U=K.B-K.A,V=K.C-K.A,N=Cruz(B,V);
                const double D=Producto(U,N);
                if (std::abs(D)<1.e-10) continue;
                const P W=A-K.A;
                const double I=Producto(W,N)/D;
                if (I<0. || I>1.) continue;
                const P R=Cruz(W,U);
                const double J=Producto(B,R)/D;
                if (J<0. || I+J>1.) continue;
                const double S=Producto(V,R)/D;
                if (S>=0.) T=std::min(T,S);
            }
            return T;
        }
    };
    struct Figura
    {
        Superficie Mano[2],Tela;
        P Suela[2][12]{};
        bool Preparar(const SepGeo::Ciclo& C,const SepGeo::Visual& Elvira,const SepGeo::Visual& Saco)
        {
            if (Elvira.Parte!=15 || C.Modelo!=15 || C.N!=Elvira.N ||
                C.Partes<11 || C.N-C.Inicio(10)!=Cantidades[10] || (Saco.Parte!=20 && Saco.Parte!=21)) return false;
            // Los pliegues de la saya se subdividen para los ciclos de marcha.
            for (unsigned I=0;I<10;++I) if (C.Cantidad(I)!=Cantidades[I]) return false;
            for (int I=0;I<2;++I)
            {
                const auto B=7+I*2;
                // La prenda puesta sustituye las dos piezas de FIG1 del brazo.
                auto& Caras=Mano[I].Caras;
                Caras.clear();
                const unsigned Inicio=I*Prenda::PorLado+Prenda::Manga;
                const auto Dentro=[&](unsigned K){return K>=Inicio && K<Inicio+Prenda::Mano;};
                for (unsigned J=0;J<Prenda::Indices;J+=3)
                {
                    const auto* Indice=Prenda::Triangulos+J;
                    if (!Dentro(Indice[0])) continue;
                    if (!Dentro(Indice[1]) || !Dentro(Indice[2])) return false;
                    Caras.push_back({Prenda::Puntadas[Indice[0]].Local,Prenda::Puntadas[Indice[1]].Local,
                                     Prenda::Puntadas[Indice[2]].Local});
                }
                if (Caras.size()!=708) return false;
                for (int J=0;J<12;++J)
                {
                    Suela[I][J]=Reposo[B].Local(Elvira.Vertice(C.Inicio(B)+J).P);
                    if (std::abs(Suela[I][J].Z)>.01) return false;
                }
            }
            return Tela.Incluir(Saco,0,Saco.N);
        }
    };

    inline Bulto Llevar(const Disposicion& D,const Camino& M,const Postura& H,double T,P Pie)
    {
        const double Aire=Fase(T,Levantar,Salida)-Fase(T,M.Llegada,M.Deja);
        const double Subir=D.Carga?0.:Fase(T,M.Llegada-1.61,M.Llegada-.827);
        const P Adelante=Avance(Pie,H.Raiz.Giro,39.9+2.2*Subir)+Costado(H.Raiz.Giro)*(1.9*H.Vaiven);
        const Q Giro=Q::Azimut(H.Raiz.Giro-Pi)*Q::Cabeceo(-.066)*
                     Q::Azimut(-.018*H.Vaiven)*Q::Inclinar(.036*H.Vaiven);
        const double U=T<Salida?Fase(T,Levantar+.183,Salida):1.-Fase(T,M.Llegada,M.Deja-.19);
        const auto Ancla=((T<Salida)!=D.Carga)?D.EnSilla(M,T):(D.Carga?D.A:D.B);
        Bulto S;
        S.Base.Pos=Mezclar(Ancla.Base.Pos,Adelante,U);
        S.Base.Pos.Z=Mezclar(Ancla.Base.Pos.Z,Pie.Z+83.2+H.Bote+.4*std::sin(10.*T)+22.9*Subir,Aire)
                    +16.2*std::sin(Pi*Aire);
        S.Base.Giro=Q::Interpolar(Ancla.Base.Giro,Giro,U);
        S.Escala=Mezclar(Ancla.Escala,P{.972,.978,1.008},U);
        const double Caida=std::sin(Pi*Sat((T-M.Deja+.028)/.166));
        S.Escala.Z*=1.-.022*Caida*Caida;
        return S;
    }

    struct Gesto
    {
        Marco Cuerpo{};
        Marco Grupo[10]{};
        Marco Transformar[10]{};
        Bulto Saco{};
        P Objetivo[2]{},Cadera[2]{},Palma[2]{};
        Postura Huella{};
        double Cerrar=0.,Altura=0.,Adelantar=0.;
        // Todas las transformaciones son relativas a la pelvis en planta,
        // salvo Cuerpo, Saco, Objetivo y Palma, expresados en el mundo.
        P Bajo(int I) const
        {
            // Nueve anillos del vestido. La apertura se adapta a la separación
            // entre las dos rodillas, sin cortar el movimiento del pie en vuelo.
            constexpr double L=52.6;
            constexpr double Cotas[9]={L,L-1.4,L-3.2,.74*L,.52*L,.27*L,.09*L,0.,-6.3};
            const double D=Cotas[I/32],R=Sat(D/L),Angulo=2.*Pi*(I%32)/32.;
            const double Pliegue=1.+(.012+.029*R)*(I%2?1.:-1.);
            const double Y=(D<0.?15.3:18.5+7.7*std::sqrt(R))*Pliegue*std::sin(Angulo);
            const double X=-(D<0.?11.6:13.7+5.9*std::sqrt(R))*Pliegue*std::cos(Angulo);
            P C[2]{};
            for (int J=0;J<2;++J)
            {
                const auto Rodilla=Grupo[6+2*J].Pos,Pie=Grupo[7+2*J].Pos+Vertical*8.7;
                C[J]=D<Femur?Mezclar(Cadera[J],Rodilla,D/Femur):Mezclar(Rodilla,Pie,(D-Femur)/Femur);
                C[J].Z=Mezclar(Altura-D,C[J].Z,Sat(R*1.25));
            }
            const double S=Sat(.5+Y*.046);
            return {Mezclar(C[0].X,C[1].X,S)+X*(1.+std::abs(C[0].X-C[1].X)*.0023)-R*R*.48,
                    Y+Mezclar(C[0].Y+9.6,C[1].Y-9.6,S)+Huella.Vaiven*(1.-R)*1.2,
                    Mezclar(C[0].Z,C[1].Z,S)};
        }
        template<typename F>
        void Piernas(const Figura& Base,double Flexion,double Inclina,F Suelo,double Retirar)
        {
            Altura=85.8-Flexion;
            // Compensar el avance del hombro sin arrimar las rodillas
            // ni la falda a la rueda del carro. Las botas siguen calzadas.
            Adelantar=5.2*std::max(0.,Inclina-.12)-Retirar;
            for (int I=0;I<2;++I)
            {
                const double S=I?1.:-1.;
                const auto& H=Huella.Botas[I];
                P Muestras[16]{};
                for (int J=0;J<12;++J) Muestras[J]=Base.Suela[I][J];
                Muestras[12].X=13.5; Muestras[13].X=9.2; Muestras[14].X=4.5; Muestras[15].X=-4.5;
                Grupo[7+I*2]=Cuerpo.Inverso().Componer(Calzar<12>(Muestras,H,Huella.Raiz.Giro,Suelo));
                const P Local=Grupo[7+I*2].Pos;
                const double DX=Local.X-Adelantar,DY=Local.Y-S*9.6;
                Altura=std::min(Altura,Local.Z+8.7+std::sqrt(std::max(500.,6400.-DX*DX-DY*DY)));
            }
            for (int I=0;I<2;++I)
            {
                const double S=I?1.:-1.;
                Cadera[I]={Adelantar,S*9.6,Altura};
                const P D=Grupo[7+I*2].Pos+Vertical*8.7-Cadera[I];
                const double A=std::atan2(D.X,std::hypot(D.Y,D.Z)),R=std::atan2(D.Y,-D.Z);
                const double B=std::acos(Sat(Norma(D)/(2.*Femur)));
                const P Rodilla=Cadera[I]+P{std::sin(A+B),std::cos(A+B)*std::sin(R),-std::cos(A+B)*std::cos(R)}*Femur;
                Grupo[6+I*2]={Rodilla,Q::Inclinar(R)*Q::Cabeceo(A-B)};
            }
        }
        void Brazos(double Inclina,double Mirada,bool DesdeCarro)
        {
            constexpr double Humero=28.5;
            const double Mano=Norma(InteriorMano),Alcance=Humero+Mano-.01;
            auto& Torso=Grupo[0];
            Torso={{Adelantar,2.5*Huella.Vaiven,Altura},Q::Cabeceo(-Inclina)*Q::Inclinar(.026*Huella.Vaiven)};
            const auto Hombro=[](int I){return P{0.,I?18.4:-18.4,36.9};};
            double Extra=0.;
            for (int I=0;I<2;++I)
                Extra=std::max(Extra,Norma(Torso.Local(Cuerpo.Local(Objetivo[I]))-Hombro(I))-Alcance+.9);
            Torso.Pos.X+=std::min(10.2,Extra*1.35)*Cerrar;
            Grupo[1]=Torso.Componer({Cabeza,Q::Cabeceo(Mirada+.56*Inclina)*Q::Azimut(-.028*Huella.Vaiven)*
                                             Q::Inclinar(.011*Huella.Vaiven)});
            for (int I=0;I<2;++I)
            {
                const double S=I?1.:-1.;
                P U=Mezclar(P{11.6,S*25.8,-16.9},Torso.Local(Cuerpo.Local(Objetivo[I])),Cerrar);
                const double Arco=std::sin(Pi*Cerrar);
                U.Y+=S*(DesdeCarro?4.3:9.6)*Arco;
                if (DesdeCarro)
                {
                    U.Z+=23.1*Arco*std::cos(Inclina);
                    U.X-=23.1*Arco*std::sin(Inclina);
                }
                P O=Hombro(I);
                const double Falta=std::clamp(Norma(U-O)-Alcance+.3,0.,5.2)*Cerrar;
                O=O+Uni(U-O)*Falta;
                const P Dir=Uni(U-O);
                const double D=std::clamp(Norma(U-O),2.5,Alcance);
                const double Ancho=(Humero*Humero-Mano*Mano+D*D)/(2.*D);
                const double Radio=std::sqrt(std::max(0.,Humero*Humero-Ancho*Ancho));
                P V={-.76,.76*S,-.94};
                if (DesdeCarro && Inclina>.09)
                {
                    const P Lateral=Uni(P{0.,S,0.}-Dir*(S*Dir.Y));
                    const P Arriba=Uni({-Dir.Z,0.,Dir.X});
                    const double A=std::atan2(Producto(V,Arriba),Producto(V,Lateral));
                    const double F=Sat((Inclina-.09)/.721);
                    const double Giro=Mezclar(A,1.535,F+F*(1.-F)*(.65-1.7*F));
                    V=Lateral*std::cos(Giro)+Arriba*std::sin(Giro);
                }
                V=Uni(V-Dir*Producto(Dir,V))*Radio+Dir*Ancho;
                Grupo[2+2*I]=Torso.Componer({O,Prenda::Orientar(Uni(V),S,Inclina,DesdeCarro)});
                Grupo[3+2*I]=Torso.Componer({O+V,Q::Llevar(Uni(InteriorMano),Uni(Dir*D-V))});
                Palma[I]=Cuerpo.Mundo(Grupo[3+2*I].Mundo(InteriorMano));
            }
        }
        // Ajustar el contacto en la propia geometría, incluidas las costuras.
        bool Acercar(const Figura& Base,P Derecha)
        {
            bool Cambio=false;
            const auto SinEscala=[&](P V){return P{V.X/Saco.Escala.X,V.Y/Saco.Escala.Y,V.Z/Saco.Escala.Z};};
            for (int I=0;I<2;++I)
            {
                const P Eje=Derecha*(I?-1.:1.);
                const auto Mano=Cuerpo.Componer(Grupo[3+2*I]).Inverso();
                const double Tela=Base.Tela.Cortar(SinEscala(Saco.Base.Local(Palma[I])),
                                                    SinEscala(Saco.Base.Giro.Inversa().Rotar(Eje)));
                const double Piel=Base.Mano[I].Cortar(Mano.Mundo(Palma[I]+Eje*8.2),Mano.Giro.Rotar(Eje*-1.));
                if (Tela>1.e6 || Piel>1.e6) continue;
                const double Error=Tela+Piel-8.2+.2;
                if (std::abs(Error)>.022)
                {
                    Cambio=true;
                    Objetivo[I]=Objetivo[I]+Eje*(std::clamp(Error,-2.5,2.5)*Fase(Cerrar,.82,1.));
                }
            }
            return Cambio;
        }
        template<typename F>
        void Muestra(const Figura& Base,const Disposicion& D,const Camino& M,double Tiempo,F Suelo)
        {
            const double T=std::clamp(Tiempo,0.,M.Duracion);
            Huella=M.Leer(T);
            Cuerpo={Huella.Raiz.Pie,Q::Azimut(Huella.Raiz.Giro)};
            Cuerpo.Pos.Z=Suelo(Cuerpo.Pos);
            Saco=Llevar(D,M,Huella,T,Cuerpo.Pos);
            const P Derecha=Costado(Huella.Raiz.Giro);
            const P Local=Saco.Base.Giro.Inversa().Rotar(Derecha);
            const double Radio=1./std::hypot(Local.Y/(20.1*Saco.Escala.Y),Local.X/(17.3*Saco.Escala.X));
            for (int I=0;I<2;++I)
            {
                const double S=I?1.:-1.;
                Objetivo[I]=Saco.Mundo({0.,0.,19.+S*3.6})+Derecha*((Radio+3.9)*S);
            }
            const double U=Fase(T,Levantar,Salida),V=Fase(T,M.Llegada,M.Deja);
            Cerrar=Fase(T,.06,Toma)*(1.-Fase(T,M.Deja+.044,M.Duracion-.03));
            if (!D.Carga && T>M.Deja)
                for (auto& Mano:Objetivo)
                    Mano=Mano+(Vertical*17.5-Frente(Huella.Raiz.Giro)*6.5)*std::sin(Pi*Cerrar);
            const double Sostener=Fase(T,Toma-.026,Toma+.108)*(1.-Fase(T,M.Deja-.18,M.Deja+.047));
            const double Recoge=Fase(T,0.,Toma-.04)*(1.-U),Deposita=V*(1.-Fase(T,M.Deja+.12,M.Duracion));
            const double Baja=D.Carga?Recoge:0.,Alto=D.Carga?Deposita:Recoge,Media=D.Carga?0.:Deposita;
            const double Desnivel=std::clamp(Cuerpo.Pos.Z+92.5-std::min(Objetivo[0].Z,Objetivo[1].Z),0.,49.)*
                                 (D.Carga?V:1.-U)*Cerrar;
            // La cadera inicia el alzado. La inclinación cambia antes de
            // abandonar la mesa y al preparar el apoyo en el otro extremo.
            const double Empuje=Fase(T,Levantar-.107,Levantar)*(1.-Fase(T,Levantar+.093,Levantar+.347));
            const double Aproxima=Fase(T,M.Llegada-1.42,M.Llegada-.55);
            const double Flexion=15.3*Baja+2.1*Media+3.1*Alto+4.2*Sostener-Huella.Bote-.56*Empuje+.641*Desnivel;
            const double Inclinacion=.054+.757*Baja+.175*Media+.12*Alto+.035*Sostener+.0112*Desnivel+
                (U-V)*(.013+Huella.Tension+.009*std::sin(2.03*T)
                    -.045*Fase(T,Levantar+.218,Salida)*(1.-Fase(T,Salida,Salida+.557))
                    -.027*(D.Carga?0.:Aproxima));
            const double Mirada=-.105*Cerrar+(U-V)*(.05-.071*Aproxima+.016*Huella.Vaiven);
            Piernas(Base,Flexion,Inclinacion,Suelo,3.3*Baja);
            for (int I=0;I<3;++I)
            {
                Brazos(Inclinacion,Mirada,D.Carga && T<Salida);
                if (I==2 || Cerrar<.82 || !Acercar(Base,Derecha)) break;
            }
            for (int I=0;I<10;++I) Transformar[I]=Grupo[I].Componer(Reposo[I].Inverso());
        }
    };
}
