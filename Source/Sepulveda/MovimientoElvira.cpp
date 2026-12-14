#include "MovimientoElvira.h"
#include "Elvira.h"
#include "Calle.h"

void UMovimientoElvira::ReiniciarPaso()
{
    Paso={};
}

void UMovimientoElvira::CompletarSubpaso()
{
    if (!Paso.Pendiente || !UpdatedComponent) return;
    const FVector Avance=UpdatedComponent->GetComponentLocation()-Desde;
    const auto Fin=SepViraje::HaciaUnreal(Paso.Confirmar(SepViraje::DesdeUnreal(Avance.X,Avance.Y)));
    Velocity.X=Fin.X;
    Velocity.Y=Fin.Y;
}

void UMovimientoElvira::CalcVelocity(float DeltaTime,float Friction,bool bFluid,float BrakingDeceleration)
{
    const AElvira* E=Cast<AElvira>(CharacterOwner);
    if (!E || !E->bListo || !E->Calle || E->bVistas || E->bGuiando || E->Menu() ||
        E->Maniobra.Activa() || E->Estado.Escena!=Sep::Espacio::Calle ||
        !IsMovingOnGround() || bFluid || !UpdatedComponent || DeltaTime<=0.f ||
        HasAnimRootMotion() || !E->IsLocallyControlled())
    {
        ReiniciarPaso();
        Super::CalcVelocity(DeltaTime,Friction,bFluid,BrakingDeceleration);
        return;
    }
    // PhysWalking puede consultar la velocidad más de una vez en el mismo
    // cuadro. Primero se confirma la porción recorrida desde la consulta anterior.
    const bool bSubpaso=Paso.Pendiente;
    if (bSubpaso) CompletarSubpaso();
    Desde=UpdatedComponent->GetComponentLocation();
    const FControlSep& C=E->Calle->Control;
    const SepViraje::Limites Limites{C.Aceleracion*.01,C.Frenada*.01,C.Correr*.01,C.GiroManual,C.AceleracionGiro};
    const double Entrada=FMath::Clamp(Acceleration.Size2D()/FMath::Max(1.,double(GetMaxAcceleration())),0.,1.);
    const double Cuerpo=bSubpaso?Paso.Rumbo:FMath::DegreesToRadians(E->GetActorRotation().Yaw);
    const double Rumbo=Entrada>0.?FMath::Atan2(Acceleration.Y,Acceleration.X):Cuerpo;
    const double Maximo=FMath::Min(double(GetMaxSpeed()),Entrada*(E->bCorrer?C.Correr:C.Andar));
    const auto Anterior=SepViraje::DesdeUnreal(Velocity.X,Velocity.Y);
    const auto Media=Paso.Solicitar(Anterior,Cuerpo,{Rumbo,Maximo*.01},DeltaTime,Limites);
    const auto Movimiento=SepViraje::HaciaUnreal(Media);
    Velocity.X=Movimiento.X;
    Velocity.Y=Movimiento.Y;
}

void UMovimientoElvira::PhysicsRotation(float DeltaTime)
{
    // La cápsula es circular. Se da la orientación al recibir el desplazamiento
    // aceptado, incluidos los límites de la grupa y el cuello de la mula.
    if (!Paso.Pendiente) Super::PhysicsRotation(DeltaTime);
}

void UMovimientoElvira::ConfirmarPaso()
{
    if (!Paso.Pendiente) return;
    if (!CharacterOwner || !UpdatedComponent || !IsMovingOnGround())
    {
        ReiniciarPaso();
        return;
    }
    CompletarSubpaso();
    CharacterOwner->SetActorRotation(FRotator(0.,FMath::RadiansToDegrees(Paso.Rumbo),0.));
    UpdateComponentVelocity();
}
