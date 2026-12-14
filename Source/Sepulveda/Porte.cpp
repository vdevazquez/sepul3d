#include "Calle.h"
#include "ProceduralMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"

namespace SepAdaptarPorte
{
    using namespace SepPorte;
    static FVector ConvertirPorte(P V) { return FVector(V.X,V.Y,V.Z); }
    static FQuat ConvertirPorte(Q V) { return FQuat(V.X,V.Y,V.Z,V.W).GetNormalized(); }
    static FTransform ConvertirPorte(Marco M) { return FTransform(ConvertirPorte(M.Giro),ConvertirPorte(M.Pos)); }
    static FTransform ConvertirPorte(Bulto B) { return FTransform(ConvertirPorte(B.Base.Giro),ConvertirPorte(B.Base.Pos),ConvertirPorte(B.Escala)); }
    static P Pos(FVector V) { return {V.X,V.Y,V.Z}; }
    static Q Giro(FQuat V) { return {V.X,V.Y,V.Z,V.W}; }
    static void Dibujar(FMarchaSep& M)
    {
        const TArray<FProcMeshTangent> SinTangentes;
        const TArray<FVector2D> SinUso;
        M.Malla->UpdateMeshSection(0,M.Deformada,M.Normales,M.UV,M.PatronTela,M.TramaTela,SinUso,M.Colores,SinTangentes);
    }
    static void Posar(FMarchaSep& M,const Gesto& G,const Piezas& Partes,
                      const SepGeo::Visual& Modelo,FPrendaSep& R)
    {
        M.Malla->SetWorldTransform(ConvertirPorte(G.Cuerpo));
        if (!R.bCreada)
        {
            // Conservamos los índices de FIG1 fuera de los brazos. Las
            // costuras del codo y los dedos comparten el patrón de Three.js.
            R.Pos.SetNum(Modelo.N+Prenda::Total);
            R.Norm.SetNum(Modelo.N+Prenda::Total);
            R.UV=M.UV;
            R.PatronTela=M.PatronTela;
            R.TramaTela=M.TramaTela;
            R.Colores=M.Colores;
            const bool Hilos=M.PatronTela.Num()==int32(Modelo.N);
            for (const auto& V:Prenda::Puntadas)
            {
                const SepTejido::Muestra H{float(V.Hilo[0]),float(V.Hilo[1]),float(V.Hilo[2]),float(V.Hilo[3])};
                R.UV.Emplace(H.X,H.Y);
                if (Hilos)
                {
                    const auto S=H.Trama();
                    R.PatronTela.Emplace(H.Z,H.Codigo);
                    R.TramaTela.Emplace(S.X,S.Y);
                }
                R.Colores.Emplace(V.R,V.G,V.B,255);
            }
            R.Tri.Reserve(Modelo.Tri*3+Prenda::Indices);
            Partes.TriangulosPorte(Modelo,[&](uint32 A,uint32 B,uint32 C)
            {
                R.Tri.Add(int32(A));
                R.Tri.Add(int32(B));
                R.Tri.Add(int32(C));
            });
        }
        for (uint32 I=0;I<Modelo.N;++I)
        {
            R.Pos[I]=ConvertirPorte(Partes.Aplicar(G,I,Pos(M.Inicial[I])));
            R.Norm[I]=I<Partes.Falda ?
                ConvertirPorte(G.Transformar[Partes.Indices[I]].Giro.Rotar(Pos(M.NormalInicial[I]))) : FVector::ZeroVector;
        }
        Prenda::Posar(G.Grupo,[&](unsigned K,P V)
        {
            R.Pos[Modelo.N+K]=ConvertirPorte(V);
            R.Norm[Modelo.N+K]=FVector::ZeroVector;
        });
        // La saya, las mangas y las manos toman sus normales de la superficie
        // actual. El orden de los índices ya está convertido al de Unreal.
        for (int32 I=0;I<R.Tri.Num();I+=3)
        {
            const int32 A=R.Tri[I];
            if (A<int32(Partes.Falda)) continue;
            const int32 B=R.Tri[I+1],C=R.Tri[I+2];
            const auto Normal=FVector::CrossProduct(R.Pos[C]-R.Pos[A],R.Pos[B]-R.Pos[A]);
            R.Norm[A]+=Normal;
            R.Norm[B]+=Normal;
            R.Norm[C]+=Normal;
        }
        for (int32 I=int32(Partes.Falda);I<R.Norm.Num();++I)
            if (!R.Norm[I].Normalize())
                R.Norm[I]=I<int32(Modelo.N)?M.NormalInicial[I]:FVector::UpVector;
        const TArray<FProcMeshTangent> SinTangentes;
        const TArray<FVector2D> SinUso;
        if (!R.bCreada)
        {
            M.Malla->CreateMeshSection(1,R.Pos,R.Tri,R.Norm,R.UV,R.PatronTela,R.TramaTela,SinUso,R.Colores,SinTangentes,false);
            M.Malla->SetMaterial(1,M.Malla->GetMaterial(0));
            M.Malla->SetMeshSectionVisible(0,false);
            R.bCreada=true;
        }
        else M.Malla->UpdateMeshSection(1,R.Pos,R.Norm,R.UV,R.PatronTela,R.TramaTela,SinUso,R.Colores,SinTangentes);
    }
    static void RestaurarPrenda(FMarchaSep& M,FPrendaSep& R)
    {
        if (!R.bCreada) return;
        M.Malla->SetMeshSectionVisible(0,true);
        M.Malla->ClearMeshSection(1);
        R=FPrendaSep{};
    }
}

double ACalle::CotaTraslado(SepGeo::Posicion Punto) const
{
    double Z=0.;
    if (bLaboratorio)
    {
        if (AlturasBota.Medir(Punto,Z) || SondaLaboratorio.Medir(Punto,Z)) return Z;
    }
    else if (SondaOriginal.Medir(Punto,Z)) return Z;
    return Piso(FVector(Punto.X,Punto.Y,Punto.Z)).Z;
}

bool ACalle::LimiteTraslado(SepGeo::Posicion Punto,double Radio,bool bVista) const
{
    const auto Suelo=[this](SepGeo::Posicion Q){return CotaTraslado(Q);};
    if (ParedesMula.Tramo({Punto,Punto,true,Radio},0.,bLaboratorio,Suelo,bVista?Punto.Z:-1.e7).Hay) return true;
    for (const auto& Ref:Vuelo)
    {
        const auto& O=Ref.Planta;
        if (O.Capa()>Referencias || !O.Ocupa(Punto.X,Punto.Y,Radio)) continue;
        if (!bVista || Punto.Z<Suelo({O.X,O.Y,0.})+O.Alto+12.) return true;
    }
    return false;
}

double ACalle::IniciarTraslado(const Sep::Estado& E,Sep::Acto Accion,double Aspecto,bool bQuieta,
                              FVector Pies,double RumboInicial)
{
    using namespace SepPorte;
    using namespace SepAdaptarPorte;
    if (Traslado.bActivo || bBanco || bAislada || !Jugadora || !Marcha.Malla || !Trote.Malla ||
        !Puesto || !LonaRecogida || !Sacos[0] || !Sacos[1] || !Modelos.IsValidIndex(31) || !Trasladar(Accion)) return 0.;
    const bool bSubir=Cargar(Accion);
    const int32 I=Indice(Accion);
    if (I<0 || I>=2 || E.Sacos[I]!=(bSubir?Sep::Ubicacion::Corral:Sep::Ubicacion::Mula)) return 0.;
    auto& T=Traslado;
    T=FTrasladoSep{};
    T.bRamal=E.Ramal;
    if (!T.Partes.Preparar(Marcha.Ciclo) || !T.Apoyos.Preparar(Trote.Ciclo,Modelos[7]) ||
        !T.Figura.Preparar(Marcha.Ciclo,Modelos[15],Modelos[20+I])) return 0.;
    const auto Suelo=[this](P V){return CotaTraslado(V);};
    const auto Muros=[this](P V,double R){return LimiteTraslado(V,R,false);};
    const auto Vista=[this](P V,double R){return LimiteTraslado(V,R,true);};
    const auto Apoyar=[&](FVector V)
    {
        auto O=Pos(V);
        O.Z=Suelo(O);
        return O;
    };
    const auto& Animal=Vecino(Sep::Sitio::Mula);
    const auto& Corral=Vecino(Sep::Sitio::Corral);
    const auto Donde=Apoyar(Animal.Punto);
    const auto Mesa=Apoyar(bSubir?Corral.Punto:Puesto->GetComponentLocation());
    const double RumboAnimal=FMath::DegreesToRadians(Animal.Raiz->GetComponentRotation().Yaw);
    const auto& Base=(bSubir?LonaRecogida:Puesto)->GetComponentTransform();
    const P Ancla=bSubir?SepOficio::EnCarro(I):SepOficio::EnPuesto(I);
    const Bulto SobreMesa{{Pos(Base.TransformPosition(ConvertirPorte(Ancla))),Giro(Base.GetRotation())}};
    auto& D=T.Entorno;
    D.Apoyo.Preparar(Donde,RumboAnimal,I,E.Sacos[1-I]==Sep::Ubicacion::Mula,Paseo/1.13,Suelo);
    const auto EnSilla=D.Apoyo.Situar(bSubir?0.:1.,0.,I);
    D.Situar(bSubir,I,Donde,RumboAnimal,Mesa,EnSilla,SobreMesa);
    D.OtroEnCorral=bSubir && E.Sacos[1-I]==Sep::Ubicacion::Corral;
    for (int32 J=0;J<Sep::Personas;++J)
    {
        const auto& O=Gente[J];
        if (!O.bPresente || !O.Raiz || FVector::Dist2D(O.Punto,Animal.Punto)>=1000.) continue;
        D.Gente.push_back({Apoyar(O.Punto),22.6,false,FMath::DegreesToRadians(O.Raiz->GetComponentRotation().Yaw)});
    }
    if (!bSubir) for (int32 J=0;J<Fila.Num();++J)
    {
        if (!Fila[J] || !Fila[J]->IsVisible()) continue;
        const double Rumbo=FMath::DegreesToRadians(Fila[J]->GetComponentRotation().Yaw);
        if (!J) T.Orientacion=Rumbo;
        D.Gente.push_back({Apoyar(Fila[J]->GetComponentLocation()),22.6,J==0,Rumbo});
    }
    Patio PatioActual;
    PatioActual.Elvira=Apoyar(Pies);
    PatioActual.Limite=Apoyar(bSubir?Corral.Punto:Vecino(Sep::Sitio::Ines).Punto);
    PatioActual.Laboratorio=bLaboratorio;
    PatioActual.Ramal=E.Ramal;
    PatioActual.Auxilio=E.Ayudante;
    for (const UCapsuleComponent* Vol:Cuerpos)
    {
        if (!Vol || Vol==Animal.Volumen || Vol->GetCollisionEnabled()==ECollisionEnabled::NoCollision ||
            Vol->GetCollisionResponseToChannel(ECC_Pawn)!=ECR_Block) continue;
        const auto Centro=Vol->GetComponentLocation();
        if (FVector::Dist2D(Centro,Animal.Punto)<540.)
            PatioActual.Solidos.push_back({Pos(Centro),Vol->GetScaledCapsuleRadius()});
    }
    for (const auto& Ref:Vuelo)
    {
        const auto& O=Ref.Planta;
        if (O.Capa()>Referencias || Plano({O.X,O.Y,0.},Donde)>=540.) continue;
        PatioActual.Solidos.push_back({{O.X,O.Y,0.},O.Vehiculo?.5*O.Ancho:SepGeo::Obstaculo::RadioTronco,
            O.Vehiculo?.5*O.Largo:0.,FMath::DegreesToRadians(O.Azimut)});
    }
    const auto Grada=[this](P V){return EnEscalera(ConvertirPorte(V));};
    const auto Admitir=[&](P V){
        const auto Nuevo=Piso(ConvertirPorte(V));
        return Transitable(Nuevo,Control.RadioMula) && LibreDeActores(Nuevo,Control.RadioMula,Animal.Volumen)
               && (!E.Ramal || RamalLibre(Nuevo,Pies,6.f));
    };
    if (!PrepararPatio(D,T.Camino,T.Paso,PatioActual,ParedesMula,Suelo,Grada,Muros,Admitir) ||
        !T.Encuadre.Elegir(D,T.Camino,Aspecto,bQuieta,Suelo,Vista)) return 0.;
    if (T.Paso.Activa())
    {
        const auto Pared=[&](P V,double R){return ParedesMula.Tramo({V,V,true,R},0.,bLaboratorio,Suelo,V.Z).Hay;};
        T.Antes=PlanoRetirada(T.Paso,D,Aspecto,RumboInicial,Suelo,Vista,Pared);
    }
    T.Cesion=Ceder(D,T.Camino,Muros);
    if (T.Cesion.Activo() && !Posturas[0].Malla) return 0.;
    // La ubicación de diálogo y todas las cápsulas permanecen quietas.
    // Se guardan también las normales y la pose de espera para que salir
    // durante un paso restituya el cuadro previo de la conversación.
    FMarchaSep* Grupos[]={&Marcha,&Trote,&Posturas[0]};
    for (int32 J=0;J<(T.Cesion.Activo()?3:2);++J)
    {
        T.Raiz[J]=Grupos[J]->Malla->GetComponentTransform();
        T.Forma[J]=Grupos[J]->Deformada;
        T.Normales[J]=Grupos[J]->Normales;
    }
    for (int32 J=0;J<2;++J)
    {
        T.Sacos[J]=Sacos[J]->GetComponentTransform();
        T.bVisible[J]=Sacos[J]->IsVisible();
        if (Viandantes[J])
        {
            T.bViandantes[J]=Viandantes[J]->IsVisible();
            Viandantes[J]->SetVisibility(false,true);
        }
        Sacos[J]->SetHiddenInGame(false);
    }
    T.bJugadora=Jugadora->IsVisible();
    OcultarFigura(false);
    Trote.Malla->SetHiddenInGame(false);
    if (Semillas) Semillas->SetHiddenInGame(true);
    for (auto* Tramo:Ramal) Tramo->SetHiddenInGame(true);
    Sacos[I]->SetVisibility(true);
    T.bActivo=true;
    MostrarTraslado(0.);
    return T.Camino.Duracion+T.Paso.Duracion();
}

bool ACalle::ValidarTraslado(FVector Pies,FVector& Destino,bool& bMover) const
{
    bMover=false;
    const auto& T=Traslado;
    if (!T.bActivo) return false;
    if (!T.Paso.Activa()) return true;
    const auto& Animal=Vecino(Sep::Sitio::Mula);
    Destino=Piso(SepAdaptarPorte::ConvertirPorte(T.Paso.Destino));
    if (FVector::Dist2D(Animal.Punto,SepAdaptarPorte::ConvertirPorte(T.Paso.Origen))>.1 ||
        EnEscalera(Destino) || !Transitable(Destino,Control.RadioMula) ||
        !LibreDeActores(Destino,Control.RadioMula,Animal.Volumen) ||
        (T.bRamal && (FVector::Dist2D(Pies,Destino)>SepGeo::LongitudRamal || !RamalLibre(Destino,Pies,6.f)))) return false;
    bMover=true;
    return true;
}

void ACalle::MostrarTraslado(double Reloj)
{
    using namespace SepPorte;
    using namespace SepAdaptarPorte;
    auto& T=Traslado;
    if (!T.bActivo) return;
    const auto Suelo=[this](P V){return CotaTraslado(V);};
    const auto Muro=[this](P V,double R){return LimiteTraslado(V,R,true);};
    const auto& D=T.Entorno;
    const auto& M=T.Camino;
    const double Tiempo=Reloj-T.Paso.Duracion();
    T.Ultimo=Reloj;
    if (Tiempo>=0.)
    {
        Gesto G;
        G.Muestra(T.Figura,D,M,Tiempo,Suelo);
        Posar(Marcha,G,T.Partes,Modelos[15],T.Abrigo);
        Sacos[D.Saco]->SetWorldTransform(ConvertirPorte(G.Saco));
    }
    // Elvira continúa quieta mientras la mula abre el costado. La cabeza,
    // las orejas, la cola y cada casco comparten el reloj de la albarda.
    GestoMula Bestia;
    Bestia.Muestra(T.Apoyos,T.Paso,D,M,Tiempo,T.bRamal,Suelo);
    Trote.Malla->SetWorldTransform(ConvertirPorte(Bestia.Raiz));
    for (uint32 Grupo=0;Grupo<18;++Grupo)
    {
        const auto& X=Bestia.Transformar[Grupo];
        const uint32 A=Trote.Ciclo.Inicio(Grupo),B=A+Trote.Ciclo.Cantidad(Grupo);
        for (uint32 I=A;I<B;++I)
        {
            Trote.Deformada[I]=ConvertirPorte(X.Mundo(Pos(Trote.Inicial[I])));
            Trote.Normales[I]=ConvertirPorte(X.Giro.Rotar(Pos(Trote.NormalInicial[I])));
        }
    }
    if (Tiempo<0. && !D.Carga) Sacos[D.Saco]->SetWorldTransform(ConvertirPorte(Bestia.EnSilla(D.Saco)));
    if (D.Apoyo.CargaOtra) Sacos[1-D.Saco]->SetWorldTransform(ConvertirPorte(Bestia.EnSilla(1-D.Saco)));
    Dibujar(Trote);
    if (Tiempo>=0. && T.Cesion.Activo())
    {
        auto& Cliente=Posturas[0];
        Marco Raiz{T.Cesion.Ubicar(Tiempo),Q::Azimut(T.Orientacion)};
        Raiz.Pos.Z=Suelo(Raiz.Pos);
        Apartarse Desvio;
        Desvio.Situar(Cliente.Ciclo,T.Cesion,Raiz,Tiempo,Suelo);
        Cliente.Malla->SetWorldTransform(ConvertirPorte(Raiz));
        for (int32 I=0;I<Cliente.Deformada.Num();++I)
            Cliente.Deformada[I]=ConvertirPorte(Desvio.Aplicar(I,Pos(Cliente.Inicial[I]),Pos(T.Forma[2][I])));
        Dibujar(Cliente);
    }
    T.Vista=Tiempo<0.?T.Antes:T.Encuadre.Leer(M,Tiempo,Suelo,Muro);
    // El ensayo analítico trata huellas. El barrido final incluye el volumen
    // que presentan las fachadas detalladas en la escena de Unreal.
    FHitResult Golpe;
    const auto A=ConvertirPorte(T.Vista.Blanco),B=ConvertirPorte(T.Vista.Ojo);
    if (GetWorld()->SweepSingleByChannel(Golpe,A,B,FQuat::Identity,ECC_Visibility,
          FCollisionShape::MakeSphere(9.f),FCollisionQueryParams(NAME_None,true)) && !Golpe.bStartPenetrating)
    {
        const double Libre=FMath::Max(.02,double(Golpe.Time)-.01);
        T.Vista.Ojo=Mezclar(T.Vista.Blanco,T.Vista.Ojo,Libre);
        T.Vista.Fraccion*=Libre;
    }
}

void ACalle::RetirarTraslado()
{
    auto& T=Traslado;
    if (!T.bActivo) return;
    SepAdaptarPorte::RestaurarPrenda(Marcha,T.Abrigo);
    FMarchaSep* Grupos[]={&Marcha,&Trote,&Posturas[0]};
    for (int32 J=0;J<(T.Cesion.Activo()?3:2);++J)
    {
        auto& M=*Grupos[J];
        M.Malla->SetWorldTransform(T.Raiz[J]);
        M.Deformada=MoveTemp(T.Forma[J]);
        M.Normales=MoveTemp(T.Normales[J]);
        SepAdaptarPorte::Dibujar(M);
    }
    for (int32 J=0;J<2;++J)
    {
        Sacos[J]->SetWorldTransform(T.Sacos[J]);
        Sacos[J]->SetVisibility(T.bVisible[J]);
        if (Viandantes[J]) Viandantes[J]->SetVisibility(T.bViandantes[J],true);
    }
    if (Semillas) Semillas->SetHiddenInGame(false);
    for (auto* Tramo:Ramal) Tramo->SetHiddenInGame(false);
    OcultarFigura(!T.bJugadora);
    T=FTrasladoSep{};
}
