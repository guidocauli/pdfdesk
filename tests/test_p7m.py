# PDFDesk — Guido Cauli <guido.cauli@gmail.com>
# Buste firmate CAdES (.p7m) e firme separate (.p7s): estrazione, buste annidate, Base64/PEM, verifica, interfaccia.
import base64, datetime, os, shutil, subprocess, sys, tempfile, unittest
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
TMP = tempfile.mkdtemp(prefix="pdfdesk-p7m-")
os.environ["PDFDESK_DATA"] = os.path.join(TMP, "data")

import pymupdf as fitz
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs7
from cryptography.x509.oid import NameOID

from pdfdesk import p7m, signing


def _cert(cn):
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    n = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn), x509.NameAttribute(NameOID.COUNTRY_NAME, "IT")])
    now = datetime.datetime.now(datetime.timezone.utc)
    c = (x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(k.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(now - datetime.timedelta(days=1))
         .not_valid_after(now + datetime.timedelta(days=30))
         .add_extension(x509.KeyUsage(True, True, False, False, False, False, False, False, False), critical=True)
         .sign(k, hashes.SHA256()))
    return c, k


def _sign(data, signers, detached=False, enc=serialization.Encoding.DER):
    b = pkcs7.PKCS7SignatureBuilder().set_data(data)
    for c, k in signers:
        b = b.add_signer(c, k, hashes.SHA256())
    opts = [pkcs7.PKCS7Options.Binary] + ([pkcs7.PKCS7Options.DetachedSignature] if detached else [])
    return b.sign(enc, opts)


def _pdf(text="Contenuto della busta"):
    d = fitz.open(); d.new_page().insert_text((72, 72), text); return d.tobytes()


A, B = _cert("Mario Rossi"), _cert("Anna Bianchi")
PDF = _pdf()


class EnvelopeTests(unittest.TestCase):
    def test_attached(self):
        env = p7m.open_envelope(_sign(PDF, [A]), "/x/contratto.pdf.p7m")
        self.assertEqual(env.content, PDF); self.assertEqual(env.name, "contratto.pdf"); self.assertTrue(env.is_pdf)
        self.assertEqual(env.levels, 1); self.assertEqual(len(env.statuses), 1)
        s = env.statuses[0]
        self.assertTrue(s.intact and s.valid); self.assertFalse(s.trusted)          # autofirmato: non attendibile
        self.assertIn("Mario Rossi", s.signer); self.assertTrue(s.signed_at)
        self.assertIn("Mario Rossi", signing.describe_status(s))
        self.assertTrue(env.all_valid)

    def test_nested_and_multiple_signers(self):
        env = p7m.open_envelope(_sign(_sign(PDF, [A]), [B]), "doc.pdf.p7m.p7m")
        self.assertEqual(env.levels, 2); self.assertEqual(env.content, PDF); self.assertEqual(env.name, "doc.pdf")
        self.assertEqual([("Anna" in s.signer, "Mario" in s.signer) for s in env.statuses], [(True, False), (False, True)])
        self.assertTrue(env.all_valid)
        env = p7m.open_envelope(_sign(PDF, [A, B]), "x.p7m")
        self.assertEqual(len(env.statuses), 2); self.assertTrue(env.all_valid); self.assertEqual(env.name, "x.pdf")
        self.assertIn("2 firme, 2 integre", p7m.summary_text(env))

    def test_base64_and_pem(self):
        for data in (_sign(PDF, [A], enc=serialization.Encoding.PEM), base64.encodebytes(_sign(PDF, [A])),
                     base64.b64encode(_sign(PDF, [A]))):
            env = p7m.open_envelope(data, "y.pdf.p7m")
            self.assertEqual(env.content, PDF); self.assertTrue(env.all_valid)

    def test_tampered_content(self):
        e = bytearray(_sign(PDF, [A]))
        i = bytes(e).find(b"%PDF-") + 5; self.assertGreater(i, 5); e[i] ^= 1
        env = p7m.open_envelope(bytes(e), "t.pdf.p7m")
        self.assertFalse(env.statuses[0].intact); self.assertFalse(env.all_valid)

    def test_detached(self):
        sig = _sign(PDF, [A], detached=True)
        sts = p7m.verify_detached(sig, PDF)
        self.assertTrue(sts[0].intact and sts[0].valid)
        self.assertFalse(p7m.verify_detached(sig, PDF + b" ")[0].intact)
        with self.assertRaises(p7m.P7mError):
            p7m.open_envelope(sig, "d.pdf.p7s")              # niente documento: si verifica con verify_detached
        with self.assertRaises(p7m.P7mError):
            p7m.verify_detached(_sign(PDF, [A]), PDF)        # busta con documento: si apre come .p7m

    def test_not_an_envelope(self):
        for junk in (PDF, b"", b"ciao", b"0\x80garbage", _sign(PDF, [A])[:500]):
            with self.assertRaises(p7m.P7mError):
                p7m.open_envelope(junk, "j.p7m")
        self.assertFalse(p7m.is_envelope(PDF))

    def test_names_and_sniff(self):
        self.assertEqual(p7m.inner_name("fattura.xml.p7m", b"<?xml version"), "fattura.xml")
        self.assertEqual(p7m.inner_name("RINOMINATO.BIN", b"%PDF-1.7"), "RINOMINATO.pdf")
        self.assertEqual(p7m.inner_name("a.docx.p7m", b"PK\x03\x04"), "a.docx")
        self.assertEqual(p7m.inner_name("Doc.PDF.P7M", PDF), "Doc.PDF")
        f = os.path.join(TMP, "senza-estensione")
        open(f, "wb").write(_sign(PDF, [A]))
        self.assertTrue(p7m.sniff(f))
        g = os.path.join(TMP, "x.pdf"); open(g, "wb").write(PDF)
        self.assertFalse(p7m.sniff(g))

    @unittest.skipUnless(shutil.which("openssl"), "openssl assente")
    def test_openssl_cades_ber_stream(self):
        """Busta CAdES in BER a lunghezza indefinita, come quelle prodotte in streaming."""
        k, c, src, out = (os.path.join(TMP, n) for n in ("k.pem", "c.pem", "s.pdf", "s.pdf.p7m"))
        open(src, "wb").write(PDF)
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", k, "-out", c, "-days", "2",
                        "-subj", "/CN=Giulia Verdi/C=IT"], check=True, capture_output=True)
        subprocess.run(["openssl", "cms", "-sign", "-cades", "-nodetach", "-binary", "-stream", "-in", src, "-signer", c,
                        "-inkey", k, "-outform", "DER", "-out", out], check=True, capture_output=True)
        raw = open(out, "rb").read()
        self.assertEqual(raw[1], 0x80)                       # lunghezza indefinita
        env = p7m.read_envelope_file(out)
        self.assertEqual(env.content, PDF); self.assertTrue(env.all_valid); self.assertIn("Giulia Verdi", env.statuses[0].signer)

    def test_cli(self):
        from pdfdesk import cli
        f = os.path.join(TMP, "cli.pdf.p7m"); open(f, "wb").write(_sign(PDF, [A]))
        od = os.path.join(TMP, "out")
        self.assertEqual(cli.main(["--p7m", f, "--outdir", od]), 0)
        self.assertEqual(open(os.path.join(od, "cli.pdf"), "rb").read(), PDF)
        self.assertEqual(cli.main(["--p7m", f, "--outdir", od]), 3)            # esiste già
        self.assertEqual(cli.main(["--p7m", f, "--outdir", od, "--overwrite"]), 0)
        self.assertEqual(cli.main(["--verify", f]), 0)
        s = os.path.join(TMP, "cli.pdf.p7s"); open(s, "wb").write(_sign(PDF, [B], detached=True))
        d = os.path.join(TMP, "cli.pdf"); open(d, "wb").write(PDF)
        self.assertEqual(cli.main(["--p7s", s, d]), 0)
        open(d, "ab").write(b"x")
        self.assertEqual(cli.main(["--p7s", s, d]), 2)


class EnvelopeGuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtCore import QSettings
        from PySide6.QtWidgets import QApplication
        QSettings.setDefaultFormat(QSettings.IniFormat); QSettings.setPath(QSettings.IniFormat, QSettings.UserScope, TMP)
        cls.app = QApplication.instance() or QApplication([])
        from make_samples import block_modal_dialogs; block_modal_dialogs()

    def setUp(self):
        from pdfdesk.mainwindow import MainWindow
        from PySide6.QtTest import QTest
        self.QTest = QTest
        self.w = MainWindow(); self.w.resize(1100, 760); self.w.show(); QTest.qWait(50)

    def tearDown(self):
        for d in self.w.docs:
            d.modified = False
        self.w.close(); self.QTest.qWait(20)

    def test_open_envelope_tab(self):
        f = os.path.join(TMP, "gui.pdf.p7m"); open(f, "wb").write(_sign(_sign(PDF, [A]), [B]))
        self.assertTrue(self.w.open_path(f)); self.QTest.qWait(200)
        d = self.w.pdf
        self.assertIsNone(d.path); self.assertEqual(d.envelope_path, os.path.abspath(f))
        self.assertEqual(d.suggest_path, os.path.join(TMP, "gui.pdf"))
        self.assertEqual(self.w._doc_label(d), "gui.pdf"); self.assertFalse(d.modified)
        self.assertEqual(d.page_count, 1)
        self.assertTrue(self.w.banner.isVisible()); self.assertIn("gui.pdf.p7m", self.w.banner_lbl.text())
        self.assertTrue(self.w.a_verify.isEnabled())
        # riaprendo la stessa busta si torna alla scheda esistente
        self.assertTrue(self.w.open_path(f)); self.assertEqual(len(self.w.docs), 1)
        # la verifica mostra le firme della busta
        from pdfdesk import dialogs
        seen = []
        orig = dialogs.VerifyDialog.exec
        import pdfdesk.mainwindow as mw
        mw.VerifyDialog.exec = lambda self_: seen.append(self_.statuses) or 0
        try:
            self.w.verify_signatures()
        finally:
            mw.VerifyDialog.exec = orig
        self.assertEqual(len(seen[0]), 2)
        # salvando diventa un PDF normale
        out = os.path.join(TMP, "salvato.pdf")
        open(out, "wb").write(d.current_bytes()); d.mark_saved(out); self.w._refresh_ui(); self.QTest.qWait(50)
        self.assertIsNone(d.envelope); self.assertFalse(self.w.banner.isVisible())

    def test_tampered_envelope_warns(self):
        e = bytearray(_sign(PDF, [A])); i = bytes(e).find(b"%PDF-") + 5; self.assertGreater(i, 5); e[i] ^= 1
        f = os.path.join(TMP, "alterata.pdf.p7m"); open(f, "wb").write(bytes(e))
        from PySide6.QtWidgets import QMessageBox
        warned = []
        old = QMessageBox.warning
        QMessageBox.warning = staticmethod(lambda *a, **k: warned.append(a[2]) or QMessageBox.Ok)
        try:
            self.assertTrue(self.w.open_path(f))
        finally:
            QMessageBox.warning = old
        self.assertTrue(warned and "alterato" in warned[0])

    def test_non_pdf_content_offers_save(self):
        xml = b"<?xml version='1.0'?><fattura/>"
        f = os.path.join(TMP, "fattura.xml.p7m"); open(f, "wb").write(_sign(xml, [A]))
        from PySide6.QtWidgets import QFileDialog, QMessageBox
        out = os.path.join(TMP, "estratta.xml")
        oq, of = QMessageBox.question, QFileDialog.getSaveFileName
        QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.Save)
        QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (out, ""))
        try:
            self.assertFalse(self.w.open_path(f))
        finally:
            QMessageBox.question, QFileDialog.getSaveFileName = oq, of
        self.assertEqual(open(out, "rb").read(), xml); self.assertEqual(len(self.w.docs), 0)

    def test_open_failure_is_reported(self):
        f = os.path.join(TMP, "rotta.p7m"); open(f, "wb").write(b"non sono una busta")
        from PySide6.QtWidgets import QMessageBox
        warned = []
        old = QMessageBox.warning
        QMessageBox.warning = staticmethod(lambda *a, **k: warned.append(a[2]) or QMessageBox.Ok)
        try:
            self.assertFalse(self.w.open_path(f))
        finally:
            QMessageBox.warning = old
        self.assertTrue(warned)


if __name__ == "__main__":
    unittest.main()
