# -*- coding: utf-8 -*-
"""V3 Ana Sayfa: özet kartlar, işlem türü halka grafiği, mahalle istatistikleri.
YALNIZCA görünüm: kayıtları okur (ana pencerenin load() çağrısından gelen liste); veritabanına yazmaz, iş mantığı içermez."""
import math
from collections import Counter
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import Qt
import json
import datetime
import encumen_kayit as ek
import v11_ikonlar as v11i
import v11_gorsel as v11g

KART_IKON = {"mavi": "folder", "yesil": "calendar", "kirmizi": "refresh", "turuncu": "receipt", "mor": "layers"}
RENKLER = ["#1E7BF2", "#F5A524", "#E5645B", "#2EBE7B", "#9B6AE8", "#8A94A6"]


def _renk(ad, varsayilan):
    return QtGui.QColor(getattr(ek, ad, varsayilan) or varsayilan)


class HalkaGrafik(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.dilimler = []   # [(ad, adet)]
        self.setMinimumHeight(190)

    def ata(self, dilimler):
        self.dilimler = dilimler
        self.update()

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        metin, soluk = _renk("METIN", "#222222"), _renk("SOLUK", "#777777")
        toplam = sum(a for _, a in self.dilimler)
        w, h = self.width(), self.height()
        cap = max(90, min(h - 16, w // 2 - 10, 220))
        cx, cy = 12 + cap / 2, h / 2
        kalinlik = cap * 0.22
        kutu = QtCore.QRectF(cx - cap / 2 + kalinlik / 2, cy - cap / 2 + kalinlik / 2, cap - kalinlik, cap - kalinlik)
        if toplam <= 0:
            p.setPen(soluk)
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Kayıt yok")
            return
        aci = 90 * 16
        for i, (ad, adet) in enumerate(self.dilimler):
            span = -int(round(adet / toplam * 360 * 16))
            kalem = QtGui.QPen(QtGui.QColor(RENKLER[i % len(RENKLER)]), kalinlik)
            kalem.setCapStyle(Qt.PenCapStyle.FlatCap)
            p.setPen(kalem)
            p.drawArc(kutu, aci, span)
            aci += span
        f = p.font()
        f.setPointSizeF(max(16, cap / 7))
        f.setBold(True)
        p.setFont(f)
        p.setPen(metin)
        p.drawText(QtCore.QRectF(kutu.x(), cy - cap * 0.2, kutu.width(), cap * 0.25), Qt.AlignmentFlag.AlignCenter, str(toplam))
        f.setPointSizeF(9)
        f.setBold(False)
        p.setFont(f)
        p.setPen(soluk)
        p.drawText(QtCore.QRectF(kutu.x(), cy + cap * 0.03, kutu.width(), 20), Qt.AlignmentFlag.AlignCenter, "Toplam")
        # gösterge
        x, y = cx + cap / 2 + 24, max(8, cy - len(self.dilimler) * 14)
        for i, (ad, adet) in enumerate(self.dilimler):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QtGui.QColor(RENKLER[i % len(RENKLER)]))
            p.drawEllipse(QtCore.QPointF(x + 5, y + 10), 5, 5)
            p.setPen(metin)
            yuzde = adet / toplam * 100
            p.drawText(QtCore.QRectF(x + 18, y, w - x - 18, 22), Qt.AlignmentFlag.AlignVCenter,
                       p.fontMetrics().elidedText(f"{ad}   {adet}  (%{yuzde:.1f})".replace(".", ","), Qt.TextElideMode.ElideRight, int(w - x - 20)))
            y += 28


class MahalleGrafik(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.satirlar = []   # [(ad, adet)]
        self.setMinimumHeight(190)

    def ata(self, satirlar):
        self.satirlar = satirlar
        self.update()

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        metin, soluk, kenar = _renk("METIN", "#222222"), _renk("SOLUK", "#777777"), _renk("KENAR", "#DDDDDD")
        if not self.satirlar:
            p.setPen(soluk)
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Kayıt yok")
            return
        enb = max(a for _, a in self.satirlar) or 1
        satir_h = min(34, (self.height() - 6) / len(self.satirlar))
        etiket_w = min(130, self.width() * 0.32)
        sayi_w = 44
        cubuk_w = max(20, self.width() - etiket_w - sayi_w - 12)
        for i, (ad, adet) in enumerate(self.satirlar):
            y = 3 + i * satir_h
            p.setPen(metin)
            p.drawText(QtCore.QRectF(0, y, etiket_w - 6, satir_h), Qt.AlignmentFlag.AlignVCenter,
                       p.fontMetrics().elidedText(ad, Qt.TextElideMode.ElideRight, int(etiket_w - 8)))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(kenar)
            p.drawRoundedRect(QtCore.QRectF(etiket_w, y + satir_h * 0.28, cubuk_w, satir_h * 0.44), 4, 4)
            p.setBrush(QtGui.QColor(RENKLER[i % len(RENKLER)] if ad != "Diğer" else "#8A94A6"))
            p.drawRoundedRect(QtCore.QRectF(etiket_w, y + satir_h * 0.28, max(6, cubuk_w * adet / enb), satir_h * 0.44), 4, 4)
            p.setPen(metin)
            p.drawText(QtCore.QRectF(etiket_w + cubuk_w + 6, y, sayi_w, satir_h), Qt.AlignmentFlag.AlignVCenter, str(adet))


def _en_cok(sayac, n):
    ilk = sayac.most_common(n)
    diger = sum(sayac.values()) - sum(a for _, a in ilk)
    return ilk + ([("Diğer", diger)] if diger > 0 else [])


class AnaSayfa(QtWidgets.QWidget):
    def __init__(self, ana):
        super().__init__()
        self.ana = ana
        v = QtWidgets.QVBoxLayout(self)
        v.setContentsMargins(14, 10, 14, 10)
        v.setSpacing(10)
        bas = QtWidgets.QLabel("Ana Sayfa")
        bas.setObjectName("v3PageTitle")
        alt = QtWidgets.QLabel("Genel durum, işlem dağılımı ve mahalle istatistikleri")
        alt.setObjectName("v3PageSubtitle")
        h = QtWidgets.QHBoxLayout()
        h.addWidget(bas)
        h.addSpacing(10)
        h.addWidget(alt)
        h.addStretch(1)
        v.addLayout(h)

        self.kpi = {}
        kr = QtWidgets.QHBoxLayout()
        kr.setSpacing(14)
        for anahtar, baslik, vurgu in (("acik", "Açık işler", "mavi"), ("encumen", "Bu ay encümen", "yesil"),
                                       ("gecik", "Geciken işler", "kirmizi"), ("harc", "Bu ay tahsil edilen harç", "turuncu"),
                                       ("parsel", "Pasif parsel — onay bekliyor", "mor")):
            k = QtWidgets.QFrame()
            k.setObjectName("kart")
            k.setProperty("vurgu", vurgu)
            k.setCursor(Qt.CursorShape.PointingHandCursor)
            k.setMinimumHeight(84)
            kv = QtWidgets.QVBoxLayout(k)
            kv.setContentsMargins(14, 10, 14, 9)
            sayi = QtWidgets.QLabel("–")
            sayi.setObjectName("kartSayi")
            sayi.setProperty("vurgu", vurgu)
            b = QtWidgets.QLabel(baslik)
            b.setObjectName("kartBaslik")
            b.setWordWrap(True)
            kv.addWidget(sayi)
            kv.addWidget(b)
            k.mousePressEvent = lambda e, a=anahtar: (self.ana.nb.setCurrentIndex(0), self.ana.kart_tikla(a))
            # Kayıtlar sayfasındaki kartlarla aynı görünüm: sağ üst ikon + gölge/hover yükselme (tıklama işlevi değişmedi)
            ik = QtWidgets.QLabel(k)
            ik.setObjectName("kartIkon")
            ik.setFixedSize(34, 34)
            ik.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ik.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
            ik.setPixmap(v11i.ikon(KART_IKON[vurgu], "#FFFFFF", 20).pixmap(20, 20))
            ik.move(12, 12)
            k._ikon = ik
            k.resizeEvent = lambda e, k=k: k._ikon.move(k.width() - 46, 12)
            v11g.kart_efekti(k)
            kr.addWidget(k, 1)
            self.kpi[anahtar] = sayi
        v.addLayout(kr)

        orta = QtWidgets.QHBoxLayout()
        orta.setSpacing(10)
        self.halka = HalkaGrafik()
        self.mahalle = MahalleGrafik()
        orta.addWidget(self._panel("İşlem Türlerine Dağılım", self.halka), 1)
        orta.addWidget(self._panel("Mahalle Bazlı İstatistikler", self.mahalle), 1)
        v.addLayout(orta, 1)

        alt = QtWidgets.QHBoxLayout()
        alt.setSpacing(10)
        self.son_kutu = QtWidgets.QVBoxLayout()
        self.son_kutu.setSpacing(4)
        son_icerik = QtWidgets.QWidget()
        son_icerik.setLayout(self.son_kutu)
        alt.addWidget(self._panel("Son İşlemler", son_icerik), 3)
        hizli = QtWidgets.QWidget()
        izg = QtWidgets.QGridLayout(hizli)
        izg.setContentsMargins(0, 0, 0, 0)
        izg.setSpacing(8)
        ana_ = self.ana
        eylemler = (("Yeni Kayıt", ana_.yeni, "plus"), ("Parsel Sorgu", ana_.parsel_sorgu_ac, "pin"),
                    ("Fen Klasörü", lambda: ana_.nb.setCurrentIndex(2), "folder"),
                    ("Grafikler ve Raporlar", lambda: ana_.nb.setCurrentIndex(1), "chart"),
                    ("İmar Uygulamaları", lambda: ana_.nb.setCurrentIndex(0), "building"),
                    ("Kayıtlı Parseller Haritası", ana_.fen.harita_ac, "map"))
        for i, (ad, fonk, ikon) in enumerate(eylemler):
            b = QtWidgets.QPushButton(ad)
            b.setMinimumHeight(40)
            b.setIconSize(QtCore.QSize(18, 18))
            if i == 0:
                b.setIcon(v11i.ikon(ikon, "#FFFFFF", 18))
            else:
                b.setIcon(v11i.ikon(ikon, getattr(ek, "SOLUK", "#64748B"), 18))
                b.setProperty("_v11_ikon", ikon)   # tema değişince ana pencere ikonu yeniden renklendirir
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            if i == 0:
                b.setObjectName("vurgu")
            b.clicked.connect(lambda _=False, f=fonk: f())
            izg.addWidget(b, i // 2, i % 2)
        izg.setRowStretch(3, 1)
        alt.addWidget(self._panel("Hızlı Erişim", hizli), 2)
        v.addLayout(alt, 1)

    def _panel(self, baslik, icerik):
        f = QtWidgets.QFrame()
        f.setObjectName("anaPanel")
        fv = QtWidgets.QVBoxLayout(f)
        fv.setContentsMargins(16, 12, 16, 12)
        fv.setSpacing(8)
        t = QtWidgets.QLabel(baslik)
        t.setObjectName("anaPanelBaslik")
        fv.addWidget(t)
        fv.addWidget(icerik, 1)
        return f

    def guncelle(self, tum, sayilar):
        """tum: [(iid, kayıt sözlüğü)]; sayilar: ana penceredeki kart değerleri (aynı hesap, tekrar yazılmaz)."""
        for k, metin in sayilar.items():
            self.kpi[k].setText(metin)
        islem = Counter((ek.islem_kanon(d.get("islem") or "") or "Belirtilmemiş") for _, d in tum)
        mahalle = Counter(((d.get("mahalle") or "").strip() or "Belirtilmemiş") for _, d in tum)
        self.halka.ata(_en_cok(islem, 5))
        self.mahalle.ata(_en_cok(mahalle, 6))
        self._gunluk_isle(tum)
        self._son_ciz()

    # ---- Son işlemler: değişiklik günlüğü (ayar tablosunda JSON olarak tutulur; şema değişmez)
    def _gunluk_oku(self):
        try:
            return json.loads(ek.ayar("son_islemler") or "[]")
        except ValueError:
            return []

    def _gunluk_isle(self, tum):
        imza = {iid: tuple(d.get(k, "") for k in ek.KEYS) for iid, d in tum}
        ad = lambda d: f"{d.get('mahalle') or '-'} {d.get('ada_parsel') or ''} – {d.get('islem') or ''}".strip()
        onceki = getattr(self, "_onceki", None)
        yeni = []
        if onceki is not None:
            simdi = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
            veri = dict(tum)
            for iid, im in imza.items():
                if iid not in onceki:
                    yeni.append({"t": simdi, "m": "Kayıt eklendi: " + ad(veri[iid])})
                elif onceki[iid][0] != im:
                    alanlar = [self.kolon_baslik(k) for k, a_, b_ in zip(ek.KEYS, onceki[iid][0], im) if a_ != b_]
                    yeni.append({"t": simdi, "m": "Kayıt güncellendi (" + ", ".join(alanlar[:3]) + (" …" if len(alanlar) > 3 else "") + "): " + ad(veri[iid])})
            for iid, (im, metin) in onceki.items():
                if iid not in imza:
                    yeni.append({"t": simdi, "m": "Kayıt silindi: " + metin})
        veri = dict(tum)
        self._onceki = {iid: (im, ad(veri[iid])) for iid, im in imza.items()}
        if yeni:
            try:
                ek.q("INSERT OR REPLACE INTO ayar VALUES (?,?)", ("son_islemler", json.dumps((yeni[::-1] + self._gunluk_oku())[:30], ensure_ascii=False)))
            except Exception:
                pass
        self._tum_son = list(tum)[-6:][::-1]

    def _son_ciz(self):
        while self.son_kutu.count():
            o = self.son_kutu.takeAt(0).widget()
            if o:
                o.deleteLater()
        soluk = getattr(ek, "SOLUK", "#64748B")
        gunluk = self._gunluk_oku()[:6]
        if gunluk:
            satirlar = [(g["m"], g["t"]) for g in gunluk]
        else:   # henüz günlük yok: en son eklenen kayıtlar (zaman bilgisi tutulmadığı için saat yazılmaz)
            satirlar = [("Kayıt: " + f"{d.get('mahalle') or '-'} {d.get('ada_parsel') or ''} – {d.get('islem') or ''}", "") for _, d in self._tum_son]
        for metin, zaman in satirlar:
            etiket = QtWidgets.QLabel(f"{metin.replace('<', '&lt;')}" + (f" &nbsp;<span style='color:{soluk};'>🕒 {zaman}</span>" if zaman else ""))
            etiket.setTextFormat(Qt.TextFormat.RichText)
            etiket.setWordWrap(True)
            self.son_kutu.addWidget(etiket)
        self.son_kutu.addStretch(1)
