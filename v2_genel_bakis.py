# -*- coding: utf-8 -*-
"""V2 Genel Bakış: yalnızca mevcut verileri okur; iş kurallarına ve veritabanı şemasına dokunmaz."""
import datetime

from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import Qt

import encumen_kayit as ek


class OzetKarti(QtWidgets.QFrame):
    def __init__(self, baslik, vurgu):
        super().__init__()
        self.setObjectName("kart")
        self.setMinimumHeight(94)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        duzen = QtWidgets.QVBoxLayout(self)
        duzen.setContentsMargins(14, 10, 14, 10)
        duzen.setSpacing(3)
        self.baslik = QtWidgets.QLabel(baslik)
        self.baslik.setObjectName("kartBaslik")
        self.deger = QtWidgets.QLabel("—")
        self.deger.setObjectName("kartSayi")
        self.deger.setProperty("vurgu", vurgu)
        duzen.addWidget(self.baslik)
        duzen.addWidget(self.deger)
        duzen.addStretch(1)

    def yaz(self, deger):
        self.deger.setText(str(deger))


class GenelBakisSekmesi(QtWidgets.QWidget):
    """KPI özeti, hızlı filtre kısayolları ve son eklenen kayıtlar."""

    def __init__(self, app):
        super().__init__()
        self.app = app
        self._satir_idleri = []
        ana = QtWidgets.QVBoxLayout(self)
        ana.setContentsMargins(18, 16, 18, 12)
        ana.setSpacing(12)

        ust = QtWidgets.QHBoxLayout()
        basliklar = QtWidgets.QVBoxLayout()
        baslik = QtWidgets.QLabel("Genel Bakış")
        baslik.setStyleSheet("font-size:18pt;font-weight:700;")
        alt = QtWidgets.QLabel("İş yükü, bekleyen işlemler ve son kayıtlar")
        alt.setStyleSheet("color:#7B8798;")
        basliklar.addWidget(baslik)
        basliklar.addWidget(alt)
        ust.addLayout(basliklar)
        ust.addStretch(1)
        self.tarih = QtWidgets.QLabel()
        self.tarih.setStyleSheet("font-weight:600;")
        ust.addWidget(self.tarih)
        ana.addLayout(ust)

        self.kartlar = {}
        kart_duzen = QtWidgets.QGridLayout()
        kart_duzen.setHorizontalSpacing(12)
        kart_duzen.setVerticalSpacing(12)
        tanimlar = [
            ("toplam", "Toplam kayıt", "mavi"),
            ("acik", "Açık işler", "yesil"),
            ("gecik", "Geciken işler", "kirmizi"),
            ("encumen", "Bu ay encümen", "mor"),
            ("harc", "Bu ay tahsil edilen", "turuncu"),
            ("parsel", "Parsel onayı bekleyen", "turuncu"),
        ]
        for i, (anahtar, ad, renk) in enumerate(tanimlar):
            kart = OzetKarti(ad, renk)
            kart_duzen.addWidget(kart, i // 3, i % 3)
            self.kartlar[anahtar] = kart
        ana.addLayout(kart_duzen)

        hizli = QtWidgets.QHBoxLayout()
        hizli.addWidget(QtWidgets.QLabel("Hızlı erişim:"))
        for ad, ikon, fn in (
            ("Tüm kayıtlar", "📋", lambda: self.app.nb.setCurrentIndex(0)),
            ("Geciken işler", "⏰", lambda: self._filtreye_git("gecik")),
            ("Parsel onayı bekleyen", "🧭", lambda: self._filtreye_git("parsel")),
            ("Bu ay encümen", "📅", lambda: self._filtreye_git("encumen")),
            ("Fen Klasörü", "📁", lambda: self.app.nb.setCurrentIndex(2)),
            ("Grafikler", "📊", lambda: self.app.nb.setCurrentIndex(1)),
        ):
            b = QtWidgets.QPushButton(f"{ikon}  {ad}")
            b.clicked.connect(fn)
            hizli.addWidget(b)
        hizli.addStretch(1)
        ana.addLayout(hizli)

        alt_duzen = QtWidgets.QHBoxLayout()
        sol = QtWidgets.QVBoxLayout()
        bas = QtWidgets.QLabel("Son eklenen kayıtlar")
        bas.setStyleSheet("font-size:12pt;font-weight:700;")
        sol.addWidget(bas)
        self.son_tablo = QtWidgets.QTableWidget(0, 5)
        self.son_tablo.setHorizontalHeaderLabels(["Mahalle", "Ada / Parsel", "İşlem", "Durum", "Tarih"])
        self.son_tablo.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.son_tablo.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.son_tablo.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.SingleSelection)
        self.son_tablo.verticalHeader().setVisible(False)
        self.son_tablo.setShowGrid(False)
        self.son_tablo.setAlternatingRowColors(True)
        self.son_tablo.horizontalHeader().setStretchLastSection(True)
        self.son_tablo.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        self.son_tablo.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        self.son_tablo.horizontalHeader().setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.son_tablo.horizontalHeader().setSectionResizeMode(3, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        self.son_tablo.horizontalHeader().setSectionResizeMode(4, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        self.son_tablo.doubleClicked.connect(self.kaydi_ac)
        sol.addWidget(self.son_tablo, 1)
        alt_duzen.addLayout(sol, 3)

        sag = QtWidgets.QFrame()
        sag.setObjectName("kart")
        sag_duzen = QtWidgets.QVBoxLayout(sag)
        sag_duzen.setContentsMargins(16, 14, 16, 14)
        sag_duzen.setSpacing(9)
        bilgi_bas = QtWidgets.QLabel("Günlük kontrol")
        bilgi_bas.setStyleSheet("font-size:12pt;font-weight:700;")
        sag_duzen.addWidget(bilgi_bas)
        self.fen_bilgi = QtWidgets.QLabel("Fen klasörü kayıtları: —")
        self.fen_bilgi.setWordWrap(True)
        sag_duzen.addWidget(self.fen_bilgi)
        self.durum_bilgi = QtWidgets.QLabel("Veriler yenilendikçe bu ekran da otomatik güncellenir.")
        self.durum_bilgi.setWordWrap(True)
        self.durum_bilgi.setStyleSheet("color:#7B8798;")
        sag_duzen.addWidget(self.durum_bilgi)
        sag_duzen.addStretch(1)
        yenile = QtWidgets.QPushButton("↻  Özeti yenile")
        yenile.clicked.connect(lambda: self.app.load())
        sag_duzen.addWidget(yenile)
        alt_duzen.addWidget(sag, 1)
        ana.addLayout(alt_duzen, 1)

    def guncelle(self, tum):
        bugun = datetime.date.today()
        acik = gecik = encumen = parsel = 0
        harc = 0.0
        for _, d in tum:
            if not ek.arsiv_mi(d.get("onay", "")):
                acik += 1
            if self.app.geciken(d):
                gecik += 1
            if d.get("parsel_onay"):
                parsel += 1
            t = ek.tarih_oku(d.get("encumen_tarihi", ""))
            if t and (t.year, t.month) == (bugun.year, bugun.month):
                encumen += 1
            t = ek.tarih_oku(d.get("makbuz_tarihi", ""))
            if t and (t.year, t.month) == (bugun.year, bugun.month):
                harc += ek.para(d.get("alinan_ucret", ""))
        self.kartlar["toplam"].yaz(len(tum))
        self.kartlar["acik"].yaz(acik)
        self.kartlar["gecik"].yaz(gecik)
        self.kartlar["encumen"].yaz(encumen)
        self.kartlar["harc"].yaz(ek.para_yaz(harc, 0))
        self.kartlar["parsel"].yaz(parsel)
        self.tarih.setText(bugun.strftime("%d/%m/%Y"))

        son = sorted(tum, key=lambda x: x[0], reverse=True)[:12]
        self._satir_idleri = []
        self.son_tablo.setRowCount(len(son))
        for r, (iid, d) in enumerate(son):
            self._satir_idleri.append(iid)
            tarih = d.get("encumen_tarihi") or d.get("karar_tarihi") or d.get("makbuz_tarihi") or ""
            degerler = [
                d.get("mahalle", ""),
                d.get("ada_parsel", ""),
                d.get("islem", ""),
                d.get("onay", ""),
                tarih,
            ]
            for c, deger in enumerate(degerler):
                oge = QtWidgets.QTableWidgetItem(str(deger or ""))
                oge.setData(Qt.ItemDataRole.UserRole, iid)
                self.son_tablo.setItem(r, c, oge)
        try:
            adet = ek.q("SELECT COUNT(*) FROM fen_islem")
            self.fen_bilgi.setText(f"Fen klasöründe kayıtlı işlem: {adet[0][0] if adet else 0}")
        except Exception:
            self.fen_bilgi.setText("Fen klasörü özeti şu anda alınamadı.")
        self.son_tablo.resizeRowsToContents()

    def _filtreye_git(self, anahtar):
        self.app.nb.setCurrentIndex(0)
        self.app.kart_tikla(anahtar)

    def kaydi_ac(self, index):
        if not index.isValid():
            return
        iid = self._satir_idleri[index.row()] if index.row() < len(self._satir_idleri) else None
        if iid is None:
            return
        self.app.nb.setCurrentIndex(0)
        satir = self.app.model.satir_bul(iid)
        if satir < 0:
            # Genel Bakış'tan açılan kayıt mevcut filtre nedeniyle gizliyse filtreleri temizleyip kaydı bul.
            self.app.filtre_sifirla()
            self.app.gorunum.setCurrentText(ek.GORUNUMLER[1])
            self.app.load()
            satir = self.app.model.satir_bul(iid)
        if satir >= 0:
            self.app.tablo.selectRow(satir)
            self.app.tablo.scrollTo(self.app.model.index(satir, 0))
        else:
            self.app.bildir("Bu kayıt artık listede bulunmuyor.")
