# PDFDesk — Guido Cauli <guido.cauli@gmail.com> — 0.7.24

## Correzioni
- **Crash dopo un uso prolungato** (per esempio spostando molte volte una casella di testo): «Fatal Python error: deallocating None». Era un difetto di PySide6 6.12.0 con Python 3.11, che a ogni disegno dell'interfaccia perdeva un riferimento interno. Aggiornato a PySide6 6.12.1, che lo corregge; il programma ha anche una protezione nel caso il difetto ricomparisse.
- **Caselle di testo che si spostavano insieme.** Con più caselle selezionate, trascinando dallo spazio vuoto fra di esse si spostavano tutte: ora la selezione multipla si sposta solo afferrando uno degli oggetti selezionati.
- **Annulla dopo la modifica di una casella** che cresceva con il testo: servivano due annullamenti, ora la modifica è un solo passo.
- **Strumento Casella su una casella esistente.** Trascinandola se ne creava una nuova sovrapposta: ora la casella esistente si afferra per spostarla o ridimensionarla.

## Novità
- **Barra di formato nella scrittura diretta.** Mentre si scrive in una casella di testo, sopra la casella compare una barra con carattere, corpo, grassetto, corsivo, sottolineato, barrato, colore e sfondo. Le modifiche si vedono subito, valgono per tutta la casella e restano per le caselle successive.
- **Modifica diretta delle caselle esistenti.** Con un doppio clic si scrive nella casella stessa, con la barra di formato, invece che in una finestra di dialogo. La casella cresce con il testo; svuotata, si elimina; alla fine resta selezionata.

## File della release
- `pdfdesk-0.7.24-windows-x86_64-setup.exe`, `pdfdesk-0.7.24-windows-x86_64.zip`
- `pdfdesk_0.7.24_amd64.deb`, `pdfdesk-0.7.24-1.x86_64.rpm`, `pdfdesk-0.7.24-linux-x86_64.tar.gz`
- `pdfdesk-0.7.24-macos-arm64.zip` (Apple Silicon; al primo avvio usare `sblocca.sh` incluso nello zip)
- `pdfdesk-0.7.24-sorgenti.tar.gz`
- `SHA256SUMS-0.7.24.txt`
