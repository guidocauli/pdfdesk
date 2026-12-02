# PDFDesk — Guido Cauli <guido.cauli@gmail.com>
import sys

if __name__ == "__main__":            # i processi di calcolo (spawn) reimportano questo modulo: non devono avviare il programma
    from . import cpucheck            # prima di qualsiasi libreria compilata: vedi run_pdfdesk.py
    if "--version" not in sys.argv[1:] and not cpucheck.ensure_supported():
        sys.exit(3)
    from .cli import main
    sys.exit(main())
