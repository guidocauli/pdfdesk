# PDFDesk — Guido Cauli <guido.cauli@gmail.com> — 0.7.23

## Novità
- **Modifica del testo che conserva l'aspetto.** Quando si modifica un blocco di testo del PDF restano carattere, corpo, colore, allineamento e interlinea originali: le righe non toccate restano intatte, quelle cambiate si riscrivono nella stessa posizione. Il font è quello incorporato nel PDF; se mancano dei caratteri si usa lo stesso font installato nel sistema e solo in ultima istanza il più simile fra quelli standard. Una riga più lunga va a capo con l'interlinea originale. Carattere, dimensione e colore cambiano solo se li si modifica nella finestra, che mostra la formattazione originale.
- **Scrittura diretta nelle caselle di testo nuove.** Si disegna la casella (o si fa clic) e si scrive direttamente sulla pagina, con l'aspetto finale già visibile: font, corpo, colore, sfondo e interlinea. La casella cresce con il testo e lo stile si può cambiare dal pannello Proprietà durante la scrittura. Si conferma con un clic fuori, Esc o Ctrl+Invio (anche cambiando strumento, scheda, salvando o chiudendo); una casella vuota non viene creata.
- **Processori non supportati su Linux.** Qt 6.12 su Linux richiede un processore x86-64-v2 (SSE4.2 e POPCNT: Intel dal 2008, AMD dal 2011). Su un processore più vecchio PDFDesk ora mostra un messaggio con le istruzioni mancanti invece di chiudersi con «Istruzione non consentita». Requisito indicato nel README.

## Correzioni
- Il testo di una riga con stili diversi (per esempio una lettera in grassetto) veniva proposto per la modifica con uno spazio in più in mezzo alla parola.
- Lo spostamento di un blocco di testo con font incorporato, nel percorso di riserva, finiva con un errore.
- Windows: annullando un'esportazione parallela restava nella cartella temporanea una copia del documento.

## Compilazione
- Tutti i pacchetti (Windows, Linux, macOS) si compilano e si collaudano nella build di GitHub. Windows si collauda su Windows reale.
- Linux: Python 3.11.18 e Ghostscript 10.02.1 compilati per l'x86-64 di base.

## File della release
- `pdfdesk-0.7.23-windows-x86_64-setup.exe`, `pdfdesk-0.7.23-windows-x86_64.zip`
- `pdfdesk_0.7.23_amd64.deb`, `pdfdesk-0.7.23-1.x86_64.rpm`, `pdfdesk-0.7.23-linux-x86_64.tar.gz`
- `pdfdesk-0.7.23-macos-arm64.zip` (Apple Silicon; al primo avvio usare `sblocca.sh` incluso nello zip)
- `pdfdesk-0.7.23-sorgenti.tar.gz`
- `SHA256SUMS-0.7.23.txt`
