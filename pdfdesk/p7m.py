# PDFDesk — Guido Cauli <guido.cauli@gmail.com>
"""Buste firmate CMS/CAdES (.p7m) e firme separate (.p7s).

- estrazione del contenuto, anche da buste annidate (documento.pdf.p7m.p7m) e da file codificati in Base64/PEM;
- verifica di ogni firma (integrità del contenuto, validità crittografica, attendibilità del certificato
  rispetto all'archivio fiduciario del sistema, senza scaricare CRL/OCSP);
- dati del firmatario e dei certificati, nello stesso formato delle firme PDF (signing.SigStatus).
"""
from __future__ import annotations

import asyncio
import base64
import binascii
import os
import re
from dataclasses import dataclass, field as dc_field
from typing import Optional

from asn1crypto import cms

from . import signing
from .i18n import tr

ENVELOPE_EXT = (".p7m", ".p7s", ".p7c", ".p7")
MAX_LEVELS = 10                                   # buste annidate oltre questo numero: file sospetto


class P7mError(Exception):
    pass


@dataclass
class Envelope:
    content: bytes                                 # contenuto più interno
    name: str                                      # nome suggerito per il contenuto (es. documento.pdf)
    levels: int                                    # numero di buste annidate
    statuses: list = dc_field(default_factory=list)  # [signing.SigStatus], dalla busta esterna a quella interna
    detached: bool = False                         # la busta non contiene il documento (firma separata)

    @property
    def is_pdf(self) -> bool:
        return self.content[:1024].lstrip().startswith(b"%PDF") or b"%PDF-" in self.content[:1024]

    @property
    def all_valid(self) -> bool:
        return bool(self.statuses) and all(s.intact and s.valid for s in self.statuses)


# ------------------------------------------------------------------ riconoscimento e decodifica
def has_envelope_ext(path: str) -> bool:
    return path.lower().endswith(ENVELOPE_EXT)


def _der(data: bytes) -> Optional[bytes]:
    """I byte DER/BER della busta: così come sono, o decodificati da Base64 o PEM. None se non è una busta."""
    if data[:1] == b"\x30":
        return data
    head = data[:64].lstrip()
    if not head:
        return None
    txt = data.strip()
    m = re.search(rb"-----BEGIN [A-Z0-9 ]+-----(.*?)-----END [A-Z0-9 ]+-----", txt, re.S)
    if m:
        txt = m.group(1)
    if not re.fullmatch(rb"[A-Za-z0-9+/=\s]+", txt[:4096]):
        return None
    try:
        raw = base64.b64decode(re.sub(rb"\s+", b"", txt), validate=True)
    except (binascii.Error, ValueError):
        return None
    return raw if raw[:1] == b"\x30" else None


def _signed_data(data: bytes) -> Optional[cms.SignedData]:
    der = _der(data)
    if der is None:
        return None
    try:
        ci = cms.ContentInfo.load(der, strict=False)
        if ci["content_type"].native != "signed_data":
            return None
        sd = ci["content"]
        sd["signer_infos"]                         # forza il parsing: errori qui = non è una busta
        return sd
    except Exception:
        return None


def is_envelope(data: bytes) -> bool:
    return _signed_data(data) is not None


def sniff(path: str) -> bool:
    """La busta si riconosce dall'estensione o, per i file rinominati, dal contenuto."""
    if has_envelope_ext(path):
        return True
    try:
        with open(path, "rb") as f:
            head = f.read(8)
        if head.startswith(b"%PDF"):
            return False
        with open(path, "rb") as f:
            return is_envelope(f.read(64 * 1024 * 1024))
    except OSError:
        return False


_MAGIC = [(b"%PDF", ".pdf"), (b"<?xml", ".xml"), (b"PK\x03\x04", ".zip"), (b"\x89PNG", ".png"), (b"\xff\xd8\xff", ".jpg"),
          (b"{\\rtf", ".rtf"), (b"\xd0\xcf\x11\xe0", ".doc"), (b"GIF8", ".gif"), (b"II*\x00", ".tif"), (b"MM\x00*", ".tif")]


_ZIP_LIKE = {".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp", ".jar", ".epub", ".zip"}
_KNOWN = {".pdf", ".xml", ".txt", ".doc", ".rtf", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".gif", ".csv", ".html", ".htm"} | _ZIP_LIKE


def inner_name(path: str, content: bytes = b"") -> str:
    """documento.pdf.p7m.p7m → documento.pdf; senza estensione, la si ricava dal contenuto."""
    base = os.path.basename(path) or "documento"
    while has_envelope_ext(base):
        base = base[: base.rfind(".")]
    stem, cur = os.path.splitext(base)
    if content:
        head = content[:16].lstrip()
        for magic, ext in _MAGIC:
            if head.startswith(magic) and cur.lower() != ext and not (ext == ".tif" and cur.lower() == ".tiff") \
                    and not (ext == ".jpg" and cur.lower() == ".jpeg") and not (ext == ".zip" and cur.lower() in _ZIP_LIKE):
                # nessuna estensione, o una che non corrisponde al contenuto (busta rinominata): si usa quella giusta
                return (stem or "documento") + ext if cur and cur.lower() not in _KNOWN else (base or "documento") + ext
    return base or "documento"


# ------------------------------------------------------------------ verifica
def _single(sd: cms.SignedData, si) -> cms.SignedData:
    """Una copia della busta con un solo firmatario (pyHanko ne valida uno per volta)."""
    one = sd.copy()
    eci = sd["encap_content_info"]
    if eci["content"].native is not None:            # contenuto incorporato: la verifica lo riceve a parte
        one["encap_content_info"] = cms.ContentInfo({"content_type": eci["content_type"].native})
    one["signer_infos"] = cms.SignerInfos([cms.SignerInfo.load(si.dump())])
    return one


def _cert_of(sd: cms.SignedData, si):
    sid = si["sid"]
    for c in sd["certificates"] or []:
        if c.name != "certificate":
            continue
        cert = c.chosen
        try:
            if sid.name == "issuer_and_serial_number":
                if cert.issuer == sid.chosen["issuer"] and cert.serial_number == sid.chosen["serial_number"].native:
                    return cert
            elif cert.key_identifier == sid.chosen.native:
                return cert
        except Exception:
            continue
    return None


def _status(sd: cms.SignedData, si, content, label: str, detached: bool) -> signing.SigStatus:
    from pyhanko.sign.validation.generic_cms import async_validate_detached_cms
    from pyhanko_certvalidator import ValidationContext
    cert = _cert_of(sd, si)
    who = cert.subject.human_friendly if cert is not None else "?"
    try:
        st = asyncio.run(async_validate_detached_cms(content, _single(sd, si),
                                                     signer_validation_context=ValidationContext(allow_fetching=False)))
    except Exception as e:
        s = signing.SigStatus(label, who, False, False, False, "ENTIRE_FILE", False, "", tr("errore: {}").format(e))
        s.cert = signing.cert_info(cert) if cert is not None else None
        s.filter = "CMS/CAdES"
        return s
    signer_cert = st.signing_cert or cert
    if signer_cert is not None:
        who = signer_cert.subject.human_friendly
    when = signing._fmt_dt(st.signer_reported_dt) if st.signer_reported_dt else ""
    s = signing.SigStatus(label, who, bool(st.intact), bool(st.valid), bool(st.trusted), "ENTIRE_FILE", False, when,
                          st.summary(), cert=signing.cert_info(signer_cert) if signer_cert is not None else None)
    s.digest_algo = str(st.md_algorithm or "")
    s.sig_mechanism = str(getattr(st.pkcs7_signature_mechanism, "signature_algo", st.pkcs7_signature_mechanism) or "")
    s.filter = "CMS/CAdES"
    s.subfilter = tr("firma separata (.p7s)") if detached else tr("busta con il documento (.p7m)")
    ts = getattr(st, "timestamp_validity", None)
    if ts is not None:
        s.timestamp = signing._fmt_dt(getattr(ts, "timestamp", None))
        s.timestamp_valid = bool(getattr(ts, "valid", False) and getattr(ts, "intact", False))
    chain = []
    for c in sd["certificates"] or []:
        if c.name == "certificate":
            chain.append(signing.cert_info(c.chosen))
    s.chain = chain
    try:
        s.problems = [str(x) for x in (st.trust_problem_indic or [])] if st.trust_problem_indic else []
    except Exception:
        pass
    return s


def _verify_layer(sd: cms.SignedData, content, level: int, levels_hint: str, detached: bool) -> list:
    out = []
    sis = list(sd["signer_infos"])
    for k, si in enumerate(sis, 1):
        label = tr("Busta {}").format(level) + levels_hint
        if len(sis) > 1:
            label += " · " + tr("firma {} di {}").format(k, len(sis))
        out.append(_status(sd, si, content, label, detached))
    return out


# ------------------------------------------------------------------ API
def _content_bytes(sd: cms.SignedData) -> bytes:
    inner = sd["encap_content_info"]["content"]
    v = inner.native
    return v if isinstance(v, bytes) else inner.contents


def open_envelope(data: bytes, path: str = "", verify: bool = True) -> Envelope:
    """Apre una busta .p7m (anche annidata o in Base64) e restituisce il contenuto con l'esito delle firme."""
    sd = _signed_data(data)
    if sd is None:
        raise P7mError(tr("Il file non è una busta firmata CMS/CAdES (.p7m) valida."))
    layers = []
    content = data
    while sd is not None:
        if len(layers) >= MAX_LEVELS:
            raise P7mError(tr("Troppe buste annidate (più di {}).").format(MAX_LEVELS))
        eci = sd["encap_content_info"]
        inner = eci["content"]
        if inner.native is None:
            if not layers:
                raise P7mError(tr("La busta non contiene il documento: è una firma separata (.p7s). "
                                  "Usa «Verifica firma separata (.p7s)…» indicando anche il documento firmato."))
            break
        layers.append(sd)
        content = _content_bytes(sd)
        sd = _signed_data(content)
    env = Envelope(content=content, name=inner_name(path or "documento", content), levels=len(layers))
    if verify:
        for i, layer in enumerate(layers, 1):
            hint = "" if len(layers) == 1 else " / " + str(len(layers))
            env.statuses += _verify_layer(layer, _content_bytes(layer), i, hint, False)
    return env


def verify_detached(signature: bytes, content: bytes) -> list:
    """Verifica una firma separata (.p7s) sul documento indicato."""
    sd = _signed_data(signature)
    if sd is None:
        raise P7mError(tr("Il file non è una firma CMS/CAdES (.p7s) valida."))
    if sd["encap_content_info"]["content"].native is not None:
        raise P7mError(tr("Questa firma contiene già il documento: aprila come busta .p7m."))
    return _verify_layer(sd, content, 1, "", True)


def read_envelope_file(path: str, verify: bool = True) -> Envelope:
    with open(path, "rb") as f:
        return open_envelope(f.read(), path, verify)


def summary_text(env: Envelope) -> str:
    """Riga breve per la barra di stato."""
    n = len(env.statuses)
    ok = sum(1 for s in env.statuses if s.intact and s.valid)
    tru = sum(1 for s in env.statuses if s.trusted)
    who = "; ".join(dict.fromkeys(s.cert and _cn(s.cert) or s.signer for s in env.statuses))
    return tr("Busta firmata: {} firme, {} integre, {} attendibili — {}").format(n, ok, tru, who)


def _cn(ci) -> str:
    for k, v in ci.subject:
        if k.startswith("Nome comune"):
            return v
    return ""
