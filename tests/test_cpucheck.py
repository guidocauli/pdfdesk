# test_cpucheck.py: controllo del processore (x86-64-v2) prima di caricare Qt.
import os, sys, tempfile, unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pdfdesk import cpucheck

ATHLON = "model name\t: AMD Athlon(tm) II X2 250 Processor\nflags\t\t: fpu sse sse2 pni cx16 lahf_lm popcnt sse4a abm\n"
MODERN = "model name\t: Intel(R) Core(TM) i5\nflags\t\t: fpu sse sse2 pni ssse3 cx16 sse4_1 sse4_2 popcnt lahf_lm avx avx2\n"


class CpuCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def cpu(self, text):
        p = os.path.join(self.tmp, "cpuinfo"); open(p, "w").write(text); return p

    def linux(self):
        return mock.patch.multiple(cpucheck, sys=mock.Mock(platform="linux"), platform=mock.Mock(machine=lambda: "x86_64"))

    def test_old_cpu_detected(self):
        with self.linux():
            model, miss = cpucheck.missing_features(self.cpu(ATHLON))
        self.assertIn("Athlon", model); self.assertEqual(miss, ["SSSE3", "SSE4.1", "SSE4.2"])

    def test_modern_cpu_ok(self):
        with self.linux():
            self.assertEqual(cpucheck.missing_features(self.cpu(MODERN))[1], [])

    def test_unreadable_or_other_platforms_never_block(self):
        with self.linux():
            self.assertEqual(cpucheck.missing_features(os.path.join(self.tmp, "assente"))[1], [])
        with mock.patch.multiple(cpucheck, sys=mock.Mock(platform="win32"), platform=mock.Mock(machine=lambda: "AMD64")):
            self.assertEqual(cpucheck.missing_features(self.cpu(ATHLON))[1], [])
        with mock.patch.multiple(cpucheck, sys=mock.Mock(platform="linux"), platform=mock.Mock(machine=lambda: "aarch64")):
            self.assertEqual(cpucheck.missing_features(self.cpu(ATHLON))[1], [])

    def test_message_bilingual(self):
        t = cpucheck.message("Athlon", ["SSE4.2"])
        self.assertIn("Processore non supportato (Athlon)", t); self.assertIn("Unsupported processor (Athlon)", t)
        self.assertIn("SSE4.2", t)

    def test_cli_stops_before_qt(self):
        """Con un processore non supportato il programma esce con codice 3 senza caricare Qt."""
        from pdfdesk import cli
        import subprocess
        code = ("import sys; sys.path.insert(0, %r)\n"
                "from unittest import mock\nfrom pdfdesk import cpucheck, cli\n"
                "with mock.patch.object(cpucheck, 'missing_features', lambda *a: ('Athlon', ['SSE4.2'])), "
                "mock.patch.object(cpucheck, '_notify', lambda t: None):\n"
                "    rc = cli.main(['--selftest'])\n"
                "print(rc, any(m.startswith('PySide6') for m in sys.modules))\n") % os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env={**os.environ, "PDFDESK_SKIP_CPU_CHECK": ""})
        self.assertEqual(r.stdout.strip().splitlines()[-1], "3 False", r.stdout + r.stderr)
        self.assertIn("Unsupported processor", r.stderr)

    def test_entry_point_loads_no_compiled_library_before_check(self):
        """run_pdfdesk.py controlla il processore prima di caricare librerie compilate di terze parti o di sistema
        (Qt, PyMuPDF, pikepdf, OpenSSL, bzip2, xz): su un processore non supportato si ferma con codice 3."""
        import subprocess
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        code = ("import sys, runpy\nsys.argv = ['pdfdesk', '--help']\nsys.path.insert(0, %r)\n"
                "from pdfdesk import cpucheck\n"
                "cpucheck.missing_features = lambda *a: ('Athlon', ['SSE4.2']); cpucheck._notify = lambda t: None\n"
                "try:\n    runpy.run_path(%r, run_name='__main__')\n"
                "except SystemExit as e:\n"
                "    so = sorted(m for m, v in sys.modules.items() if (getattr(v, '__file__', '') or '').endswith(('.so', '.pyd')))\n"
                "    print(e.code, ','.join(so))\n") % (root, os.path.join(root, "run_pdfdesk.py"))
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        rc, _, so = r.stdout.strip().splitlines()[-1].partition(" ")
        self.assertEqual(rc, "3", r.stdout + r.stderr)
        for bad in ("PySide6", "shiboken", "pymupdf", "fitz", "pikepdf", "_hashlib", "_ssl", "_bz2", "_lzma", "_ctypes"):
            self.assertNotIn(bad, so)

    def test_skip_variable(self):
        with mock.patch.dict(os.environ, {"PDFDESK_SKIP_CPU_CHECK": "1"}), \
                mock.patch.object(cpucheck, "missing_features", lambda *a: ("x", ["SSE4.2"])):
            self.assertTrue(cpucheck.ensure_supported())


if __name__ == "__main__":
    unittest.main()
