#!/usr/bin/env bash
# PDFDesk — Guido Cauli <guido.cauli@gmail.com>
# Pacchetti .deb e .rpm dall'eseguibile Linux già compilato (dist/pdfdesk).
# Uso: packaging/linux/make_pkgs.sh deb|rpm|tree   (dalla radice del sorgente)
#   tree  prepara soltanto l'albero di installazione in build/pkgroot
#   deb   richiede dpkg-deb;  rpm  richiede rpmbuild (build_linux.sh lo esegue nel container AlmaLinux 9)
# Disposizione: /opt/pdfdesk (programma e documenti), /usr/bin/pdfdesk, voce di menu e icone in /usr/share.
set -euo pipefail
cd "$(dirname "$0")/../.."
WHAT=${1:?uso: make_pkgs.sh deb|rpm|tree}
VER=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' pdfdesk/__init__.py)
[ -x dist/pdfdesk ] || { echo "Errore: manca dist/pdfdesk (compila prima con build_linux.sh)"; exit 1; }
ROOT=build/pkgroot
AUTHOR="Guido Cauli <guido.cauli@gmail.com>"

tree() {
  rm -rf "$ROOT"
  install -d "$ROOT/opt/pdfdesk" "$ROOT/usr/bin" "$ROOT/usr/share/applications" "$ROOT/usr/share/icons/hicolor/scalable/apps" \
             "$ROOT/usr/share/doc/pdfdesk"
  install -m 755 dist/pdfdesk "$ROOT/opt/pdfdesk/pdfdesk"
  for f in LICENSE README.md THIRD_PARTY.md; do install -m 644 "$f" "$ROOT/opt/pdfdesk/$f"; done
  ln -s ../../opt/pdfdesk/pdfdesk "$ROOT/usr/bin/pdfdesk"
  sed -e 's|^Exec=.*|Exec=/usr/bin/pdfdesk %F|' -e 's|^TryExec=.*|TryExec=/usr/bin/pdfdesk|' \
      packaging/linux/pdfdesk.desktop.in > "$ROOT/usr/share/applications/pdfdesk.desktop"
  chmod 644 "$ROOT/usr/share/applications/pdfdesk.desktop"
  if grep -q '@EXEC' "$ROOT/usr/share/applications/pdfdesk.desktop"; then echo "Errore: voce di menu non generata"; exit 1; fi
  for s in 16 32 48 64 128 256 512; do
    install -D -m 644 "packaging/assets/pdfdesk-$s.png" "$ROOT/usr/share/icons/hicolor/${s}x${s}/apps/pdfdesk.png"
  done
  install -m 644 packaging/assets/pdfdesk.svg "$ROOT/usr/share/icons/hicolor/scalable/apps/pdfdesk.svg"
  # copyright in formato Debian: la licenza completa resta in /opt/pdfdesk/LICENSE
  { echo "Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/"
    echo "Upstream-Name: PDFDesk"
    echo "Source: https://github.com/guidocauli/pdfdesk"
    echo
    echo "Files: *"
    echo "Copyright: $AUTHOR"
    echo "License: AGPL-3.0-or-later"
    echo " Il testo completo della licenza è in /opt/pdfdesk/LICENSE."
    echo " Il programma è fornito «così com'è», senza alcuna garanzia (sezioni 15 e 16)."
  } > "$ROOT/usr/share/doc/pdfdesk/copyright"
}

deb() {
  tree
  local ARCH; ARCH=$(dpkg --print-architecture 2>/dev/null || echo amd64)
  install -d "$ROOT/DEBIAN"
  local SIZE; SIZE=$(du -sk --exclude=DEBIAN "$ROOT" | cut -f1)
  cat > "$ROOT/DEBIAN/control" <<EOF
Package: pdfdesk
Version: $VER
Section: graphics
Priority: optional
Architecture: $ARCH
Installed-Size: $SIZE
Depends: libc6 (>= 2.34), tzdata, ca-certificates, libgl1, libegl1, libfontconfig1, libfreetype6, libdbus-1-3, libxkbcommon0, libxkbcommon-x11-0, libx11-6, libx11-xcb1, libxcb1, libxcb-cursor0, libxcb-icccm4, libxcb-image0, libxcb-keysyms1, libxcb-randr0, libxcb-render-util0, libxcb-shape0, libxcb-xfixes0, libxcb-xinerama0, libxcb-xkb1, libwayland-client0, libwayland-cursor0, libwayland-egl1
Recommends: opensc, fonts-dejavu-core
Maintainer: $AUTHOR
Homepage: https://github.com/guidocauli/pdfdesk
Description: editor di PDF: modifica, firma, oscura, converte
 PDFDesk modifica testo e immagini dei PDF, unisce e divide file, firma con
 certificati e smart card, oscura informazioni, converte in PDF/A e PDF/X,
 riconosce il testo (OCR) e traduce i documenti.
EOF
  cat > "$ROOT/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database -q /usr/share/applications || true
command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true
exit 0
EOF
  cp "$ROOT/DEBIAN/postinst" "$ROOT/DEBIAN/postrm"
  chmod 755 "$ROOT/DEBIAN/postinst" "$ROOT/DEBIAN/postrm"
  local OUT="dist/pdfdesk_${VER}_${ARCH}.deb"
  dpkg-deb --root-owner-group -Zxz --build "$ROOT" "$OUT" >/dev/null
  echo "Creato $OUT"
}

rpm_pkg() {
  tree
  local TOP; TOP=$(pwd)/build/rpmbuild
  rm -rf "$TOP" && mkdir -p "$TOP"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
  sed -e "s/@VERSION@/$VER/" -e "s|@PACKAGER@|$AUTHOR|" packaging/linux/pdfdesk.rpm.spec > "$TOP/SPECS/pdfdesk.spec"
  rpmbuild -bb --quiet --define "_topdir $TOP" --define "pkgroot $(pwd)/$ROOT" "$TOP/SPECS/pdfdesk.spec"
  local F; F=$(find "$TOP/RPMS" -name '*.rpm' | head -1)
  cp "$F" dist/ && echo "Creato dist/$(basename "$F")"
}

case "$WHAT" in
  tree) tree ;;
  deb)  deb ;;
  rpm)  rpm_pkg ;;
  *) echo "uso: make_pkgs.sh deb|rpm|tree"; exit 2 ;;
esac
