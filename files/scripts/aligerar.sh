#!/usr/bin/env bash
# Se ejecuta al construir la imagen. Solo desactiva servicios (no borra paquetes del sistema,
# para no romper las actualizaciones de Bazzite). Todo se puede reactivar con systemctl enable.
set -euo pipefail

desactivar() {
  for u in "$@"; do
    if systemctl list-unit-files "$u" --no-legend 2>/dev/null | grep -q .; then
      systemctl disable "$u" && echo "desactivado: $u" || echo "no se pudo: $u"
    else
      echo "no existe: $u"
    fi
  done
}

# Servicios de sistema que una TV box no usa
desactivar \
  cups.service cups.socket cups.path cups-browsed.service \
  ModemManager.service \
  waydroid-container.service \
  input-remapper.service \
  rpm-ostree-countme.service rpm-ostree-countme.timer \
  podman.socket podman-auto-update.timer \
  libvirtd.service libvirtd.socket virtqemud.socket \
  tailscaled.service \
  brew-setup.service brew-update.timer brew-upgrade.timer \
  ublue-guest-user.service \
  bazzite-flatpak-manager.service ublue-flatpak-manager.service \
  flatpak-add-fedora-repos.service

# Servicios de usuario sobrantes
for u in sunshine.service podman-auto-update.timer; do
  systemctl --global disable "$u" 2>/dev/null && echo "desactivado (usuario): $u" || echo "no existe (usuario): $u"
done

# SSH activo desde el primer arranque, para administrar la Legion desde la Mac
systemctl enable sshd.service

# Crea los accesos de la TV box en Steam la primera vez que se inicia sesión en Steam
systemctl --global enable tvbox-steam-setup.service

# Dual boot: menú rEFInd siempre primero
systemctl enable tvbox-refind-primero.service

# Las actualizaciones automáticas (uupd.timer) se mantienen: solo se aplican al reiniciar.
