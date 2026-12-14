#pragma once
#include "Nucleo/Palmas.h"
#include <cassert>
#include <numeric>

// Comprobación independiente sobre caras de FIG1 ya posadas en cm.
// La consulta no usa la cápsula que planifica el camino ni los rayos de agarre.
namespace SepPrueba
{
    using namespace SepPorte;
    using Triangulo=std::array<P,3>;
    constexpr double Tope2=30.*30.;
    inline double Cuadrado(P V){return Producto(V,V);}
    inline double Eje(P V,int K){return K==0?V.X:(K==1?V.Y:V.Z);}
    inline double Extremo(P V,P A,P B)
    {
        const P E=B-A;
        return Cuadrado(A+E*Sat(Producto(E,V-A)/std::max(1.e-25,Cuadrado(E)))-V);
    }
    inline double Proyectar(P V,P A,P B,P C)
    {
        const P U=B-A,W=C-A,N=Cruz(U,W),R=V-A;
        const double D=Cuadrado(N);
        const double S=Producto(Cruz(R,W),N),T=Producto(Cruz(U,R),N);
        if (D<1.e-20 || S<0. || T<0. || S+T>D)
            return std::min({Extremo(V,A,B),Extremo(V,A,C),Extremo(V,B,C)});
        const double H=Producto(N,R);
        return H*H/D;
    }
    inline double Arista(P A,P B,P C,P D,P E)
    {
        const P U=B-A,V=D-C,W=E-C,R=A-C,N=Cruz(V,W);
        const double Den=Producto(U,N);
        if (std::abs(Den)>1.e-18)
        {
            const double H=-Producto(R,N)/Den;
            if (H>=0. && H<=1.)
            {
                const P V0=R+U*H;
                const double S=Producto(Cruz(V0,W),N),T=Producto(Cruz(V,V0),N);
                if (S>=0. && T>=0. && S+T<=Cuadrado(N)) return 0.;
            }
        }
        return Proyectar(A,C,D,E);
    }
    inline double Entre(P A,P B,P C,P D)
    {
        const P U=B-A,V=D-C,R=C-A,N=Cruz(U,V);
        const double Z=Cuadrado(N);
        if (Z>1.e-23)
        {
            const double S=Producto(Cruz(R,V),N),T=Producto(Cruz(R,U),N);
            if (S>=0. && S<=Z && T>=0. && T<=Z)
            {
                const double H=Producto(R,N);
                return H*H/Z;
            }
        }
        // Los extremos y los segmentos paralelos ya los cubre Proyectar().
        return Tope2;
    }
    inline double Distancia2(Triangulo A,Triangulo B,double Minimo=Tope2)
    {
        for (int I=0;I<3;++I)
        {
            const int J=(I+1)%3;
            Minimo=std::min({Minimo,Arista(A[I],A[J],B[0],B[1],B[2]),Arista(B[I],B[J],A[0],A[1],A[2])});
            if (Minimo<=0.) return 0.;
            for (int K=0;K<3;++K) Minimo=std::min(Minimo,Entre(A[I],A[J],B[K],B[(K+1)%3]));
        }
        return Minimo;
    }
    struct Caja
    {
        P Inf{1.e10,1.e10,1.e10},Sup{-1.e10,-1.e10,-1.e10};
        void Incluir(P V)
        {
            Inf={std::min(Inf.X,V.X),std::min(Inf.Y,V.Y),std::min(Inf.Z,V.Z)};
            Sup={std::max(Sup.X,V.X),std::max(Sup.Y,V.Y),std::max(Sup.Z,V.Z)};
        }
        void Unir(const Caja& B){Incluir(B.Inf);Incluir(B.Sup);}
        double Separacion(const Caja& B) const
        {
            const P A0=B.Inf-Sup,A1=Inf-B.Sup;
            return Cuadrado({std::max({0.,A0.X,A1.X}),std::max({0.,A0.Y,A1.Y}),std::max({0.,A0.Z,A1.Z})});
        }
    };
    struct Nodo
    {
        Caja C;
        int N=0,Izq=-1,Der=-1,Tri=-1;
    };
    class Objeto
    {
        std::vector<P> Puntos;
        std::vector<std::array<unsigned,3>> Indices;
        std::vector<Nodo> Arbol;
        Triangulo CaraI(int I) const
        {
            const auto& J=Indices[I];
            return {Puntos[J[0]],Puntos[J[1]],Puntos[J[2]]};
        }
        Caja CajaI(int I) const
        {
            Caja B;
            for (P V:CaraI(I)) B.Incluir(V);
            return B;
        }
        int Separar(std::vector<int>& Orden,int Inicio,int Fin)
        {
            const int N=int(Arbol.size());
            Arbol.emplace_back();
            const int Tam=Fin-Inicio;
            Arbol[N].N=Tam;
            if (Tam==1){Arbol[N].Tri=Orden[Inicio];return N;}
            Caja B;
            for (int J=Inicio;J<Fin;++J) B.Unir(CajaI(Orden[J]));
            const P Largo=B.Sup-B.Inf;
            int K=Largo.X>Largo.Y?0:1;
            if (Largo.Z>Eje(Largo,K)) K=2;
            auto Centro=[&](int J){const auto V=CaraI(J);return Eje(V[0]+V[1]+V[2],K);};
            const int Medio=Inicio+Tam/2;
            std::nth_element(Orden.begin()+Inicio,Orden.begin()+Medio,Orden.begin()+Fin,
                [&](int X,int Y){return Centro(X)<Centro(Y);});
            Arbol[N].Izq=Separar(Orden,Inicio,Medio);
            Arbol[N].Der=Separar(Orden,Medio,Fin);
            return N;
        }
        double Recorrer(const Objeto& B,int I,int J,double D) const
        {
            const auto& A0=Arbol[I];
            const auto& B0=B.Arbol[J];
            if (A0.C.Separacion(B0.C)>=D) return D;
            if (A0.Tri>=0 && B0.Tri>=0) return Distancia2(CaraI(A0.Tri),B.CaraI(B0.Tri),D);
            const bool Partir=A0.N>B0.N;
            int I1=Partir?A0.Izq:I,J1=Partir?J:B0.Izq,I2=Partir?A0.Der:I,J2=Partir?J:B0.Der;
            if (Arbol[I1].C.Separacion(B.Arbol[J1].C)>Arbol[I2].C.Separacion(B.Arbol[J2].C))
            {
                std::swap(I1,I2);std::swap(J1,J2);
            }
            const double T=Recorrer(B,I1,J1,D);
            return T<=0.?0.:Recorrer(B,I2,J2,T);
        }
    public:
        std::vector<P> Iniciales;
        unsigned Desde=0;
        void Cargar(const SepGeo::Visual& M,unsigned Primero=0,unsigned N=0)
        {
            assert(Arbol.empty() && Iniciales.empty());
            Desde=Primero;
            if (!N) N=M.N-Primero;
            for (unsigned I=Primero;I<Primero+N;++I) Iniciales.push_back(M.Vertice(I).P);
            Puntos=Iniciales;
            for (unsigned I=0;I<M.Tri;++I)
            {
                const auto A=M.Indice(3*I),B=M.Indice(3*I+1),C=M.Indice(3*I+2);
                if (A<Primero || A>=Primero+N) continue;
                assert(B>=Primero && B<Primero+N && C>=Primero && C<Primero+N);
                Indices.push_back({A-Primero,B-Primero,C-Primero});
            }
            Indexar();
        }
        // Recibe posturas de la malla visible en Three.js, en cm y ejes NEZ.
        // Las coordenadas de la primera muestra solo ordenan el árbol.
        void CargarMalla(std::vector<P> Vertices,std::vector<std::array<unsigned,3>> Caras)
        {
            assert(Arbol.empty() && Iniciales.empty() && !Vertices.empty() && !Caras.empty());
            for (const auto& Tri:Caras) for (const auto I:Tri) assert(I<Vertices.size());
            Iniciales=std::move(Vertices);
            Indices=std::move(Caras);
            Puntos=Iniciales;
            Indexar();
        }
        // El contacto se calcula sobre la misma lista de triángulos que
        // forma la sección del porte en el componente de Unreal.
        template<typename F>
        void CargarPrenda(const SepGeo::Visual& M,const F& Partes)
        {
            assert(Arbol.empty() && Iniciales.empty());
            for (unsigned I=0;I<M.N;++I) Iniciales.push_back(M.Vertice(I).P);
            for (const auto& V:Prenda::Puntadas) Iniciales.push_back(V.Local);
            Puntos=Iniciales;
            Partes.TriangulosPorte(M,[&](unsigned A,unsigned B,unsigned C)
            {
                assert(A<Puntos.size() && B<Puntos.size() && C<Puntos.size());
                Indices.push_back({A,B,C});
            });
            Indexar();
        }
    private:
        void Indexar()
        {
            assert(!Indices.empty());
            std::vector<int> Orden(Indices.size());
            std::iota(Orden.begin(),Orden.end(),0);
            assert(Separar(Orden,0,int(Orden.size()))==0);
        }
    public:
        template<typename F>
        void Posar(F Transformar)
        {
            for (unsigned I=0;I<Iniciales.size();++I) Puntos[I]=Transformar(Desde+I,Iniciales[I]);
            for (int I=int(Arbol.size())-1;I>=0;--I)
            {
                auto& R=Arbol[I];
                R.C=R.Tri>=0?CajaI(R.Tri):Arbol[R.Izq].C;
                if (R.Tri<0) R.C.Unir(Arbol[R.Der].C);
            }
        }
        double Distancia(const Objeto& B,double Maximo=30.) const
        {
            return std::sqrt(Recorrer(B,0,0,Maximo*Maximo));
        }
    };
    inline void VerificarTriangulos()
    {
        const Triangulo A={P{},P{10.,0.,0.},P{0.,10.,0.}};
        assert(Distancia2(A,{P{2.,2.,5.},P{2.,2.,-5.},P{8.,2.,5.}})==0.);
        assert(std::abs(Distancia2(A,{P{2.,2.,5.},P{2.,2.,7.5},P{8.,2.,5.}})-25.)<1.e-12);
        assert(Distancia2(A,{P{-1.,4.,0.},P{12.,4.,0.},P{13.,4.,0.}})==0.);
        assert(std::abs(Distancia2(A,{P{-1.,4.,.5},P{12.,4.,.5},P{13.,4.,.5}})-.25)<1.e-12);
        assert(Distancia2(A,{P{},P{},P{}})==0.);
    }
}
