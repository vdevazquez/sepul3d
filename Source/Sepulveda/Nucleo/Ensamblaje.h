#pragma once
#include "Palmas.h"
#include "Espera.h"

namespace SepPorte
{
    // Índice estable de las piezas rígidas en FIG1. El vestido ocupa los
    // rangos que siguen a las dos botas y se reconstruye por anillos.
    struct Piezas
    {
        std::vector<unsigned> Indices;
        std::uint32_t Falda=0;
        bool Preparar(const SepGeo::Ciclo& C)
        {
            if (C.Modelo!=15 || C.Partes<11 || C.N-C.Inicio(10)!=Cantidades[10]) return false;
            Falda=C.Inicio(10);
            Indices.resize(Falda);
            unsigned Inicio=0;
            for (unsigned I=0;I<10;++I)
            {
                if (Inicio!=C.Inicio(I) || C.Cantidad(I)!=Cantidades[I]) return false;
                for (unsigned K=0;K<C.Cantidad(I);++K) Indices[Inicio++]=I;
            }
            return Inicio==Falda;
        }
        // La ropa activa de brazos y manos sustituye los grupos 2 a 5
        // durante la maniobra. Al cancelar se descubre el FIG1 intacto.
        template<typename F>
        void TriangulosPorte(const SepGeo::Visual& Modelo,F Agregar) const
        {
            for (unsigned I=0;I<Modelo.Tri*3;I+=3)
            {
                const auto A=Modelo.Indice(I);
                if (A<Falda && Indices[A]>=2 && Indices[A]<=5) continue;
                Agregar(A,Modelo.Indice(I+1),Modelo.Indice(I+2));
            }
            for (unsigned I=0;I<Prenda::Indices;I+=3)
            {
                const auto* J=Prenda::Triangulos+I;
                Agregar(Modelo.N+J[0],Modelo.N+J[1],Modelo.N+J[2]);
            }
        }
        P Aplicar(const Gesto& G,unsigned I,P Inicial) const
        {
            return I<Falda?G.Transformar[Indices[I]].Mundo(Inicial):G.Bajo(int(I-Falda));
        }
    };

    // El primer cliente se mueve solo en la representación. Su volumen,
    // la hora de la cola y la ubicación del guardado no avanzan durante la toma.
    struct Apartarse
    {
        P Bota[2]{};
        unsigned Pernera[2]{},Inicio[2]{},Fin[2]{};
        template<typename F>
        void Situar(const SepGeo::Ciclo& C,const PasoLateral& Paso,Marco Raiz,double T,F Suelo)
        {
            if (!Paso.Activo()) return;
            for (int J=0;J<2;++J)
            {
                const auto I=SepEspera::Figuras[0].Zapato[J];
                Pernera[J]=C.Inicio(I-2);
                Inicio[J]=C.Inicio(I);
                Fin[J]=Inicio[J]+C.Cantidad(I);
                const P Pie{4.,J?10.:-10.,0.};
                const P Inicial=Raiz.Mundo(Pie);
                Bota[J]=Paso.Bota(T,J);
                const P Actual=Raiz.Mundo(Pie+Bota[J]);
                const P Antes=Paso.A+(Inicial-Raiz.Pos);
                Bota[J].Z+=Suelo(Actual)-Suelo(Raiz.Pos)-Suelo(Antes)+Suelo(Paso.A);
            }
        }
        P Aplicar(unsigned I,P Inicial,P EnEspera) const
        {
            for (int J=0;J<2;++J)
            {
                if (I<Pernera[J] || I>=Fin[J]) continue;
                if (I>=Inicio[J]) return EnEspera+Bota[J];
                // Fundir el desplazamiento del tobillo hasta el apoyo de la cadera.
                const double Peso=Curva((83.-Inicial.Z)/72.);
                return EnEspera+Bota[J]*Peso;
            }
            return EnEspera;
        }
    };
}
