#pragma once
#include "Nucleo/Animacion.h"
#include <array>

// Las poses de ANM1 interpolan coeficientes afines. La envolvente convexa de
// todas las claves y el reposo encierra también cualquier mezcla intermedia.
// Se comparan aristas completas contra la planta de los dos pies del vano.
namespace Galibo
{
    static double Lado(P A,P B,P Q)
    {
        return (B.X-A.X)*(Q.Y-A.Y)-(B.Y-A.Y)*(Q.X-A.X);
    }

    struct Silueta
    {
        std::vector<P> Poligono;
        double Alto=0.,Radio=0.;
        void Cerrar()
        {
            std::vector<P> Original;
            Original.swap(Poligono);
            assert(Original.size()>3);
            std::sort(Original.begin(),Original.end(),[](P A,P B){return A.X==B.X?A.Y<B.Y:A.X<B.X;});
            for (int I=0;I<2;++I)
            {
                const auto Inicio=Poligono.size();
                for (auto Q:Original)
                {
                    Radio=std::max(Radio,std::hypot(Q.X,Q.Y));
                    Alto=std::max(Alto,Q.Z);
                    while (Poligono.size()>=Inicio+2 && Lado(Poligono[Poligono.size()-2],Poligono.back(),Q)<=0.)
                        Poligono.pop_back();
                    Poligono.push_back(Q);
                }
                Poligono.pop_back();
                std::reverse(Original.begin(),Original.end());
            }
            assert(Poligono.size()>=3 && Alto>100. && Radio>45.);
            for (auto Q:Original) for (std::size_t I=0;I<Poligono.size();++I)
                assert(Lado(Poligono[I],Poligono[(I+1)%Poligono.size()],Q)>=-1.e-6);
        }

        double Separacion(SepGeo::MarchaAnimal M,const std::vector<Tramo>& Jambas) const
        {
            const double C=std::cos(M.Giro),S=std::sin(M.Giro);
            const auto Mundo=[&](P Q)
            {
                return P{M.Centro.X+C*Q.X-S*Q.Y,M.Centro.Y+S*Q.X+C*Q.Y,0.};
            };
            double Minimo=1.e7;
            P Anterior=Mundo(Poligono.back());
            for (auto Q:Poligono)
            {
                const auto Actual=Mundo(Q);
                const Tramo T{"",'f',Anterior,Actual,0.};
                for (const auto& J:Jambas)
                {
                    if (Lado(T.A,T.B,J.A)*Lado(T.A,T.B,J.B)<0. &&
                        Lado(J.A,J.B,T.A)*Lado(J.A,J.B,T.B)<0.) return 0.;
                    Minimo=std::min({Minimo,T.Distancia(J.A),T.Distancia(J.B),J.Distancia(Actual)});
                }
                Anterior=Actual;
            }
            return Minimo;
        }
    };

    static std::array<Silueta,3> Envolventes()
    {
        const auto Figuras=Abrir("Content/Datos/Figuras.spl");
        const auto Ciclos=Abrir("Content/Datos/Movimientos.spl");
        std::vector<SepGeo::Visual> Modelos;
        assert(SepGeo::LeerEnsayo(Figuras.data(),Figuras.size(),[&](const auto& F){Modelos.push_back(F);},true));
        SepGeo::Ciclo Paso;
        assert(SepGeo::LeerCiclos(Ciclos.data(),Ciclos.size(),[&](auto Clip)
        {
            if (Clip.Modelo==7) Paso=Clip;
        }));
        assert(Paso.N==Modelos[7].N && Paso.Partes==18);
        std::array<Silueta,3> Resultado;
        for (std::uint32_t F=0;F<=Paso.Cuadros;++F)
        {
            const auto Clave=[&](std::uint32_t K)
            {
                if (F==Paso.Cuadros) return Paso.Pose(K,0.f,0.f);
                SepGeo::Transformacion H;
                const auto* Bytes=Paso.Animacion+(12+48*Paso.Partes)*F+12+48*K;
                for (std::uint32_t I=0;I<12;++I) H.Matriz[I]=SepGeo::Escalar<float>(Bytes+4*I);
                return H;
            };
            for (std::uint32_t K=0;K<Paso.Partes;++K)
            {
                const auto H=Clave(K);
                for (std::uint32_t I=0;I<Paso.Cantidad(K);++I)
                {
                    const auto Q=Modelos[7].Vertice(Paso.Inicio(K)+I).P;
                    Resultado[0].Poligono.push_back(H.Aplicar(Q.X,Q.Y,Q.Z,true));
                }
            }
            for (int J=0;J<2;++J)
            {
                const auto A=SepOficio::EnMula(J);
                const auto& T=A.Anclaje;
                const auto Centro=Clave(0).Aplicar(T.X,T.Y,T.Z,true);
                constexpr double Rad=3.14159265358979323846/180.;
                const double C=std::cos(A.Rumbo*Rad),S=std::sin(A.Rumbo*Rad);
                SepOficio::Apoyo Giro;
                Giro.Cabeceo=A.Cabeceo*Rad;
                Giro.Balanceo=A.Balanceo*Rad;
                const auto& Saco=Modelos[20+J];
                for (std::uint32_t I=0;I<Saco.N;++I)
                {
                    const auto R=Saco.Vertice(I).P;
                    const auto Q=Giro.Girar({R.X*A.Escala.X,R.Y*A.Escala.Y,R.Z*A.Escala.Z});
                    Resultado[J+1].Poligono.push_back({Centro.X+C*Q.X-S*Q.Y,Centro.Y+S*Q.X+C*Q.Y,Centro.Z+Q.Z});
                }
            }
        }
        for (auto& V:Resultado) V.Cerrar();
        return Resultado;
    }
}

static void ProbarGalibo(const Planta& Ciudad,const SepGeo::Guia& Eje)
{
    const auto Siluetas=Galibo::Envolventes();
    std::vector<Tramo> Jambas;
    for (const auto& T:Ciudad.Lista) if (T.Nombre=="D591") Jambas.push_back(T);
    assert(Jambas.size()==9);
    const auto A=Eje.Punto(Eje.PrimerUmbral),B=Eje.Punto(Eje.SegundoUmbral);
    const Tramo EjePuerta{"",'f',A,B,0.};
    const auto Abscisa=[&](P Q)
    {
        return ((Q.X-A.X)*(B.X-A.X)+(Q.Y-A.Y)*(B.Y-A.Y))/Dist(A,B);
    };
    // Las dos jambas terminan en ángulos distintos. El intervalo engloba
    // incluso el saliente más alejado de cada umbral y 18 cm de reserva.
    double Primero=0.,Ultimo=Dist(A,B);
    for (const auto& J:Jambas)
    {
        Primero=std::min(Primero,Abscisa(J.A)-18.);
        Ultimo=std::max(Ultimo,Abscisa(J.A)+18.);
    }
    for (int Signo:{1,-1}) for (int Hz:{30,60,120})
    {
        const double Inicio=Signo>0?15400.:18150., Fin=Signo>0?18200.:15400.;
        auto Pie=Eje.Punto(Inicio);
        const auto Inicial=Eje.Punto(Inicio-Signo*180.);
        SepGeo::MarchaAnimal M{Inicial,std::atan2(Pie.Y-Inicial.Y,Pie.X-Inicial.X)};
        double Disco=1.e6,Altura=1.e6;
        int Muestras=0;
        double Barrido=0.;
        double Minimos[3]={1.e6,1.e6,1.e6};
        const int Pasos=int(std::ceil(std::abs(Fin-Inicio)*Hz/148.));
        for (int J=1;J<=Pasos;++J)
        {
            const auto Proximo=Eje.Punto(Inicio+Signo*std::min(std::abs(Fin-Inicio),148.*J/Hz));
            assert(SepGeo::PermitirPaso(Pie,Proximo,M.Centro,false,Ciudad.Cuerda(Proximo,M.Centro)));
            Pie=Proximo;
            const auto Anterior=M;
            M=SepGeo::SeguirRamal(M.Centro,Pie,M.Giro,1./Hz,true,[&](P Q)
            {
                const auto L=Ciudad.Leer(Q,false);
                return L.Margen>=57. && !L.Escalera && Ciudad.Cuerda(Q,Pie);
            },A,B);
            if (EjePuerta.Distancia(M.Centro)>350.) continue;
            ++Muestras;
            for (const auto& T:Jambas) Disco=std::min(Disco,T.Distancia(M.Centro)-57.);
            const double Suelo=Ciudad.Suelo.Leer(M.Centro).Altura;
            for (int I=0;I<3;++I)
            {
                // Respecto al más cercano de dos instantes. Válido para
                // interpolación lineal de la posición y del ángulo.
                const double Delta=Dist(Anterior.Centro,M.Centro)+Siluetas[I].Radio*std::abs(M.Giro-Anterior.Giro);
                Barrido=std::max(Barrido,Delta*.5);
                Minimos[I]=std::min(Minimos[I],Siluetas[I].Separacion(M,Jambas));
                const double Longitud=Abscisa(M.Centro);
                if (Longitud+Siluetas[I].Radio>=Primero && Longitud-Siluetas[I].Radio<=Ultimo)
                    Altura=std::min(Altura,8048.-Suelo-Siluetas[I].Alto);
            }
        }
        std::cout<<"   Vano cargado "<<(Signo>0?"154 a 182":"181,50 a 154")<<" m, "<<Hz<<" Hz · "
                 <<Muestras<<" posiciones. Disco "<<Disco<<", mula "<<Minimos[0]<<", S1 "<<Minimos[1]
                 <<", S2 "<<Minimos[2]<<", cota de movimiento entre muestras "<<Barrido<<", margen bajo dintel "<<Altura<<" cm.\n";
        assert(Muestras>5*Hz && Disco>5. && Altura>15.);
        for (auto Minimo:Minimos) assert(Minimo>Barrido+.1);
    }
    std::cout<<"46 OK  Azogue · seis pasos con carga. Siluetas convexas de todas las claves y reposo de la mula, S1 y S2. Vano experimental.\n";
}
