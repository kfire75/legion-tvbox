# bazzite-deck-tvbox

Bazzite Deck aligerado para usar una Lenovo Legion Go como TV box.

- Base: `ghcr.io/ublue-os/bazzite-deck:stable`
- Servicios de fondo que no hacen falta, desactivados (`files/scripts/aligerar.sh`). No se borran paquetes del sistema.
- SSH activo desde el primer arranque.
- Flatpaks incluidos en la ISO: Chrome, Edge, chiaki-ng, Kodi, RetroDECK.
- Al iniciar sesión en Steam por primera vez se añaden a la Biblioteca: YouTube (TV), Netflix, Disney+, Prime Video, Max, Paramount+, Xbox Cloud Gaming, GeForce NOW, chiaki-ng, Kodi y RetroDECK.

La imagen se construye con `.github/workflows/build.yml` y la ISO con `.github/workflows/build_iso.yml` (lanzado a mano). El instalador está adaptado de [ublue-os/bazzite](https://github.com/ublue-os/bazzite/tree/main/installer).
