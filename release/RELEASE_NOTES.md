# PDFDesk — Guido Cauli <guido.cauli@gmail.com> — 0.7.25

## Caselle di testo
- **Spostamento pulito.** Durante il trascinamento si sposta solo la casella (testo, sfondo e bordo), non più anche ciò che le sta sotto; la casella vera resta nascosta fino al rilascio, così non si vede doppia.
- **Il testo scorre invece di deformarsi.** Allungando o accorciando una casella il testo va a capo alla nuova larghezza già durante il trascinamento. Mentre si scrive, i bordi laterali della casella si trascinano per cambiarne la larghezza.
- **Una riga di altezza.** Una casella nuova nasce alta una riga (trascinando si decide la larghezza) e l'altezza segue il testo: cresce quando il testo va a capo e si riduce se lo si cancella.
- **Tasti.** Invio conferma la casella, Alt+Invio (o Maiusc+Invio) va a capo.
- **Mirino.** Lo strumento Casella di testo ha il puntatore a croce, per puntare l'angolo della casella da creare.

## Correzioni
- Un ridisegno della pagina a metà trascinamento poteva riportare la selezione nella posizione di partenza e annullare lo spostamento.

## File della release
- `pdfdesk-0.7.25-windows-x86_64-setup.exe`, `pdfdesk-0.7.25-windows-x86_64.zip`
- `pdfdesk_0.7.25_amd64.deb`, `pdfdesk-0.7.25-1.x86_64.rpm`, `pdfdesk-0.7.25-linux-x86_64.tar.gz`
- `pdfdesk-0.7.25-macos-arm64.zip` (Apple Silicon; al primo avvio usare `sblocca.sh` incluso nello zip)
- `pdfdesk-0.7.25-sorgenti.tar.gz`
- `SHA256SUMS-0.7.25.txt`
