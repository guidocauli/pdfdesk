# PDFDesk — Guido Cauli
# cpucheck.py: controllo del processore prima di caricare Qt.
#
# Le librerie Qt ufficiali (PySide6 6.10 e successive) per Linux x86_64 sono compilate per x86-64-v2: richiedono SSE3, SSSE3,
# SSE4.1, SSE4.2, POPCNT e CMPXCHG16B (Intel dal 2008, AMD dal 2011). Su un processore più vecchio il programma si fermerebbe
# con «Istruzione non consentita»; questo controllo lo dice prima, in modo comprensibile.
# Il controllo legge /proc/cpuinfo e non carica librerie: deve funzionare anche dove Qt non può partire.
from __future__ import annotations

import os
import platform
import sys

# flag di /proc/cpuinfo per x86-64-v2 (pni = SSE3)
X86_64_V2 = ("cx16", "lahf_lm", "popcnt", "pni", "ssse3", "sse4_1", "sse4_2")
NAMES = {"cx16": "CMPXCHG16B", "lahf_lm": "LAHF/SAHF", "popcnt": "POPCNT", "pni": "SSE3", "ssse3": "SSSE3",
         "sse4_1": "SSE4.1", "sse4_2": "SSE4.2"}


def _cpuinfo(path: str = "/proc/cpuinfo") -> tuple[str, set[str]]:
    model, flags = "", set()
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                key, _, val = line.partition(":")
                key = key.strip().lower()
                if key == "model name" and not model:
                    model = val.strip()
                elif key == "flags" and not flags:
                    flags = set(val.split())
                if model and flags:
                    break
    except OSError:
        pass
    return model, flags


def missing_features(path: str = "/proc/cpuinfo") -> tuple[str, list[str]]:
    """(modello del processore, istruzioni mancanti). Solo Linux x86_64; altrove, o se /proc/cpuinfo non si legge,
    la lista è vuota (nel dubbio non si blocca il programma)."""
    if not sys.platform.startswith("linux") or platform.machine().lower() not in ("x86_64", "amd64"):
        return "", []
    model, flags = _cpuinfo(path)
    if not flags:
        return model, []
    return model, [NAMES[f] for f in X86_64_V2 if f not in flags]


def message(model: str, missing: list[str]) -> str:
    """In italiano e in inglese: la lingua scelta si legge con Qt, che qui non può partire."""
    m = f" ({model})" if model else ""
    miss = ", ".join(missing)
    return (f"Processore non supportato{m}.\n"
            f"PDFDesk usa Qt 6, che su Linux richiede un processore x86-64-v2 (Intel dal 2008, AMD dal 2011).\n"
            f"Istruzioni mancanti: {miss}.\n\n"
            f"Unsupported processor{m}.\n"
            f"PDFDesk uses Qt 6, which on Linux requires an x86-64-v2 processor (Intel from 2008, AMD from 2011).\n"
            f"Missing instructions: {miss}.")


def _which(name: str) -> str | None:
    """Come shutil.which, che però carica bz2 e lzma (librerie compilate da caricare solo dopo il controllo)."""
    for d in os.environ.get("PATH", "").split(os.pathsep):
        p = os.path.join(d, name)
        if d and os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


def _notify(text: str) -> None:
    """Mostra il messaggio anche senza terminale (avvio dal menu), con gli strumenti del desktop se ci sono."""
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return
    title = "PDFDesk"
    for cmd in (["zenity", "--error", "--no-wrap", f"--title={title}", f"--text={text}"],
                ["kdialog", "--title", title, "--error", text],
                ["notify-send", "-u", "critical", "-i", "dialog-error", title, text],
                ["xmessage", "-center", text]):
        if _which(cmd[0]):
            try:
                import subprocess
                subprocess.run(cmd, timeout=600, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return
            except Exception:
                continue


def ensure_supported() -> bool:
    """True se si può proseguire; altrimenti avvisa (terminale e, se possibile, finestra del desktop) e restituisce False.
    PDFDESK_SKIP_CPU_CHECK=1 salta il controllo (per prove)."""
    if os.environ.get("PDFDESK_SKIP_CPU_CHECK") == "1":
        return True
    model, missing = missing_features()
    if not missing:
        return True
    text = message(model, missing)
    print(text, file=sys.stderr)
    _notify(text)
    return False
