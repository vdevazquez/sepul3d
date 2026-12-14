#pragma once
#include "Rodeo.h"

namespace SepPorte
{
    // Búsqueda sobre la maniobra en planta y comprobación de la altura de
    // cámara sobre cada tramo. No prolonga el camino ni cambia un apoyo.
    struct PlanoCamara
    {
        P Ojo{},Blanco{};
        double Fraccion=1.;
    };
    struct Encuadre
    {
        double Azimut=0.,Giro=0.,Distancia=240.,Inicio=0.,Fin=1.,Coste=1.e30,Alza=96.;
        double Angulo(double F) const{return Azimut+Giro*Fase(F,Inicio,Fin);}
        static P Mirar(Apoyo Pose,double Alcance)
        {
            return Avance(Pose.Pie,Pose.Giro,.52*Alcance);
        }
        template<typename F,typename G>
        static double PasoLibre(P A,P B,F Suelo,G Muro)
        {
            const int N=std::max(1,int(std::ceil(Plano(A,B)/7.)));
            for (int I=1;I<=N;++I)
            {
                const P V=Mezclar(A,B,double(I)/N);
                if (Muro(V,19.) || V.Z<Suelo(V)+20.) return std::max(.02,double(I-1)/N);
            }
            return 1.;
        }
        template<typename F,typename G>
        PlanoCamara Leer(const Camino& M,double T,F Suelo,G Muro) const
        {
            const auto Pose=M.Leer(T).Raiz;
            const double U=T<Salida?Fase(T,Levantar+.183,Salida):1.-Fase(T,M.Llegada,M.Deja-.19);
            const double R=Mezclar(T<Salida?M.Inicio.Fondo:M.Fin.Fondo,39.2,U);
            P Blanco=Mirar(Pose,R);
            Blanco.Z=Suelo(Pose.Pie)+99.3;
            const double Dir=Angulo(std::max(0.,(T-Salida)/M.Marcha));
            const P Ideal=Avance(Blanco,Dir,Distancia)+Vertical*Alza;
            const double L=PasoLibre(Blanco,Ideal,Suelo,Muro);
            return {Mezclar(Blanco,Ideal,L),Blanco,L};
        }
        template<typename F,typename G>
        bool Elegir(const Disposicion& D,const Camino& M,double Aspecto,bool Quieta,F Suelo,G Muro)
        {
            if (!(M.Marcha>.01 && Aspecto>0. && std::isfinite(Aspecto))) return false;
            const double Largo=std::max(240.,139./std::max(.35,Aspecto)),Lado=D.Lado();
            // El paso y el vaivén se calculan antes de elegir la cámara. La
            // puntuación usa metros, las coordenadas del mundo se conservan en cm.
            struct Obstaculo
            {
                P Centro;
                double Radio,Base;
            };
            std::vector<Obstaculo> Obstaculos;
            const auto Poner=[&](P Punto,double Z,double Radio,double Base=-1.e12)
            {
                Punto.Z=Z;
                Obstaculos.push_back({Punto,Radio,Base});
            };
            for (const auto& O:D.Gente) Poner(O.Pie,Suelo(O.Pie)+178.,24.);
            const P Animal=D.Mula.Centro;
            const double Piso=Suelo(Animal);
            const auto Local=[&](double X,double Z)
            {
                return Animal+Frente(D.Mula.Angulo)*Z+Costado(D.Mula.Angulo)*X;
            };
            for (double Z:{-54.,-22.,13.,42.}) Poner(Local(0.,Z),Piso+149.5,39.1);
            Poner(Local(0.,65.5),Piso+161.5,23.8);
            Poner(Local(0.,96.4),Piso+169.,18.4,Piso+108.1);
            Poner(Local(0.,117.2),Piso+146.4,16.1,Piso+105.5);
            Poner(Local(0.,87.2),Piso+189.9,18.1,Piso+153.9);
            if (D.Apoyo.CargaOtra)
                for (double Z:{-10.5,19.3}) Poner(Local(-Lado*44.1,Z),Piso+156.1,15.9,Piso+99.);
            // El otro lugar de la maniobra queda fuera del radio de la lente.
            const P Origen=D.Mesa.Centro;
            const double Mesa=Suelo(Origen);
            for (double S:{-1.,1.})
            {
                if (!D.Carga) Poner(Origen+P{45.1,S*30.,0.},Mesa+214.2,6.7);
                else
                {
                    for (double Z:{-47.,47.}) Poner(Origen+P{Z,S*68.7,0.},Mesa+148.8,6.6);
                    for (double Z:{-21.3,21.}) Poner(Origen+P{Z,S*68.9,0.},Mesa+142.4,11.2,Mesa+129.9);
                }
            }
            if (D.Carga && D.OtroEnCorral)
                Poner(Origen+P{-26.,Lado*25.7,0.},Mesa+114.8,17.4);

            struct Muestra
            {
                P Blanco,Saco;
                double Seno,Coseno,Fraccion,Peso;
                std::vector<Obstaculo> Puntos;
            };
            const int N=std::max(25,int(std::ceil(M.Marcha*7.)));
            std::vector<Muestra> V;
            V.reserve(N+1);
            for (int I=0;I<=N;++I)
            {
                const double U=double(I)/N;
                const auto A=M.Leer(Salida+M.Marcha*U).Raiz;
                const double R=I==0?M.Inicio.Fondo:I==N?M.Fin.Fondo:39.9;
                const double Base=Suelo(A.Pie);
                const double Alto=D.Carga?0.:Fase(U*M.Marcha,M.Marcha-1.61,M.Marcha-.827);
                const bool Punta=I==0 || I==N;
                P Blanco=Mirar(A,R),Saco=Avance(A.Pie,A.Giro,R);
                Blanco.Z=Base+99.3;
                Saco.Z=Punta?(I==0 && D.Carga?Mesa+91.4:I==N && !D.Carga?Mesa+116.:Piso+122.8):
                             Base+107.2+22.9*Alto;
                V.push_back({Blanco,Saco,std::sin(A.Giro),std::cos(A.Giro),Curva(U),Punta?4.:1.,{}});
                for (const auto& O:Obstaculos)
                    if (O.Centro.Z>=Saco.Z-10. && Plano(O.Centro,Saco)<=Largo+79.) V.back().Puntos.push_back(O);
            }
            struct Opcion { double A,B,H,Precio; };
            std::vector<Opcion> Opciones;
            const double MaxGiro=std::min(.514,M.Marcha*.115);
            const std::array<double,5> Alturas=Quieta?std::array<double,5>{143.,174.,204.6,0.,0.}:
                                                       std::array<double,5>{86.,104.,126.,148.,173.};
            const int Numero=Quieta?3:5;
            const double Angulos[]={0.,-.52,.52,-1.04,1.04,-1.57,1.57,-2.09,2.09,-2.46,2.46};
            const double Suaves[]={0.,-MaxGiro,MaxGiro};
            Opciones.reserve((Quieta?3:11)*40*Numero);
            for (int J=0;J<(Quieta?3:11);++J)
            {
                const double B=Quieta?Suaves[J]:Angulos[J];
                if (!Quieta && 1.5*std::abs(B)>=1.07*M.Marcha) continue;
                for (int I=0;I<40;++I)
                {
                    const double A=I*Pi/20.;
                    double Precios[5]{};
                    for (int K=0;K<Numero;++K) Precios[K]=Quieta?
                        .45*std::abs(B)+.005*std::abs(Alturas[K]-146.):
                        .21*std::abs(B)+.025*std::abs(Alturas[K]-98.);
                    for (const auto& Q0:V)
                    {
                        const double T=A+B*Q0.Fraccion;
                        const double Este=std::sin(T),Norte=std::cos(T);
                        const double Paralelo=Este*Q0.Seno+Norte*Q0.Coseno;
                        const double Lateral=std::abs(Este*Q0.Coseno-Norte*Q0.Seno);
                        double Penalizacion=.019*(1.-Lateral)+std::max(0.,-Paralelo-.82)*56.;
                        if (D.Carga && Q0.Fraccion==0.)
                            Penalizacion+=Quieta?std::max(0.,Este*Lado-.62)*3.2:
                                std::max(0.,Este*Lado-.54)*3.2+std::max(0.,Paralelo+.35)*4.+
                                std::max(0.,-Este*Lado-.44)*std::max(0.,Paralelo+.18)*35.;
                        if (Q0.Peso>1.) Penalizacion+=.27*(1.-Lateral)+.16*std::max(0.,-Paralelo);
                        const P Ojo=Q0.Blanco+P{Norte*Largo,Este*Largo,0.};
                        const P Dst=Ojo-Q0.Saco;
                        const double L2=1./(Dst.X*Dst.X+Dst.Y*Dst.Y);
                        const double Inv=std::sqrt(L2);
                        for (const auto& O:Q0.Puntos)
                        {
                            const P Dif=O.Centro-Q0.Saco;
                            const double U=(Dif.X*Dst.X+Dif.Y*Dst.Y)*L2;
                            if (U<.015 || U>1.05) continue;
                            const double Hueco=O.Radio+10.7-std::abs(Dif.Y*Dst.X-Dif.X*Dst.Y)*Inv;
                            if (Hueco<=0.) continue;
                            for (int K=0;K<Numero;++K)
                            {
                                const double Z=Q0.Saco.Z+(Dst.Z+Alturas[K])*U;
                                const double E=std::min({Hueco,O.Centro.Z+10.3-Z,Z-O.Base+10.3});
                                if (E>0.) Precios[K]+=E*E*.0043*Q0.Peso;
                            }
                        }
                        for (int K=0;K<Numero;++K)
                        {
                            if (!D.Carga && std::abs(Ojo.Y-Origen.Y)<100.5 &&
                                std::abs(Ojo.X-Origen.X)<64.8 && Ojo.Z+Alturas[K]<Mesa+240.) Precios[K]+=10.;
                            const double DZ=Dst.Z+Alturas[K];
                            const double U=std::abs(DZ)>1.e-10?(Mesa+(D.Carga?158.1:202.)-Q0.Saco.Z)/DZ:0.;
                            const P Cruce=Q0.Saco+Dst*U-Origen;
                            const bool Cubierto=U>0. && U<1. && std::abs(Cruce.Y)<(D.Carga?75.1:Quieta?116.:97.7) &&
                                                 std::abs(Cruce.X)<(D.Carga?9.2:Quieta?71.5:56.5);
                            Precios[K]+=(Penalizacion+(Cubierto?(D.Carga?2.:Quieta?26.:4.):0.))*Q0.Peso;
                        }
                    }
                    for (int K=0;K<Numero;++K) Opciones.push_back({A,B,Alturas[K],Precios[K]});
                }
            }
            std::stable_sort(Opciones.begin(),Opciones.end(),[](const Opcion& A,const Opcion& B){return A.Precio<B.Precio;});
            // Priorizar la esquina que recortó la alternativa precedente,
            // contando cada obstáculo una sola vez por toma candidata.
            int Prueba[23]={N,0},Critica=-1;
            for (int I=1;I<22;++I) Prueba[I+1]=int(std::round(N*I/22.));
            Coste=1.e30;
            for (const auto& O:Opciones)
            {
                double Precio=O.Precio;
                if (Precio>=Coste) break;
                const int Previa=Critica;
                for (int I=Previa>=0?-1:0;I<23;++I)
                {
                    const int Indice=I<0?Previa:Prueba[I];
                    if (I>=0 && Indice==Previa) continue;
                    const auto& R=V[Indice];
                    const auto Ojo=Avance(R.Blanco,O.A+O.B*R.Fraccion,Largo)+Vertical*O.H;
                    const double L=PasoLibre(R.Blanco,Ojo,Suelo,Muro);
                    if (L<1.)
                    {
                        Precio+=350.+874.*(1.-L);
                        Critica=Indice;
                        if (Precio>=Coste) break;
                    }
                }
                if (Precio<Coste) *this={O.A,O.B,Largo,0.,1.,Precio,O.H};
            }
            return Coste<1.e30;
        }
    };
}
