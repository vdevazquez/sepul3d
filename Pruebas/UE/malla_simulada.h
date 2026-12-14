#pragma once
// Soporte común para ejecutar las llamadas de la escena. El sombreado,
// las colisiones y la representación final requieren el motor real.
#include "Nucleo/Tejido.h"
#include <cassert>
#include <string>
#include <vector>

using int32=std::int32_t;
using uint32=std::uint32_t;
using FString=std::string;
#define TEXT(x) x
template<typename T> auto MoveTemp(T& V){return std::move(V);}
template<typename T> struct TArray:std::vector<T>
{
    void SetNum(int32 N){this->resize(N);}
    void Reserve(int32 N){this->reserve(N);}
    void Add(T V){this->push_back(V);}
    template<typename... A> void Emplace(A... X){this->emplace_back(X...);}
    int32 Num() const{return int32(this->size());}
    bool IsValidIndex(int I) const{return I>=0 && I<Num();}
};
struct FMath
{
    static double DegreesToRadians(double A){return A/SepPorte::Grados;}
    static double Max(double A,double B){return std::max(A,B);}
};
struct FVector
{
    double X=0.,Y=0.,Z=0.;
    static const FVector ZeroVector,UpVector;
    double Largo() const {return std::sqrt(X*X+Y*Y+Z*Z);}
    static double Dist2D(FVector V,FVector W){return std::hypot(V.X-W.X,V.Y-W.Y);}
    FVector operator-(FVector B) const{return {X-B.X,Y-B.Y,Z-B.Z};}
    FVector& operator+=(FVector B){X+=B.X;Y+=B.Y;Z+=B.Z;return *this;}
    bool operator==(const FVector&) const=default;
    bool Normalize()
    {
        const double D=std::hypot(X,Y,Z);
        if (D<.0001) return false;
        X/=D;Y/=D;Z/=D;
        return true;
    }
    static FVector CrossProduct(FVector A,FVector B)
    {
        return {A.Y*B.Z-A.Z*B.Y,A.Z*B.X-A.X*B.Z,A.X*B.Y-A.Y*B.X};
    }
};
inline const FVector FVector::ZeroVector{},FVector::UpVector{0.,0.,1.};
struct FQuat
{
    double X=0.,Y=0.,Z=0.,W=1.;
    static const FQuat Identity;
    FQuat GetNormalized() const
    {
        const double D=std::sqrt(X*X+Y*Y+Z*Z+W*W);
        assert(std::abs(1.-D)<.001);
        return {X/D,Y/D,Z/D,W/D};
    }
    bool operator==(const FQuat&) const=default;
};
inline const FQuat FQuat::Identity{};
struct FTransform
{
    FQuat Giro{};
    FVector Pos{},Escala{1.,1.,1.};
    FVector TransformPosition(FVector V) const
    {
        const auto Q=SepPorte::Q{Giro.X,Giro.Y,Giro.Z,Giro.W};
        const auto U=Q.Rotar({V.X*Escala.X,V.Y*Escala.Y,V.Z*Escala.Z});
        return {U.X+Pos.X,U.Y+Pos.Y,U.Z+Pos.Z};
    }
    FQuat GetRotation() const{return Giro;}
    bool operator==(const FTransform&) const=default;
};
struct FRotator {double Yaw=0.;};
struct FVector2D {double X=0.,Y=0.;bool operator==(const FVector2D&) const=default;};
struct FProcMeshTangent {};
struct FColor {std::uint8_t R,G,B,A;bool operator==(const FColor&) const=default;};
struct USceneComponent
{
    FTransform Marco{};
    FRotator Rumbo{};
    bool Visible=true,Oculta=false;
    const FTransform& GetComponentTransform() const{return Marco;}
    FVector GetComponentLocation() const{return Marco.Pos;}
    FRotator GetComponentRotation() const{return Rumbo;}
    void SetWorldTransform(FTransform A){Marco=A;}
    void SetWorldLocation(FVector V){Marco.Pos=V;}
    void SetVisibility(bool V,bool=false){Visible=V;}
    void SetHiddenInGame(bool V){Oculta=V;}
    bool IsVisible() const{return Visible;}
};
struct UPrimitiveComponent:USceneComponent {};
struct UStaticMeshComponent:UPrimitiveComponent {};
struct UProceduralMeshComponent:UPrimitiveComponent
{
    bool Hilos=false,Inicial=true,Puesta=false;
    int32 N=0,Original=0,Material=0,Altas=0,Renovaciones=0,Bajas=0,Originales=0;
    TArray<FVector2D> Fijos[3];
    TArray<FColor> Base;
    int Veces=0;
    void Comprobar(const TArray<FVector>& V,const TArray<FVector>& Normales)
    {
        assert(V.Num()>0 && V.Num()==Normales.Num());
        for (int K=0;K<V.Num();++K)
        {
            assert(std::isfinite(V[K].X+V[K].Y+V[K].Z));
            const auto& T=Normales[K];
            assert(std::abs(T.X*T.X+T.Y*T.Y+T.Z*T.Z-1.)<.003);
        }
        ++Veces;
    }
    int32 GetMaterial(int32 I) const {assert(I==0);return Hilos?2:1;}
    void SetMaterial(int32 I,int32 M){assert(I==1 && M==GetMaterial(0));Material=M;}
    void SetMeshSectionVisible(int32 I,bool B){assert(I==0 && Puesta && B!=Inicial);Inicial=B;}
    void ClearMeshSection(int32 I){assert(I==1 && Inicial && Puesta);Puesta=false;++Bajas;}
    void CreateMeshSection(int32 I,const TArray<FVector>& V,const TArray<int32>& T,const TArray<FVector>& Norm,
            const TArray<FVector2D>& A,const TArray<FVector2D>& B,const TArray<FVector2D>& C,
            const TArray<FVector2D>& D,const TArray<FColor>& Col,const TArray<FProcMeshTangent>& Tang,bool Colision)
    {
        assert(I==1 && Inicial && !Puesta && !Colision && V.Num()==N && Norm.Num()==N && T.Num()%3==0);
        assert(A.Num()==N && B.Num()==(Hilos?N:0) && C.Num()==B.Num() && D.empty() && Tang.empty() && Col.Num()==N);
        Comprobar(V,Norm);
        Fijos[0]=A;Fijos[1]=B;Fijos[2]=C;Base=Col;
        Puesta=true;
        ++Altas;
    }
    void UpdateMeshSection(int32 I,const TArray<FVector>& V,const TArray<FVector>& Norm,
            const TArray<FVector2D>& A,const TArray<FVector2D>& B,const TArray<FVector2D>& C,
            const TArray<FVector2D>& D,const TArray<FColor>& Col,const TArray<FProcMeshTangent>& Tang)
    {
        Comprobar(V,Norm);
        assert(Tang.empty() && D.empty());
        if (!I)
        {
            assert(Inicial && !Puesta && V.Num()==Original && Norm.Num()==V.Num());
            ++Originales;
            return;
        }
        assert(I==1 && Puesta && !Inicial && V.Num()==N && Norm.Num()==N && Material==GetMaterial(0));
        assert(Fijos[0]==A && Fijos[1]==B && Fijos[2]==C && Base==Col);
        ++Renovaciones;
    }
};
