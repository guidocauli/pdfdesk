# test_textedit_layout.py: modifica di un blocco di testo che conserva font, corpo, colore e impaginazione.
import os, sys, tempfile, unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pymupdf as fitz
from pdfdesk.core import PdfDocument

FONT = next((p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf",
                         "/Library/Fonts/Arial Unicode.ttf", "C:/Windows/Fonts/arial.ttf") if os.path.exists(p)), None)


def spans(doc, pno=0):
    return [s for b in doc[pno].get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"] if s["text"].strip()]


@unittest.skipUnless(FONT, "serve un font TrueType di sistema")
class KeepLayoutTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        d = fitz.open(); p = d.new_page()
        p.insert_font(fontname="F1", fontfile=FONT)
        self.lines = ["Prima riga del paragrafo di prova", "seconda riga del paragrafo di pro", "terza riga"]
        for i, t in enumerate(self.lines):
            p.insert_text((72, 100 + i * 16), t, fontname="F1", fontsize=11, color=(0.2, 0.3, 0.6))
        fo = fitz.Font(fontfile=FONT)
        self.cx = p.rect.width / 2
        w = fo.text_length("Titolo centrato", fontsize=14)
        p.insert_text((self.cx - w / 2, 400), "Titolo centrato", fontname="F1", fontsize=14)
        self.font_name = spans(d)[0]["font"]
        self.path = os.path.join(self.tmp, "t.pdf"); d.save(self.path)
        self.pd = PdfDocument.open(self.path)

    def test_unchanged_text_changes_nothing(self):
        before, undo = self.pd.doc[0].read_contents(), len(self.pd._undo)
        blk = self.pd.text_block_at(0, (80, 100))
        self.assertTrue(self.pd.replace_text_block_keep_layout(0, blk, blk["text"]))
        self.assertEqual(self.pd.doc[0].read_contents(), before)
        self.assertEqual(len(self.pd._undo), undo)                # nessun passo di annullamento inutile

    def test_changed_line_keeps_font_size_color_position(self):
        blk = self.pd.text_block_at(0, (80, 100))
        new = blk["text"].replace("terza riga", "terza riga modificata, àèìòù")
        self.assertTrue(self.pd.replace_text_block_keep_layout(0, blk, new))
        ss = {s["text"].strip(): s for s in spans(self.pd.doc)}
        s = ss["terza riga modificata, àèìòù"]
        self.assertEqual(s["font"], self.font_name)              # font incorporato riusato, non Helvetica/Times
        self.assertAlmostEqual(s["size"], 11, places=1)
        self.assertEqual(s["color"], 0x334d99)
        self.assertAlmostEqual(s["origin"][0], 72, places=1)
        self.assertAlmostEqual(s["origin"][1], 132, places=1)
        self.assertAlmostEqual(ss[self.lines[0]]["origin"][1], 100, places=1)   # le altre righe non si muovono

    def test_long_line_wraps_with_original_leading(self):
        blk = self.pd.text_block_at(0, (80, 100))
        new = blk["text"].replace("seconda riga del paragrafo di pro", "seconda riga molto più lunga del paragrafo di prova originale")
        self.pd.replace_text_block_keep_layout(0, blk, new)
        ys = sorted(round(s["origin"][1], 1) for s in spans(self.pd.doc) if s["origin"][1] < 300)
        self.assertEqual(ys, [100.0, 116.0, 132.0, 148.0])        # a capo con interlinea 16 e terza riga spostata giù
        self.assertTrue(all(s["font"] == self.font_name for s in spans(self.pd.doc)))

    def test_centered_title_stays_centered(self):
        blk = self.pd.text_block_at(0, (self.cx, 396))
        self.pd.replace_text_block_keep_layout(0, blk, "Un titolo nuovo e più lungo")
        s = [s for s in spans(self.pd.doc) if s["origin"][1] > 300][0]
        fo = fitz.Font(fontfile=FONT)
        centre = s["origin"][0] + fo.text_length(s["text"], fontsize=14) / 2
        self.assertAlmostEqual(centre, self.cx, delta=1.0)
        self.assertEqual(s["text"], "Un titolo nuovo e più lungo")

    def test_override_font_size_applies(self):
        blk = self.pd.text_block_at(0, (80, 100))
        self.pd.replace_text_block_keep_layout(0, blk, blk["text"], fontname="tiro", fontsize=12)
        ss = spans(self.pd.doc)
        top = [s for s in ss if s["origin"][1] < 300]
        self.assertTrue(all("Times" in s["font"] and abs(s["size"] - 12) < 0.1 for s in top))

    def test_override_style_bold_italic(self):
        blk = self.pd.text_block_at(0, (80, 100))
        self.pd.replace_text_block_keep_layout(0, blk, blk["text"], fontname="helv", fontsize=13, style="bi")
        top = [s for s in spans(self.pd.doc) if s["origin"][1] < 300]
        self.assertTrue(all("Bold" in s["font"] and ("Oblique" in s["font"] or "Italic" in s["font"]) for s in top), [s["font"] for s in top])
        self.assertTrue(all(abs(s["size"] - 13) < 0.1 for s in top))

    def test_move_text_spans_with_embedded_font(self):
        """Spostamento di riserva di un blocco con font incorporato: il font va registrato nella pagina (prima: errore)."""
        blk = self.pd.text_block_at(0, (80, 100))
        r = blk["rect"]
        self.assertTrue(self.pd._move_text_spans(0, blk, fitz.Rect(r.x0 + 20, r.y0 + 30, r.x1 + 20, r.y1 + 30)))
        top = [s for s in spans(self.pd.doc) if s["origin"][1] < 300]
        self.assertEqual(sorted(round(s["origin"][1]) for s in top), [130, 146, 162])
        self.assertTrue(all(s["font"] == self.font_name for s in top))

    def test_line_join_has_no_extra_spaces(self):
        d = fitz.open(); p = d.new_page()
        p.insert_text((72, 100), "paro", fontname="helv", fontsize=11)
        x = 72 + fitz.get_text_length("paro", fontname="helv", fontsize=11)
        p.insert_text((x, 100), "la", fontname="hebo", fontsize=11)
        path = os.path.join(self.tmp, "j.pdf"); d.save(path)
        pd = PdfDocument.open(path)
        self.assertEqual(pd.text_block_at(0, (80, 97))["text"], "parola")


if __name__ == "__main__":
    unittest.main()
