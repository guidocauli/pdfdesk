# test_refcount.py: i metodi Qt non devono consumare riferimenti a None (PySide6 6.12.0 su Python 3.11: crash
# «deallocating None» dopo un po' di uso; corretto in 6.12.1). Il programma ha anche una rete di sicurezza (cli._pin_none).
import os, sys, unittest
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QImage, QPainter, QPen
from PySide6.QtWidgets import QApplication, QGraphicsRectItem, QGraphicsScene

app = QApplication.instance() or QApplication([])


class RefcountTests(unittest.TestCase):
    def test_qt_void_methods_keep_none_refcount(self):
        img = QImage(20, 20, QImage.Format_ARGB32)
        p = QPainter(img)
        sc = QGraphicsScene(); it = QGraphicsRectItem(0, 0, 1, 1); sc.addItem(it)
        try:
            calls = (lambda: p.drawRect(QRectF(1, 1, 5, 5)), lambda: p.setPen(QPen(QColor(1, 2, 3))),
                     lambda: (p.save(), p.restore()), lambda: it.scene())
            for fn in calls:
                fn()
                before = sys.getrefcount(None)
                for _ in range(300):
                    fn()
                self.assertGreater(sys.getrefcount(None) - before, -30, "PySide consuma riferimenti a None")
        finally:
            p.end()

    def test_pin_none(self):
        from pdfdesk import cli
        cli._pin_none()
        if sys.version_info < (3, 12):
            self.assertGreater(sys.getrefcount(None), 1 << 39)


if __name__ == "__main__":
    unittest.main()
