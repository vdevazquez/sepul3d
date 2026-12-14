// Las posiciones ya vienen dibujadas por la figura de la versión web.
// Solo la lectura de triángulos y la búsqueda de mínimos se hacen en C++.
#include "triangulos.h"
#include <iostream>
#include <iomanip>
#include <cstdint>
#include <bit>
namespace
{
    static_assert(std::endian::native==std::endian::little && sizeof(unsigned)==4);
    static_assert(sizeof(SepPrueba::P)==24 && sizeof(std::array<unsigned,3>)==12);
    template<class T> void Recibir(T* P,std::size_t N=1)
    {
        if (!std::cin.read(reinterpret_cast<char*>(P),std::streamsize(sizeof(T)*N))) std::exit(2);
    }
    unsigned Entero()
    {
        unsigned N{};
        Recibir(&N);
        return N;
    }
    struct Pano
    {
        SepPrueba::Objeto Cuerpo;
        std::vector<SepPrueba::P> Puntos;
        void Iniciar()
        {
            const unsigned N=Entero(),T=Entero();
            assert(N>0 && N<30000 && T>0 && T<60000);
            Puntos.resize(N);
            std::vector<std::array<unsigned,3>> Caras(T);
            Recibir(Caras.data(),T);
            Recibir(Puntos.data(),N);
            Cuerpo.CargarMalla(Puntos,std::move(Caras));
        }
        void Posar()
        {
            Recibir(Puntos.data(),Puntos.size());
            Cuerpo.Posar([&](unsigned K,SepPrueba::P){return Puntos[K];});
        }
    };
}

int main()
{
    std::ios::sync_with_stdio(false);
    SepPrueba::VerificarTriangulos();
    assert(Entero()==0x31444552);
    std::cout<<std::setprecision(10);
    for (unsigned Saco=1;Saco<=2;++Saco)
    {
        assert(Entero()==Saco);
        const unsigned Cuadros=Entero(),Prendas=Entero(),Tablas=Entero();
        assert(Cuadros>2 && Cuadros<=2000 && Prendas>1 && Prendas<32 && Tablas>0 && Tablas<8);
        std::vector<Pano> Mujer(Prendas),Carro(Tablas);
        for (auto& V:Mujer) V.Iniciar();
        for (auto& V:Carro) V.Iniciar();
        for (unsigned K=0;K<Cuadros;++K)
        {
            for (auto& V:Mujer) V.Posar();
            for (auto& V:Carro) V.Posar();
            std::cout<<Saco<<" "<<K;
            for (auto& A:Mujer)
            {
                double Menor=8.;
                for (auto& B:Carro) Menor=A.Cuerpo.Distancia(B.Cuerpo,Menor);
                std::cout<<" "<<Menor*10.;
            }
            std::cout<<"\n";
        }
    }
    assert(std::cin.peek()==std::char_traits<char>::eof());
}
