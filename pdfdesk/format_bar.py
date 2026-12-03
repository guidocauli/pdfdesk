# PDFDesk — Guido Cauli
# format_bar.py: barra di formato della casella di testo in scrittura (carattere, corpo, stile, colore, sfondo).
#
# Compare sopra la casella (o sotto, se sopra non c'è spazio) come figlio della vista; i clic sulla barra non chiudono
# la scrittura. Una casella di testo PDF ha un solo stile: le modifiche valgono per tutto il testo della casella.
from __future__ import annotations

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtWidgets import QCheckBox, QDoubleSpinBox, QFrame, QHBoxLayout, QLabel

from .dialogs import ColorButton, FontCombo, StyleButtons
from .i18n import tr


class FormatBar(QFrame):
    changed = Signal(dict)            # stile completo della casella: fontname, fontsize, style, pen, fill

    def __init__(self, parent, style: dict) -> None:
        super().__init__(parent)
        self.setObjectName("pdfdeskFormatBar")
        self.setFrameShape(QFrame.StyledPanel)
        self.setAutoFillBackground(True)
        self.setCursor(Qt.ArrowCursor)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 3, 6, 3); lay.setSpacing(4)
        self.font_ = FontCombo()
        self.font_.setToolTip(tr("Carattere"))
        self.size = QDoubleSpinBox(); self.size.setRange(4, 200); self.size.setDecimals(1); self.size.setSingleStep(1)
        self.size.setSuffix(" pt"); self.size.setToolTip(tr("Corpo del carattere"))
        self.styles_ = StyleButtons()
        self.color = ColorButton((0, 0, 0)); self.color.setToolTip(tr("Colore del testo"))
        self.fill_on = QCheckBox(tr("Sfondo"))
        self.fill = ColorButton((1, 1, 0.8)); self.fill.setToolTip(tr("Colore dello sfondo"))
        for w in (self.font_, self.size, self.styles_, QLabel(tr("Colore")), self.color, self.fill_on, self.fill):
            lay.addWidget(w)
        self._lock = False
        self.load(style)
        self.font_.codeChanged.connect(self._font_changed)
        self.size.valueChanged.connect(lambda _v: self._emit())
        self.styles_.changed.connect(lambda _s: self._emit())
        self.color.changed.connect(lambda _c: self._emit())
        self.fill.changed.connect(lambda _c: (self.fill_on.setChecked(True), self._emit()))
        self.fill_on.toggled.connect(lambda _on: self._emit())
        self.adjustSize()

    def load(self, style: dict) -> None:
        self._lock = True
        try:
            code = style.get("fontname", "helv") or "helv"
            st = set(style.get("style", "") or "")
            if not code.startswith("@"):                     # hebo, tiit… → carattere base + stile
                if code.endswith(("bo", "bi")):
                    st.add("b")
                if code.endswith(("it", "bi")):
                    st.add("i")
                from .textbox import base_code
                code = base_code(code)
            self.font_.set_code(code)
            self.size.setValue(float(style.get("fontsize", 12)))
            self.styles_.set_custom_font(code.startswith("@"))
            self.styles_.set_style("".join(k for k in "bius" if k in st))
            self.color.set_color(style.get("pen", (0, 0, 0)))
            fill = style.get("fill")
            self.fill_on.setChecked(bool(fill))
            if fill:
                self.fill.set_color(fill)
        finally:
            self._lock = False

    def _font_changed(self, code: str) -> None:
        self.styles_.set_custom_font(code.startswith("@"))
        self._emit()

    def value(self) -> dict:
        return {"fontname": self.font_.code(), "fontsize": self.size.value(), "style": self.styles_.style(),
                "pen": self.color.color, "fill": self.fill.color if self.fill_on.isChecked() else None}

    def _emit(self) -> None:
        if not self._lock:
            self.changed.emit(self.value())

    def place(self, top_left: QPoint, bottom_left: QPoint) -> None:
        """Sopra la casella; se non c'è spazio, sotto. Sempre dentro la vista."""
        self.adjustSize()
        par = self.parentWidget()
        x = max(2, min(top_left.x(), par.width() - self.width() - 2))
        y = top_left.y() - self.height() - 4
        if y < 2:
            y = min(bottom_left.y() + 4, par.height() - self.height() - 2)
        self.move(x, max(2, y))
        self.raise_()
        self.show()
