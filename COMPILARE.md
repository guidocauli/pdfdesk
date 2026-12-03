# Compilare PDFDesk

**PDFDesk — Guido Cauli <guido.cauli@gmail.com>**

## Ambiente di compilazione

Tutti gli eseguibili si compilano con **Python 3.11** e con le versioni esatte dei moduli in `requirements.lock`, in modo identico su Windows, Linux e macOS. Python 3.11 è necessario perché Wine, usato per compilare Windows da Linux, non supporta Python 3.12 e successivi.

`build.sh`, `build.bat` e `build_windows_wine.sh` installano il lock (con `--no-deps`: il lock è completo, così non entrano pacchetti in più, come i moduli di analisi del layout di PyMuPDF che il programma non usa) e lanciano `check_build_env.py`, che blocca la compilazione se Python o un modulo non corrispondono. La versione di patch di Python (3.11.x) può variare.

NumPy è fissato alla 1.26.4: serve a PyMuPDF per riconoscere le tabelle, e le versioni 2.x non si caricano sotto Wine.

Il sorgente deve restare compatibile con Python 3.11: per esempio, niente f-string con apici dello stesso tipo o barre rovesciate dentro le espressioni.

### Requisiti

| Sistema | Requisiti |
|---|---|
| Tutti | Python 3.11, **Ghostscript** (viene incluso nel pacchetto) |
| Debian / Ubuntu | `apt install ghostscript fonts-urw-base35 libegl1 libgl1 libxkbcommon0 libdbus-1-3 libfontconfig1 libxcb-cursor0` |
| Fedora / RedHat | `dnf install ghostscript mesa-libEGL mesa-libGL libxkbcommon dbus-libs fontconfig xcb-util-cursor` |
| Arch | `pacman -S ghostscript libglvnd libxkbcommon dbus fontconfig xcb-util-cursor` |
| macOS | Xcode Command Line Tools, `brew install python@3.11 ghostscript` |
| Windows | Python 3.11 da python.org, Ghostscript da ghostscript.com |

## Comandi

PyInstaller non compila per altri sistemi: ogni eseguibile si costruisce con le librerie della propria piattaforma.

| Obiettivo | Da dove | Comando |
|---|---|---|
| Linux (tar.gz, .deb, .rpm) | Linux con Docker o Podman | `./build_linux.sh` |
| Linux, solo per il sistema in uso | Linux | `./build.sh` |
| Windows | Windows (anche una VM) | `build.bat` |
| Windows | Linux, con Wine | `./build_windows_wine.sh [--with-tests]` |
| macOS | un Mac | `PYTHON=python3.11 ./build.sh` |
| macOS | Linux, con un Mac raggiungibile via SSH | `MAC_HOST=utente@mac.lan ./build_macos_remote.sh` |
| Windows, Linux e macOS Apple Silicon | GitHub Actions | *Actions → build → Run workflow*, oppure push di un tag `v*` |
| tutto il possibile | Linux | `MAC_HOST=… ./build_all.sh` |

Con `--skip-tests` `build.sh` salta la suite di test.

**Linux compatibile.** `build_linux.sh` compila dentro un container AlmaLinux 9 (glibc 2.34, il minimo richiesto da Qt 6.12), così l'eseguibile parte anche su distribuzioni meno recenti di quella usata per compilare: Ubuntu 22.04, Linux Mint 21, Debian 12, RHEL 9 e successive. Python 3.11.18 e Ghostscript 10.02.1 si compilano nel container dai sorgenti ufficiali, verificati con SHA-256 (`packaging/linux/el9/Dockerfile`); vengono scaricati la prima volta in `~/.cache/pdfdesk-el9`. L'immagine si ricostruisce da sola quando cambiano `requirements.lock` o il Dockerfile; `./build_linux.sh --image` la ricostruisce a mano. Dietro un proxy che ispeziona HTTPS, `PDFDESK_EXTRA_CA=/percorso/ca.crt` aggiunge il suo certificato nel container. `./build.sh` su Linux usa invece le librerie del sistema in uso: l'eseguibile funziona solo su distribuzioni con glibc uguale o più recente.

**Windows con Wine.** Produce un vero `pdfdesk.exe` con Python 3.11. Sotto Wine si può eseguire l'autotest della parte non grafica; la finestra richiede Windows, perché Qt usa librerie (`icuuc.dll`) che Wine non fornisce.

**GitHub Actions.** Il workflow `.github/workflows/build.yml` compila e collauda tutti i pacchetti con `requirements.lock`:
- **macOS Apple Silicon**: artefatto `pdfdesk-macos-arm64`, lo zip con `sblocca.sh`. macOS Intel non si compila: `cryptography` 50 non ha pacchetti per macOS x86_64.
- **Windows**: l'eseguibile si compila e si collauda su Windows, con Python 3.11.9 (lo stesso della compilazione con Wine) e Ghostscript 10.02.1 verificato con SHA-256. La firma, l'installatore NSIS e lo zip si fanno su Linux con `build_installer.sh`. Risultato: artefatto `pdfdesk-windows`.
- **Linux**: `build_linux.sh` produce l'artefatto `pdfdesk-linux` con tar.gz, .deb e .rpm. L'immagine AlmaLinux 9 resta nel registro `ghcr.io` del repository (`pdfdesk-build-el9`) e si ricompila solo quando cambiano `requirements.lock` o il Dockerfile.

**Firma su GitHub.** La chiave privata non è nel repository. Per firmare i pacchetti Windows nella build di GitHub va salvata come secret `PDFDESK_SIGN_KEY` (*Settings → Secrets and variables → Actions → New repository secret*, con il contenuto di `packaging/signing/pdfdesk-sign.key`). Senza il secret i pacchetti Windows restano non firmati e il riepilogo della build lo segnala. Se la chiave non corrisponde a `pdfdesk-sign.cer`, la build si ferma.

**macOS in VM.** Le licenze Apple consentono macOS virtualizzato solo su hardware Apple.

## Pacchetti

| Comando | Risultato |
|---|---|
| `./build_linux.sh` | `dist/pdfdesk-<versione>-linux-x86_64.tar.gz` (si estrae in `pdfdesk-<versione>/`), `dist/pdfdesk_<versione>_amd64.deb`, `dist/pdfdesk-<versione>-1.x86_64.rpm` |
| `./build.sh` (Linux) | solo `dist/pdfdesk-<versione>-linux-x86_64.tar.gz` |
| `./build.sh` (macOS) | `dist/pdfdesk-<versione>-macos-<arch>.zip` con `sblocca.sh` |
| `./build_installer.sh` | `dist/pdfdesk-<versione>-windows-x86_64-setup.exe`, firmato |
| `./make_sources.sh` | `dist/pdfdesk-<versione>-sorgenti.tar.gz` (senza chiavi di firma) |

La versione si legge da `pdfdesk/__init__.py`.

### Installatore Windows

`./build_installer.sh` richiede `makensis` (pacchetto `nsis`) e parte da `dist-wine/pdfdesk.exe` o `dist/pdfdesk.exe`. Lo script NSIS è `packaging/windows/pdfdesk.nsi`. Componenti: programma, collegamenti, associazione ai PDF, certificato dell'editore, OCR (dati delle lingue italiano e inglese scaricati da internet, versione e SHA-256 fissati in `pdfdesk/ocr.py`; il motore Tesseract è già dentro PyMuPDF).

Le icone si rigenerano con `python packaging/make_icons.py` (cartella `packaging/assets/`).

### Firma degli eseguibili Windows

```bash
./sign_windows.sh ENTRATA.exe USCITA.exe
```

Usa la chiave privata `packaging/signing/pdfdesk-sign.key`, che non è nel repository, e richiede `osslsigncode`. `build_installer.sh` firma da solo eseguibile e installatore. Il certificato pubblico è `packaging/windows/pdfdesk-sign.cer`.

### Release su GitHub

1. Aggiornare la versione (`pdfdesk/__init__.py`, `packaging/windows/pdfdesk.nsi`), scrivere le note in `dist/RELEASE_NOTES-<versione>.md` e creare l'archivio dei sorgenti con `./make_sources.sh`.
2. `./prepara_release.sh`: copia in `release/` le note e l'archivio dei sorgenti. La cartella `release/` va nel repository.
3. Caricare il codice e avviare *Actions → build → Run workflow* con **pubblica** attivo (oppure `gh workflow run build.yml -f pubblica=true`).
4. La build compila e collauda Windows, Linux e macOS, poi crea la Release come **bozza** `v<versione>` con tutti i file: installatore e zip Windows, tar.gz, .deb e .rpm Linux, zip macOS, sorgenti e `SHA256SUMS-<versione>.txt`.
5. Si controlla la bozza e si preme **Publish release**. Finché è una bozza la Release non è visibile e il controllo degli aggiornamenti non la segnala.

Una bozza già esistente della stessa versione viene sostituita (per ricompilare dopo una correzione). La procedura si ferma con un errore, senza toccare nulla, se la Release della versione è già pubblicata, se le note non sono della versione giusta o se manca uno dei pacchetti. Le compilazioni locali (`build_linux.sh`, `build_windows_wine.sh`, `build_installer.sh`) restano utili per provare prima di una release.

## Test

```bash
export QT_QPA_PLATFORM=offscreen
pip install -r requirements-test.txt
python -I -W ignore tests/test_core.py         # annotazioni, redazione, compressione, firme, riga di comando
python -I -W ignore tests/test_gui.py          # interfaccia con mouse simulato
python -I -W ignore tests/test_features.py     # font TTF/OTF, moduli, smart card (con SoftHSM, se installato)
python -I -W ignore tests/test_standards.py    # PDF/A e PDF/X (richiede Ghostscript; veraPDF facoltativo)
python -I -W ignore tests/test_newfeatures.py  # funzioni recenti, pacchetti, OCR
python -I -W ignore tests/test_mergescan.py    # unione e scansione
```

Tutta la suite: `python -W ignore -m unittest discover -s tests -p "test_*.py"`.

L'eseguibile compilato si collauda con `pdfdesk --selftest`.

## Traduzioni

I testi dell'interfaccia passano da `tr()` (`pdfdesk/i18n.py`). Il catalogo inglese è `pdfdesk/i18n_en.py`; per una nuova lingua basta un catalogo analogo.
