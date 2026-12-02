#!/usr/bin/env bash
# PDFDesk — Guido Cauli
# Prepara la cartella release/ che la build di GitHub (Actions → build → Run workflow, «pubblica» attivo) usa per creare la
# bozza della Release: note di rilascio e archivio dei sorgenti. Tutti i pacchetti (Windows, Linux, macOS) e le somme SHA-256
# li produce la build di GitHub.
# Uso: ./prepara_release.sh   (dopo make_sources.sh; note in dist/RELEASE_NOTES-<versione>.md)
set -euo pipefail
cd "$(dirname "$0")"
VER=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' pdfdesk/__init__.py)
for f in "pdfdesk-$VER-sorgenti.tar.gz" "RELEASE_NOTES-$VER.md"; do
  [ -f "dist/$f" ] || { echo "Manca dist/$f" >&2; exit 1; }
done
grep -q -- "— $VER" "dist/RELEASE_NOTES-$VER.md" || { echo "Le note dist/RELEASE_NOTES-$VER.md non sono della versione $VER" >&2; exit 1; }
rm -rf release && mkdir release
cp "dist/RELEASE_NOTES-$VER.md" release/RELEASE_NOTES.md
cp "dist/pdfdesk-$VER-sorgenti.tar.gz" release/
echo "release/ pronta per la versione $VER:"
ls -la release
