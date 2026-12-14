// Ejecuta la misma reserva y los mismos cálculos de pose que el adaptador
// de ACalle sobre los binarios SPL locales. Prueba sin dispositivos de Unreal.
#include "Nucleo/Guardar.h"
#include "Nucleo/Muestreo.h"
#include "Nucleo/Ensamblaje.h"
#include "Nucleo/Cascos.h"
#include "Nucleo/Oficios.h"
#include "Tests/EnsayoManiobra.h"
#include "mallas_porte.h"
#include <cassert>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string_view>

namespace
{
    using namespace SepPorte;
    using namespace SepEnsayoPatio;
    Bulto Carga(std::istream& F)
    {
        const P V=Pie(F);
        const Q G{Leer<double>(F),Leer<double>(F),Leer<double>(F),Leer<double>(F)};
        return {{V,G},Pie(F)};
    }
    void ComprobarAlbarda()
    {
        // El saco de marcha y el del gesto deben tener la misma orientación
        // respecto al torso. El primero se expresa con FRotator en el adaptador.
        Lomo Centro;
        for (int I:{0,1})
        {
            const auto Asiento=SepOficio::EnMula(I);
            const auto Fija=Centro.Situar(0.,0.,I);
            const Bulto Marcha{{Asiento.Anclaje,Q::Azimut(Asiento.Rumbo/Grados)*
                Q::Cabeceo(Asiento.Cabeceo/Grados)*Q::Inclinar(-Asiento.Balanceo/Grados)},Asiento.Escala};
            for (P V:{P{},P{30.,0.,0.},P{0.,30.,0.},P{0.,0.,30.}})
                assert(Norma(Fija.Mundo(V)-Marcha.Mundo(V))<1.e-10);
        }
    }
    void ComprobarReferencia()
    {
        const auto Maqueta=Abrir("Content/Datos/Maqueta.spl");
        SepGeo::MuestreoReferencia Sonda;
        int Comprobadas=0;
        assert(SepGeo::Leer(Maqueta.data(),Maqueta.size(),[&](const SepGeo::Bloque& B)
        {
            if (B.Id!=-1) return;
            assert(Sonda.Preparar(B));
            for (std::uint32_t I=0;I<B.Tri*3;I+=3)
            {
                const auto A=B.Indice(I),U=B.Indice(I+1),V=B.Indice(I+2);
                if (!SepGeo::Central(A) || !SepGeo::Central(U) || !SepGeo::Central(V)) continue;
                const auto Dentro=B.Vertice(A)*.31+B.Vertice(U)*.28+B.Vertice(V)*.41;
                double Z=0.;
                assert(Sonda.Medir(Dentro,Z) && std::abs(Dentro.Z-Z)<1.e-6);
                ++Comprobadas;
            }
        }));
        assert(Comprobadas==7442);
        double Z=0.;
        assert(!Sonda.Medir({-16000.,0.,0.},Z));
        std::cout<<"   Cámara de referencia · cota interior de "<<Comprobadas<<" triángulos del MDT05 frente al SPL original.\n";
    }

    void ProbarReservas(int Hz)
    {
        using A=Sep::Acto;
        using S=Sep::Sitio;
        using U=Sep::Ubicacion;
        const Sep::Contexto Cerca{true,0,true};
        Sep::Estado E;
        const auto Orden=[&](S Lugar,A Acto){assert(Sep::Aplicar(E,Lugar,Acto,Cerca));};
        Orden(S::Martin,A::Permiso); Orden(S::Corral,A::Marca);
        Orden(S::Martin,A::Confesion); Orden(S::Sol,A::Pacto); Orden(S::Mula,A::Tomar);
        for (auto Accion:{A::CargarS1,A::DescargarS1,A::CargarS2,A::DescargarS2})
        {
            const S Lugar=Cargar(Accion)?S::Corral:S::Ines;
            const auto Guardada=Sep::Guardar(E);
            const auto Volver=[&](){
                Sep::Estado R;
                assert(Sep::Recuperar(Sep::Guardar(E),R));
                E=R;
            };
            const auto Abrir=[&](Reserva& R)
            {
                assert(!R.Abrir(E,Lugar,A::Total,Cerca,5.));
                assert(!R.Abrir(E,Lugar,Accion,Cerca,-1.));
                assert(!R.Abrir(E,Lugar,Accion,Cerca,61.));
                assert(R.Abrir(E,Lugar,Accion,Cerca,5.217));
                assert(!R.Abrir(E,Lugar,Accion,Cerca,5.217));
                assert(!R.Avanzar(-1.));
                assert(!R.Avanzar(std::numeric_limits<double>::quiet_NaN()));
                assert(!R.Avanzar(.5));
                assert(!R.Confirmar(E,Cerca,true));
            };
            Reserva R;
            Abrir(R);
            assert(!R.Avanzar(2.61));
            R.Cancelar();
            Volver();
            assert(!R.Activa() && !R.Avanzar(7.) && !R.Confirmar(E,Cerca,true) && Guardada==Sep::Guardar(E));
            Abrir(R);
            assert(R.Avanzar(5.) && !R.Confirmar(E,Cerca,false));
            assert(!R.Activa() && Guardada==Sep::Guardar(E));
            Abrir(R);
            auto Lejos=Cerca;
            Lejos.MulaCerca=false;
            assert(R.Avanzar(5.) && !R.Confirmar(E,Lejos,true));
            assert(!R.Activa() && Guardada==Sep::Guardar(E));
            Abrir(R);
            auto Caducada=E;
            ++Caducada.Revision;
            assert(R.Avanzar(5.) && !R.Confirmar(Caducada,Cerca,true) && !R.Activa());
            Abrir(R);
            const int Antes=E.Revision;
            while (!R.Avanzar(1./Hz)) assert(Guardada==Sep::Guardar(E));
            assert(R.Confirmar(E,Cerca,true) && E.Revision==Antes+1);
            const int Numero=Indice(Accion);
            assert(Numero>=0 && Numero<2);
            assert(E.Sacos[Numero]==(Cargar(Accion)?U::Mula:U::Horno));
            const auto Completa=Sep::Guardar(E);
            Volver();
            assert(E.Pacto && E.Ramal==(Accion!=A::DescargarS2) && Completa==Sep::Guardar(E));
            assert(!R.Confirmar(E,Cerca,true) && !R.Abrir(E,Lugar,Accion,Cerca,5.217));
            assert(Completa==Sep::Guardar(E));
        }
        Orden(S::Sol,A::Aceptar);
        Sep::Estado Amanecer;
        assert(Sep::Recuperar(Sep::Guardar(E),Amanecer));
        assert(Amanecer.Dia==2 && Amanecer.Resolucion==Sep::Final::Privada &&
               Amanecer.DeudaElvira==1 && Amanecer.Pan()==12 && Amanecer.Cola()==2);
    }
    void Comparar(const Banco& Mundo,std::istream& F,int Hz)
    {
        const auto Suelo=[&](P V){return Mundo.Z(V);};
        const auto Muro=[&](P V,double R){return Mundo.Lindes.Cerca(V,R,true,Suelo);};
        const auto CargarSaco=Leer<bool>(F);
        const auto I=Leer<int>(F);
        const P Animal=Pie(F);
        const double Giro=Leer<double>(F);
        const P Mesa=Pie(F);
        const double Reloj=Leer<double>(F);
        const bool Otra=Leer<bool>(F);
        const Bulto EnMula=Carga(F),EnMesa=Carga(F);
        const bool OtroEnBase=Leer<bool>(F);
        std::vector<int> Modelos;
        Disposicion D;
        D.Situar(CargarSaco,I,Animal,Giro,Mesa,EnMula,EnMesa);
        D.OtroEnCorral=CargarSaco && OtroEnBase;
        D.Apoyo.Preparar(Animal,Giro,I,Otra,Reloj,Suelo);
        assert(Norma(EnMula.Base.Pos-D.Apoyo.Situar(CargarSaco?0.:1.,0.,I).Base.Pos)<.001);
        const int Vecinos=Leer<int>(F);
        for (int J=0;J<Vecinos;++J)
        {
            Persona V;
            V.Pie=Pie(F);
            Modelos.push_back(Leer<int>(F));
            V.Primero=Modelos.back()==25;
            V.Giro=Leer<double>(F);
            D.Gente.push_back(V);
        }
        std::cout<<"  "<<(CargarSaco?"Carga":"Descarga")<<" S"<<I+1<<" · ";
        Camino M;
        assert(Buscar(D,M,Muro));
        PasoLateral Paso=Ceder(D,M,Muro);
        const double Largo=Leer<double>(F),Atras=Leer<double>(F),Inicio=Leer<double>(F),Fin=Leer<double>(F),MargenFila=Leer<double>(F);
        assert(std::abs(Paso.Largo-Largo)<.001 && std::abs(Paso.Atras-Atras)<.001 &&
               std::abs(Paso.Inicio-Inicio)<.001 && std::abs(Paso.Fin-Fin)<.001 && std::abs(Paso.Margen-MargenFila)<.001);
        const double Segundos=Leer<double>(F),Margen=Leer<double>(F);
        const int N=Leer<int>(F);
        std::vector<P> Ruta;
        for (int J=0;J<N;++J) Ruta.push_back(Pie(F));
        std::cout<<Segundos<<" / "<<M.Duracion<<" s, "<<M.Margen<<" / "<<Margen<<" cm, "<<M.Ruta.size()<<" / "<<N<<" quiebros. Paso "<<Paso.Largo<<" cm, margen "<<Paso.Margen<<" cm.\n";
        assert(std::abs(Segundos-M.Duracion)<1.e-6 && std::abs(M.Margen-Margen)<.001 && int(M.Ruta.size())==N);
        for (int J=0;J<N;++J) assert(Plano(Ruta[J],M.Ruta[J])<.001);
        const int Golpes=Leer<int>(F);
        assert(Golpes==int(M.Pasos.size())-1);
        for (int J=1;J<=Golpes;++J) assert(std::abs(Leer<double>(F)-M.Pisada(J))<1.e-6);
        Figura Base;
        assert(Base.Preparar(Mundo.ClipsUE[15],Mundo.FiguraUE[15],Mundo.FiguraUE[20+I]));
        double Diferencias[10]{};
        std::vector<P> Prendas(Prenda::Total);
        const auto Contrastar=[&](int K,double Dato){Diferencias[K]=std::max(Diferencias[K],std::abs(Dato));};
        const int Tiempos=Leer<int>(F);
        for (int J=0;J<Tiempos;++J)
        {
            const double T=Leer<double>(F);
            Gesto G;
            G.Muestra(Base,D,M,T,Suelo);
            Contrastar(0,Norma(G.Cuerpo.Pos-Pie(F)));
            Contrastar(1,Delta(G.Huella.Raiz.Giro-Leer<double>(F)));
            const Bulto B=Carga(F);
            Contrastar(2,Norma(G.Saco.Base.Pos-B.Base.Pos));
            Contrastar(3,Norma(G.Saco.Mundo({22.,15.,11.})-B.Mundo({22.,15.,11.})));
            Contrastar(4,G.Cerrar-Leer<double>(F));
            for (int K:{7,9,0,1,2,4,3,5})
            {
                const P A=G.Cuerpo.Mundo(G.Grupo[K].Pos),B1=Pie(F),E=A-B1;
                Contrastar(K>5?5:K>1?7:6,Norma(E));

            }
            for (const auto& K:G.Palma) Contrastar(8,Norma(K-Pie(F)));
            Prenda::Posar(G.Grupo,[&](unsigned K,P V){Prendas[K]=G.Cuerpo.Mundo(V);});
            for (unsigned Lado:{0u,1u}) for (unsigned InicioGrupo:{0u,Prenda::Manga})
            {
                const unsigned NGrupo=InicioGrupo==0?Prenda::Manga:Prenda::Mano;
                for (unsigned K=0;K<7;++K)
                {
                    const unsigned Indice=(103u*unsigned(J)+137u*K)%NGrupo;
                    const P V=Prendas[Lado*Prenda::PorLado+InicioGrupo+Indice];
                    Contrastar(9,Norma(V-Pie(F)));
                }
            }
        }
        std::cout<<"    Comparadas "<<Tiempos<<" poses. Raíz "<<Diferencias[0]<<" cm, giro "<<Diferencias[1]<<" rad, saco "<<Diferencias[2]<<" cm, sonda "<<Diferencias[3]<<" cm, cierre "<<Diferencias[4]<<", pies "<<Diferencias[5]<<" cm, torso "<<Diferencias[6]<<" cm, codos "<<Diferencias[7]<<" cm, palmas "<<Diferencias[8]<<" cm.\n";
        // En el contacto se muestrean superficies FIG1 en precisión simple.
        std::cout<<"    153 OK  "<<28*Tiempos<<" vértices de manga y mano, error máximo "<<Diferencias[9]
                 <<" cm. "<<Golpes<<" instantes de contacto del pie.\n";
        for (int K=0;K<10;++K) assert(Diferencias[K]<(K>=7?.04:.0001));
        const auto ComprobarVista=[&](P V,double R)
        {
            return Mundo.Lindes.Tramo({V,V,true,R},0.,true,Suelo,V.Z).Hay;
        };
        const int Camaras=Leer<int>(F);
        assert(Camaras==4);
        for (int J=0;J<Camaras;++J)
        {
            const double Aspecto=Leer<double>(F);
            const bool Quieta=Leer<bool>(F);
            const int Muestras=Leer<int>(F);
            Encuadre E;
            assert(E.Elegir(D,M,Aspecto,Quieta,Suelo,ComprobarVista));
            if (Quieta) assert(std::abs(E.Giro)<=.514 && (E.Alza==143. || E.Alza==174. || E.Alza==204.6));
            double Error=0.,ErrorDir=0.,Minimo=1.;
            for (int K=0;K<Muestras;++K)
            {
                const double T=Leer<double>(F);
                const auto Vista=E.Leer(M,T,Suelo,ComprobarVista);
                const auto Ojo=Pie(F),Eje=Pie(F);
                Error=std::max(Error,Norma(Ojo-Vista.Ojo));
                ErrorDir=std::max(ErrorDir,Norma(Eje-Uni(Vista.Blanco-Vista.Ojo)));
                Minimo=std::min(Minimo,Vista.Fraccion);
            }
            assert(Error<.001 && ErrorDir<1.e-6 && Minimo>.99);
            std::cout<<"    Cámara "<<J<<" · "<<E.Azimut<<" + "<<E.Giro<<" rad, eje "<<ErrorDir
                     <<", error de ojo "<<Error<<" cm, paso "<<Minimo<<".\n";
        }
        if (Hz>0) assert(MedirMallas(Mundo,D,M,Base,Paso,Modelos,OtroEnBase,Hz));
        // En Three.js el carro toma dos pendientes. ACalle ajusta las ruedas
        // y dos puntales a la rasante. Repetir con el transformado de ese carro.
        const SepGeo::PlanoIndicio Guia(Mesa,D.Mesa.Angulo);
        const auto R=CargarSaco?SepOficio::Asentar(Guia,Mundo.FiguraUE[22],Suelo):SepOficio::Apoyo{};
        const P Ancla=CargarSaco?SepOficio::EnCarro(I):SepOficio::EnPuesto(I);
        const Bulto Apoyada{{Guia.Mundo(R.Girar(Ancla)),Q::Azimut(D.Mesa.Angulo)*Q::Cabeceo(R.Cabeceo)*
                              Q::Inclinar(-R.Balanceo)}};
        for (P V:{P{},P{30.,0.,0.},P{0.,30.,0.},P{0.,0.,30.}})
            assert(Norma(Apoyada.Mundo(V)-Guia.Mundo(R.Girar(Ancla+V)))<1.e-9);
        const double Diferencia=Norma(Apoyada.Base.Pos-EnMesa.Base.Pos);
        assert(Diferencia<(CargarSaco?10.:.001));
        if (CargarSaco)
        {
            D.A=Apoyada;
            Camino Ajustado;
            assert(Buscar(D,Ajustado,Muro));
            std::cout<<"    Carro con llantas y puntales · anclaje a "<<Diferencia
                     <<" cm de la postura de Three.js. Duración "<<Ajustado.Duracion<<" s.\n";
            for (double Formato:{16./9.,9./16.}) for (bool Quieta:{false,true})
            {
                Encuadre E;
                assert(E.Elegir(D,Ajustado,Formato,Quieta,Suelo,ComprobarVista));
                for (int K=0;K<=std::ceil(60.*Ajustado.Duracion);++K)
                {
                    const double T=std::min(Ajustado.Duracion,double(K)/60.);
                    const auto Vista=E.Leer(Ajustado,T,Suelo,ComprobarVista);
                    assert(Vista.Fraccion>.99);
                }
            }
            if (Hz>0) assert(MedirMallas(Mundo,D,Ajustado,Base,Ceder(D,Ajustado,Muro),Modelos,OtroEnBase,Hz));
        }
    }
}

int main(int argc,char** argv)
{
    SepPrueba::VerificarTriangulos();
    ComprobarAlbarda();
    std::cout<<std::unitbuf;
    for (int Frecuencia:{7,24,60,120}) ProbarReservas(Frecuencia);
    std::cout<<"   Cuatro cadencias. Cancelación a mitad del traslado, pérdida de acceso, cambio de turno y guardado entre los dos sacos. Pacto y deuda al día siguiente.\n";
    if (argc==2 && std::string_view(argv[1])=="--sin-datos") return 0;
    if (argc>1) return 2;
    ComprobarReferencia();
    Banco Mundo;
    Sep::Estado Ultima;
    SepEnsayoManiobra::Registro Datos;
    assert(SepEnsayoManiobra::Preparar(Ultima));
    SepVoces::Historia Oidas,Leidas;
    const auto Voz=SepVoces::Indice(Ultima,0);
    assert(Oidas.Escuchar(Ultima,0,Voz,Ultima.Revision,true));
    assert(Leidas.Leer(Oidas.Datos.data(),Oidas.Largo*3,Ultima) && Leidas.Recuerda(Voz));
    const auto DatosMaqueta=Abrir("Content/Datos/Maqueta.spl");
    SepGeo::Linderos Lindes;
    assert(SepGeo::Leer(DatosMaqueta.data(),DatosMaqueta.size(),[&](const SepGeo::Bloque& B){Lindes.Edificio(B);}));
    assert(SepEnsayoManiobra::Ensayar(Mundo.Terreno,Lindes,Mundo.ClipsUE[15],Mundo.FiguraUE[15],
                                         Mundo.FiguraUE[21],Ultima,Datos));
    assert(Sep::Aplicar(Ultima,Sep::Sitio::Sol,Sep::Acto::Aceptar));
    assert(!Sep::Aplicar(Ultima,Sep::Sitio::Sol,Sep::Acto::Aceptar));
    assert(Leidas.Leer(Oidas.Datos.data(),Oidas.Largo*3,Ultima) && Leidas.Recuerda(Voz));
    assert(Ultima.Dia==2 && Ultima.DeudaElvira==1 && Ultima.Pan()==12 && Ultima.Cola()==2);
    std::cout<<"   Ensayo compartido con la prueba de editor · "<<Datos.Cuadros<<" poses, "
             <<Datos.PasoLateral<<" cm de cesión.\n";
    std::ifstream F("Pruebas/UE/porte.txt");
    constexpr int Hz=60;
    for (int I=0;I<4;++I) Comparar(Mundo,F,Hz);
    F>>std::ws;
    assert(F.eof());
    std::cout<<"139 OK  Dos cargas y dos entregas. Cuerpos y sacos por triángulos, relevo de cola, cámaras y persistencia. Sin ejecutar el motor.\n";
}
