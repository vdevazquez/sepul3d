#pragma once
#include "Nucleo/Cascos.h"
#include "Nucleo/Ensamblaje.h"
#include "patio.h"
#include "triangulos.h"
#include <iostream>

namespace SepEnsayoPatio
{
    struct Contacto
    {
        double Minimo=15.,Momento=0.;
        int Cruces=0;
        void Evaluar(const SepPrueba::Objeto& A,const SepPrueba::Objeto& B,double T)
        {
            const double X=A.Distancia(B,std::max(.01,Minimo));
            if (X<Minimo){Minimo=X;Momento=T;}
            if (X<1.e-6) ++Cruces;
        }
    };
    inline bool MedirMallas(const Banco& Mundo,const Disposicion& D,const Camino& M,const Figura& Base,
                     const PasoLateral& Paso,const std::vector<int>& Modelos,bool EnBase,int Hz,
                     bool Ramal=true,bool Mostrar=true)
    {
        using Objeto=SepPrueba::Objeto;
        Piezas Partes;
        assert(Partes.Preparar(Mundo.ClipsUE[15]));
        const auto Suelo=[&](P V){return Mundo.Z(V);};
        Objeto Actor,Saco,Otra,Mesa,Animal;
        const int Mueble=D.Carga?22:18;
        Animal.Cargar(Mundo.FiguraUE[7]);
        Actor.CargarPrenda(Mundo.FiguraUE[15],Partes);
        const auto Inicio=Mundo.FiguraUE[15].N;
        std::vector<P> Manos(Prenda::Total);
        Saco.Cargar(Mundo.FiguraUE[20+D.Saco]);
        Otra.Cargar(Mundo.FiguraUE[21-D.Saco]);
        Mesa.Cargar(Mundo.FiguraUE[Mueble]);
        const SepGeo::PlanoIndicio Guia(D.Mesa.Centro,D.Mesa.Angulo);
        const auto R=D.Carga?SepOficio::Asentar(Guia,Mundo.FiguraUE[Mueble],Suelo):SepOficio::Apoyo{};
        Mesa.Posar([&](unsigned,P V){
            return Guia.Mundo(D.Carga?R.Girar(R.Puntal(Guia,V,Suelo)):SepOficio::PataDeMesa(Guia,V,Suelo));
        });
        if (EnBase)
        {
            const auto Asiento=D.Carga?SepOficio::EnCarro(1-D.Saco):SepOficio::EnPuesto(1-D.Saco);
            Otra.Posar([&](unsigned,P V){return Guia.Mundo(R.Girar(Asiento+V));});
        }
        std::vector<Objeto> Personas(Modelos.size());
        for (std::size_t I=0;I<Modelos.size();++I)
        {
            const auto& V=D.Gente[I];
            const Marco Raiz{V.Pie,Q::Azimut(V.Giro)};
            Personas[I].Cargar(Mundo.FiguraUE[Modelos[I]]);
            Personas[I].Posar([&](unsigned,P W){return Raiz.Mundo(W);});
        }
        Contacto Elvira[5]{},Tela[5]{};
        const int N=int(std::ceil(M.Duracion*Hz));
        Cascos H;
        const auto& Ciclo=Mundo.ClipsUE[7];
        assert(H.Preparar(Ciclo,Mundo.FiguraUE[7]));
        std::vector<unsigned> Pieza(Ciclo.N);
        for (unsigned K=0;K<Ciclo.Partes;++K)
            std::fill_n(Pieza.begin()+Ciclo.Inicio(K),Ciclo.Cantidad(K),K);
        for (int I=0;I<=N;++I)
        {
            const double T=std::min(M.Duracion,double(I)/Hz);
            Gesto G;
            G.Muestra(Base,D,M,T,Suelo);
            Prenda::Posar(G.Grupo,[&](unsigned K,P V){Manos[K]=V;});
            Actor.Posar([&](unsigned K,P V){
                return G.Cuerpo.Mundo(K<Inicio?Partes.Aplicar(G,K,V):Manos[K-Inicio]);
            });
            Saco.Posar([&](unsigned,P V){return G.Saco.Mundo(V);});
            const double Peso=D.Peso(M,T),Pulso=D.Respira(M,T);
            GestoMula Bestia;
            Bestia.Muestra(H,{},D,M,T,Ramal,Suelo);
            Animal.Posar([&](unsigned K,P V){
                return Bestia.Raiz.Mundo(Bestia.Transformar[Pieza[K]].Mundo(V));
            });
            assert(Norma(Bestia.EnSilla(D.Saco).Base.Pos-D.Apoyo.Situar(Peso,Pulso,D.Saco).Base.Pos)<.001);
            if (D.Apoyo.CargaOtra)
            {
                const auto B=Bestia.EnSilla(1-D.Saco);
                Otra.Posar([&](unsigned,P V){return B.Mundo(V);});
            }
            const auto Medir=[&](int K,const Objeto& B)
            {
                Elvira[K].Evaluar(Actor,B,T);
                Tela[K].Evaluar(Saco,B,T);
            };
            Medir(0,Mesa);
            Medir(1,Animal);
            if (D.Apoyo.CargaOtra || EnBase) Medir(2,Otra);
            for (std::size_t J=0;J<Modelos.size();++J)
            {
                const auto& V=D.Gente[J];
                if (Paso.Activo() && V.Primero)
                {
                    Marco Raiz{Paso.Ubicar(T),Q::Azimut(V.Giro)};
                    Raiz.Pos.Z=Suelo(Raiz.Pos);
                    Apartarse Desvio;
                    Desvio.Situar(Mundo.ClipsUE[25],Paso,Raiz,T,Suelo);
                    Personas[J].Posar([&](unsigned K,P W){return Raiz.Mundo(Desvio.Aplicar(K,W,W));});
                }
                Medir(V.Primero || Modelos[J]>=25?3:4,Personas[J]);
            }
        }
        const char* Nombres[]={D.Carga?"carro":"puesto","mula","otro saco","cola","vecinos"};
        bool Limpio=true;
        if (Mostrar) std::cout<<"    "<<N+1<<" poses a "<<Hz<<" Hz. Cruces de Elvira / saco y holgura mínima hasta 15 cm.\n";
        for (int J=0;J<5;++J)
        {
            if (J==2 && !(D.Apoyo.CargaOtra || EnBase)) continue;
            if (J==3 && std::none_of(Modelos.begin(),Modelos.end(),[](int K){return K>=25;})) continue;
            if (J==4 && std::none_of(Modelos.begin(),Modelos.end(),[](int K){return K<25;})) continue;
            const auto& A=Elvira[J];
            const auto& B=Tela[J];
            if (A.Cruces || B.Cruces) Limpio=false; else if (!Mostrar) continue;
            std::cout<<"       "<<Nombres[J]<<" · "<<A.Cruces<<"/"<<B.Cruces<<" · "<<A.Minimo<<" / "<<B.Minimo
                     <<" cm en t "<<A.Momento<<" / "<<B.Momento<<".\n";
        }
        return Limpio;
    }
}
