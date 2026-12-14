#pragma once
#include "Mision.h"
namespace Sep
{
    inline constexpr const char* Sitios[] = {"ines","domingo","sancha","martin","yusuf","lope","sol",
        "mula","grano","corral","cuenta","oveja1","oveja2","oveja3","huellas","descanso","escena"};
    inline constexpr const char* Acciones[] = {
        "ocho","leerOcho","horno","descargarS1","descargarS2","recuperar","seis","leerSeis",
        "molino","admitir","aro","reparacion","ayuda","testigo","reunir","permiso","confesion","reparar",
        "intrusion","marca","cargarS1","cargarS2","rastro","cubierta","tomar","soltar","seguir",
        "trato","pacto","acusar","queja","callar","noche","amanecer","volver","comparar","pedirAyuda","aceptar"};
    static_assert(sizeof(Sitios)/sizeof(*Sitios) == Lugares);
    static_assert(sizeof(Acciones)/sizeof(*Acciones) == int(Acto::Total));
}
