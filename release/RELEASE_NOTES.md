# PDFDesk — Guido Cauli <guido.cauli@gmail.com> — 0.7.26

## Oggetti e caselle di testo
- **Copia, taglia, incolla** (Ctrl+C, Ctrl+X, Ctrl+V) di oggetti e caselle di testo, anche tra documenti diversi. Con il puntatore sulla pagina gli oggetti si incollano lì; dal menu si incollano sul posto, spostati di 10 pt a ogni incolla. Nel menu contestuale c'è anche «Incolla qui».
- **Testo dagli appunti.** Il testo copiato da un'altra applicazione e incollato in una zona libera della pagina diventa una nuova casella di testo, già dimensionata sul testo; sopra un campo di testo del modulo, invece, compila il campo. Si incollano anche le immagini.
- **Duplica** (Ctrl+D): la copia compare leggermente spostata rispetto all'originale, già selezionata per lo spostamento. I Metadati del documento passano a Ctrl+Alt+D.
- Testo e grafica del PDF copiati diventano caselle di testo e immagini indipendenti.
- **Gruppi annidati.** Si possono raggruppare gruppi già fatti; «Separa il gruppo» toglie solo il livello più esterno. Gli oggetti incollati o duplicati formano gruppi nuovi, indipendenti dagli originali.
- **Frecce.** Gli oggetti selezionati (anche più di uno) si spostano con i tasti freccia: 1 pt, con Maiusc a scatti agganciati a una griglia di 10 pt, con Alt di 0,1 pt.
- **La casella si adatta al testo.** Alla chiusura della scrittura la casella si stringe intorno al testo.

## Correzioni
- Selezionando o modificando una casella di testo il carattere senza grazie poteva diventare un carattere con grazie (Serif): ora l'editor usa gli stessi caratteri del PDF anche se il sistema non ha Helvetica o Arial.
- Rettangoli ed ellissi si allargavano di un punto a ogni spostamento.

## File della release
- `pdfdesk-0.7.26-windows-x86_64-setup.exe`, `pdfdesk-0.7.26-windows-x86_64.zip`
- `pdfdesk_0.7.26_amd64.deb`, `pdfdesk-0.7.26-1.x86_64.rpm`, `pdfdesk-0.7.26-linux-x86_64.tar.gz`
- `pdfdesk-0.7.26-macos-arm64.zip` (Apple Silicon; al primo avvio usare `sblocca.sh` incluso nello zip)
- `pdfdesk-0.7.26-sorgenti.tar.gz`
- `SHA256SUMS-0.7.26.txt`
