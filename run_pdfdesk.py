# PDFDesk — Guido Cauli <guido.cauli@gmail.com>
# Punto d'ingresso per PyInstaller e per l'avvio da sorgente.
import multiprocessing
import sys

if __name__ == "__main__":
    multiprocessing.freeze_support()          # eseguibile PyInstaller: i processi di calcolo (spawn) ripartono da qui
    # controllo del processore prima di caricare qualsiasi libreria compilata (Qt, PyMuPDF, OpenSSL…): su un processore
    # senza x86-64-v2 un messaggio chiaro invece di «Istruzione non consentita»
    from pdfdesk import cpucheck
    if "--version" not in sys.argv[1:] and not cpucheck.ensure_supported():
        sys.exit(3)
    from pdfdesk.cli import main
    sys.exit(main())
