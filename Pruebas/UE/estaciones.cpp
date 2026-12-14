// Control geométrico de oclusión en el paquete. Dos capas a igual rasante y objetivo.
// Solo identificadores y profundidad óptica. No mide aspecto, fotogramas ni visibilidad real.
#include "territorio.h"
constexpr int Ancho=320,Alto=180;
constexpr double Cerca=4.;

struct Pixel
{
    double Inversa=0.;
    Id Pieza=0;
};
using Pantalla=std::vector<Pixel>;

struct Proyeccion
{
    P Ojo{},Frente{},Derecha{},Arriba{};
    double F=0.;
    std::vector<P> Local;
    void Orientar(const SepVista::Toma& V,P Origen)
    {
        Ojo=Origen;
        F=Ancho*V.Focal/36.;
        const double A=V.RumboGrados()*SepVista::Radianes;
        const double E=V.InclinarGrados(Ojo.Z)*SepVista::Radianes;
        Frente={std::cos(E)*std::cos(A),std::cos(E)*std::sin(A),std::sin(E)};
        Derecha={-std::sin(A),std::cos(A),0.};
        Arriba={-std::sin(E)*std::cos(A),-std::sin(E)*std::sin(A),std::cos(E)};
        const auto C=Convertir(V.Objetivo);
        assert(std::abs(C.X)+std::abs(C.Y)<1.e-8 && C.Z>Cerca);
        assert(std::abs(SepVista::Horizontal(V.VerticalGrados(16./9.),16./9.)-V.HorizontalGrados())<1.e-9);
        const auto Desplazar=[&](P R)
        {
            return Proyectar(Convertir({V.Objetivo.X+R.X,V.Objetivo.Y+R.Y,V.Objetivo.Z+R.Z}));
        };
        assert(Desplazar(Derecha).X>Ancho*.5 && Desplazar(Arriba).Y<Alto*.5);
    }
    P Convertir(P A) const
    {
        const double X=A.X-Ojo.X,Y=A.Y-Ojo.Y,Z=A.Z-Ojo.Z;
        const auto Producto=[&](P V){return X*V.X+Y*V.Y+Z*V.Z;};
        return {F*Producto(Derecha),-F*Producto(Arriba),Producto(Frente)};
    }
    static P Proyectar(P A) { return {Ancho*.5+A.X/A.Z,Alto*.5+A.Y/A.Z,1./A.Z}; }
    static void Raster(Pantalla& M,Id Codigo,P A,P B,P C)
    {
        A=Proyectar(A); B=Proyectar(B); C=Proyectar(C);
        const double U=B.X-A.X,V=B.Y-A.Y,S=C.X-A.X,T=C.Y-A.Y;
        const double D=U*T-S*V;
        if (std::abs(D)<1.e-12) return;
        const int I0=std::max(0,int(std::ceil(std::min({A.X,B.X,C.X})-.5)));
        const int J0=std::max(0,int(std::ceil(std::min({A.Y,B.Y,C.Y})-.5)));
        const int I1=std::min(Ancho-1,int(std::floor(std::max({A.X,B.X,C.X})-.5)));
        const int J1=std::min(Alto-1,int(std::floor(std::max({A.Y,B.Y,C.Y})-.5)));
        for (int J=J0;J<=J1;++J)
        for (int I=I0;I<=I1;++I)
        {
            const double X=I+.5-A.X,Y=J+.5-A.Y;
            const double B1=(X*T-Y*S)/D,C1=(U*Y-V*X)/D;
            if (B1< -1.e-9 || C1< -1.e-9 || B1+C1>1.000000001) continue;
            const double Inv=A.Z+(B.Z-A.Z)*B1+(C.Z-A.Z)*C1;
            auto& R=M[J*Ancho+I];
            if (Inv>R.Inversa) R={Inv,Codigo};
        }
    }
    static void Cara(Pantalla& M,Id Codigo,P A,P B,P C)
    {
        if (A.Z<Cerca && B.Z<Cerca && C.Z<Cerca) return;
        if ((A.X< -A.Z*Ancho*.5 && B.X< -B.Z*Ancho*.5 && C.X< -C.Z*Ancho*.5) ||
            (A.X> A.Z*Ancho*.5 && B.X> B.Z*Ancho*.5 && C.X> C.Z*Ancho*.5) ||
            (A.Y< -A.Z*Alto*.5 && B.Y< -B.Z*Alto*.5 && C.Y< -C.Z*Alto*.5) ||
            (A.Y> A.Z*Alto*.5 && B.Y> B.Z*Alto*.5 && C.Y> C.Z*Alto*.5)) return;
        if (A.Z>=Cerca && B.Z>=Cerca && C.Z>=Cerca) {Raster(M,Codigo,A,B,C);return;}
        const P Entrada[4]={A,B,C,A};
        P V[4]{};
        int N=0;
        for (int I=0;I<3;++I)
        {
            const P Q=Entrada[I],W=Entrada[I+1];
            if (Q.Z>=Cerca) V[N++]=Q;
            if ((Q.Z<Cerca)!=(W.Z<Cerca))
            {
                const double T=(Cerca-Q.Z)/(W.Z-Q.Z);
                V[N++]={Q.X+(W.X-Q.X)*T,Q.Y+(W.Y-Q.Y)*T,Cerca};
            }
        }
        for (int I=2;I<N;++I) Raster(M,Codigo,V[0],V[I-1],V[I]);
    }
    void Procesar(Pantalla& M,const std::vector<Superficie>& Lotes)
    {
        for (const auto& S:Lotes)
        {
            Local.clear();
            Local.reserve(S.Vertices.size());
            for (const P V:S.Vertices) Local.push_back(Convertir(V));
            for (std::size_t I=0;I<S.Indices.size();I+=3)
                Cara(M,S.Pieza==2?Id(10000+I/3):S.Pieza,
                     Local[S.Indices[I]],Local[S.Indices[I+1]],Local[S.Indices[I+2]]);
        }
    }
};

template<class T> static void Escribir(std::ofstream& F,T D){F.write(reinterpret_cast<const char*>(&D),sizeof(D));}
int main(int Argc,char** Argv)
{
    assert(Argc==2);
    Pantalla Prueba(Ancho*Alto);
    Proyeccion::Cara(Prueba,1,{-40,-40,10},{40,-40,10},{0,40,10});
    Proyeccion::Cara(Prueba,2,{-80,-80,20},{80,-80,20},{0,80,20});
    auto Centro=(Alto/2)*Ancho+Ancho/2;
    assert(Prueba[Centro].Pieza==1 && std::abs(Prueba[Centro].Inversa-.1)<1.e-12);
    Proyeccion::Cara(Prueba,3,{-40,-40,2},{40,-40,7},{0,40,7});
    assert(Prueba[Centro].Pieza==3 && Prueba[Centro].Inversa>1./7.);
    const auto Camaras=Archivo("Content/Datos/Camaras.spl");
    std::vector<SepVista::Toma> Lista;
    assert(!SepVista::LeerTomas(Camaras.data(),Camaras.size()-1,[](auto){}));
    assert(SepVista::LeerTomas(Camaras.data(),Camaras.size(),[&](const auto& V){Lista.push_back(V);}));
    Territorio Mundo;
    Mundo.Preparar();
    Proyeccion Calculo;
    std::ofstream F(Argv[1],std::ios::binary);
    assert(F);
    for (const auto& V:Lista)
    {
        const auto O=Mundo.Ojo(V.Pie);
        Calculo.Orientar(V,O);
        Pantalla A(Ancho*Alto);
        Calculo.Procesar(A,Mundo.Compartida);
        Pantalla B0=A;
        Calculo.Procesar(A,Mundo.Base);
        Calculo.Procesar(B0,Mundo.Detalle);
        Pantalla B=B0;
        Calculo.Procesar(B,Mundo.Vegetacion);
        Pantalla B2=B;
        Calculo.Procesar(B2,Mundo.Vehiculos);
        Escribir(F,V.Numero);
        for (double K:{O.X,O.Y,O.Z,V.RumboGrados(),V.InclinarGrados(O.Z),V.HorizontalGrados(),V.VerticalGrados(16./9.)})
            Escribir(F,K);
        for (const auto* Vista:{&A,&B,&B0,&B2})
        {
            std::vector<Id> Valores;
            Valores.reserve(2*Vista->size());
            for (const auto& R:*Vista)
            {
                Valores.push_back(R.Pieza);
                Valores.push_back(R.Inversa>0.?Id(std::clamp(std::round(1./R.Inversa),Cerca,65535.)):0);
            }
            F.write(reinterpret_cast<const char*>(Valores.data()),std::streamsize(Valores.size()*2));
        }
    }
    F.close();
    assert(F);
    std::cout<<"27 OK  CAM1 · "<<Lista.size()<<" parejas a 1,65 m. "<<(Lista.size()*2*Ancho*Alto)
             <<" muestras de profundidad en la geometría del cliente. Frente, derecha y arriba comprobados. Sin motor.\n";
}
