# PDFDesk — Guido Cauli <guido.cauli@gmail.com> — 0.7.27

## Buste firmate .p7m (CAdES)
- **Apertura dei file .p7m** come i PDF, dal menu, dai recenti o trascinandoli nella finestra. PDFDesk estrae il documento e lo apre in una scheda; un riquadro indica da quale busta proviene e quante firme sono integre e attendibili.
- **Buste annidate** (`documento.pdf.p7m.p7m`), **più firmatari** nella stessa busta, file in **Base64/PEM** e buste in BER a lunghezza indefinita. Si riconoscono anche le buste rinominate senza estensione .p7m.
- **Verifica firme** mostra, per ogni busta e ogni firmatario, integrità del contenuto, validità della firma, data dichiarata, algoritmi e tutti i dati del certificato. Se una firma non è valida o il contenuto è stato alterato, compare un avviso all'apertura.
- **Contenuti che non sono PDF** (per esempio la fattura elettronica XML): PDFDesk propone di salvarli.
- **Firma ▸ Estrai contenuto da busta .p7m…** salva il documento contenuto e mostra l'esito delle firme.
- **Firma ▸ Verifica firma separata (.p7s)…** verifica una firma separata sul documento a cui si riferisce.
- **Riga di comando**: `--p7m FILE…` estrae i contenuti (con `--outdir` e `--overwrite`), `--p7s FIRMA DOCUMENTO` verifica una firma separata, `--verify` accetta anche le buste .p7m.
- Su Linux PDFDesk compare tra i programmi per aprire i file .p7m.

L'attendibilità del certificato si valuta sull'archivio dei certificati del sistema, senza controllo di revoca (CRL/OCSP) né liste di fiducia europee: un certificato qualificato può risultare «non attendibile» pur con firma integra e valida.

## File della release
- `pdfdesk-0.7.27-windows-x86_64-setup.exe`, `pdfdesk-0.7.27-windows-x86_64.zip`
- `pdfdesk_0.7.27_amd64.deb`, `pdfdesk-0.7.27-1.x86_64.rpm`, `pdfdesk-0.7.27-linux-x86_64.tar.gz`
- `pdfdesk-0.7.27-macos-arm64.zip` (Apple Silicon; al primo avvio usare `sblocca.sh` incluso nello zip)
- `pdfdesk-0.7.27-sorgenti.tar.gz`
- `SHA256SUMS-0.7.27.txt`
