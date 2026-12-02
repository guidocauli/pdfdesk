# PDFDesk — Guido Cauli <guido.cauli@gmail.com> — 0.7.22

## Novità
- **Pacchetti .deb e .rpm per Linux.** Oltre all'archivio portatile ci sono `pdfdesk_0.7.22_amd64.deb` (Debian, Ubuntu, Linux Mint) e `pdfdesk-0.7.22-1.x86_64.rpm` (Fedora, RHEL/AlmaLinux/Rocky, openSUSE). Installano il programma in `/opt/pdfdesk`, il comando `pdfdesk`, la voce di menu con l'associazione ai PDF e le icone; il gestore dei pacchetti installa anche le librerie necessarie. Installazione: `sudo apt install ./pdfdesk_0.7.22_amd64.deb` oppure `sudo dnf install ./pdfdesk-0.7.22-1.x86_64.rpm`.
- **Compatibilità Linux più ampia.** Il programma Linux ora richiede glibc 2.34 invece di 2.38, quindi funziona su Linux Mint 21, Ubuntu 22.04, Debian 12, RHEL/AlmaLinux/Rocky 9 e successive (prima non si avviava su queste distribuzioni). Vale per tutti e tre i formati Linux.

## Compilazione
- `build_linux.sh` compila Linux in un container AlmaLinux 9 (Docker o Podman) e crea tar.gz, .deb e .rpm. Python 3.11.18 e Ghostscript 10.02.1, gli stessi di Windows e macOS, si compilano dai sorgenti ufficiali verificati.
- Il repository GitHub contiene di nuovo gli script di compilazione (`build.sh`, `build.bat`, `build_installer.sh`, `build_linux.sh` e gli altri), che mancavano dalla 0.7.8. Gli archivi dei sorgenti delle release li hanno sempre contenuti.

## File della release
- `pdfdesk-0.7.22-windows-x86_64-setup.exe`, `pdfdesk-0.7.22-windows-x86_64.zip`
- `pdfdesk_0.7.22_amd64.deb`, `pdfdesk-0.7.22-1.x86_64.rpm`, `pdfdesk-0.7.22-linux-x86_64.tar.gz`
- `pdfdesk-0.7.22-macos-arm64.zip` (Apple Silicon; al primo avvio usare `sblocca.sh` incluso nello zip)
- `pdfdesk-0.7.22-sorgenti.tar.gz`
- `SHA256SUMS-0.7.22.txt`
