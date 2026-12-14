#pragma once
#include "Nucleo/Convivencia.h"
#include "Nucleo/Guardar.h"
#include "Nucleo/Perfil.h"

struct Cruces
{
    const Planta& Ciudad;
    P Casa{},Domingo{};
    SepCalle::Ronda Pase;
    SepCalle::Caminante Lope{},Vecinos[2]{};
    bool Vuelta=false;
    double VelMax=0.,MargenMin=1.e6,SeparacionPie=1.e6,SeparacionMula=1.e6;
    double Distancia[2]={1.e6,1.e6},Encuentro[2]={-1.,-1.};
    int Muestras=0;
    Cruces(const Planta& Base,const SepGeo::Guia& Camino,bool Preparar=true):Ciudad(Base)
    {
        for (const auto& O:Base.Lista)
        {
            if (O.Nombre=="lope") Casa=O.A;
            if (O.Nombre=="domingo") Domingo=O.A;
        }
        assert(Casa.Y>0 && Domingo.Y<0);
        if (Preparar) assert(Pase.Preparar(Casa,Camino));
    }
    bool Libre(P Meta,double Radio,bool Visita=false) const
    {
        for (auto I:Ciudad.Cerca(Meta))
        {
            const auto& T=Ciudad.Lista[I];
            if (T.Tipo=='e' || T.Tipo=='q' || (Visita && T.Nombre=="lope")) continue;
            if (T.Distancia(Meta)<Radio) return false;
        }
        return true;
    }
    bool Barrido(P Origen,P Meta,double Radio) const
    {
        const Tramo S{"",'f',Origen,Meta,0.};
        for (auto I:Ciudad.Cerca(Origen))
        {
            const auto& T=Ciudad.Lista[I];
            if (T.Tipo!='f' && T.Tipo!='b') continue;
            if (T.Distancia(Origen)>Radio+Dist(Origen,Meta)) continue;
            if (T.Distancia(Origen)<Radio || T.Distancia(Meta)<Radio ||
                S.Distancia(T.A)<T.R+Radio || S.Distancia(T.B)<T.R+Radio) return false;
            const auto Lado=[](P Q,P U,P W){return (U.X-Q.X)*(W.Y-Q.Y)-(U.Y-Q.Y)*(W.X-Q.X);};
            if (Lado(Origen,Meta,T.A)*Lado(Origen,Meta,T.B)<0. && Lado(T.A,T.B,Origen)*Lado(T.A,T.B,Meta)<0.) return false;
        }
        return true;
    }
    bool EntreVecinos(P Pos,double Radio,int Salvo=-1) const
    {
        if (Lope.Presente && Salvo!=2 && Dist(Pos,Lope.Pos)<Radio+SepCalle::Radio) return false;
        for (int I=0;I<2;++I)
            if (I!=Salvo && Vecinos[I].Presente && Dist(Pos,Vecinos[I].Pos)<Radio+SepCalle::Radio) return false;
        return true;
    }
    void Registrar(const SepCalle::Caminante& C,const SepCalle::Pareja& A,bool Visita=false)
    {
        const double DP=Dist(C.Pos,A.Elvira)-SepCalle::Radio-A.RadioElvira;
        const double DM=Dist(C.Pos,A.Mula)-SepCalle::Radio-A.RadioMula;
        SeparacionPie=std::min(SeparacionPie,DP);
        SeparacionMula=std::min(SeparacionMula,DM);
        VelMax=std::max(VelMax,C.Rapidez);
        assert(DP>=-.00001 && DM>=-.00001 && C.Rapidez<=295.00001 && Libre(C.Pos,SepCalle::Radio-.00001,Visita));
        if (A.Ramal) MargenMin=std::min(MargenMin,SepCalle::AlSegmento(C.Pos,A.Elvira,A.Mula)-SepCalle::Radio);
        ++Muestras;
    }
    void MoverLope(const SepCalle::Pareja& Actores,double Minuto,double Dt)
    {
        if (!Lope.Presente) Lope={Casa,0.,0.,true};
        if (!Vuelta && !SepCalle::Ronda::Turno(Minuto)) return;
        Vuelta=true;
        const auto Admitir=[&](P Q,double R){return EntreVecinos(Q,R,2) && Libre(Q,R,true);};
        const auto Paso=[&](P A,P B,double R){return Barrido(A,B,R);};
        const auto Meta=Pase.Esperar(Pase.Objetivo(Lope.Pos,Minuto,Casa),Lope.Pos,Actores,Admitir);
        Lope=SepCalle::Caminar(Lope,Meta,Actores,Dt,295.,Admitir,Paso);
        Registrar(Lope,Actores,true);
        if (Meta.Fin && Dist(Lope.Pos,Casa)<.1) Vuelta=false;
    }
    void Peatones(const SepGeo::Guia& Camino,const SepCalle::Pareja& Actores,double Segundos,double Dt)
    {
        const auto Eje=[&](double M){return Camino.Punto(M);};
        for (int I=0;I<2;++I)
        {
            const auto Antes=Vecinos[I];
            const double M=std::fmod(Segundos*113.+I*1900.,SepCalle::Vuelta);
            const auto Objetivo=SepCalle::Peaton(M+(Antes.Presente?17.:0.),Eje);
            const double Empuje=Antes.Presente?std::clamp(113.+.7*(Dist(Antes.Pos,Objetivo.Meta)-17.),82.,168.):113.;
            const auto Admitir=[&](P Q,double R){return EntreVecinos(Q,R,I) && Libre(Q,R);};
            Vecinos[I]=SepCalle::Caminar(Antes,Objetivo,Actores,Dt,Empuje,Admitir,
                [&](P A,P B,double R){return Barrido(A,B,R);});
            const auto& C=Vecinos[I];
            assert(C.Presente && EntreVecinos(C.Pos,SepCalle::Radio,I));
            Registrar(C,Actores);
            const double D=Dist(C.Pos,Actores.Elvira);
            if (D<Distancia[I]) {Distancia[I]=D;Encuentro[I]=Segundos;}
        }
    }
};

static void ProbarRonda(const Planta& Ciudad,const SepGeo::Guia& Camino)
{
    using S=Sep::Sitio;
    Cruces C(Ciudad,Camino);
    int Casos=0,Contactos=0,Esperas=0,Reanudadas=0,Recargas=0;
    double Retorno=0.;
    const auto Admitir=[&](P Q,double R){return C.Libre(Q,R,true);};
    const auto Paso=[&](P A,P B,double R){return C.Barrido(A,B,R);};
    for (const int Hz:{30,60,120})
    for (const int PK:{0,161,163,165,167,169,171,174,177,181,183,184})
    for (const bool Mula:{false,true})
    for (const bool Retirar:{false,true})
    {
        const bool Bloqueo=Mula && (PK==167 || PK==169);
        if (Retirar && !Bloqueo) continue;
        const auto Obstaculo=PK==0?C.Casa:Camino.Punto(100.*PK);
        if (!Admitir(Obstaculo,Mula?57.:27.5)) continue;
        SepCalle::Pareja Actores{Camino.Punto(15300.),Camino.Punto(824.)};
        if (Mula) Actores.Mula=Obstaculo; else Actores.Elvira=Obstaculo;
        Sep::Estado E;
        assert(Sep::Aplicar(E,S::Corral,Sep::Acto::Intrusion,{false,Sep::Mascara(S::Lope),true}));
        Sep::Avanzar(E,24);
        const double Dt=1./Hz;
        double Fraccion=0.;
        SepCalle::Caminante Lope{C.Casa,0.,0.,true};
        auto Sitio=C.Casa;
        if (!PK)
        {
            const auto Validar=[&](P& Y){return Admitir(Y,28.) && Paso(C.Casa,Y,12.);};
            assert(SepGeo::BuscarSitio(C.Casa,C.Casa,Actores.Elvira,Actores.Mula,25.7,27.5,57.,Validar,Sitio));
            Lope.Pos=Sitio;
        }
        int Mensajes=0;
        double Acceso=0.,Separacion=1.e6;
        for (int I=0;I<Hz*34;++I)
        {
            if (Retirar && I==Hz*5) Actores.Mula=Camino.Punto(824.);
            Sep::Reloj(E,Fraccion,Dt,false);
            const double Minuto=E.Minuto%60+Fraccion;
            const auto Meta=C.Pase.Esperar(C.Pase.Objetivo(Lope.Pos,Minuto,Sitio),Lope.Pos,Actores,Admitir);
            const auto Antes=Lope;
            Lope=SepCalle::Caminar(Lope,Meta,Actores,Dt,295.,Admitir,Paso);
            C.Registrar(Lope,Actores,true);
            assert(Dist(Antes.Pos,Lope.Pos)<=295.*Dt+.0001);
            if (I==Hz*9)
            {
                const auto Datos=Sep::Guardar(E);
                Sep::Estado Leido;
                assert(Sep::Recuperar(Datos,Leido));
                E=Leido;
                const auto Guardado=Lope;
                assert(C.Pase.Recuperable(Guardado.Pos,Guardado.Giro));
                assert(!C.Pase.Recuperable({-300.,200.,0.},Guardado.Giro));
                assert(!C.Pase.Recuperable(Guardado.Pos,9999.));
                Lope=SepCalle::Caminar(Guardado,Meta,Actores,0.,295.,Admitir,Paso);
                assert(Dist(Guardado.Pos,Lope.Pos)==0. && Guardado.Giro==Lope.Giro);
                ++Recargas;
            }
            if (SepCalle::Ronda::Visita(Minuto))
            {
                assert(!SepCalle::Ronda::Contacto(E,Minuto,Lope.Pos,C.Domingo,false));
                assert(!SepCalle::Ronda::Contacto(E,Minuto,C.Domingo,{C.Domingo.X+290.,C.Domingo.Y,0.},true));
                if (SepCalle::Ronda::Contacto(E,Minuto,Lope.Pos,C.Domingo,Paso(Lope.Pos,C.Domingo,8.))) ++Mensajes;
            }
            if (Bloqueo && !Retirar)
            {
                auto Copia=Camino;
                Copia.Situar(Lope.Pos);
                Acceso=std::max(Acceso,Copia.Estacion);
                Separacion=std::min(Separacion,Dist(Actores.Mula,Lope.Pos));
            }
            if (Meta.Fin && Dist(Lope.Pos,Sitio)<.1) break;
        }
        const bool Espera=Bloqueo && !Retirar;
        const double Delta=Dist(Lope.Pos,Sitio);
        if (Delta>1. || Mensajes!=int(!Espera) || (Espera && std::abs(Separacion-117.)>.01))
            std::cerr<<"  Revisar ronda "<<Hz<<" Hz "<<PK<<" m "<<(Mula?"mula":"Elvira")
                     <<" retirada "<<Retirar<<" llegada "<<Delta<<" cm, avisos "<<Mensajes<<", avance "<<Acceso*.01<<" m, margen "<<Separacion<<" cm\n";
        Retorno=std::max(Retorno,Delta);
        Esperas+=Espera;
        Reanudadas+=Retirar;
        ++Casos;
        Contactos+=Mensajes;
        assert(Mensajes==int(!Espera) && Delta<1.);
        if (Espera) assert(std::abs(Separacion-117.)<.01);
    }
    assert(Casos==78 && Esperas==6 && Reanudadas==6 && Recargas==Casos);
    std::cout<<"33 OK  Ronda · "<<Casos<<" casos, "<<Contactos<<" transmisiones, "<<Esperas<<" esperas con regreso y sin rumor, "
             <<Reanudadas<<" reanudaciones, "<<Recargas<<" restauraciones, error final máximo "<<Retorno<<" cm, máxima velocidad "
             <<C.VelMax<<" cm/s. A 30, 60 y 120 Hz.\n";
}

static void ProbarCortes(const Planta& Ciudad,const SepGeo::Guia& Camino)
{
    using S=Sep::Sitio;
    Cruces C(Ciudad,Camino);
    const auto Admitir=[&](P Q,double R){return C.Libre(Q,R,true);};
    const auto Paso=[&](P A,P B,double R){return C.Barrido(A,B,R);};
    int N=0,Contactos=0,Cargas=0;
    for (const int Hz:{30,60,120})
    for (const int PK:{167,169})
    for (const bool Trigo:{true,false})
    for (const int Fin:{6,26,39})
    {
        const double Dt=1./Hz;
        const int Principio=Fin==39 ? 14 : 0;
        const auto Objeto=Camino.Punto(100.*PK);
        SepCalle::Pareja Actores{Trigo?Camino.Punto(1000.):Camino.Punto(15000.),Camino.Punto(824.)};
        Sep::Estado E;
        assert(Sep::Aplicar(E,S::Corral,Sep::Acto::Intrusion,{false,Sep::Mascara(S::Lope),true}));
        Sep::Avanzar(E,23);
        double Fraccion=.6;
        SepCalle::Caminante Lope{C.Casa,0.,0.,true};
        int Mensajes=0;
        for (int I=0;I<48*Hz;++I)
        {
            if (I==Hz*Principio) Actores.Mula=Objeto;
            if (I==Hz*Fin) Actores.Mula=Camino.Punto(824.);
            Sep::Reloj(E,Fraccion,Dt,false);
            const double Minuto=E.Minuto%60+Fraccion;
            const auto Meta=C.Pase.Esperar(C.Pase.Objetivo(Lope.Pos,Minuto,C.Casa),Lope.Pos,Actores,Admitir);
            if (I%179==33)
            {
                const auto Datos=Sep::Guardar(E);
                Sep::Estado Leido;
                assert(Sep::Recuperar(Datos,Leido));
                E=Leido;
                const auto Copia=Lope;
                assert(C.Pase.Recuperable(Copia.Pos,Copia.Giro));
                Lope=SepCalle::Caminar(Copia,Meta,Actores,0.,295.,Admitir,Paso);
                assert(Dist(Copia.Pos,Lope.Pos)==0. && Copia.Giro==Lope.Giro);
                ++Cargas;
            }
            Lope=SepCalle::Caminar(Lope,Meta,Actores,Dt,295.,Admitir,Paso);
            C.Registrar(Lope,Actores,true);
            if (SepCalle::Ronda::Contacto(E,Minuto,Lope.Pos,C.Domingo,Paso(Lope.Pos,C.Domingo,8.))) ++Mensajes;
            if (Fin==39 && I==Hz*36)
            {
                auto Copia=Camino;
                Copia.Situar(Lope.Pos);
                assert(std::abs(Copia.Estacion-100.*PK-117.)<.1);
                assert(Meta.Espera && !Meta.Fin && Lope.Rapidez<.1);
            }
        }
        assert(Mensajes==int(Fin!=26) && Dist(Lope.Pos,C.Casa)<1.);
        ++N;
        Contactos+=Mensajes;
    }
    assert(N==36 && Contactos==24);
    std::cout<<"34 OK  Bloqueos a los "<<167<<" y 169 m · "<<N<<" casos, "<<Contactos
             <<" avisos únicos, "<<Cargas<<" restauraciones. Elvira en Trigo o al sur del arco, retirada a 6, 26 o 39 s. "
             <<"Espera a 117 cm, regreso desde el otro lado tras el fin del turno.\n";
}

static void ProbarVecinos(const Planta& Ciudad,const SepGeo::Guia& Camino)
{
    int Casos=0,Omitidos=0,Muestras=0;
    double Distancia=1.e6,Velocidad=0.;
    const auto Eje=[&](double M){return Camino.Punto(M);};
    for (const int Hz:{30,60,120})
    for (const int PK:{44,53,70,83,98,118,131})
    for (const bool Mula:{false,true})
    {
        Cruces C(Ciudad,Camino);
        const auto Objeto=SepCalle::Peaton(100.*(144-PK),Eje).Meta;
        SepCalle::Pareja Actores{Camino.Punto(100.*(PK+5)),Camino.Punto(824.)};
        if (Mula) Actores.Mula=Objeto; else Actores.Elvira=Objeto;
        if (!C.Libre(Objeto,Mula?57.:27.5)) {++Omitidos;continue;}
        const double Inicio=(144.-PK)/1.13-3.54;
        for (int I=0;I<13*Hz;++I) C.Peatones(Camino,Actores,Inicio+double(I)/Hz,1./Hz);
        auto Testigo=Camino;
        Testigo.Situar(C.Vecinos[0].Pos);
        assert(Testigo.Estacion<(PK-2.)*100.);
        ++Casos;
        Muestras+=C.Muestras;
        Distancia=std::min({Distancia,C.SeparacionPie,C.SeparacionMula});
        Velocidad=std::max(Velocidad,C.VelMax);
    }
    assert(Casos==42 && Omitidos==0 && Distancia>=.19 && Velocidad<=168.001);
    std::cout<<"35 OK  Paso de dos viandantes · "<<Casos<<" cruces, "<<Omitidos
             <<" orígenes omitidos por ocupación previa, "<<Muestras<<" apoyos, margen mínimo "<<Distancia
             <<" cm, máxima velocidad "<<Velocidad<<" cm/s.\n";
}

static void PaseoCompleto(const Planta& Ciudad,const SepGeo::Guia& Camino)
{
    constexpr double Dt=1./60.;
    int Pruebas=0,Muestras=0;
    double Distancia=1.e6,MayorPendiente=0.,MayorGiro=0.,MayorDemora=0.;
    for (const int PK:{24,51,78,94,105,129,144,167,174,183})
    {
        Cruces C(Ciudad,Camino);
        auto Guia=Camino;
        const SepCalle::Pareja Actores{Camino.Punto(100.*PK),Camino.Punto(824.)};
        assert(C.Libre(Actores.Elvira,27.5,true));
        double Min[2]={1.e6,1.e6},Max[2]{},Parado[2]{};
        for (int I=0;I<225*60;++I)
        {
            const SepCalle::Caminante Antes[]={C.Vecinos[0],C.Vecinos[1]};
            const double Hora=std::fmod(23.6+(I+1)*Dt*Sep::MinutosPorSegundo,60.);
            C.MoverLope(Actores,Hora,Dt);
            C.Peatones(Camino,Actores,(I+1)*Dt,Dt);
            for (int J=0;J<2;++J)
            {
                const auto& P0=Antes[J];
                const auto& P1=C.Vecinos[J];
                if (!P0.Presente) continue;
                if (P1.Rapidez<4.) Parado[J]+=Dt;
                else Parado[J]=0.;
                MayorDemora=std::max(MayorDemora,Parado[J]);
                const double Delta=P1.Giro-P0.Giro;
                const double Omega=std::abs(std::atan2(std::sin(Delta),std::cos(Delta)))/Dt;
                MayorGiro=std::max(MayorGiro,Omega);
                const double D=Dist(P1.Pos,P0.Pos);
                const double Z0=Ciudad.Suelo.Leer(P0.Pos).Altura,Z1=Ciudad.Suelo.Leer(P1.Pos).Altura;
                const double Pendiente=std::abs(Z1-Z0)/std::max(D,.05);
                MayorPendiente=std::max(MayorPendiente,Pendiente);
                Guia.Situar(P1.Pos);
                Min[J]=std::min(Min[J],Guia.Estacion);
                Max[J]=std::max(Max[J],Guia.Estacion);
            }
        }
        for (int J=0;J<2;++J)
        {
            assert(Min[J]<=2300. && Max[J]>=14300.);
        }
        ++Pruebas;
        Muestras+=C.Muestras;
        Distancia=std::min({Distancia,C.SeparacionPie,C.SeparacionMula});
    }
    assert(MayorGiro<=4.901 && Distancia>=-.001);
    std::cout<<"36 OK  Recorrido de vecinos a 60 Hz en "<<Pruebas<<" posiciones de Elvira, 225 s por posición, "
             <<Muestras<<" muestras. Margen mínimo "<<Distancia<<" cm, giro máximo "<<MayorGiro
             <<" rad/s, pendiente máxima entre apoyos "<<100.*MayorPendiente
             <<" %, mayor demora "<<MayorDemora<<" s.\n";
}

// Al recuperar la capa de ensayo durante una audiencia Lope conserva su
// posición de trabajo, salvo que haya una posición de ronda guardada.
static void ProbarCambioCapa(const Planta& Ciudad,const SepGeo::Guia& Camino)
{
    using S=Sep::Sitio;
    int Casos=0,Contactos=0,Intentos=0,Recargas=0;
    double DistanciaInicial=1.e7,MaximoPaso=0.;
    const int Testigo=Sep::Mascara(S::Lope),Domingo=Sep::Mascara(S::Domingo);
    for (int Hz:{30,60,120})
    for (int PK:{0,167,169})
    for (int Entrada:{24,29})
    {
        const double Dt=1./Hz;
        Cruces C(Ciudad,Camino);
        Sep::Estado E;
        assert(Sep::Aplicar(E,S::Corral,Sep::Acto::Intrusion,{false,Testigo,true}));
        Sep::Avanzar(E,Entrada);
        SepCalle::Pareja A{Camino.Punto(15300.),Camino.Punto(PK?100.*PK:824.)};
        // F6 a referencia durante la ronda. El guardado inmediato suprime el
        // itinerario, luego F9 o reinicio utiliza el puesto y el mismo reloj.
        const bool Fuera=SepPerfil::GuardarRonda(false,true);
        assert(SepPerfil::RondaValida(3,false,Fuera) && !Fuera);
        const auto Registro=Sep::Guardar(E);
        Sep::Estado Cargada;
        assert(Sep::Recuperar(Registro,Cargada) && Cargada.Saben==Testigo);
        E=Cargada;
        C.Lope={C.Casa,0.,0.,true};
        C.MoverLope(A,Entrada,0.);
        assert(Dist(C.Casa,C.Lope.Pos)<.00001);
        DistanciaInicial=std::min(DistanciaInicial,Dist(C.Lope.Pos,C.Domingo));
        assert(!SepCalle::Ronda::Contacto(E,Entrada,C.Lope.Pos,C.Domingo,true));
        double Fraccion=0.;
        int Mensajes=0;
        for (int K=0;K<34*Hz;++K)
        {
            Sep::Reloj(E,Fraccion,Dt,false);
            const double M=E.Minuto%60+Fraccion;
            const auto Antes=C.Lope;
            C.MoverLope(A,M,Dt);
            const double Avance=Dist(C.Lope.Pos,Antes.Pos);
            MaximoPaso=std::max(MaximoPaso,Avance);
            assert(Avance<=295.*Dt+.0001);
            if (K==0 || K==4*Hz)
            {
                const bool Dentro=SepPerfil::GuardarRonda(true,C.Vuelta);
                assert(Dentro && SepPerfil::RondaValida(3,true,Dentro));
                const auto Guardado=C.Lope;
                assert(C.Pase.Recuperable(Guardado.Pos,Guardado.Giro));
                C.MoverLope(A,M,0.);
                assert(Dist(C.Lope.Pos,Guardado.Pos)<.00001 && C.Lope.Giro==Guardado.Giro);
                ++Recargas;
            }
            if (SepCalle::Ronda::Visita(M))
            {
                ++Intentos;
                if (SepCalle::Ronda::Contacto(E,M,C.Lope.Pos,C.Domingo,C.Barrido(C.Lope.Pos,C.Domingo,8.)))
                {
                    assert(K>Hz && Dist(C.Lope.Pos,C.Domingo)<290.);
                    ++Mensajes;
                }
            }
            if (!C.Vuelta && M>=36.) break;
        }
        assert(Dist(C.Lope.Pos,C.Casa)<1. && !C.Vuelta);
        const bool Esperado=Entrada==24 && !PK;
        if (Mensajes!=int(Esperado)) std::cerr<<"  Activación "<<Entrada<<" PK "<<PK<<" mensajes "<<Mensajes<<"\n";
        assert(Mensajes==int(Esperado) && bool(E.Saben&Domingo)==Esperado);
        Contactos+=Mensajes;
        ++Casos;
    }
    assert(Casos==18 && Recargas==36 && Contactos==3);
    std::cout<<"58 OK  Cambio de capa · "<<Casos<<" casos, 09:24 o 09:29, libre o con mula en PK167 y PK169. "
             <<Recargas<<" recargas instantáneas de la ronda, "<<Intentos<<" muestras de audiencia. "
             <<Contactos<<" avisos tras llegar a pie y ninguno al activar. Comienza a "<<DistanciaInicial*.01
             <<" m de Domingo, avance máximo "<<MaximoPaso<<" cm. Simulación sin motor.\n";
}
