# PDFDesk — Guido Cauli
# inline_text.py: scrittura diretta nella casella di testo nuova, sopra la pagina (senza finestra di dialogo).
#
# L'editor riproduce l'aspetto della casella che verrà creata: stesso font, corpo, colore, sfondo, stile, margini e interlinea.
# Le coordinate della scena di DocView sono punti PDF.
from __future__ import annotations

import os
from typing import Callable, Optional

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QFontDatabase, QPen, QTextBlockFormat, QTextCursor, QTextOption
from PySide6.QtWidgets import QGraphicsRectItem, QGraphicsTextItem

from . import fonts

# Due motori di disegno della casella finale (core.add_text):
#  - font base-14 senza stile: aspetto di MuPDF, testo dal bordo, prima linea di base a 0,8 × corpo, interlinea 1,2 × corpo;
#  - font personalizzato o stile (grassetto, corsivo, sottolineato, barrato): textbox.build_ap, margine 3 pt, interlinea 1,15.
# L'editor riproduce quello che verrà usato. Il testo si disegna SCALE volte più grande e si riduce in scala: il corpo
# così è esatto anche con frazioni di punto e non dipende dai DPI dello schermo.
SCALE = 16.0
FAMILIES = {"helv": ["Helvetica", "Arial", "Liberation Sans", "Nimbus Sans", "DejaVu Sans", "sans-serif"],
            "tiro": ["Times New Roman", "Times", "Liberation Serif", "Nimbus Roman", "DejaVu Serif", "serif"],
            "cour": ["Courier New", "Courier", "Liberation Mono", "Nimbus Mono PS", "DejaVu Sans Mono", "monospace"]}
_loaded: dict[str, list[str]] = {}


def _families(code: str) -> list[str]:
    if fonts.is_custom(code):
        path = fonts.resolve(code)
        if path and path not in _loaded:
            fid = QFontDatabase.addApplicationFont(path)
            _loaded[path] = QFontDatabase.applicationFontFamilies(fid) if fid >= 0 else []
        fam = _loaded.get(path or "", [])
        return fam + [code[1:]] + FAMILIES["helv"]
    from .textbox import base_code
    return FAMILIES.get(base_code(code or "helv"), FAMILIES["helv"])


def uses_html_engine(style: dict) -> bool:
    return fonts.is_custom(style.get("fontname", "helv")) or bool(style.get("style"))


def qfont_for(style: dict) -> QFont:
    """QFont del corpo indicato (punti) moltiplicato per SCALE, in pixel: in scena l'editor è ridotto di 1/SCALE."""
    code = style.get("fontname", "helv") or "helv"
    st = style.get("style", "") or ""
    f = QFont()
    f.setFamilies(_families(code))
    f.setPixelSize(max(1, round(float(style.get("fontsize", 12)) * SCALE)))
    f.setBold("b" in st or code.endswith(("bo", "bi")))
    f.setItalic("i" in st or code.endswith(("it", "bi")))
    f.setUnderline("u" in st)
    f.setStrikeOut("s" in st)
    return f


class _TextItem(QGraphicsTextItem):
    def __init__(self, owner: "InlineTextEditor") -> None:
        super().__init__()
        self._owner = owner

    def paint(self, painter, option, widget=None) -> None:
        from PySide6.QtWidgets import QStyle
        option.state &= ~(QStyle.State_Selected | QStyle.State_HasFocus)   # niente cornice tratteggiata di Qt
        super().paint(painter, option, widget)

    def keyPressEvent(self, e) -> None:
        if e.key() in (Qt.Key_Return, Qt.Key_Enter):
            if e.modifiers() & (Qt.AltModifier | Qt.ShiftModifier):    # Alt+Invio (o Maiusc+Invio): nuova riga
                self.textCursor().insertBlock()
                return
            self._owner.finish(True)                                    # Invio (anche Ctrl+Invio): conferma
            return
        if e.key() == Qt.Key_Escape:
            self._owner.finish(True)
            return
        super().keyPressEvent(e)


class InlineTextEditor:
    """Casella di testo in scrittura. `on_finish(pno, rect, text, style)` riceve il rettangolo finale in coordinate della
    pagina (alto quanto il testo, se è cresciuto) e il testo; con testo vuoto non viene chiamata."""

    def __init__(self, scene, page_origin, pno: int, rect: QRectF, style: dict,
                 on_finish: Optional[Callable[[int, QRectF, str, dict], None]] = None, text: str = "",
                 on_close: Optional[Callable[[], None]] = None, keep_empty: bool = False,
                 editable: bool = True, fit: bool = True) -> None:
        """`fit`: l'altezza segue il testo (minimo una riga); altrimenti l'altezza iniziale è il minimo e la casella
        cresce soltanto. `editable=False`: anteprima di sola lettura (spostamento e ridimensionamento di una casella)."""
        self.scene = scene
        self.origin = page_origin                    # angolo della pagina in scena
        self.pno = pno
        self.rect = QRectF(rect)                     # coordinate della pagina
        self.style = dict(style)
        self.on_finish = on_finish
        self.on_close = on_close            # chiamata sempre alla chiusura (anche senza conferma)
        self.keep_empty = keep_empty        # casella esistente svuotata: on_finish riceve il testo vuoto
        self.editable = editable
        self.fit = fit
        self.min_h = 0.0 if fit else float(rect.height())
        self.done = False
        self.frame = QGraphicsRectItem()
        if editable:
            pen = QPen(QColor(30, 120, 230), 1, Qt.DashLine)
            pen.setCosmetic(True)
        else:                                # anteprima: il bordo vero della casella (se ce l'ha)
            w = float(style.get("width", 0) or 0)
            pen = QPen(QColor.fromRgbF(*(style.get("stroke") or style.get("pen") or (0, 0, 0))), w) if w > 0 else QPen(Qt.NoPen)
        self.frame.setPen(pen)
        self.frame.setZValue(70)
        scene.addItem(self.frame)
        self.item = _TextItem(self)
        self.item.setZValue(71)
        self.item.setScale(1.0 / SCALE)
        self.item.document().setDocumentMargin(0)
        opt = QTextOption()
        opt.setWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
        self.item.document().setDefaultTextOption(opt)
        self.item.setTextInteractionFlags(Qt.TextEditorInteraction if editable else Qt.NoTextInteraction)
        self.item.setCursor(Qt.IBeamCursor if editable else Qt.ClosedHandCursor)
        if text:
            self.item.setPlainText(text)
        scene.addItem(self.item)
        self.apply_style(self.style)
        self.item.document().contentsChanged.connect(self._grow)
        self._place()
        if editable:
            self.item.setFocus(Qt.OtherFocusReason)
            cur = self.item.textCursor()
            cur.movePosition(QTextCursor.End)
            self.item.setTextCursor(cur)
        else:
            self.frame.setOpacity(0.85); self.item.setOpacity(0.85)

    # -------------------------------------------------------------- aspetto
    def apply_style(self, style: dict) -> None:
        """Applica (anche durante la scrittura) font, corpo, colore, sfondo e stile."""
        self.style.update(style)
        self.item.setFont(qfont_for(self.style))
        self.item.setDefaultTextColor(QColor.fromRgbF(*self.style.get("pen", (0, 0, 0))))
        fill = self.style.get("fill")
        self.frame.setBrush(QBrush(QColor.fromRgbF(*fill)) if fill else QBrush(QColor(255, 255, 255, 0)))
        cur = QTextCursor(self.item.document())
        cur.select(QTextCursor.Document)
        bf = QTextBlockFormat()
        size = float(self.style.get("fontsize", 12))
        if uses_html_engine(self.style):
            self.pad, lead = 3.0, 1.15
        else:
            self.pad, lead = 0.0, 1.2
        bf.setLineHeight(lead * size * SCALE, QTextBlockFormat.LineHeightTypes.FixedHeight.value)
        cur.mergeBlockFormat(bf)
        # prima linea di base: MuPDF a 0,8 × corpo dal bordo; HTML a metà dello spazio di interlinea + ascendente
        from PySide6.QtGui import QFontMetricsF
        fm = QFontMetricsF(self.item.font())
        asc = fm.ascent() / SCALE
        if uses_html_engine(self.style):
            want = (lead * size - (fm.ascent() + fm.descent()) / SCALE) / 2 + asc
        else:
            want = 0.8 * size
        # con interlinea fissa Qt mette la linea di base a (interlinea - discendente); si sposta l'editor per farla coincidere
        qt_base = lead * size - fm.descent() / SCALE
        self.dy = want - qt_base
        self._place()
        self._grow()

    def _place(self) -> None:
        r = self.rect.translated(self.origin)
        self.frame.setRect(r)
        pad = getattr(self, "pad", 0.0)
        self.item.setPos(r.left() + pad, r.top() + pad + getattr(self, "dy", 0.0))
        self.item.setTextWidth(max(10.0, r.width() - 2 * pad) * SCALE)

    def content_height(self) -> float:
        pad = getattr(self, "pad", 0.0)
        return self.item.document().size().height() / SCALE + 2 * pad + max(0.0, getattr(self, "dy", 0.0)) + 0.5

    def _grow(self) -> None:
        """Altezza: quella del testo (almeno una riga) se `fit`; altrimenti cresce soltanto, a partire da quella iniziale."""
        if not hasattr(self, "fit"):
            return
        need = max(self.content_height(), self.min_h)
        if (self.fit and abs(need - self.rect.height()) > 0.25) or need > self.rect.height() + 0.5:
            self.rect.setHeight(need)
            self._place()

    def set_scene_rect(self, r: QRectF) -> None:
        """Nuovo rettangolo (coordinate della scena): il testo scorre alla nuova larghezza, senza deformarsi."""
        self.rect = QRectF(r).translated(-self.origin)
        if not self.fit:
            self.min_h = self.rect.height()
        self._place()
        if self.editable:
            self._grow()

    def set_width(self, x0: float, x1: float) -> None:
        """Larghezza nuova (coordinate della pagina), da un bordo trascinato durante la scrittura."""
        x0, x1 = min(x0, x1), max(x0, x1)
        if x1 - x0 < 12:
            return
        self.rect.setLeft(x0); self.rect.setRight(x1)
        self._place()
        self._grow()

    # -------------------------------------------------------------- stato
    def contains(self, scene_pt) -> bool:
        return self.frame.rect().adjusted(-2, -2, 2, 2).contains(scene_pt)

    def text(self) -> str:
        return self.item.toPlainText()

    def remove(self) -> None:
        for it in (self.item, self.frame):
            if it.scene() is not None:
                it.scene().removeItem(it)

    def finish(self, commit: bool = True) -> Optional[tuple]:
        """Chiude l'editor. Con `commit` e testo non vuoto chiama on_finish. Restituisce (pno, rect, testo, stile)."""
        if self.done:
            return None
        self.done = True
        data = (self.pno, QRectF(self.rect), self.text(), dict(self.style))
        self.remove()
        try:
            if commit and self.on_finish is not None and (data[2].strip() or self.keep_empty):
                self.on_finish(*data)
                return data
            return None
        finally:
            if self.on_close is not None:
                self.on_close()
