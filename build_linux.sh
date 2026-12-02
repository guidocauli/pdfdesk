#!/usr/bin/env bash
# PDFDesk — Guido Cauli <guido.cauli@gmail.com>
# Compilazione Linux compatibile (glibc 2.34) dentro un container AlmaLinux 9 e creazione di
# tar.gz, .deb e .rpm in dist/. Serve Docker (o Podman con DOCKER=podman).
# Uso: ./build_linux.sh            compila e crea i tre pacchetti
#      ./build_linux.sh --image    ricostruisce soltanto l'immagine di compilazione
# Variabili facoltative: PDFDESK_EL9_SRC (cartella dei sorgenti di Python e Ghostscript, scaricati se mancano),
#                        PDFDESK_EXTRA_CA (certificato .crt da aggiungere nel container, per proxy che ispezionano HTTPS)
set -euo pipefail
cd "$(dirname "$0")"
DOCKER=${DOCKER:-docker}
IMAGE=pdfdesk-build-el9
SRC=${PDFDESK_EL9_SRC:-$HOME/.cache/pdfdesk-el9}
VER=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' pdfdesk/__init__.py)
NET=(); [ -n "${HTTPS_PROXY:-}" ] && NET=(--network host -e HTTPS_PROXY="$HTTPS_PROXY" -e https_proxy="$HTTPS_PROXY")

# impronta della ricetta dell'immagine: se cambiano il lock o il Dockerfile, l'immagine si ricostruisce
recipe() { cat requirements.lock packaging/linux/el9/Dockerfile | sha256sum | cut -c1-16; }

fetch() {   # nome url sha256
  local f="$SRC/$1"
  [ -f "$f" ] || { echo "Scarico $1…"; curl -fsSL -o "$f.part" "$2" && mv "$f.part" "$f"; }
  echo "$3  $f" | sha256sum -c --quiet - || { echo "Errore: somma di controllo errata per $1"; rm -f "$f"; exit 1; }
}

image() {
  mkdir -p "$SRC"
  fetch Python-3.11.18.tgz https://www.python.org/ftp/python/3.11.18/Python-3.11.18.tgz \
        5f62711b12470fd435f83f1451c1b1ef4a179aebc715c716874b0967567d814e
  fetch ghostscript-10.02.1.tar.gz https://github.com/ArtifexSoftware/ghostpdl-downloads/releases/download/gs10021/ghostscript-10.02.1.tar.gz \
        e429e4f5b01615a4f0f93a4128e8a1a4d932dff983b1774174c79c0630717ad9
  local CTX; CTX=$(mktemp -d)
  trap 'rm -rf "$CTX"; trap - RETURN' RETURN
  mkdir -p "$CTX/src" "$CTX/ca"
  cp packaging/linux/el9/Dockerfile requirements.lock "$CTX/"
  cp "$SRC/Python-3.11.18.tgz" "$SRC/ghostscript-10.02.1.tar.gz" "$CTX/src/"
  [ -n "${PDFDESK_EXTRA_CA:-}" ] && cp "$PDFDESK_EXTRA_CA" "$CTX/ca/"
  local ARGS=(); [ -n "${HTTPS_PROXY:-}" ] && ARGS=(--network host --build-arg HTTPS_PROXY="$HTTPS_PROXY" --build-arg https_proxy="$HTTPS_PROXY")
  "$DOCKER" build "${ARGS[@]}" --label "pdfdesk.lock=$(recipe)" -t "$IMAGE" "$CTX"
}

[ "${1:-}" = "--image" ] && { image; exit 0; }
LOCK=$(recipe)
if [ "$("$DOCKER" image inspect -f '{{index .Config.Labels "pdfdesk.lock"}}' "$IMAGE" 2>/dev/null)" != "$LOCK" ]; then image; fi

mkdir -p dist build
RUN=("$DOCKER" run --rm "${NET[@]}" -v "$PWD:/src" -w /src --user "$(id -u):$(id -g)" -e HOME=/tmp "$IMAGE")
"${RUN[@]}" ./build.sh --skip-tests
"${RUN[@]}" packaging/linux/make_pkgs.sh rpm
if command -v dpkg-deb >/dev/null; then
  packaging/linux/make_pkgs.sh deb
else
  "$DOCKER" run --rm -v "$PWD:/src" -w /src --user "$(id -u):$(id -g)" debian:12-slim packaging/linux/make_pkgs.sh deb
fi
echo "Pacchetti Linux $VER in dist/:"
ls -1 dist | grep -E "pdfdesk-$VER-linux|pdfdesk_${VER}_|pdfdesk-$VER-1\." || true
