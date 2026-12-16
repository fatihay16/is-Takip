# -*- coding: utf-8 -*-
"""İş Takip -> EBYS üstyazı aktarımı.

Bu modül yalnızca seçilen iş kaydından, kayıt durumuna bakmadan aktarım metni
ve EBYS uzantısının okuyacağı taşınabilir kodu üretir. Veritabanına yazmaz.
"""
import base64
import json
import re

from PySide6 import QtWidgets


KOD_ON_EKI = "IS-TAKIP-EBYS1:"


def _sayisal(s):
    try:
        return int(str(s))
    except (TypeError, ValueError):
        return 0


def _parselleri_sirala(parseller):
    tekil = []
    for ada, parsel in parseller:
        ada, parsel = str(ada or "0"), str(parsel or "")
        if parsel and (ada, parsel) not in tekil:
            tekil.append((ada, parsel))
    return sorted(tekil, key=lambda x: (_sayisal(x[0]), _sayisal(x[1]), x[0], x[1]))


def _gruplar(parseller):
    gruplar = {}
    for ada, parsel in _parselleri_sirala(parseller):
        gruplar.setdefault(ada, []).append(parsel)
    return gruplar


def _konu_parsel(parseller):
    gruplar = _gruplar(parseller)
    bolumler = []
    for ada, numaralar in gruplar.items():
        if ada in ("0", ""):
            bolumler.append("-".join(numaralar))
        else:
            bolumler.append(f"{ada}/" + "-".join(numaralar))
    return ", ".join(bolumler)


def _liste_turkce(liste):
    if len(liste) <= 1:
        return "".join(liste)
    if len(liste) == 2:
        return " ve ".join(liste)
    return ", ".join(liste[:-1]) + " ve " + liste[-1]


def _govde_parsel(parseller):
    gruplar = _gruplar(parseller)
    bolumler = []
    for ada, numaralar in gruplar.items():
        sayilar = _liste_turkce(numaralar)
        if ada in ("0", ""):
            bolumler.append(f"{sayilar} nolu")
        else:
            bolumler.append(f"{ada} ada {sayilar} nolu")
    if len(parseller) == 1:
        return bolumler[0] + " parselin"
    return _liste_turkce(bolumler) + " parsellerin"


def _turkce_baslik(metin):
    """Türkçe mahalle adını, birleşik nokta karakteri üretmeden başlık biçimine çevirir."""
    metin = str(metin or "").strip()
    if not metin:
        return ""
    kucuk = metin.translate(str.maketrans({"I": "ı", "İ": "i"})).lower()
    kucuk = kucuk.replace("\u0307", "")
    ilk = {"i": "İ", "ı": "I"}.get(kucuk[0], kucuk[0].upper())
    return ilk + kucuk[1:]


def _tarih_duzelt(metin):
    metin = str(metin or "").strip()
    es = re.fullmatch(r"(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})", metin)
    if not es:
        return metin
    gun, ay, yil = map(int, es.groups())
    if yil < 100:
        yil += 2000
    return f"{gun:02d}.{ay:02d}.{yil:04d}"


def aktarim_verisi(kayit, kayit_id, parseller):
    mahalle = _turkce_baslik(kayit.get("mahalle") or "")
    encumen_tarihi = _tarih_duzelt(kayit.get("encumen_tarihi"))
    karar_no = str(kayit.get("karar_no") or "").strip()
    parseller = _parselleri_sirala(parseller)
    if not mahalle:
        raise ValueError("Kayıtta mahalle bilgisi boş.")
    if not encumen_tarihi:
        raise ValueError("Kayıtta Encümen Tarihi boş.")
    if not karar_no:
        raise ValueError("Kayıtta Karar No boş.")
    if not parseller:
        raise ValueError("Kayıttaki Ada/Parsel bilgisi çözümlenemedi.")

    konu = f"Tescil İşlemi {mahalle} {_konu_parsel(parseller)}"
    konu += " Parsel" if len(parseller) == 1 else " Parseller"
    parsel_ifadesi = _govde_parsel(parseller)
    govde = (
        f"Belediye Encümeninin {encumen_tarihi} tarih ve {karar_no} sayılı kararı ile "
        f"onaylamış olduğu İlçenin {mahalle} Mahallesi {parsel_ifadesi} "
        f"3194 sayılı İmar Kanunu'nun 15 ve 16. maddeleri gereğince hazırlanan "
        f"imar uygulaması dosyasının tescili için gereğinin yapılmasını arz ve rica ederim."
    )

    en_kucuk_ada, en_kucuk_parsel = parseller[0]
    ek_ust = (en_kucuk_parsel if en_kucuk_ada in ("0", "")
              else f"{en_kucuk_ada}/{en_kucuk_parsel}")
    return {
        "version": 1,
        "source": "is-takip",
        "record_id": int(kayit_id),
        "subject": konu,
        "body": govde,
        "attachment": "1 adet dosya",
        "attachment_metadata": ek_ust,
        "mahalle": mahalle,
        "encumen_date": encumen_tarihi,
        "decision_number": karar_no,
        "parcels": [{"ada": a, "parsel": p} for a, p in parseller],
    }


def aktarim_kodu(veri):
    ham = json.dumps(veri, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return KOD_ON_EKI + base64.urlsafe_b64encode(ham).decode("ascii").rstrip("=")


class UstyaziDialog(QtWidgets.QDialog):
    def __init__(self, parent, kayit, kayit_id, parseller):
        super().__init__(parent)
        self.setWindowTitle("EBYS Üstyazı Aktarımı")
        self.setModal(True)
        self.resize(760, 650)
        self.setMinimumSize(620, 540)

        veri = aktarim_verisi(kayit, kayit_id, parseller)
        self.kod = aktarim_kodu(veri)

        ana = QtWidgets.QVBoxLayout(self)
        ana.setContentsMargins(22, 20, 22, 18)
        ana.setSpacing(10)

        baslik = QtWidgets.QLabel("EBYS Üstyazı Aktarımı")
        baslik.setStyleSheet("font-size:18px;font-weight:700;")
        ana.addWidget(baslik)
        aciklama = QtWidgets.QLabel(
            "Bilgiler seçtiğiniz satırdaki kayıttan oluşturuldu. Kodu kopyalayın; EBYS ekranında eklentinin "
            "“İş Takip Üstyazı Aktarımı” bölümüne yapıştırın."
        )
        aciklama.setWordWrap(True)
        ana.addWidget(aciklama)

        self.konu = self._alan(ana, "Konu", veri["subject"], tek_satir=True)
        self.govde = self._alan(ana, "Üstyazı metni", veri["body"])
        self.ek = self._alan(ana, "Ek", veri["attachment"], tek_satir=True)
        self.ek_ust = self._alan(ana, "Ek üst veriler", veri["attachment_metadata"], tek_satir=True)

        kod_baslik = QtWidgets.QLabel("EBYS aktarım kodu")
        kod_baslik.setStyleSheet("font-weight:700;")
        ana.addWidget(kod_baslik)
        self.kod_alani = QtWidgets.QLineEdit(self.kod)
        self.kod_alani.setReadOnly(True)
        self.kod_alani.setCursorPosition(0)
        self.kod_alani.setToolTip("Bu kodun tamamı EBYS uzantısına yapıştırılacak.")
        ana.addWidget(self.kod_alani)

        alt = QtWidgets.QHBoxLayout()
        alt.addStretch(1)
        kopyala = QtWidgets.QPushButton("Kodu Kopyala")
        kopyala.setDefault(True)
        kopyala.clicked.connect(self.kopyala)
        kapat = QtWidgets.QPushButton("Kapat")
        kapat.clicked.connect(self.accept)
        alt.addWidget(kopyala)
        alt.addWidget(kapat)
        ana.addLayout(alt)

    @staticmethod
    def _alan(yerlesim, etiket, metin, tek_satir=False):
        baslik = QtWidgets.QLabel(etiket)
        baslik.setStyleSheet("font-weight:700;")
        yerlesim.addWidget(baslik)
        if tek_satir:
            alan = QtWidgets.QLineEdit(metin)
            alan.setReadOnly(True)
            yerlesim.addWidget(alan)
        else:
            alan = QtWidgets.QPlainTextEdit(metin)
            alan.setReadOnly(True)
            alan.setMinimumHeight(116)
            yerlesim.addWidget(alan)
        return alan

    def kopyala(self):
        QtWidgets.QApplication.clipboard().setText(self.kod)
