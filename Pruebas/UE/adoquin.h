#pragma once
#include "Nucleo/Caliza.h"
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

// Oráculo independiente del conversor Python. Recalcula el trazado F01/F02
// de Plaza de España y las coordenadas del despiece de Plaza del Trigo.
struct ControlPlaza
{
    struct Medidas
    {
        std::size_t Vertices=0,Riesgos=0;
        double ErrorMM=0.,ErrorRad=0.,MaxDirecto=0.,MaxSeparado=0.;
    } Plaza,Trigo,Canal,Jardin,Carcel,Barbacana,Regidor,Torreones;
    std::size_t InvertidasBA=0,AuxiliaresBA=0,AuxiliaresFabrica=0;
    double AreaT02=0.,AreaBA01=0.;
    std::size_t Dominantes=0,TotalCalzadas=0,Curva=0,Altos=0,PlanosAuxiliares=0;
    double ErrorCalzadas=0.,ErrorAlto=0.,ErrorTono=0.;
    std::size_t Grises=0,TonoBorde=0,TonoInterior=0;
    double AreaP01=0.,AreaP05=0.,AreaT01=0.,AreaSubida=0.,AreaJardin=0.;

    // Redondeo al representable más cercano de IEEE binary16 para los
    // rangos de esta prueba, incluidos residuos subnormales.
    static double Mitad(double X)
    {
        int Exponente=0;
        std::frexp(X,&Exponente);
        const double Paso=std::ldexp(1.,std::max(-24,Exponente-11));
        return std::nearbyint(X/Paso)*Paso;
    }
    static double Reunir(float F,bool Atlas)
    {
        const auto Eje=SepCaliza::Desdoblar(F,Atlas);
        assert((Atlas ? (F>=0.f && F<=1.f) : std::abs(F)<=32.f) && Mitad(Eje.Grueso)==Eje.Grueso);
        assert(Eje.Grueso+Eje.Fino==F && std::abs(Eje.Fino)<=1.f/(Atlas?4096.f:std::abs(F)>16.f?128.f:256.f));
        return Eje.Grueso+Mitad(Eje.Fino);
    }
    void VerificarExterior(const SepGeo::Visual& M)
    {
        auto& R=M.Canal()?Canal:Jardin;
        std::vector<SepCaliza::Derivadas> Datos(M.N);
        std::vector<bool> Usado(M.N);
        double& Area=M.Canal()?AreaSubida:AreaJardin;
        for (std::uint32_t I=0;I<M.Tri*3;I+=3)
        {
            const auto A=M.Vertice(M.Indice(I)).P,B=M.Vertice(M.Indice(I+1)).P,C=M.Vertice(M.Indice(I+2)).P;
            const double D=(B.Y-A.Y)*(C.X-A.X)-(C.Y-A.Y)*(B.X-A.X);
            assert(D>0.);
            for (int J=0;J<3;++J) Usado[M.Indice(I+J)]=true;
            Area+=D/20000.;
        }
        const auto Revisar=[&](std::uint32_t I,SepGeo::Posicion T,bool Invertir,bool Plano)
        {
            using namespace SepCaliza;
            if (!Usado[I]) return;
            assert(!Plano);
            const auto Q=M.Vertice(I);
            const auto N=Q.Normal;
            const double X=Q.P.Y*.01,Y=Q.P.X*.01,Z=Q.P.Z*.01-.010;
            assert(N.Z>.1 && std::abs(Producto(T,N))<1.e-5 && std::abs(Producto(T,T)-1.)<1.e-5);
            double DU,DV;
            if (M.Canal())
            {
                constexpr double Este=-.9135454576426008,Norte=.40673664307580054;
                assert(Invertir && Q.U>0. && Q.U<1. && Q.V>0. && Q.V<1.);
                DU=Q.U*94.208-(X*Este+Y*Norte+20.5);
                DV=(1.-Q.V)*16.384-(X*Norte-Y*Este-6.4);
                const auto U=Unitario(P{Norte,Este,-(Norte*N.X+Este*N.Y)/N.Z});
                const auto W=Cruz(U,T);
                R.ErrorRad=std::max(R.ErrorRad,std::atan2(std::sqrt(Producto(W,W)),Producto(U,T)));
            }
            else
            {
                constexpr double S=.5299192642332049,C=.848048096156426;
                const bool Abrupta=N.Z<std::max(std::abs(N.X),std::abs(N.Y));
                Dominantes+=Abrupta;
                const double U=Abrupta?(std::abs(N.Y)>std::abs(N.X)?-Y:X):X*S+Y*C;
                const double V=Abrupta?Z:X*C-Y*S;
                DU=std::remainder(1.86*Q.U-U,1.86);
                DV=std::remainder(1.86*Q.V-V,1.86);
                const double F=.18*std::sin(X*1.173+Y*.29)+.08*std::sin(Y*2.67-X*.28);
                assert(std::abs(Q.R*1.2/255.-(.95+.9*F))<.00236);
                assert(std::abs(Q.G*1.2/255.-(.98+.54*F))<.00236);
                assert(std::abs(Q.B*1.2/255.-(.88+.52*F))<.00236);
            }
            R.ErrorMM=std::max(R.ErrorMM,1000.*std::hypot(DU,DV));
            const double A=M.Canal()?94.208:1.86,B=M.Canal()?16.384:1.86;
            const double PC=1000.*std::hypot((Mitad(Q.U)-Q.U)*A,(Mitad(Q.V)-Q.V)*B);
            const double PS=1000.*std::hypot((Reunir(Q.U,M.Atlas())-Q.U)*A,(Reunir(Q.V,M.Atlas())-Q.V)*B);
            R.MaxDirecto=std::max(R.MaxDirecto,PC);
            R.MaxSeparado=std::max(R.MaxSeparado,PS);
            ++R.Vertices;
        };
        assert(SepCaliza::Tangentes(M,Datos.data(),Datos.size(),Revisar));
    }

    void VerificarPano(const SepGeo::Visual& M)
    {
        auto& R=M.Carcel()?Carcel:M.Hiladas()?Barbacana:M.Regidor()?Regidor:Torreones;
        const double Ancho=M.Carcel()?24.:M.Regidor()?9.9381:M.Hiladas()?2.16:4.;
        const double Fondo=M.Carcel()?12.:M.Regidor()?10.53:Ancho;
        std::vector<SepCaliza::Derivadas> Datos(M.N);
        if (!M.Fabrica())
        {
            double& Area=M.Carcel()?AreaT02:AreaBA01;
            for (std::uint32_t I=0;I<M.Tri*3;I+=3)
            {
                const auto A=M.Vertice(M.Indice(I)).P,B=M.Vertice(M.Indice(I+1)).P,C=M.Vertice(M.Indice(I+2)).P;
                const double D=(B.Y-A.Y)*(C.X-A.X)-(C.Y-A.Y)*(B.X-A.X);
                assert(D>0.);
                Area+=D/20000.;
            }
        }
        const auto Revisar=[&](std::uint32_t I,SepGeo::Posicion T,bool Invertir,bool Plano)
        {
            using namespace SepCaliza;
            const auto Q=M.Vertice(I);
            const auto N=Q.Normal;
            assert(std::abs(Producto(T,N))<1.e-5 && std::abs(Producto(T,T)-1.)<1.e-5);
            if (M.Carcel())
            {
                assert(!Invertir && !Plano);
                const double X=Q.P.Y*.01,Y=Q.P.X*.01;
                const double U=.03070946595301519*X+.02816096255442473*Y+.8306456407137063;
                const double V=1.-(-.05632192510884946*X+.06141893190603038*Y+4.116815557106701);
                R.ErrorMM=std::max(R.ErrorMM,1000.*std::hypot(Ancho*(Q.U-U),Fondo*(Q.V-V)));
                const double E=.03070946595301519,L=.02816096255442473;
                const auto VectorU=Unitario(P{L,E,-(L*N.X+E*N.Y)/N.Z});
                const auto Cruzado=Cruz(VectorU,T);
                R.ErrorRad=std::max(R.ErrorRad,std::atan2(std::sqrt(Producto(Cruzado,Cruzado)),Producto(VectorU,T)));
            }
            else if (M.Hiladas())
            {
                InvertidasBA+=Invertir;
                AuxiliaresBA+=Plano;
                SepGeo::Visual Alternativa=M;
                Alternativa.ReponerAsfalto=true;
                const auto A=Alternativa.Vertice(I);
                assert(Alternativa.Asfalto() && !Alternativa.Hiladas());
                assert(A.P.X==Q.P.X && A.P.Y==Q.P.Y && A.P.Z==Q.P.Z && A.A==Q.A && A.R==Q.R);
                const double E=Q.P.Y*.01-(A.U+16.)*1.82,L=Q.P.X*.01-(18.-A.V)*1.82;
                R.ErrorMM=std::max(R.ErrorMM,1000.*std::hypot(E,L));
            }
            else AuxiliaresFabrica+=Plano;
            const double DU=Q.U-Reunir(Q.U,M.UVLimitada()),DV=Q.V-Reunir(Q.V,M.UVLimitada());
            R.MaxSeparado=std::max(R.MaxSeparado,1000.*std::hypot(DU*Ancho,DV*Fondo));
            R.MaxDirecto=std::max(R.MaxDirecto,1000.*std::hypot((Q.U-Mitad(Q.U))*Ancho,(Q.V-Mitad(Q.V))*Fondo));
            ++R.Vertices;
        };
        assert(SepCaliza::Tangentes(M,Datos.data(),Datos.size(),Revisar));
    }

    void Leer(const SepGeo::Visual& M)
    {
        if (M.Carcel() || M.Hiladas() || M.Fabrica())
        {
            VerificarPano(M);
            if (M.Hiladas())
            {
                SepGeo::Visual Alternativa=M;
                Alternativa.ReponerAsfalto=true;
                Leer(Alternativa);
            }
            return;
        }
        if (M.Calzada() || M.Muro() || M.Tono())
        {
            std::vector<SepCaliza::Derivadas> Datos(M.N);
            assert(!M.Atlas() && !M.Caliza());
            const auto Revisar=[&](std::uint32_t I,SepGeo::Posicion T,bool Invertir,bool Plano)
            {
                using namespace SepCaliza;
                const auto Q=M.Vertice(I);
                assert(std::abs(Producto(T,Q.Normal))<1.e-5 && std::abs(Producto(T,T)-1.)<1.e-5);
                const double DU=Q.U-Reunir(Q.U,false),DV=Q.V-Reunir(Q.V,false);
                if (M.Muro())
                {
                    const auto* Inicio=M.Puntos+36*I;
                    const double U=SepGeo::Escalar<float>(Inicio+24),V=SepGeo::Escalar<float>(Inicio+28);
                    const double E=88000./3.*(U*3./88.-Reunir(Q.U,false));
                    const double Z=44000./3.*(1.-(1.-V-75.5)*3./44.-Reunir(Q.V,false));
                    ErrorAlto=std::max(ErrorAlto,std::hypot(E,Z));
                    ++Altos;
                    return;
                }
                assert(M.Parte==2003 && Q.Normal.Z>0.);
                if (M.Tono())
                {
                    assert(!Invertir && !Plano && Q.R==Q.G && Q.R==Q.B);
                    assert(Q.R>=212 && Q.R<=252);
                    if (Q.A==0)++TonoBorde;
                    else if (Q.A==255)++TonoInterior;
                    else ++Grises;
                    ErrorTono=std::max(ErrorTono,1820.*std::hypot(DU,DV));
                    return;
                }
                if (M.Calzada()!=11)assert(Invertir && !Plano);
                else { ++Curva; PlanosAuxiliares+=Plano; }
                const double Escala=(M.Calzada()==11 || M.Calzada()==8)?3250.:1860.;
                ErrorCalzadas=std::max(ErrorCalzadas,Escala*std::hypot(DU,DV));
                ++TotalCalzadas;
            };
            assert(SepCaliza::Tangentes(M,Datos.data(),Datos.size(),Revisar));
            return;
        }
        if (!M.FirmeConMapa()) return;
        assert(M.Parte==2003 && !M.Caliza() && M.Metal==0.f);
        if (M.Canal() || M.Jardin()) {VerificarExterior(M); return;}
        const bool Principal=M.Plaza()==1;
        const bool Atlas=M.Trigo();
        assert(Atlas || Principal || M.Plaza()==5);
        auto& R=Atlas ? Trigo : Plaza;
        const double Ancho=Atlas?16.:Principal?3.84:3.60;
        const double Fondo=Atlas?8.:Principal?3.84:3.52;
        const double Este=Atlas?-.8286661742389041:.914166836;
        const double Norte=Atlas?-.5597431300804487:-.405338125;
        std::vector<SepCaliza::Derivadas> Datos(M.N);
        const auto Ensayar=[&](std::uint32_t I,SepGeo::Posicion T,bool Invertir,bool Plano)
        {
            using namespace SepCaliza;
            assert(!Plano && !Invertir);
            const auto Q=M.Vertice(I);
            const auto N=Q.Normal;
            assert(std::abs(Producto(T,T)-1.)<1.e-6 && std::abs(Producto(T,N))<1.e-6 && N.Z>.9);
            const double X=Q.P.Y*.01-(Atlas?40.77:56.5);
            const double Y=Q.P.X*.01+(Atlas?41.27:22.25);
            const double Du=Q.U*Ancho-(X*Este+Y*Norte+(Atlas?1.:0.));
            const double Dv=Q.V*Fondo-(X*Norte-Y*Este+(Atlas?.5:0.));
            R.ErrorMM=std::max(R.ErrorMM,1000.*std::hypot(Du,Dv));
            const auto Error=[&](double A,double B)
            {
                return 1000.*std::hypot((A-Q.U)*Ancho,(B-Q.V)*Fondo);
            };
            const double Directo=Error(Mitad(Q.U),Mitad(Q.V));
            const double Separado=Error(Reunir(Q.U,Atlas),Reunir(Q.V,Atlas));
            assert(Separado<=Directo+1.e-9);
            R.Riesgos+=Directo>6.;
            R.MaxDirecto=std::max(R.MaxDirecto,Directo);
            R.MaxSeparado=std::max(R.MaxSeparado,Separado);
            // Proyecta el eje de la hilada en el plano tangente de la rasante.
            const auto U=Unitario(P{Norte,Este,-(Norte*N.X+Este*N.Y)/N.Z});
            const auto W=Cruz(U,T);
            R.ErrorRad=std::max(R.ErrorRad,std::atan2(std::sqrt(Producto(W,W)),Producto(U,T)));
            assert(Producto(Cruz(N,T),P{-Este,Norte,0.})>.9);
            ++R.Vertices;
        };
        assert(SepCaliza::Tangentes(M,Datos.data(),Datos.size(),Ensayar));
        double& Area=Atlas?AreaT01:Principal?AreaP01:AreaP05;
        for (std::uint32_t I=0;I<M.Tri*3;I+=3)
        {
            const auto A=M.Vertice(M.Indice(I)).P,B=M.Vertice(M.Indice(I+1)).P,C=M.Vertice(M.Indice(I+2)).P;
            const double D=(B.Y-A.Y)*(C.X-A.X)-(C.Y-A.Y)*(B.X-A.X);
            assert(D>0.);
            Area+=D/20000.;
        }
    }

    void Resumen() const
    {
        assert(Carcel.Vertices==1244 && std::abs(AreaT02-138.6159)<.001 && Carcel.ErrorMM<.01);
        assert(Carcel.ErrorRad<1.e-4 && Carcel.MaxSeparado<.004);
        assert(Barbacana.Vertices==7918 && std::abs(AreaBA01-368.5)<.002 && Barbacana.ErrorMM<.005);
        assert(Barbacana.MaxSeparado<.01 && AuxiliaresBA<8 && InvertidasBA>Barbacana.Vertices-8);
        std::cout<<"145 OK  T02 · "<<AreaT02<<" m², "<<Carcel.Vertices<<" vértices. Desvío UV "
                 <<Carcel.ErrorMM<<" mm. En BA01, "<<AreaBA01<<" m², "<<InvertidasBA
                 <<" tangentes según el eje y "<<AuxiliaresBA<<" auxiliares. Alternativa de asfalto con UV a "
                 <<Barbacana.ErrorMM<<" mm. Misma geometría y opacidad.\n";
        assert(Regidor.Vertices==11532 && Torreones.Vertices==51100);
        assert(Regidor.MaxSeparado<.003 && Torreones.MaxSeparado<.012);
        std::cout<<"146 OK  FP16 · desvío de UV1 + UV2 en mm. Regidor "<<Regidor.MaxSeparado
                 <<", torreones "<<Torreones.MaxSeparado<<", Cárcel "<<Carcel.MaxSeparado<<", BA01 "
                 <<Barbacana.MaxSeparado<<". Tangentes auxiliares en paños verticales "<<AuxiliaresFabrica<<".\n";
        assert(TotalCalzadas>12000 && Curva>3000 && Altos>200);
        std::cout<<"98 OK  Teselas métricas · "<<TotalCalzadas<<" vértices, "<<Curva<<" en LF01 y "
                 <<PlanosAuxiliares<<" tangentes auxiliares. Desvío FP16 máximo "<<ErrorCalzadas<<" mm.\n";
        std::cout<<"99 OK  Remate y merlones · "<<Altos<<" UV métricas a la misma escala del paño inferior. "
                 <<"Desvío FP16 máximo "<<ErrorAlto<<" mm.\n";
        assert(Grises>500 && TonoBorde>130 && TonoInterior>2000 && ErrorTono<.006);
        std::cout<<"106 OK  Tono de Fueros · "<<Grises<<" puntos intermedios, sin juntas. Desvío FP16 máximo "
                 <<ErrorTono<<" mm.\n";
        assert(ErrorCalzadas<.006 && ErrorAlto<.04 && PlanosAuxiliares<Curva/100);
        assert(Canal.Vertices==10511 && std::abs(AreaSubida-341.0773)<.002);
        assert(Canal.ErrorMM<.015 && Canal.MaxSeparado<.006 && Canal.ErrorRad<1.e-4);
        std::cout<<"92 OK  ES01 · "<<AreaSubida<<" m², "<<Canal.Vertices<<" vértices. Desvío UV máximo "
                 <<Canal.ErrorMM<<" mm. Simulación FP16 "<<Canal.MaxDirecto<<" mm directo y "<<Canal.MaxSeparado<<" mm con UV1 + UV2.\n";
        assert(Jardin.Vertices>7000 && Dominantes>0 && std::abs(AreaJardin-211.7074)<.002);
        assert(Jardin.ErrorMM<.015 && Jardin.MaxSeparado<.006);
        std::cout<<"94 OK  J01 · "<<AreaJardin<<" m², "<<Jardin.Vertices<<" vértices, "<<Dominantes
                 <<" sobre planos inclinados con UV vertical. Desvío UV máximo "<<Jardin.ErrorMM<<" mm.\n";
        const auto& [Vertices,Riesgos,ErrorMM,ErrorRad,MaxDirecto,MaxSeparado]=Plaza;
        assert(Vertices>2000 && std::abs(AreaP01-290.0398)<.001 && std::abs(AreaP05-100.8352)<.001);
        assert(ErrorMM<.01 && ErrorRad<1.e-5);
        assert(Riesgos>0 && MaxDirecto>6. && MaxSeparado<.006);
        std::cout<<"69 OK  Simulación de atributos FP16 · "<<Riesgos
                 <<" vértices superarían los 6 mm con UV directa. Máximos "<<MaxDirecto
                 <<" mm en un canal y "<<MaxSeparado<<" mm con UV1 + UV2. Sin motor.\n";
        std::cout<<"64 OK  Adoquín · P01 y P05 sobre "<<AreaP01+AreaP05<<" m², "<<Vertices
                 <<" vértices. Desvío UV máximo "<<ErrorMM<<" mm y angular "<<ErrorRad*1.e6<<" µrad.\n";
        // Mortero y piezas comparten los ejes. La superficie de esta suma
        // incluye el soporte y las losas. La huella efectiva se mide en losas.py.
        assert(Trigo.Vertices>20000 && std::abs(AreaT01-(88.8025+85.1868))<.001);
        assert(Trigo.ErrorMM<.01 && Trigo.ErrorRad<1.e-5 && Trigo.MaxSeparado<.002);
        std::cout<<"71 OK  Atlas T01 · "<<Trigo.Vertices<<" vértices. Desvío UV máximo "
                 <<Trigo.ErrorMM<<" mm y angular "<<Trigo.ErrorRad*1.e6<<" µrad. Atributo FP16 "
                 <<Trigo.MaxDirecto<<" mm directo y "<<Trigo.MaxSeparado<<" mm con UV1 + UV2.\n";
    }
};
