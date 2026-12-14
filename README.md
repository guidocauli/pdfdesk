# PDFDesk

**PDFDesk — Guido Cauli <guido.cauli@gmail.com>**

Editor PDF grafico per **Windows, Linux e macOS**. Si distribuisce come singolo eseguibile: non serve installare Python né altre librerie.

- [Download e installazione](#download-e-installazione)
- [Funzioni](#funzioni)
- [Firme digitali](#firme-digitali)
- [PDF/A e PDF/X](#pdfa-e-pdfx)
- [Scansione e OCR](#scansione-e-ocr)
- [Traduzione](#traduzione)
- [Interfaccia e preferenze](#interfaccia-e-preferenze)
- [Riga di comando](#riga-di-comando)
- [Funzioni non supportate e limiti](#funzioni-non-supportate-e-limiti)
- [Compilare dai sorgenti](#compilare-dai-sorgenti)
- [Licenza](#licenza)
- [Esclusione di responsabilità](#esclusione-di-responsabilità)

---

## Download e installazione

I pacchetti si trovano nella pagina [Releases](https://github.com/guidocauli/pdfdesk/releases).

| Sistema | File |
|---|---|
| Windows 10/11 (64 bit) | `pdfdesk-<versione>-windows-x86_64-setup.exe` (installatore) oppure `…-windows-x86_64.zip` (portatile) |
| Linux x86_64: Debian, Ubuntu, Linux Mint | `pdfdesk_<versione>_amd64.deb` |
| Linux x86_64: Fedora, RHEL/AlmaLinux/Rocky, openSUSE | `pdfdesk-<versione>-1.x86_64.rpm` |
| Linux x86_64: tutte le distribuzioni (portatile) | `pdfdesk-<versione>-linux-x86_64.tar.gz` |
| macOS Apple Silicon (M1 e successivi) | `pdfdesk-<versione>-macos-arm64.zip` |
| Sorgenti | `pdfdesk-<versione>-sorgenti.tar.gz` |

### Windows

1. Esegui `…-setup.exe` (servono i diritti di amministratore).
2. Nei componenti puoi scegliere:
   - **Collegamento sul desktop** e **«Apri con» per i PDF**;
   - **Certificato dell'editore**: rende riconosciuta la firma del programma ed evita l'avviso «editore sconosciuto» di SmartScreen;
   - **OCR**: scarica le lingue italiano e inglese per il riconoscimento del testo, circa 7 MB (vedi [Scansione e OCR](#scansione-e-ocr)).
3. Il programma viene installato in `C:\Program Files\PDFDesk`.

Per **aggiornare** basta eseguire l'installatore della nuova versione: aggiorna la cartella esistente e mantiene impostazioni e firme salvate. Per **disinstallare** usa *Impostazioni → App*.

Versione portatile: estrai lo zip ed esegui `pdfdesk.exe`. Per installare il certificato, clic destro su `installa-certificato.cmd` → *Esegui come amministratore*.

Installazione silenziosa: `setup.exe /S [/CERT] [/OCR] [/D=C:\percorso]`.

> Gli eseguibili sono firmati con il certificato **autofirmato** «PDFDesk - Guido Cauli» (`pdfdesk-sign.cer`, impronta SHA-256 `9A:26:92:17:2A:EF:24:83:C1:00:CD:31:A2:90:F8:94:75:97:39:C3:C4:11:4B:C0:28:26:85:60:01:C9:F6:2D`). Installalo solo se hai scaricato il programma da questa pagina.

### Linux

PDFDesk funziona sulle distribuzioni con **glibc 2.34 o successiva**: Ubuntu 22.04+, Linux Mint 21+, Debian 12+, Fedora 35+, RHEL/AlmaLinux/Rocky 9+, openSUSE Leap 15.6 e Tumbleweed, Arch. Le distribuzioni più vecchie (per esempio Ubuntu 20.04, Debian 11, RHEL 8) non sono supportate: Qt 6.12 richiede glibc 2.34.

Serve un processore **x86-64-v2**, con SSE4.2 e POPCNT: Intel dal 2008 (Core i3/i5/i7 e successivi), AMD dal 2011 (Bulldozer, Ryzen e successivi). Le librerie Qt 6.12 per Linux lo richiedono. Su un processore più vecchio, per esempio Core 2, Athlon II o Phenom, PDFDesk non parte: lo segnala con un messaggio e indica le istruzioni mancanti. Per controllare: `grep -o -w 'sse4_2\|popcnt' /proc/cpuinfo | sort -u` deve mostrare entrambe.

**Pacchetto .deb** (Debian, Ubuntu, Linux Mint):

```bash
sudo apt install ./pdfdesk_<versione>_amd64.deb
```

**Pacchetto .rpm** (Fedora, RHEL/AlmaLinux/Rocky, openSUSE):

```bash
sudo dnf install ./pdfdesk-<versione>-1.x86_64.rpm      # openSUSE: sudo zypper install ./pdfdesk-…rpm
```

I pacchetti installano il programma in `/opt/pdfdesk`, il comando `pdfdesk`, la voce di menu con l'associazione ai PDF e le icone; `apt` e `dnf` installano anche le librerie di sistema necessarie. Per aggiornare si installa il pacchetto nuovo allo stesso modo; per rimuovere: `sudo apt remove pdfdesk` oppure `sudo dnf remove pdfdesk`.

**Archivio portatile** (tutte le distribuzioni, anche senza privilegi di amministratore):

```bash
tar xzf pdfdesk-<versione>-linux-x86_64.tar.gz
cd pdfdesk-<versione>
./install.sh                 # per l'utente corrente (~/.local)
sudo ./install.sh --system   # per tutti gli utenti (/opt/pdfdesk)
```

`install.sh` aggiunge la voce nel menu delle applicazioni, l'associazione ai PDF e le icone. Il file `pdfdesk.desktop.in` del pacchetto è il modello da cui lo script crea la voce del menu: non si apre direttamente. Per aggiornare si lancia `install.sh` del pacchetto nuovo. Per rimuovere: `~/.local/share/pdfdesk/uninstall.sh` (oppure `sudo /opt/pdfdesk/uninstall.sh --system`). Se si passa dall'archivio al pacchetto .deb o .rpm, conviene prima rimuovere l'installazione fatta con `install.sh`: una voce di menu in `~/.local` ha la precedenza su quella del pacchetto.

**Wayland e X11.**
- In una sessione Wayland PDFDesk usa **Wayland nativo**, quindi le finestre restano nitide con qualsiasi scala; se Wayland non è disponibile passa da solo a X11. Con *Preferenze → Aspetto → Sistema grafico* si può forzare X11 (XWayland).
- La finestra ha l'identificativo `pdfdesk`, uguale alla voce di menu: icona, raggruppamento e regole del compositor funzionano.
- Sui **compositor a tasselli** (niri, Hyprland, sway, river, i3) la dimensione della finestra la decide il compositor. La finestra principale si stringe fino a circa 300 pixel: i pulsanti e i controlli che non ci stanno passano nel menu «»» delle barre, e la barra di stato si accorcia.
- I dialoghi galleggiano sopra la finestra e non superano mai lo schermo, nemmeno su schermi piccoli.

Librerie di sistema richieste da Qt con l'archivio portatile (di solito già presenti in un desktop; con .deb e .rpm le installa il gestore dei pacchetti):

| Distribuzione | Pacchetti |
|---|---|
| Debian / Ubuntu | `libegl1 libgl1 libxkbcommon0 libdbus-1-3 libfontconfig1 libxcb-cursor0 libwayland-client0 libwayland-cursor0` |
| Fedora / RedHat | `mesa-libEGL mesa-libGL libxkbcommon dbus-libs fontconfig xcb-util-cursor libwayland-client libwayland-cursor` |
| Arch | `libglvnd libxkbcommon dbus fontconfig xcb-util-cursor wayland` |

### macOS

1. Apri lo zip e trascina `PDFDesk.app` in *Applicazioni*.
2. Al primo avvio macOS può segnalare l'app come «danneggiata», perché non è firmata da Apple. Nel Terminale esegui lo script incluso nello zip:
   ```bash
   sh sblocca.sh /Applications/PDFDesk.app
   ```
   Lo script toglie l'attributo di quarantena (`xattr -cr`). Va ripetuto a ogni nuova versione.

Per aggiornare si sostituisce l'app.

### Aggiornamenti

*Aiuto → Registro degli errori…* mostra gli errori registrati dal programma (file `pdfdesk-errori.log` nella cartella dei dati: `%APPDATA%\PDFDesk` su Windows, `~/Library/Application Support/PDFDesk` su macOS, `~/.local/share/PDFDesk` su Linux), da allegare a una segnalazione. Dopo una chiusura imprevista il programma lo propone al riavvio.

*Aiuto → Verifica aggiornamenti…* confronta la versione in uso con l'ultima release su GitHub. Il controllo avviene solo su richiesta e non invia dati.

---

## Funzioni

### Pagina «Attività»
All'avvio si apre la pagina **Attività** (pulsante con la casetta all'inizio della barra principale, Alt+Home):
- in alto le attività principali: aprire, creare, unire, scansionare, compilare un modulo, firmare, ridurre le dimensioni, convertire in PDF/A o PDF/X, esportare, tradurre, verificare le firme, oscurare informazioni;
- in basso **Continua a lavorare**: gli ultimi 10 PDF aperti, con miniatura, cartella e data (tasto destro per toglierli dall'elenco).

Ricompare quando si chiude l'ultimo documento; si può disattivare all'avvio in *Preferenze → Generale*.

### Visualizzazione
- Più PDF aperti insieme, uno per scheda; ogni scheda ricorda zoom, posizione e cronologia di annulla.
- Scorrimento continuo, zoom (Ctrl+rotella, adatta alla larghezza o alla pagina), miniature, ricerca nel testo (Ctrl+F).
- PDF protetti da password, apertura con trascina e rilascia.
- Barra di stato: dimensione su disco, parole, caratteri e formato della pagina, con un clic per tutte le statistiche (righe, pagine senza testo, immagini, font, versione, firme). In basso a destra, cursore dello zoom accanto alla percentuale (doppio clic sul cursore: 100%; clic sulla percentuale per scriverla).
- Schermo intero con F11 o con doppio clic su una zona libera della finestra (barre, sfondo attorno alle pagine); si esce allo stesso modo o con Esc.

### Annotazioni e disegno
- Penna, evidenziatore, linee, frecce, rettangoli ed ellissi, con colore, spessore e opacità.
- Evidenziare, sottolineare e barrare il testo, selezionando per righe (come in un lettore PDF) oppure ad area tenendo premuto **Alt**.
- **Caselle di testo** con carattere, dimensione, colore, sfondo e stile (grassetto, corsivo, sottolineato, barrato).
- **Commenti**: note standard del PDF, leggibili in qualsiasi lettore.
- **Font TTF/OTF**: si usano i font del sistema o si aggiungono i propri file `.ttf`/`.otf`; supportano accenti, €, greco, cirillico e ogni carattere presente nel font.

### Testo, immagini e oggetti del PDF
- **Modifica testo**: riscrive un blocco di testo esistente (il testo originale viene rimosso dal file).
- **Modifica oggetti**: sposta, ridimensiona ed elimina testo, immagini e grafica già presenti nel PDF.
- **Immagini**: inserimento da file (anche PNG trasparenti), dimensioni numeriche, rotazione libera o a 90°, sostituzione ed esportazione. Un clic su un'immagine selezionata attiva la rotazione con il mouse (Maiusc = scatti di 15°).
- **Selezione multipla** (rettangolo o Ctrl+clic) e **gruppi**, anche annidati (Ctrl+G / Ctrl+Maiusc+G).
- **Spostamento con le frecce**: 1 pt; con Maiusc agganciato a passi di 10 pt; con Alt 0,1 pt.
- **Copia, taglia, incolla e duplica** oggetti e caselle di testo (Ctrl+C, Ctrl+X, Ctrl+V, Ctrl+D), anche tra documenti diversi. Il testo copiato da altre applicazioni diventa una nuova casella di testo (o compila il campo del modulo sotto il puntatore). Testo e grafica del PDF copiati diventano caselle di testo e immagini.
- **Griglia** con passo a scelta (mm, cm, pollici, punti) e aggancio degli oggetti.
- **Redazione**: oscura in modo permanente testo, immagini e grafica di un'area o di un singolo oggetto; può rimuovere anche i metadati.
- Annulla e ripeti per tutte le operazioni.

### Pagine
- Riordino trascinando le miniature, rotazione, duplicazione, eliminazione.
- Inserimento di pagine vuote o da un altro PDF, estrazione in un nuovo PDF.
- **Unisci PDF**: unisce PDF e immagini in un unico file, con scelta delle pagine di ogni sorgente e un segnalibro per ogni file. I metadati (titolo, autore, oggetto, parole chiave, XMP) si prendono dal file scelto in *Metadati da*; se non si sceglie, dal primo PDF dell'elenco che ne ha. Le dichiarazioni PDF/A e PDF/X non vengono copiate. Da riga di comando: `--merge USCITA FILE… --meta-from N`.

### Moduli
- Compilazione dei moduli **AcroForm**: testo, multiriga, caselle, opzioni, menu e liste, campi firma.
- **Appiattisci**: rende fisso il contenuto dei campi.

### Firme
- **Firma olografica**: disegnata con mouse o penna, oppure importata da una foto con lo sfondo reso trasparente; resta in una libreria personale.
- **Firma digitale** PAdES con certificato `.p12`/`.pfx` o **smart card / token USB** (PKCS#11). Dettagli in [Firme digitali](#firme-digitali).

### Traduzione
- **Traduci PDF** (Ctrl+Maiusc+T): traduce il documento aperto o più PDF insieme, mantenendo l'impaginazione. Dettagli in [Traduzione](#traduzione).

### Esportazione, stampa e salvataggio
- **Esporta** in PNG, JPG, TIFF (anche multipagina), testo semplice, **DOCX** e **ODT**, con titoli, paragrafi, tabelle e immagini ricostruiti.
- **Stampa** su qualsiasi stampante di sistema o su file PDF.
- **Salva con nome / Ottimizza**: qualità predefinite (*Originale*, *Alta* 300 dpi, *Media* 150, *Bassa* 96, *Minima* 72) o personalizzate, scala di grigi, rimozione dei metadati, con stima della dimensione finale. Il testo resta sempre testo selezionabile: la compressione agisce solo su immagini, font e struttura del file.
  - L'ottimizzazione e le conversioni PDF/A e PDF/X creano sempre un **nuovo file** (proposto come `nome_ottimizzato.pdf`), aperto in una scheda accanto all'originale; il file originale non viene modificato.
  - **Font**: lasciati come sono, ridotti ai soli caratteri usati, **incorporati tutti** (anche quelli mancanti, con Ghostscript) oppure **non incorporati** per un file più piccolo. Quest'ultima opzione toglie solo i font a codifica standard: i font composti (CID) e quelli simbolici restano incorporati, perché senza il loro file il testo non sarebbe leggibile. L'analisi del file indica quanti font sono incorporati e quali mancano.
  - Da riga di comando: `pdfdesk --compress INGRESSO USCITA --fonts keep|subset|embed|unembed` (l'uscita deve essere un file diverso).
- **Metadati** (Ctrl+Alt+D): campi standard e personalizzati, XMP.
- **Estrai immagini**: tutte le immagini incorporate, oppure un'area della pagina in PNG, JPG o TIFF o negli appunti.

---

## Firme digitali

**Formati.** Firma PAdES con marca temporale RFC 3161 facoltativa e riquadro visibile facoltativo con la firma-immagine. Si può firmare anche dentro i campi firma dei moduli.

**Smart card e token.** In *Firma → Firma digitale* scegli «Smart card / token USB». Il programma cerca da solo i moduli PKCS#11 più comuni (OpenSC, Bit4id, Aruba Key, InfoCamere/Incard, SafeNet…); premi *Rileva* e scegli il certificato. Sono supportati i lettori con tastierino (pinpad). Il PIN non viene mai salvato.

> Più PIN errati consecutivi bloccano la scheda.

**Validità legale.** Il valore legale della firma (firma qualificata) dipende dal certificato emesso dal prestatore, non dal programma. I certificati autofirmati, che si creano da *Firma → Crea certificato autofirmato*, garantiscono l'integrità del documento, ma i lettori PDF li segnalano come «non attendibili».

**Firme e modifiche.**

| Situazione | Comportamento |
|---|---|
| Comprimere e firmare | *Firma → Firma digitale* comprime prima e firma dopo: il file finale è valido |
| Annotare un PDF già firmato | le modifiche si aggiungono come revisione successiva e le firme restano valide |
| Più firme | si aggiungono in sequenza senza invalidare le precedenti |
| Modifiche permanenti su un PDF firmato (testo, oggetti, redazioni) | al salvataggio si sceglie «Mantieni le firme» (salvataggio incrementale) o «Scarta le firme» |
| Comprimere un PDF già firmato | le firme verrebbero invalidate: il programma chiede conferma e rimuove i campi firma |

**Verifica firme.** Per ogni firma mostra esito, integrità, copertura, modifiche successive, data e marca temporale, algoritmi e tutti i dati dei certificati.

**Buste firmate .p7m (CAdES).** I file `.p7m` si aprono come i PDF (anche con il trascinamento): PDFDesk estrae il documento e ne mostra le firme in *Verifica firme*. Sono supportate le buste annidate (`documento.pdf.p7m.p7m`), più firmatari nella stessa busta e i file codificati in Base64/PEM. Quando la busta contiene un file che non è un PDF (per esempio la fattura elettronica XML), PDFDesk propone di salvarlo. Dal menu Firma:
- *Estrai contenuto da busta .p7m…* salva il documento contenuto;
- *Verifica firma separata (.p7s)…* verifica una firma separata sul documento a cui si riferisce.

Il documento estratto si salva come PDF a sé con *Salva*. La busta originale resta intatta.

---

## PDF/A e PDF/X

*File → Conformità PDF/A e PDF/X…* verifica un documento e lo converte in un nuovo file. La stessa scelta è presente in *Salva con nome* e in *Firma digitale*, dove il documento viene prima convertito e poi firmato.

| Standard | Uso | Conversione |
|---|---|---|
| PDF/A-1b, 2b, 3b | archiviazione a lungo termine | font incorporati, profilo sRGB, metadati XMP, niente JavaScript né cifratura; A-3b ammette allegati |
| PDF/X-1a, X-3, X-4 | stampa | colori CMYK con il profilo di stampa scelto, riquadri di rifilo e abbondanza; X-4 conserva le trasparenze |

Effetti della conversione sul documento:
- annotazioni e campi dei moduli diventano parte della pagina e non sono più modificabili; il testo resta selezionabile e ricercabile;
- le trasparenze non ammesse dallo standard diventano colori pieni equivalenti;
- i collegamenti restano nei PDF/A e vengono rimossi nei PDF/X;
- i documenti già firmati non si convertono, perché la conversione invaliderebbe la firma. L'ordine corretto è modifica → comprimi → converti → firma.

Per PDF/X va scelto il **profilo ICC dello stampatore** (per esempio FOGRA39 o SWOP); senza, si usa un profilo CMYK generico.

Un file che dichiara uno standard viene riconosciuto all'apertura. Se lo modifichi, al salvataggio puoi ripristinarne la conformità.

**Verifica.** PDF/A si verifica con il controllo interno e, se installato, con **veraPDF** (comando `verapdf` o variabile `PDFDESK_VERAPDF`). PDF/X si verifica con il solo controllo interno, che non sostituisce il preflight dello stampatore.

---

## Scansione e OCR

*File → Crea PDF da scansione…* acquisisce dallo scanner:

| Sistema | Driver |
|---|---|
| Windows | WIA (già incluso in Windows) |
| Linux | SANE: `sane-utils` (Debian/Ubuntu), `sane` (Fedora, Arch) |
| macOS | SANE: `brew install sane-backends` |

Si scelgono scanner, piano o alimentatore automatico, colore/grigi/bianco e nero, risoluzione e formato. Le pagine si riordinano, ruotano ed eliminano prima di creare il PDF. Senza scanner si possono comunque importare immagini già salvate.

### OCR (testo ricercabile)

Il motore OCR ([Tesseract](https://github.com/tesseract-ocr/tesseract)) è **incluso in PDFDesk** su Windows, macOS e Linux: non va installato. Servono solo i dati delle lingue, da scaricare una volta sola:

- *Preferenze → Scansione e OCR → Scarica lingue…*: si spuntano le lingue (33 disponibili, 1–8 MB ciascuna). I file si verificano con SHA-256 e vanno nella cartella dei dati di PDFDesk, senza privilegi di amministratore.
- Su Windows anche con il componente «OCR» dell'installatore (italiano e inglese).
- Se nel sistema c'è già Tesseract (per esempio `tesseract-ocr-ita` su Debian/Ubuntu), PDFDesk ne usa anche le lingue installate.

L'OCR si applica:

- **alle scansioni**: casella *Rendi il testo ricercabile (OCR)* nella finestra di scansione;
- **ai PDF esistenti**: *File → Rendi ricercabile (OCR)…* (Ctrl+Maiusc+O) o l'attività *Rendi ricercabile (OCR)*:
  - il documento aperto e/o altri PDF (anche trascinati nella finestra);
  - ogni file si salva come nuovo file con un suffisso (predefinito `_ocr`: `relazione.pdf` → `relazione_ocr.pdf`), nella stessa cartella o in una scelta; gli originali non vengono modificati;
  - il documento aperto, una volta riconosciuto, si apre in una scheda accanto;
  - si possono scegliere più lingue insieme e la risoluzione (200, 300, 400 dpi);
  - in modo predefinito si riconoscono solo le pagine senza testo.
- Il testo riconosciuto è invisibile e si sovrappone alla pagina. L'aspetto non cambia (immagini, grafica e qualità restano quelle di prima), ma il testo diventa selezionabile, copiabile e ricercabile.

Da riga di comando: `pdfdesk --ocr FILE.pdf… [--ocr-lang ita+eng] [--ocr-suffix _ocr] [--outdir CARTELLA] [--ocr-all] [--dpi 300]`; le lingue si scaricano con `pdfdesk --ocr-download ita+eng+deu`.

---

## Traduzione

*File → Traduci PDF…* (Ctrl+Maiusc+T, oppure la scheda «Traduci un PDF» della pagina Attività) traduce il testo di ogni casella del PDF — paragrafi, titoli, voci di elenco, celle delle tabelle, didascalie — e lo riscrive nella stessa posizione, con lo stesso tipo di carattere, dimensione e colore. Immagini, grafica e impaginazione restano quelle dell'originale.

- **Più file insieme**: oltre al documento aperto si possono aggiungere altri PDF (anche trascinandoli nella finestra).
- **Lingua di partenza**: rilevata automaticamente per ogni file (dal testo di più pagine) oppure scelta a mano.
- **File tradotti**: `<nome>_translated_<lingua>.pdf` nella cartella dell'originale; nome e cartella si possono cambiare (`{name}` e `{lang}` nello schema). Il documento aperto, una volta tradotto, si apre in una **scheda accanto all'originale**.
- **Testo più lungo dell'originale**: si rimpicciolisce per entrare nella casella, fino a una dimensione minima scelta (predefinita 50 %). Le etichette su una riga possono anche allargarsi nello spazio libero a destra, senza superare linee di tabelle o altro testo.
- **Restano invariati**: importi e numeri isolati, testo a spaziatura fissa (codice, comandi), indirizzi e-mail e web, percorsi e nomi di file, testo ruotato.
- **Anche**, a scelta: commenti, segnalibri, titolo e oggetto del documento.
- **Resoconto finale**: caselle rimpicciolite, caselle in cui il testo non entra del tutto e caselle in cui la traduzione ha cambiato dei numeri, con le pagine da controllare.

**Motori** (*Preferenze → Traduzione*):

| Motore | Note |
|---|---|
| **Locale** (predefinito) | funziona senza internet: il testo non lascia il computer. I modelli (circa 90 MB per direzione) si scaricano al primo uso; le coppie senza modello diretto passano per l'inglese. Lingue: arabo, bulgaro, catalano, ceco, cinese, coreano, danese, ebraico, estone, finlandese, francese, giapponese, greco, hindi, indonesiano, inglese, irlandese, italiano, lettone, lituano, malese, norvegese, olandese, persiano, polacco, portoghese, rumeno, russo, slovacco, sloveno, spagnolo, svedese, tedesco, thailandese, turco, ucraino, ungherese, urdu, vietnamita e altre |
| **DeepL** | qualità più alta; serve una chiave API (gratuita o a pagamento). Il testo viene inviato ai server DeepL |
| **LibreTranslate** | server pubblico o installato in proprio, con chiave facoltativa |

Riga di comando: `pdfdesk --translate a.pdf b.pdf --to en [--from it] [--name "{name}_{lang}"] [--outdir cartella] [--engine local|deepl|libretranslate]` (DeepL usa la variabile `DEEPL_KEY`, LibreTranslate `LIBRETRANSLATE_URL` e `LIBRETRANSLATE_KEY`).

---

## Interfaccia e preferenze

- Quattro barre (**Principale**, **Pagine**, **Strumenti**, **Proprietà**) da agganciare in alto, in basso o ai lati della finestra.
- **Esc** torna allo strumento Seleziona. Un doppio clic su un oggetto passa allo strumento adatto a modificarlo.
- Menu contestuale (tasto destro) con le azioni disponibili per l'oggetto sotto il cursore.

*Modifica → Preferenze* (Ctrl+,) è organizzata per sezioni:

| Sezione | Contenuto |
|---|---|
| Generale | lingua (italiano, inglese), numero di file recenti, pagina «Attività» all'avvio |
| Aspetto | tema (sistema, chiaro, scuro), menu a tendina, dimensione del testo (70–200 %), scala per schermi HiDPI/Retina (100–300 %), sistema grafico su Linux (Wayland nativo o X11) |
| Barre degli strumenti | icone, testo sui pulsanti, disposizione, blocco |
| Visualizzazione | ingrandimento iniziale, miniature, evidenziazione dei campi, griglia, selezione del testo |
| Prestazioni | disegno della vista (Software o OpenGL), numero di processori |
| Scansione e OCR | lingue OCR da scaricare o togliere, Tesseract di sistema (facoltativo) |
| Traduzione | motore (locale, DeepL, LibreTranslate), chiavi, modelli scaricati |

**Prestazioni.** L'esportazione in immagini o testo e la ricerca nei documenti lunghi usano più processori, fino a *n − 1*. La vista OpenGL è sperimentale; se la scheda grafica non la supporta, il programma torna al disegno software.

**Scorciatoie degli strumenti:** V seleziona · J modifica oggetti · M modifica testo · X casella di testo · C commento · P penna · E evidenziatore · R rettangolo · O ellisse · L linea · A freccia · I immagine · F firma · D redazione · G gomma · K compila modulo.

---

## Riga di comando

```bash
pdfdesk a.pdf b.pdf                                         # apre i file in schede
pdfdesk --compress in.pdf out.pdf --preset medium           # comprime
pdfdesk --compress in.pdf out.pdf --standard pdfa-2b        # converte in PDF/A-2b
pdfdesk --check file.pdf [--standard pdfx-4]                # verifica la conformità
pdfdesk --verify file.pdf                                   # verifica le firme digitali (anche di una busta .p7m)
pdfdesk --p7m documento.pdf.p7m [--outdir CARTELLA]          # estrae il contenuto delle buste .p7m
pdfdesk --p7s documento.pdf.p7s documento.pdf               # verifica una firma separata .p7s
pdfdesk --translate a.pdf b.pdf --to en                     # traduce in inglese (a_translated_en.pdf, …)
pdfdesk --merge uscita.pdf a.pdf b.pdf scansione.png        # unisce PDF e immagini
pdfdesk --selftest                                          # autotest del programma
pdfdesk --version
```

---

## Funzioni non supportate e limiti

**Non ancora supportate**
- **Traduzione** verso lingue scritte da destra a sinistra (arabo, ebraico, persiano, urdu) e di PDF scansionati senza testo (serve prima l'OCR).
- Moduli **XFA** (alcuni moduli dinamici di Adobe): si vede la pagina di ripiego. Sono supportati i moduli AcroForm.
- **Firma remota** (OTP o app del prestatore).
- Controllo di **revoca** (CRL/OCSP) e delle **liste di fiducia europee** (EUTL/AgID) per le firme CAdES e PAdES: l'attendibilità si valuta solo sull'archivio dei certificati del sistema, quindi un certificato qualificato italiano può risultare «non attendibile» pur con firma integra e valida. Non si creano buste .p7m: si firma in PAdES.
- **Carta d'Identità Elettronica (CIE)** per la firma, salvo che il sistema metta a disposizione un modulo PKCS#11 con il certificato di firma.
- PDF/A di livello **«a»** (accessibile) e **«u»**: si producono i livelli «b».
- Driver di scansione nativo per macOS (ImageCaptureCore): si usa SANE oppure si importano le immagini.
- **macOS Intel**: si distribuisce solo la versione Apple Silicon.
- Direct3D e Metal per la vista (disponibili Software e OpenGL).

**Limiti**
- **Traduzione**: grassetto o corsivo *dentro* una frase si perdono (la casella prende lo stile prevalente); la qualità del motore locale è inferiore a quella di DeepL e i termini tecnici vanno controllati; il testo tradotto non segue curve né spaziature particolari.
- **Modifica testo** usa un carattere standard simile all'originale (Helvetica, Times o Courier) e non ridistribuisce il resto della pagina. Per i caratteri non latini serve un font TTF/OTF che li contenga.
- **Font TTF/OTF** nelle caselle di testo: l'aspetto salvato è identico in qualsiasi lettore, ma per *modificare* la casella su un altro computer serve lo stesso font. Grassetto e corsivo non sono disponibili con questi font.
- Il colore del testo di una casella è anche il colore del suo bordo (limite del formato PDF).
- **Esportazione DOCX/ODT**: impaginazione esatta, colonne multiple e tabelle senza bordi non sono riprodotte fedelmente. Per i PDF scansionati conviene esportare in immagini.
- La **stampa** invia le pagine come immagini (fino a 300 dpi).
- La **redazione** non modifica segnalibri e allegati. I metadati si rimuovono con l'opzione dedicata.
- **Annulla** conserva fino a circa 400 MB di stati: con PDF molto grandi la cronologia è più corta.
- In **Modifica oggetti** le immagini non si spostano sulle pagine ruotate e la grafica complessa si seleziona pezzo per pezzo.
- **Appiattisci** trasforma in contenuto fisso anche i campi firma vuoti. Nei file firmati è disattivato.
- Le build Windows usano un certificato autofirmato e quelle macOS non sono notarizzate da Apple (vedi [Download e installazione](#download-e-installazione)).

---

## Compilare dai sorgenti

Esecuzione diretta dai sorgenti (Python 3.11):

```bash
pip install -r requirements.lock
python run_pdfdesk.py [file.pdf]
```

Per creare gli eseguibili:

```bash
./build_linux.sh   # Linux, con Docker o Podman: tar.gz, .deb e .rpm compatibili con glibc 2.34+
./build.sh         # macOS (e Linux per il solo sistema in uso): test, eseguibile, autotest e pacchetto in dist/
build.bat          # Windows
```

Tutte le piattaforme si compilano con **Python 3.11** e con le versioni esatte dei moduli in `requirements.lock`; `check_build_env.py` blocca la compilazione se qualcosa non corrisponde. Serve **Ghostscript**, che viene incluso nel pacchetto.

Compilazione per Windows da Linux (Wine), installatore, firma degli eseguibili, macOS via SSH o GitHub Actions e test sono descritti in [COMPILARE.md](COMPILARE.md).

---

## Licenza

**AGPL-3.0-or-later** (vedi [LICENSE](LICENSE)), perché il programma usa PyMuPDF (AGPL). Componenti principali: Qt/PySide6 (LGPL), pyHanko (MIT), cryptography (Apache/BSD), Ghostscript (AGPL), CTranslate2 (MIT). Elenco completo in [THIRD_PARTY.md](THIRD_PARTY.md).

---

## Esclusione di responsabilità

PDFDesk è software libero distribuito **«così com'è» (AS IS), senza garanzie di alcun tipo**, esplicite o implicite, comprese le garanzie di commerciabilità e di idoneità a uno scopo particolare, nei limiti consentiti dalla legge applicabile.

In nessun caso l'autore o chi distribuisce il programma risponde di danni diretti, indiretti, incidentali o consequenziali derivanti dall'uso o dall'impossibilità di usare il programma, compresi la perdita o l'alterazione di dati e documenti.

Spetta all'utente verificare i risultati prima di farvi affidamento, in particolare:

- che le redazioni abbiano rimosso davvero le informazioni;
- la validità legale delle firme digitali;
- la conformità effettiva dei file PDF/A e PDF/X;
- l'accuratezza del testo prodotto da OCR e traduzione automatica.

Conservare sempre una copia dei documenti originali. Il testo vincolante è quello delle sezioni 15 («Disclaimer of Warranty») e 16 («Limitation of Liability») della [licenza GNU AGPL versione 3](LICENSE).

PDFDesk — Guido Cauli <guido.cauli@gmail.com>
