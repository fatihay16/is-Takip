# -*- coding: utf-8 -*-
"""
Encümen İş Takip - PySide6 arayüzü (1. AŞAMA)

Çalıştırma:   python encumen_qt.py
Eski program: python encumen_kayit.py   (değişmedi, referans olarak durur)

Bu dosya yalnızca ARAYÜZÜ yapar. İş kuralları, hesaplamalar, SQLite tabloları, yedekleme, rapor ve
dosya mantığı encumen_kayit.py içinden aynen kullanılır (aşağıda `ek.` ile başlayan çağrılar).
Aynı veritabanı dosyası (imar_kayitlari.db) kullanılır; tablo yapısı değiştirilmez.

1. aşamada hazır olanlar : ana pencere, 3 sekme, özet kartları, arama, filtreler, tarih aralığı, kayıtlı filtreler,
                           kayıt tablosu (renkler, sıralama, çoklu seçim, hücre düzenleme), detay paneli,
                           tema, yazı boyutu, sütun gizleme, silme/geri alma, dosya açma, yedek, rapor, CSV,
                           TKGM (Parsel Sorgu) açma.
2. aşamada eklenenler   : Yeni kayıt / Formda düzenle / Satırı çoğalt, Toplu Güncelle, Listeler, Son silinenler,
                           Pasif Parseller, Rapor ayarları (encumen_qt_pencereler.py).
3. aşamada eklenenler   : Takvim, Grafikler sekmesi, Fen Klasörü sekmesi, Fen işlemi penceresi, parsel hareket listesi
                           (encumen_qt_sekmeler.py).
"""
import sys

# Köprü modu: TKGM penceresi (PySide6) bu dosyanın kendisi başka bir süreçte çağrılarak açılır (EXE'de de çalışsın diye).
# parsel_baslat.calistir Qt olay döngüsünü çalıştırır ve çıkış kodunu döndürür.
if __name__ == "__main__" and "--parsel-baslat" in sys.argv:
    import parsel_baslat
    sys.exit(parsel_baslat.calistir(sys.argv[sys.argv.index("--parsel-baslat") + 1:]) or 0)

import os
import re
import csv
import json
import sqlite3
import datetime
import tempfile
import calendar
import subprocess
import importlib.util

from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import Qt

import encumen_kayit as ek  # iş mantığı (Tkinter penceresi AÇILMAZ; yalnızca fonksiyonlar kullanılır)
import encumen_qt_sekmeler as sek  # 3. aşama: Takvim, Grafikler, Fen Klasörü, parsel hareket listesi
import encumen_qt_pencereler as pen  # 2. aşama pencereleri: Form, TopluGuncelle, Listeler, Silinenler, PasifListe, RaporAyar
import encumen_tema as et  # görünüm jetonları (renk/QSS); iş mantığı içermez
import v11_gorsel as v11g  # alternatif-tema tasarım katmanı; yalnızca görünüm
import v11_ikonlar as v11i  # tema renkli vektörel ikonlar
import v3_anasayfa as v3a  # Ana Sayfa (halka grafik, mahalle istatistikleri); yalnızca görünüm
import ebys_ustyazi as eu  # İş Takip -> EBYS üstyazı aktarımı; bağımsız yardımcı pencere

YAKINDA = "Bu pencere bir sonraki aşamada PySide6'ya taşınacak. Şimdilik eski programda (encumen_kayit.py) kullanılabilir."

MONO_YAZI = True    # karar no, tarih, alan (m²) sütunları eşit genişlikli fontla (Consolas); False: tüm tabloda tek font
KALIN_SUTUN = ("mahalle", "alinan_ucret", "ada_parsel")                   # yarı kalın
MONO_SUTUN = ("karar_no", "makbuz_no", "alan", "yuzolcum", "sira")       # + adında "tarih" geçen tüm sütunlar
_FONT_ONBELLEK = {}


def tablo_fontu(tur):
    """Tablo hücre yazı tipi (önbellekli). tur: 'yari' | 'mono'. Boyut ek.TABLO_PUNTO'ya göre ölçeklenir."""
    anahtar = (tur, ek.TABLO_PUNTO)
    if anahtar not in _FONT_ONBELLEK:
        _FONT_ONBELLEK[anahtar] = et.font_yap(ek.TABLO_PUNTO, yari=(tur == "yari"), mono=(tur == "mono"))
    return _FONT_ONBELLEK[anahtar]


def mono_sutun_mu(k):
    # Tarih sütunları da ana arayüz gibi Segoe UI kullanır; yalnızca sayısal/kimlik sütunları monospace kalır.
    return k in MONO_SUTUN


SATIR_BOYA = False  # True: eski görünüm (tüm satır durum rengiyle boyanır). False: yalnızca "onay" sütununda renkli hap.
SIRALANABILIR = set(ek.SHOWN) | {"bekleme", "parsel_durum", "parsel_yeni"}
DUZENLENEMEZ = {"sira", "karar_ok", "makbuz_ok", "bekleme", "parsel_durum", "parsel_yeni"}
ORTALI = {"sira", "karar_ok", "makbuz_ok", "bekleme"}
KOLON_AD = {"sira": "Sıra", "karar_ok": "Karar Dosyası", "makbuz_ok": "Makbuz Dosyası"}
VARSAYILAN_GENISLIK = {"sira": 50, "karar_ok": 100, "makbuz_ok": 100, "bekleme": 95, "parsel_durum": 190,
                       "parsel_yeni": 150, "aciklama": 170}
KOLON_NO = {k: i for i, k in enumerate(ek.TV_COLS)}


PARSEL_YEDEK_DESEN = re.compile(r"^parsel_kayitlari_\d{4}-\d{2}-\d{2}\.db$")


def yedekle_hepsi(ek_ad=""):
    """İki veritabanını birlikte yedekler: imar_kayitlari.db (eski ek.yedekle ile, aynen) ve parsel_kayitlari.db (TKGM).
    Döndürür: (imar_yedek_yolu, parsel_yedek_yolu | '', parsel_hata_metni). imar yedeği başarısızsa hata fırlatır;
    parsel yedeği başarısız olursa işlem durmaz, hata metni döner. Yedekler aynı klasöre yazılır; parsel yedeği de
    ek.YEDEK_SAKLA kadar saklanır."""
    yol = ek.yedekle(ek_ad)
    kaynak = os.path.join(ek.BASE, "parsel_kayitlari.db")
    if not os.path.exists(kaynak):
        return yol, "", ""
    try:
        kl = ek.yedek_klasor()
        ad = f"parsel_kayitlari_{datetime.date.today():%Y-%m-%d}.db" if not ek_ad else f"parsel_kayitlari_{ek_ad}.db"
        hedef = os.path.join(kl, ad)
        ek.db_kopyala(kaynak, hedef)
        for f in sorted(f for f in os.listdir(kl) if PARSEL_YEDEK_DESEN.match(f))[:-ek.YEDEK_SAKLA]:
            os.remove(os.path.join(kl, f))
        return yol, hedef, ""
    except Exception as ex:
        return yol, "", str(ex)


def ayar_yaz(ad, deger):
    ek.q("INSERT OR REPLACE INTO ayar VALUES (?,?)", (ad, deger))


def kolon_baslik(k):
    return KOLON_AD.get(k) or ek.LAB.get(k, k)


# ---------------------------------------------------------------- tema
TEMA_ANAHTAR = "acik"  # seçili tema (et.TEMALAR anahtarı)


def tema_ata(anahtar):
    """Seçili temayı belirler. ek.renk_ata ile temanın tabanı (açık/koyu) ek'e bildirilir; böylece durum renkleri,
    takvim ve eski modül renkleri tabana uygun kalır. Bilinmeyen anahtar 'acik' sayılır."""
    global TEMA_ANAHTAR
    TEMA_ANAHTAR = anahtar if anahtar in et.TEMALAR else "acik"
    ek.renk_ata(et.tema_koyu_mu(TEMA_ANAHTAR))


def tema():
    return et.birlestir(ek.TEMA_KOYU if ek.KOYU else ek.TEMA_ACIK, ek.KOYU, TEMA_ANAHTAR)


def palet_yap(t):
    return et.palet_yap(t)


def ok_ikon_yaz(ad, renk_kodu, yukari=False):
    """Açılır liste ve sayaç okları için ince "V" (chevron) PNG'si üretir; yolu döndürür.
    Dosya adı sürümlüdür (eski/bozuk önbellek kullanılmaz); her açılışta kontrol edilip gerekirse yeniden yazılır."""
    klasor = os.path.join(tempfile.gettempdir(), "encumen_ikon")
    os.makedirs(klasor, exist_ok=True)
    yol = os.path.join(klasor, f"ok3_{ad}_{renk_kodu.lstrip('#')}.png")
    if not os.path.exists(yol) or os.path.getsize(yol) < 60:
        im = QtGui.QImage(32, 32, QtGui.QImage.Format.Format_ARGB32)
        im.fill(0)
        p = QtGui.QPainter(im)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        kalem = QtGui.QPen(QtGui.QColor(renk_kodu), 3.4)
        kalem.setCapStyle(Qt.PenCapStyle.RoundCap)
        kalem.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(kalem)
        p.setBrush(Qt.BrushStyle.NoBrush)
        nokta = ([(8, 20), (16, 12), (24, 20)] if yukari else [(8, 12), (16, 20), (24, 12)])
        p.drawPolyline(QtGui.QPolygonF([QtCore.QPointF(x, y) for x, y in nokta]))
        p.end()
        im.save(yol, "PNG")
    return yol.replace("\\", "/")


def ok_ikon_qss(t):
    """QComboBox / QSpinBox / QDateEdit okları için tema rengine uygun resimler. Üretilemezse boş döner."""
    try:
        asagi, yukari = ok_ikon_yaz("asagi", t["SOLUK"]), ok_ikon_yaz("yukari", t["SOLUK"], True)
    except Exception:
        return ""
    if not (os.path.exists(asagi) and os.path.exists(yukari)):
        return ""
    return f"""
QComboBox::drop-down {{ subcontrol-origin:padding; subcontrol-position:center right; width:26px; border:none; background:transparent; }}
QComboBox::down-arrow {{ image:url("{asagi}"); width:14px; height:14px; border:none; background:transparent; }}
QDateEdit::drop-down {{ subcontrol-origin:padding; subcontrol-position:center right; width:26px; border:none; background:transparent; }}
QDateEdit::down-arrow {{ image:url("{asagi}"); width:14px; height:14px; border:none; background:transparent; }}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image:url("{asagi}"); width:12px; height:12px; border:none; background:transparent; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image:url("{yukari}"); width:12px; height:12px; border:none; background:transparent; }}
QWidget#v3KayitAracCubugu QPushButton::menu-indicator, QWidget#v3KayitTarihFiltreleri QPushButton::menu-indicator {{ image:url("{asagi}"); width:12px; height:12px; subcontrol-origin:padding; subcontrol-position:center right; right:9px; }}
"""


def qss_yap(t, genis=False):
    return et.qss_yap(t) + ok_ikon_qss(t) + v11g.qss_ek(t, genis)

def ikon_ata(anahtar, renk=None, boyut=18):
    """V1.1 ikonlarını mevcut tema paletine göre üretir."""
    t = tema()
    return v11i.ikon(anahtar, renk or t["SOLUK"], boyut)


def eylem_ikonu(eylem, anahtar, renk=None):
    eylem.setIcon(ikon_ata(anahtar, renk, 16))
    return eylem


# ---------------------------------------------------------------- tablo modeli
class KayitModel(QtCore.QAbstractTableModel):
    """Tabloda görünen satırlar. Süzme ve sıralama pencerede (eski program gibi) yapılır; model hazır listeyi gösterir."""

    def __init__(self, pencere):
        super().__init__(pencere)
        self.pencere = pencere
        self.rows = []  # [(iş_id, d), ...]

    def rowCount(self, parent=QtCore.QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=QtCore.QModelIndex()):
        return 0 if parent.isValid() else len(ek.TV_COLS)

    def veri_ata(self, rows):
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()

    def satir_bul(self, iid):
        for n, (i, _) in enumerate(self.rows):
            if i == iid:
                return n
        return -1

    def flags(self, index):
        f = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
        if index.isValid() and ek.TV_COLS[index.column()] not in DUZENLENEMEZ:
            f |= Qt.ItemFlag.ItemIsEditable
        return f

    def data(self, index, rol=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        i, d = self.rows[index.row()]
        k = ek.TV_COLS[index.column()]
        if rol in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole):
            if k == "sira":
                return index.row() + 1
            v = d.get(k, "")
            return "" if v is None else str(v)
        if rol == Qt.ItemDataRole.BackgroundRole:
            if not SATIR_BOYA:
                return None
            r = ek.DURUM_UI.get(d.get("onay", ""))
            return QtGui.QBrush(QtGui.QColor(r)) if r else None
        if rol == Qt.ItemDataRole.ForegroundRole:
            if self.pencere.geciken(d) or d.get("parsel_onay"):
                return QtGui.QBrush(QtGui.QColor(ek.KIRMIZI))
            if not SATIR_BOYA:
                if k == "ada_parsel":
                    return QtGui.QBrush(QtGui.QColor(tema()["VURGU"]))
                if k == "alinan_ucret":
                    return QtGui.QBrush(QtGui.QColor(tema()["YESIL"]))
            return None
        if rol == Qt.ItemDataRole.FontRole and not SATIR_BOYA:
            if k in KALIN_SUTUN:
                return tablo_fontu("yari")
            if MONO_YAZI and mono_sutun_mu(k):
                return tablo_fontu("mono")
            return None
        if rol == Qt.ItemDataRole.TextAlignmentRole:
            return int((Qt.AlignmentFlag.AlignCenter if k in ORTALI
                        else Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter))
        return None

    def headerData(self, bolum, yon, rol=Qt.ItemDataRole.DisplayRole):
        if yon != Qt.Orientation.Horizontal or rol != Qt.ItemDataRole.DisplayRole:
            return None
        k = ek.TV_COLS[bolum]
        ok = ""
        sr = self.pencere.siralama
        if sr and sr[0] == k:
            ok = " ▼" if sr[1] else " ▲"
        return et.tr_buyuk(kolon_baslik(k)) + ok


RENKLI_ALAN = ("islem", "muellif")   # hücre listesinde yazıları renkli gösterilecek alanlar (durum listesi her zaman hap biçimli)


def liste_rengi(metin):
    """Liste değerine kalıcı (her açılışta aynı) bir vurgu rengi verir; kırmızı 'geciken' anlamına geldiği için kullanılmaz."""
    import zlib
    t = tema()
    renkler = [t[k] for k in ("SAYI_MAVI", "SAYI_YESIL", "SAYI_TURUNCU", "SAYI_MOR", "VURGU") if t.get(k)] or [t["VURGU"]]
    return renkler[zlib.crc32(str(metin).encode("utf-8")) % len(renkler)]


class RenkliListeDelegate(QtWidgets.QStyledItemDelegate):
    """Hücre listesi (tamamlayıcı açılır liste) öğelerini renkli çizer: durumlar tablodaki gibi hap, diğerleri renkli yazı."""

    def __init__(self, parent, durum):
        super().__init__(parent)
        self.durum = durum

    def sizeHint(self, option, index):
        s = super().sizeHint(option, index)
        return QtCore.QSize(s.width() + 24, max(s.height(), QtGui.QFontMetrics(option.font).height() + 10))

    def paint(self, p, option, index):
        metin = index.data(Qt.ItemDataRole.DisplayRole)
        if not metin:
            return super().paint(p, option, index)
        opt = QtWidgets.QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        opt.text = ""
        stil = opt.widget.style() if opt.widget else QtWidgets.QApplication.style()
        stil.drawControl(QtWidgets.QStyle.ControlElement.CE_ItemViewItem, opt, p, opt.widget)  # seçim/üzerine gelme zemini
        f = QtGui.QFont(option.font)
        p.save()
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        if self.durum:
            zemin, yazi = et.hap_renkleri(ek.DURUM_UI.get(metin) or tema()["GRI_ZEMIN"], ek.KOYU)
            f.setBold(True)
            f.setPointSizeF(max(7.5, f.pointSizeF() - 1))
            fm = QtGui.QFontMetrics(f)
            h = fm.height() + 6
            genislik = min(fm.horizontalAdvance(metin) + 22, option.rect.width() - 10)
            r = QtCore.QRectF(option.rect.x() + 6, option.rect.center().y() - h / 2, genislik, h)
            p.setFont(f)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QtGui.QColor(zemin))
            p.drawRoundedRect(r, h / 2, h / 2)
            p.setPen(QtGui.QColor(yazi))
            p.drawText(r, int(Qt.AlignmentFlag.AlignCenter), fm.elidedText(metin, Qt.TextElideMode.ElideRight, int(r.width() - 12)))
        else:
            f.setWeight(QtGui.QFont.Weight.DemiBold)
            p.setFont(f)
            p.setPen(QtGui.QColor(liste_rengi(metin)))
            r = option.rect.adjusted(10, 0, -6, 0)
            p.drawText(r, int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft),
                       QtGui.QFontMetrics(f).elidedText(metin, Qt.TextElideMode.ElideRight, r.width()))
        p.restore()


class ListeEditor(QtWidgets.QLineEdit):
    """Tablo hücresinde liste seçimi: kutuya tıklayınca / ▾ simgesine basınca TÜM liste açılır, yazdıkça daralır
    (içinde geçen aranır). Seçilen değer hemen kaydedilir; yeni bir değer yazıp Enter'a basarak da kaydedilebilir."""

    def __init__(self, parent, degerler, bitir, alan=""):
        super().__init__(parent)
        c = QtWidgets.QCompleter(degerler, self)
        c.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        c.setFilterMode(Qt.MatchFlag.MatchContains)
        c.setCompletionMode(QtWidgets.QCompleter.CompletionMode.PopupCompletion)
        c.setMaxVisibleItems(15)
        c.setPopup(QtWidgets.QListView())
        c.popup().setStyleSheet(et.tamamlayici_popup_qss(tema()))
        durum = any(d in ek.DURUM_UI for d in degerler)   # durum listesi (Tescilde bekliyor...) tablodaki gibi hap görünür
        if durum or alan in RENKLI_ALAN:
            c.popup().setItemDelegate(RenkliListeDelegate(c.popup(), durum))
        self.setCompleter(c)
        c.activated.connect(lambda *_: QtCore.QTimer.singleShot(0, bitir))
        ok = self.addAction(self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_ArrowDown),
                            QtWidgets.QLineEdit.ActionPosition.TrailingPosition)
        ok.triggered.connect(self.hepsini_goster)

    def hepsini_goster(self):
        c = self.completer()
        if c is not None:
            c.setCompletionPrefix("")
            c.complete()

    def mousePressEvent(self, e):
        super().mousePressEvent(e)
        if not self.text():
            QtCore.QTimer.singleShot(0, self.hepsini_goster)


class ListeKutu(ListeEditor):
    """Form, Toplu Güncelle ve Fen işlemi penceresindeki seçim kutusu. Tablo hücresinde çalışan liste düzenleyicisiyle aynı
    yapıdadır (kutuya tıklayınca ya da ▾ ile TÜM liste açılır, yazdıkça daralır; listede olmayan yeni değer de yazılabilir).
    Pencereler QComboBox gibi kullanabilsin diye currentText / setEditText / lineEdit / activated sunar."""
    activated = QtCore.Signal(int)

    def __init__(self, degerler):
        super().__init__(None, degerler, lambda: self.activated.emit(0))

    def currentText(self):
        return self.text()

    def setEditText(self, metin):
        self.setText(metin)

    def lineEdit(self):
        return self

    def mousePressEvent(self, e):
        QtWidgets.QLineEdit.mousePressEvent(self, e)
        QtCore.QTimer.singleShot(0, self.hepsini_goster)  # her tıklamada liste açılır

    def keyPressEvent(self, e):
        c = self.completer()
        if e.key() == Qt.Key.Key_Down and c is not None and not c.popup().isVisible():
            self.hepsini_goster()
            return
        super().keyPressEvent(e)


class HucreDelegate(QtWidgets.QStyledItemDelegate):
    """Hücreye çift tıklayınca / F2 ile yerinde düzenleme. Kaydetme işini pencere.kaydet yapar."""

    def __init__(self, pencere):
        super().__init__(pencere)
        self.pencere = pencere
        self.aktif = None

    def createEditor(self, parent, option, index):
        k = ek.TV_COLS[index.column()]
        if k in DUZENLENEMEZ:
            return None
        t = ek.LISTE_ALAN.get(k)
        if t:
            ed = ListeEditor(parent, ek.liste(t), lambda: self._bitir(ed), alan=k)
            QtCore.QTimer.singleShot(0, ed.hepsini_goster)  # düzenleme başlar başlamaz liste açılır
        else:
            ed = QtWidgets.QLineEdit(parent)
        self.aktif = ed
        ed.destroyed.connect(lambda *_: setattr(self, "aktif", None) if self.aktif is ed else None)
        return ed

    def paint(self, p, option, index):
        self._paint_hucre(p, option, index)
        # Fare altındaki satırı hafifçe vurgula: çizimin üstüne çok saydam katman (veri/model değişmez)
        if index.row() == getattr(self.pencere, "_hover_satir", -1) and not (option.state & QtWidgets.QStyle.StateFlag.State_Selected):
            c = QtGui.QColor(tema()["VURGU"])
            c.setAlpha(26)
            p.save()
            p.fillRect(option.rect, c)
            p.restore()

    def _paint_hucre(self, p, option, index):
        k = ek.TV_COLS[index.column()]
        metin = index.data(Qt.ItemDataRole.DisplayRole)
        model = index.model()
        kayit = model.rows[index.row()][1] if hasattr(model, "rows") and index.row() < len(model.rows) else {}
        durum_rengi = ek.DURUM_UI.get(kayit.get("onay", ""))

        # Alternatif tasarımdaki gibi: her satırın en solunda durum rengiyle ince aksan şeridi.
        if index.column() == 0:
            super().paint(p, option, index)
            secili = bool(option.state & QtWidgets.QStyle.StateFlag.State_Selected)
            if secili or durum_rengi:
                p.save()
                p.setPen(Qt.PenStyle.NoPen)
                # Seçili satırda ince parlak mavi gösterge; değilse eskisi gibi durum rengi şeridi
                p.setBrush(QtGui.QColor("#2F8CFF" if secili else durum_rengi))
                p.drawRect(QtCore.QRectF(option.rect.left(), option.rect.top(), 4 if secili else 3, option.rect.height()))
                p.restore()
            return

        if SATIR_BOYA or k != "onay" or not metin:
            return super().paint(p, option, index)

        opt = QtWidgets.QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        opt.text = ""
        stil = opt.widget.style() if opt.widget else QtWidgets.QApplication.style()
        stil.drawControl(QtWidgets.QStyle.ControlElement.CE_ItemViewItem, opt, p, opt.widget)
        t = tema()
        zemin, yazi = et.hap_renkleri(durum_rengi or t["GRI_ZEMIN"], ek.KOYU)
        f = QtGui.QFont(option.font)
        f.setBold(True)
        f.setPointSizeF(max(7.5, f.pointSizeF() - 1))
        fm = QtGui.QFontMetrics(f)
        h = fm.height() + 6
        genislik = min(fm.horizontalAdvance(metin) + 32, option.rect.width() - 10)
        r = QtCore.QRectF(option.rect.x() + 6, option.rect.center().y() - h / 2, genislik, h)
        p.save()
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        p.setFont(f)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QtGui.QColor(zemin))
        p.drawRoundedRect(r, h / 2, h / 2)
        # Rozetin başındaki renkli nokta, satır şeridiyle aynı durum rengini taşır.
        p.setBrush(QtGui.QColor(yazi))
        p.drawEllipse(QtCore.QRectF(r.x() + 8, r.center().y() - 3, 6, 6))
        p.setPen(QtGui.QColor(yazi))
        yazi_alani = QtCore.QRectF(r.x() + 20, r.y(), r.width() - 22, r.height())
        p.drawText(yazi_alani, int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft),
                   fm.elidedText(metin, Qt.TextElideMode.ElideRight, max(0, int(yazi_alani.width() - 4))))
        p.restore()

    def _bitir(self, w):
        try:
            self.commitData.emit(w)
            self.closeEditor.emit(w)
        except RuntimeError:
            pass

    def setEditorData(self, editor, index):
        metin = index.data(Qt.ItemDataRole.EditRole) or ""
        editor.setText(metin)
        editor.selectAll()

    def setModelData(self, editor, model, index):
        metin = editor.text()
        iid = model.rows[index.row()][0]
        k = ek.TV_COLS[index.column()]
        QtCore.QTimer.singleShot(0, lambda: self.pencere.kaydet(iid, k, metin))  # düzenleyici kapandıktan sonra kaydet

    def updateEditorGeometry(self, editor, option, index):
        r = option.rect
        if isinstance(editor, ListeEditor):
            r = QtCore.QRect(r.x(), r.y(), max(r.width(), 170), r.height())
        editor.setGeometry(r)


# ---------------------------------------------------------------- küçük bileşenler
class TakvimDialog(QtWidgets.QDialog):
    """Geçici basit tarih seçici (Takvim penceresi 2. aşamada taşınacak). sonuc: None=iptal, ''=temizle, 'gg.aa.yyyy'."""

    def __init__(self, parent, baslangic=""):
        super().__init__(parent)
        self.setWindowTitle("Tarih seç")
        self.sonuc = None
        v = QtWidgets.QVBoxLayout(self)
        self.tk = QtWidgets.QCalendarWidget()
        self.tk.setGridVisible(True)
        t = ek.tarih_oku(baslangic)
        if t:
            self.tk.setSelectedDate(QtCore.QDate(t.year, t.month, t.day))
        self.tk.activated.connect(lambda *_: self._tamam())
        v.addWidget(self.tk)
        h = QtWidgets.QHBoxLayout()
        for ad, f in (("Tamam", self._tamam), ("Temizle", self._temizle), ("İptal", self.reject)):
            b = QtWidgets.QPushButton(ad)
            b.clicked.connect(f)
            h.addWidget(b)
        v.addLayout(h)

    def _tamam(self):
        self.sonuc = self.tk.selectedDate().toString("dd.MM.yyyy")
        self.accept()

    def _temizle(self):
        self.sonuc = ""
        self.accept()


class AkisDuzeni(QtWidgets.QLayout):
    """Sığmayan öğeleri alt satıra saran düzen (dar/yarım ekranda filtre kutularının üst üste binmesini önler).
    QHBoxLayout yerine kullanılır; addStretch/addSpacing çağrıları zararsızdır (yok sayılır)."""

    def __init__(self, parent=None, bosluk=8):
        super().__init__(parent)
        self._ogeler = []
        self._bosluk = bosluk
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item):
        self._ogeler.append(item)

    def addStretch(self, *_):
        pass

    def addSpacing(self, *_):
        pass

    def count(self):
        return len(self._ogeler)

    def itemAt(self, i):
        return self._ogeler[i] if 0 <= i < len(self._ogeler) else None

    def takeAt(self, i):
        return self._ogeler.pop(i) if 0 <= i < len(self._ogeler) else None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, genislik):
        return self._yerlestir(QtCore.QRect(0, 0, genislik, 0), True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._yerlestir(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        s = QtCore.QSize()
        for o in self._ogeler:
            s = s.expandedTo(o.minimumSize())
        m = self.contentsMargins()
        return s + QtCore.QSize(m.left() + m.right(), m.top() + m.bottom())

    def _yerlestir(self, rect, sadece_olc):
        m = self.contentsMargins()
        e = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        satirlar, mevcut, x, satir_h = [], [], e.x(), 0
        for o in self._ogeler:
            if o.isEmpty():
                continue
            b = o.sizeHint()
            if x + b.width() > e.right() + 1 and mevcut:   # sığmıyor: alt satıra geç
                satirlar.append((mevcut, satir_h))
                mevcut, x, satir_h = [], e.x(), 0
            mevcut.append((o, x, b))
            x += b.width() + self._bosluk
            satir_h = max(satir_h, b.height())
        if mevcut:
            satirlar.append((mevcut, satir_h))
        y = e.y()
        for ogeler, sh in satirlar:
            for o, ox, b in ogeler:
                if not sadece_olc:   # aynı satırdaki etiket, kutu ve düğmeler dikey ortalanır
                    o.setGeometry(QtCore.QRect(QtCore.QPoint(ox, y + (sh - b.height()) // 2), b))
            y += sh + self._bosluk
        return (y - self._bosluk if satirlar else y) - rect.y() + m.bottom()


def cift(*widgetlar, bosluk=6):
    """Etiket + kutu gibi birbirinden ayrılmaması gereken öğeleri tek parça yapar (alt satıra birlikte geçerler)."""
    k = QtWidgets.QWidget()
    h = QtWidgets.QHBoxLayout(k)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(bosluk)
    for w in widgetlar:
        h.addWidget(w)
    return k


def etiket_ustu(ad, widget, nesne_adi=""):
    """Filtre alanlarında etiketi kontrolün üstünde, dikey ve hizalı göster."""
    k = QtWidgets.QWidget()
    if nesne_adi:
        k.setObjectName(nesne_adi)
    v = QtWidgets.QVBoxLayout(k)
    v.setContentsMargins(0, 0, 0, 0)
    v.setSpacing(3)
    etiket = QtWidgets.QLabel(ad)
    etiket.setObjectName("v3AlanEtiketi")
    v.addWidget(etiket)
    v.addWidget(widget)
    return k


class TarihKutu(QtWidgets.QLineEdit):
    tiklandi = QtCore.Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("v3TarihKutu")
        self.setReadOnly(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setPlaceholderText("__.__.____")
        self.setFixedWidth(112)

    def paintEvent(self, e):
        # Tarihi gün / ay / yıl olarak üç ayrı bölümde göster; aradaki ince çizgiler
        # yalnızca görseldir, text() değeri gg.aa.yyyy biçiminde aynen korunur.
        super().paintEvent(e)
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        renk = QtGui.QColor(tema()["KENAR"])
        if self.hasFocus():
            renk = QtGui.QColor(tema()["VURGU"])
        p.setPen(QtGui.QPen(renk, 1))
        r = self.rect()
        for x in (43, 66):
            p.drawLine(x, r.top() + 8, x, r.bottom() - 8)
        p.end()

    def mousePressEvent(self, e):
        super().mousePressEvent(e)
        self.tiklandi.emit()


class AramaliCombo(QtWidgets.QComboBox):
    """Yazdıkça daralan açılır liste (eski AramaliCombobox'ın karşılığı)."""

    def __init__(self, degis, genislik=18):
        super().__init__()
        self.setEditable(True)
        self.setInsertPolicy(QtWidgets.QComboBox.InsertPolicy.NoInsert)
        c = self.completer()
        c.setFilterMode(Qt.MatchFlag.MatchContains)
        c.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        c.setPopup(QtWidgets.QListView())
        c.popup().setStyleSheet(et.tamamlayici_popup_qss(tema()))
        self.setMinimumWidth(genislik * 9)
        self._degis = degis
        self._zaman = QtCore.QTimer(self)
        self._zaman.setSingleShot(True)
        self._zaman.setInterval(300)
        self._zaman.timeout.connect(self._degis)
        self.lineEdit().textEdited.connect(lambda _: self._zaman.start())
        self.lineEdit().returnPressed.connect(self._hemen)
        self.activated.connect(lambda _: self._hemen())

    def _hemen(self):
        self._zaman.stop()
        QtCore.QTimer.singleShot(0, self._degis)  # seçim işlemi bitince filtrele (açık liste ortasında yenileme yapılmaz)


class TarihAraligi(QtWidgets.QWidget):
    def __init__(self, degis):
        super().__init__()
        self.degis = degis
        self.preset = ""
        self.duzen = QtWidgets.QGridLayout(self)
        self.duzen.setContentsMargins(0, 0, 0, 0)
        self.duzen.setHorizontalSpacing(10)
        self.duzen.setVerticalSpacing(3)
        self.alan = QtWidgets.QComboBox()
        self.alan.addItems(list(ek.TARIH_ALANLARI))
        self.alan.setCurrentText("Encümen Tarih")
        self.alan.activated.connect(lambda _: self.degis())
        self.kutu = {}
        self._tarih_alanlari = [("Tarih aralığı", self.alan)]
        for ad in ("Başlangıç", "Bitiş"):
            kt = TarihKutu()
            kt.tiklandi.connect(lambda ad=ad: self._sec(ad))
            self.kutu[ad] = kt
            self._tarih_alanlari.append((ad, kt))
        self.hz = QtWidgets.QComboBox()
        self.hz.addItems(["Bu ay", "Geçen ay", "Son 30 gün", "Bu yıl", "Aralığı temizle"])
        self.hz.setPlaceholderText("Hızlı seç")
        self.hz.setCurrentIndex(-1)
        self.hz.activated.connect(lambda _: self.hizli(self.hz.currentText()))
        self._tarih_alanlari.append(("Hızlı seç", self.hz))
        self.alan.setMinimumWidth(140)
        self.hz.setMinimumWidth(115)
        for kt in self.kutu.values():
            kt.setMinimumWidth(105)
            kt.setMaximumWidth(125)
        # Sütunlar: 0 alan | 1 başlangıç | 2 ayraç | 3 bitiş | 4 hızlı seç (kalanı ana pencere ekler)
        for (ad, widget), col in zip(self._tarih_alanlari, (0, 1, 3, 4)):
            self.duzen.addWidget(etiket_ustu(ad, widget), 0, col)
        ayrac = QtWidgets.QLabel("–")
        ayrac.setObjectName("v3TarihAyrac")
        ayrac.setFixedHeight(32)
        ayrac.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.duzen.addWidget(etiket_ustu(" ", ayrac), 0, 2)

    @property
    def bas(self):
        return self.kutu["Başlangıç"].text()

    @property
    def bit(self):
        return self.kutu["Bitiş"].text()

    def ayarla(self, bas, bit):
        self.kutu["Başlangıç"].setText(bas)
        self.kutu["Bitiş"].setText(bit)

    def _sec(self, ad):
        kt = self.kutu[ad]
        sonuc = sek.takvim_sec(self.window(), kt.text())
        if sonuc is not None:
            kt.setText(sonuc)
            self.preset = ""
            self.degis()

    def hizli(self, secim):
        self.preset = secim if secim in ("Bu ay", "Geçen ay", "Son 30 gün", "Bu yıl") else ""
        bg = datetime.date.today()
        if secim == "Bu ay":
            b, e = bg.replace(day=1), bg.replace(day=calendar.monthrange(bg.year, bg.month)[1])
        elif secim == "Geçen ay":
            e = bg.replace(day=1) - datetime.timedelta(days=1)
            b = e.replace(day=1)
        elif secim == "Son 30 gün":
            b, e = bg - datetime.timedelta(days=30), bg
        elif secim == "Bu yıl":
            b, e = bg.replace(month=1, day=1), bg.replace(month=12, day=31)
        else:
            b = e = None
        self.ayarla(b.strftime("%d.%m.%Y") if b else "", e.strftime("%d.%m.%Y") if e else "")
        self.hz.setCurrentIndex(-1)
        self.degis()

    def temizle(self):
        self.preset = ""
        self.ayarla("", "")

    def uygun(self, d):
        b, e = ek.tarih_oku(self.bas), ek.tarih_oku(self.bit)
        if b or e:
            t = ek.tarih_oku(d[ek.TARIH_ALANLARI[self.alan.currentText()]])
            if not t or (b and t < b) or (e and t > e):
                return False
        return True


class ListeFiltreleri:
    ALANLAR = [("islem", "İşlem"), ("muellif", "Müellif"), ("mahalle", "Mahalle"), ("onay", "Durum")]

    def __init__(self, duzen, degis):
        self.cb, self.vals = {}, {}
        for k, ad in self.ALANLAR:
            cb = AramaliCombo(degis)
            cb.addItem("(Tümü)")
            cb.setEditText("(Tümü)")
            if duzen is not None:
                duzen.addWidget(etiket_ustu(ad, cb))
            self.cb[k] = cb

    def yenile(self):
        for k, cb in self.cb.items():
            v = ek.liste(ek.LISTE_ALAN[k])
            self.vals[k] = set(v)
            yeni = ["(Tümü)"] + v
            if [cb.itemText(i) for i in range(cb.count())] == yeni or cb.view().isVisible():
                continue  # değişmediyse veya liste şu an açıksa dokunma (açık liste kapanmasın)
            metin = cb.currentText()
            cb.blockSignals(True)
            cb.clear()
            cb.addItems(["(Tümü)"] + v)
            cb.setEditText(metin)
            cb.blockSignals(False)

    def temizle(self):
        for cb in self.cb.values():
            cb.setEditText("(Tümü)")

    def aktif(self, k):
        return self.cb[k].currentText().strip() not in ("", "(Tümü)")

    def uygun(self, d):
        """Listeden seçilen değer birebir eşleşir; elle yazılan kısmi metin 'içinde geçen' olarak aranır."""
        for k, cb in self.cb.items():
            v = cb.currentText().strip()
            if v in ("", "(Tümü)"):
                continue
            if v in self.vals.get(k, ()):
                if d[k] != v:
                    return False
            elif ek.tr_lower(v) not in ek.tr_lower(d[k]):
                return False
        return True


KART_IKON = {"mavi": "folder", "yesil": "calendar", "kirmizi": "refresh", "turuncu": "receipt", "mor": "layers"}


class Kart(QtWidgets.QFrame):
    def __init__(self, baslik, tikla, vurgu="mavi"):
        super().__init__()
        self.setObjectName("kart")
        self.setProperty("vurgu", vurgu)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._tikla = tikla
        v = QtWidgets.QVBoxLayout(self)
        v.setContentsMargins(14, 10, 14, 9)
        v.setSpacing(4)
        self.setMinimumHeight(78)
        self.setToolTip(f"{baslik} — ilgili kayıtları görüntülemek için tıklayın")
        self.sayi = QtWidgets.QLabel("–")
        self.sayi.setObjectName("kartSayi")
        self.sayi.setProperty("vurgu", vurgu)
        b = QtWidgets.QLabel(baslik)
        b.setObjectName("kartBaslik")
        b.setWordWrap(True)   # dar pencerede kart başlığı alt satıra geçer, kartlar üst üste binmez
        v.addWidget(self.sayi)
        v.addWidget(b)
        # Sağ üst köşede küçük ikon (yalnızca süs; yerleşimi bozmaması için düzenin dışında konumlanır)
        self._ikon = QtWidgets.QLabel(self)
        self._ikon.setObjectName("kartIkon")
        self._ikon.setFixedSize(34, 34)
        self._ikon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._ikon.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._ikon.setPixmap(v11i.ikon(KART_IKON.get(vurgu, "dashboard"), "#FFFFFF", 20).pixmap(20, 20))
        v11g.kart_efekti(self)   # yumuşak gölge + hover'da hafif yükselme

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._ikon.move(self.width() - self._ikon.width() - 12, 12)

    def mousePressEvent(self, e):
        self._tikla()

    def yaz(self, metin, kirmizi=False):
        self.sayi.setText(metin)
        # Kart zemini dolu renkli olduğu için sayı rengi QSS'ten (beyaz) gelir; tema fark etmeksizin okunur.


class TiklaEtiket(QtWidgets.QLabel):
    tiklandi = QtCore.Signal()

    def mousePressEvent(self, e):
        self.tiklandi.emit()


class AraKutu(QtWidgets.QLineEdit):
    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Escape:
            self.clear()
        else:
            super().keyPressEvent(e)


# ---------------------------------------------------------------- ana pencere
class AnaPencere(QtWidgets.QMainWindow):
    # 3. aşama sekmeleri bu bileşenleri ana pencereden alır (tekrar yazılmasın diye)
    ListeFiltreleriSinif = ListeFiltreleri
    TarihAraligiSinif = TarihAraligi
    AramaliComboSinif = AramaliCombo

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mustafakemalpaşa Belediyesi | İmar ve Şehircilik Müdürlüğü")
        self.resize(1420, 780)
        self.setMinimumSize(820, 560)
        # Windows 11 Mica: yalnızca destekleniyorsa ve ayar kapatılmadıysa (ayar "mica" = 0 ise kapalı). Olmazsa normal zemin.
        self._mica = False
        try:
            if ek.ayar("mica") != "0" and v11g.mica_destekli():
                self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
                self._mica = v11g.mica_uygula(self, et.tema_koyu_mu(ek.ayar("tema_adi") or "kadastro"))
                if not self._mica:
                    self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        except Exception:
            self._mica = False
        self.son = None
        self.siralama = None
        self.gizli = 0
        self.gecik_say = 0
        self.undo = []
        self.pk = {}
        self._sessiz = False
        self._buyut = False
        self._parsel_proc = None
        self._parsel_imza = None
        self._parsel_log = ""
        self._gen = {k: VARSAYILAN_GENISLIK.get(k, 105) for k in ek.TV_COLS}
        self._gen_yukleniyor = False

        kayitli = ek.ayar("tema_adi")  # kayıtlı tema varsa koru; yeni kurulum Kadastro ile başlar
        tema_ata(kayitli if kayitli in et.TEMALAR else ("koyu" if ek.ayar("tema") == "koyu" else "kadastro"))
        try:
            ek.punto_ata(int(ek.ayar("yazi_boyut") or 10))
        except ValueError:
            pass

        for d in (ek.BASE, getattr(sys, "_MEIPASS", ek.BASE)):
            yol = os.path.join(d, "encumen.ico")
            if os.path.exists(yol):
                self.setWindowIcon(QtGui.QIcon(yol))
                break

        self._yuk_zaman = QtCore.QTimer(self)
        self._yuk_zaman.setSingleShot(True)
        self._yuk_zaman.timeout.connect(lambda: self.load(hizli=True))  # arama kutusu: yalnızca süzme
        self._bildir_zaman = QtCore.QTimer(self)
        self._bildir_zaman.setSingleShot(True)
        self._bildir_zaman.timeout.connect(lambda: self.bildirim.setText(""))
        self._esik_zaman = QtCore.QTimer(self)
        self._esik_zaman.setSingleShot(True)
        self._esik_zaman.setInterval(400)
        self._esik_zaman.timeout.connect(self.esik_degisti)
        self._parsel_zaman = QtCore.QTimer(self)
        self._parsel_zaman.setInterval(3000)
        self._parsel_zaman.timeout.connect(self._parsel_izle)

        self._kur()
        self._kisayollar()
        self.tema_uygula()
        self.ayar_yukle()
        self.load()
        # V2 başlangıç ekranı: mevcut Kayıtlar sekmesi ve kısayol indeksleri korunur.
        self.nb.setCurrentIndex(3)  # açılış: Ana Sayfa
        QtCore.QTimer.singleShot(500, self.acilis)

    # ------------------------------------------------ arayüz kurulumu
    def _eylem(self, menu, metin, fonk=None, aktif=True, kutulu=None):
        a = QtGui.QAction(metin if aktif else metin + "   (sonraki aşama)", self)
        # Alternatif temadaki çizgi ikonları; menü metninin anlamına göre eşleştirilir.
        ikon_esleme = (
            (("yedek",), "database"), (("parsel sorgu", "ara"), "search"),
            (("pasif parsel", "katman", "toplu"), "layers"),
            (("liste", "klasör", "dosyayı aç", "kararı aç"), "folder"),
            (("makbuz", "rapor", "yazdır", "pdf"), "receipt"),
            (("csv", "aktar", "indir"), "download"),
            (("sil", "çöp"), "trash"), (("düzenle", "değiştir"), "pencil"),
            (("yenile", "geri al", "geri getir"), "refresh"),
            (("tarih", "takvim"), "calendar"), (("tema", "görünüm", "ekran"), "sun"),
        )
        alt = metin.casefold()
        for kelimeler, anahtar in ikon_esleme:
            if any(k in alt for k in kelimeler):
                a.setIcon(ikon_ata(anahtar, boyut=16))
                a.setProperty("_v11_ikon", anahtar)
                break
        if kutulu is not None:
            a.setCheckable(True)
            a.setChecked(kutulu)
        if aktif and fonk is not None:
            if kutulu is not None:
                a.toggled.connect(lambda _=False, f=fonk: f())
            else:
                a.triggered.connect(lambda _=False, f=fonk: f())
        if not aktif:
            a.setEnabled(False)
            a.setToolTip(YAKINDA)
        menu.addAction(a)
        return a

    def _menu_dugme(self, metin, menu, ikon_adi=None):
        b = QtWidgets.QPushButton(metin)   # QPushButton + menü: yanındaki düğmelerle aynı çerçeve/hover görünümü
        if ikon_adi:
            b.setIcon(ikon_ata(ikon_adi))
            b.setProperty("_v11_ikon", ikon_adi)
            b.setIconSize(QtCore.QSize(14, 14))
        b.setProperty("menuBtn", "1")
        b.setMenu(menu)
        b.setFixedHeight(30)
        b.setMinimumWidth(84)
        return b

    def _dugme(self, metin, fonk, ad="", aktif=True, ikon_adi=None):
        b = QtWidgets.QPushButton(metin)
        if ikon_adi:
            b.setIcon(ikon_ata(ikon_adi))
            b.setProperty("_v11_ikon", ikon_adi)
            b.setIconSize(QtCore.QSize(14, 14))
        if ad:
            b.setObjectName(ad)
        b.setFixedHeight(30)
        if aktif:
            b.clicked.connect(lambda _=False, f=fonk: f())
        else:
            b.setEnabled(False)
            b.setToolTip(YAKINDA)
        return b

    def _kur(self):
        merkez = QtWidgets.QWidget()
        self.setCentralWidget(merkez)
        ana = QtWidgets.QHBoxLayout(merkez)
        ana.setContentsMargins(10, 10, 0, 10)   # sol menü kenarlardan ayrık, yuvarlak panel
        ana.setSpacing(0)

        # --- V3 sol gezinme paneli
        self.v3_sidebar = QtWidgets.QFrame()
        self.v3_sidebar.setObjectName("v3Sidebar")
        self.v3_sidebar.setFixedWidth(238)
        self.v3_sidebar_collapsed = False
        self.v3_sidebar.setStyleSheet(self._v3_sidebar_qss())
        sol = QtWidgets.QVBoxLayout(self.v3_sidebar)
        sol.setContentsMargins(12, 14, 12, 14)
        sol.setSpacing(5)
        self.v3_sidebar_toggle = QtWidgets.QPushButton("☰  Menüyü daralt")
        self.v3_sidebar_toggle.setObjectName("v3SidebarToggle")
        self.v3_sidebar_toggle.setMinimumHeight(36)
        self.v3_sidebar_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.v3_sidebar_toggle.setToolTip("Sol menüyü daralt")
        self.v3_sidebar_toggle.setStyleSheet("""
            QPushButton#v3SidebarToggle { color:#E7EFFD; background:#1C3C68;
                border:1px solid #365782; border-radius:8px; padding:7px 10px;
                text-align:left; font-weight:600; }
            QPushButton#v3SidebarToggle:hover { background:#285486; border-color:#6C91C2; }
        """)
        self.v3_sidebar_toggle.clicked.connect(self._v3_sidebar_toggle)
        sol.addWidget(self.v3_sidebar_toggle)
        sol.addSpacing(8)
        marka = QtWidgets.QLabel("◈  MUSTAFAKEMALPAŞA")
        marka.setObjectName("v3Brand")
        marka_alt = QtWidgets.QLabel("BELEDİYESİ  •  İmar ve Şehircilik Müdürlüğü")
        marka_alt.setObjectName("v3BrandSub")
        sol.addWidget(marka)
        sol.addWidget(marka_alt)
        self.v3_sidebar_brand = marka
        self.v3_sidebar_brand_sub = marka_alt
        self.v3_sidebar_sections = []
        bolum = QtWidgets.QLabel("İŞ VE KAYIT YÖNETİMİ")
        bolum.setObjectName("v3Section")
        sol.addWidget(bolum)
        self.v3_sidebar_sections.append(bolum)
        self.v3_nav_buttons = []
        def v3_nav(metin, hedef, ikon=""):
            b = v11g.NavDugme((ikon + "  " if ikon else "") + metin)   # seçiliyken solunda mavi gösterge çizer
            b.setObjectName("v3Nav")
            b.setCheckable(True)
            b.setProperty("v3FullText", (ikon + "  " if ikon else "") + metin)
            b.setProperty("v3Icon", ikon or "•")
            b.setToolTip(metin)
            b.setMinimumHeight(43)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, h=hedef: self._v3_navigate(h))
            sol.addWidget(b)
            self.v3_nav_buttons.append((b, hedef))
            return b
        v3_nav("Ana Sayfa", 3, "⌂")
        v3_nav("İmar Uygulamaları", 0, "▦")
        bolum2 = QtWidgets.QLabel("SAHA VE PARSEL İŞLEMLERİ")
        bolum2.setObjectName("v3Section")
        sol.addWidget(bolum2)
        self.v3_sidebar_sections.append(bolum2)
        v3_nav("Fen Klasörü", 2, "▣")
        v3_nav("Parsel Sorgu (TKGM)", "parsel", "⌕")
        bolum3 = QtWidgets.QLabel("ANALİZ VE RAPORLAMA")
        bolum3.setObjectName("v3Section")
        sol.addWidget(bolum3)
        self.v3_sidebar_sections.append(bolum3)
        v3_nav("Grafikler ve Raporlar", 1, "▥")
        sol.addStretch(1)
        yedek = QtWidgets.QPushButton("  Yedek Al")
        yedek.setObjectName("v3Backup")
        yedek.setProperty("v3FullText", "  Yedek Al")
        yedek.setToolTip("Yedek Al")
        yedek.setMinimumHeight(40)
        yedek.setCursor(Qt.CursorShape.PointingHandCursor)
        yedek.clicked.connect(self.yedek_simdi)
        sol.addWidget(yedek)
        alt_yazi = QtWidgets.QLabel("Şehrimiz için\nDaha düzenli bir gelecek")
        alt_yazi.setObjectName("v3Footer")
        alt_yazi.setWordWrap(True)
        sol.addWidget(alt_yazi)
        self.v3_sidebar_backup = yedek
        self.v3_sidebar_footer = alt_yazi
        ana.addWidget(self.v3_sidebar)

        sag = QtWidgets.QWidget()
        sag.setObjectName("v3Sag")
        self.v3_sag = sag
        sag_ana = QtWidgets.QVBoxLayout(sag)
        sag_ana.setContentsMargins(0, 0, 0, 0)
        sag_ana.setSpacing(0)
        ana.addWidget(sag, 1)

        # --- üst bant
        bant = QtWidgets.QFrame()
        bant.setObjectName("bant")
        bh = QtWidgets.QHBoxLayout(bant)
        bh.setContentsMargins(18, 10, 8, 10)
        bh.setSpacing(0)
        baslik_kutu = QtWidgets.QVBoxLayout()
        baslik_kutu.setContentsMargins(0, 0, 0, 0)
        baslik_kutu.setSpacing(2)
        l1 = QtWidgets.QLabel("İmar ve Şehircilik Müdürlüğü")
        l1.setObjectName("bantBaslik")
        l1.setContentsMargins(0, 0, 0, 0)
        l2 = QtWidgets.QLabel("Mustafakemalpaşa Belediyesi  •  İş Takip ve Parsel Yönetim Sistemi")
        l2.setObjectName("bantAlt")
        l2.setContentsMargins(2, 0, 0, 0)
        baslik_kutu.addWidget(l1)
        baslik_kutu.addWidget(l2)
        self.bildirim = QtWidgets.QLabel("")
        self.bildirim.setObjectName("bildirim")
        self.tema_dugme = TiklaEtiket()
        self.tema_dugme.setObjectName("temaDugme")
        self.tema_dugme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.tema_dugme.tiklandi.connect(self.tema_degistir)
        bh.addLayout(baslik_kutu)
        bh.addStretch(1)
        self.genel_ara = QtWidgets.QLineEdit()
        self.genel_ara.setObjectName("v3GenelArama")
        self.genel_ara.setPlaceholderText("Genel arama yapın... (Ada/Parsel, Mahalle, İşlem, Karar No)")
        self.genel_ara.setClearButtonEnabled(True)
        self.genel_ara.setMinimumWidth(300)
        self.genel_ara.setMaximumWidth(460)
        self.genel_ara.addAction(ikon_ata("search", boyut=16), QtWidgets.QLineEdit.ActionPosition.LeadingPosition)
        self.genel_ara.returnPressed.connect(self._genel_ara_git)
        bh.addWidget(self.genel_ara, 2)
        bh.addSpacing(12)
        bh.addWidget(self.bildirim)
        bh.addWidget(self.tema_dugme)
        sag_ana.addWidget(bant)

        # --- sekmeler
        self.nb = QtWidgets.QTabWidget()
        kap = QtWidgets.QWidget()
        kap.setContentsMargins(0, 0, 0, 0)
        sag_ana.addWidget(self.nb, 1)
        self.nb.tabBar().hide()
        self.nb.addTab(kap, ikon_ata("building", boyut=17), "Kayıtlar")
        self.grafikler = sek.GrafiklerSekmesi(self)
        self.fen = sek.FenSekmesi(self)
        self.nb.addTab(self.grafikler, ikon_ata("chart", boyut=17), "Grafikler")
        self.nb.addTab(self.fen, ikon_ata("folder", boyut=17), "Fen Klasörü")
        self.anasayfa = v3a.AnaSayfa(self)
        self.nb.addTab(self.anasayfa, "Ana Sayfa")
        self.anasayfa.kolon_baslik = kolon_baslik
        self.nb.currentChanged.connect(self._sekme_degisti)
        self.nb.currentChanged.connect(self._v3_nav_guncelle)
        self.nb.currentChanged.connect(self._sayfa_gecis)

        ana_duzen = QtWidgets.QVBoxLayout(kap)
        ana_duzen.setContentsMargins(12, 8, 12, 8)
        ana_duzen.setSpacing(10)

        # --- sayfa başlığı
        sayfa_baslik = QtWidgets.QHBoxLayout()
        sayfa_baslik.setContentsMargins(2, 0, 2, 0)
        sayfa_baslik.setSpacing(8)
        sayfa_adi = QtWidgets.QLabel("İmar Uygulamaları")
        sayfa_adi.setObjectName("v3PageTitle")
        sayfa_aciklama = QtWidgets.QLabel("İşlemler, kayıt durumları ve tahsilat özeti")
        sayfa_aciklama.setObjectName("v3PageSubtitle")
        sayfa_baslik.addWidget(sayfa_adi)
        sayfa_baslik.addSpacing(10)
        sayfa_baslik.addWidget(sayfa_aciklama)
        sayfa_baslik.addStretch(1)
        ana_duzen.addLayout(sayfa_baslik)

        # --- özet kartları
        kr = QtWidgets.QHBoxLayout()
        self.kartlar = {}
        kr.setSpacing(14)   # kartlar birbirinden ayrı dursun
        for anahtar, baslik, vurgu in (("acik", "Açık işler", "mavi"), ("encumen", "Bu ay encümen", "yesil"),
                                       ("gecik", "Geciken işler", "kirmizi"), ("harc", "Bu ay tahsil edilen harç", "turuncu"),
                                       ("parsel", "Pasif parsel — onay bekliyor", "mor")):
            kt = Kart(baslik, lambda a=anahtar: self.kart_tikla(a), vurgu)
            kr.addWidget(kt, 1)
            self.kartlar[anahtar] = kt
        ana_duzen.addLayout(kr)

        # --- arama + düğmeler + menüler
        satir1 = QtWidgets.QWidget()
        satir1.setObjectName("v3KayitAracCubugu")
        ust = QtWidgets.QHBoxLayout(satir1)
        ust.setContentsMargins(0, 0, 0, 0)
        ust.setSpacing(8)
        self._ust_akisi = ust
        self.ara = AraKutu()
        self.ara.setObjectName("v3KayitArama")
        self.ara.setMinimumHeight(30)
        self.ara.setMinimumWidth(190)
        self.ara.setClearButtonEnabled(True)
        self.ara_ikon_eylem = self.ara.addAction(ikon_ata("search", boyut=16), QtWidgets.QLineEdit.ActionPosition.LeadingPosition)
        self.ara.setPlaceholderText("Kayıtlarda ara...")
        self.ara.textChanged.connect(lambda _: self.load_gecikmeli())
        # Ara alanı: etiket üstte, arama kutusu altında; diğer filtrelerle aynı hizada ve daha okunaklı.
        self._ara_kutu = QtWidgets.QWidget()
        self._ara_kutu.setObjectName("v3KayitAraAlani")
        ara_duzen = QtWidgets.QVBoxLayout(self._ara_kutu)
        ara_duzen.setContentsMargins(0, 0, 0, 0)
        ara_duzen.setSpacing(3)
        ara_etiket = QtWidgets.QLabel("Ara")
        ara_etiket.setObjectName("v3KayitAraEtiket")
        ara_duzen.addWidget(ara_etiket)
        ara_duzen.addWidget(self.ara)
        self._ara_cift = self._ara_kutu   # filtre panelinin ilk öğesi olur (aşağıda)
        ust.addWidget(self._dugme("Yeni", self.yeni, "vurgu", ikon_adi="plus"))
        ust.addWidget(self._dugme("Formda Düzenle", self.duzenle, ikon_adi="pencil"))
        ust.addWidget(self._dugme("Toplu Güncelle", self.toplu, ikon_adi="gear"))
        ust.addWidget(self._dugme("Sil", self.sil, "tehlike", ikon_adi="trash"))
        ust.addWidget(self._dugme("Kararı Aç", lambda: self.ac("karar"), ikon_adi="folder"))
        ust.addWidget(self._dugme("Makbuzu Aç", lambda: self.ac("makbuz"), ikon_adi="receipt"))
        ust.addWidget(self._dugme("EBYS Üstyazı", self.ebys_ustyazi_ac, ikon_adi="file-text"))

        ym = QtWidgets.QMenu(self)
        self._eylem(ym, "Şimdi yedekle", self.yedek_simdi)
        self._eylem(ym, "Yedek klasörünü seç", self.yedek_klasoru_sec)
        self._eylem(ym, "Yedekten geri yükle", self.yedek_geri_yukle)
        ust.addWidget(self._menu_dugme("Yedek", ym, "refresh"))

        vm = QtWidgets.QMenu(self)
        self._eylem(vm, "Son işlemi geri al (Ctrl+Z)", self.geri_al)
        vm.addSeparator()
        self._eylem(vm, "Parsel Sorgu (TKGM)...", self.parsel_sorgu_ac)
        self._eylem(vm, "Pasif Parseller (liste)...", self.pasif_liste_ac)
        self._eylem(vm, "Listeler (mahalle, müellif, işlem, durum)...", self.listeler_ac)
        self._eylem(vm, "CSV Al (Google E-Tablo'dan)...", self.csv_al)
        self._eylem(vm, "CSV Aktar (tüm kayıtlar)...", self.csv_aktar)
        self._eylem(vm, "Dosya klasörleri (isteğe bağlı)...", self.klasorler)
        vm.addSeparator()
        self._eylem(vm, "Son silinenler (geri getir)...", self.silinenler_ac)
        veri_dugme = self._menu_dugme("Veri", vm, "layers")   # görseldeki sıraya uymak için Ekran'dan sonra eklenir

        rm = QtWidgets.QMenu(self)
        self._eylem(rm, "Görünen liste (yazdır / PDF)", self.rapor_liste)
        self._eylem(rm, "Müellife göre harç dökümü (yazdır / PDF)", self.rapor_muellif)
        self._eylem(rm, "Görünen listeyi Excel'e aktar (CSV)", self.excel_aktar)
        rm.addSeparator()
        self._eylem(rm, "Rapor başlığı ve imza ayarları...", self.rapor_ayar_ac)
        ust.addWidget(self._menu_dugme("Raporlar", rm, "chart"))

        em = QtWidgets.QMenu(self)
        tm = em.addMenu("Tema")
        self.tema_grup = QtGui.QActionGroup(self)
        self.tema_grup.setExclusive(True)
        self.tema_eylem = {}
        for k in et.tema_anahtarlari():
            a = QtGui.QAction(et.tema_adi(k), self)
            a.setCheckable(True)
            self.tema_grup.addAction(a)
            a.triggered.connect(lambda _=False, k=k: self.tema_sec(k))
            tm.addAction(a)
            self.tema_eylem[k] = a
        self.detay_eylem = self._eylem(em, "Detay paneli (F3)", self.detay_ac_kapa, kutulu=False)
        em.addSeparator()
        self._eylem(em, "Yazıyı büyüt (Ctrl + tekerlek yukarı  /  Ctrl +)", lambda: self.yazi_boyut(1))
        self._eylem(em, "Yazıyı küçült (Ctrl + tekerlek aşağı  /  Ctrl -)", lambda: self.yazi_boyut(-1))
        self._eylem(em, "Varsayılan yazı boyutu (Ctrl 0)", lambda: self.yazi_boyut(None))
        em.addSeparator()
        sm = em.addMenu("Sütunları göster / gizle")
        self.sutun_eylem = {}
        for k in ek.TV_COLS[1:]:
            self.sutun_eylem[k] = self._eylem(sm, ek.SUTUN_AD.get(k) or ek.LAB.get(k, k), self.sutun_uygula, kutulu=True)
        ust.addWidget(self._menu_dugme("Ekran", em, "monitor"))
        ust.addWidget(veri_dugme)
        ust.addStretch(1)
        arac_kap = QtWidgets.QHBoxLayout()
        arac_kap.setContentsMargins(0, 0, 0, 0)
        arac_kap.setSpacing(10)
        arac_kap.addWidget(satir1, 1)
        self.filtre_dugme = QtWidgets.QPushButton("Filtreler")
        self.filtre_dugme.setObjectName("v3FiltreDugme")
        self.filtre_dugme.setCheckable(True)
        self.filtre_dugme.setChecked(True)
        self.filtre_dugme.setIcon(ikon_ata("filter"))
        self.filtre_dugme.setProperty("_v11_ikon", "filter")
        self.filtre_dugme.setIconSize(QtCore.QSize(14, 14))
        self.filtre_dugme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.filtre_dugme.setToolTip("Filtre panelini aç / kapat (kapalıyken de seçili filtreler çalışmaya devam eder)")
        self.filtre_dugme.toggled.connect(lambda a: self.filtre_panel_degis(a))
        self._filtre_rozet = QtWidgets.QLabel(self.filtre_dugme)   # aktif filtre sayısı rozeti (yalnızca görünüm)
        self._filtre_rozet.setObjectName("v3FiltreRozet")
        self._filtre_rozet.setFixedSize(18, 18)
        self._filtre_rozet.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._filtre_rozet.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._filtre_rozet.hide()

        def _rozet_konumla(e, fd=self.filtre_dugme):
            QtWidgets.QPushButton.resizeEvent(fd, e)
            self._filtre_rozet.move(fd.width() - 24, (fd.height() - 18) // 2)
        self.filtre_dugme.resizeEvent = _rozet_konumla
        arac_kap.addWidget(self.filtre_dugme, 0, Qt.AlignmentFlag.AlignTop)
        ana_duzen.addLayout(arac_kap)

        # --- açılır-kapanır filtre paneli (görünüm + liste filtreleri + tarih aralığı aynı panelde)
        self.filtre_panel = QtWidgets.QFrame()
        self.filtre_panel.setObjectName("v3FiltrePanel")
        self.filtre_panel.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        fp = QtWidgets.QVBoxLayout(self.filtre_panel)
        fp.setContentsMargins(14, 12, 14, 10)
        fp.setSpacing(8)
        ana_duzen.addWidget(self.filtre_panel)

        # --- görünüm + liste filtreleri
        satir2 = QtWidgets.QWidget()
        satir2.setObjectName("v3KayitFiltreCubugu")
        f2 = QtWidgets.QGridLayout(satir2)
        f2.setContentsMargins(0, 0, 0, 0)
        f2.setHorizontalSpacing(10)
        f2.setVerticalSpacing(5)
        self._filtre_akisi = f2
        self.gorunum = QtWidgets.QComboBox()
        self.gorunum.setObjectName("v3KayitGorunum")
        self.gorunum.setMinimumHeight(30)
        self.gorunum.addItems(ek.GORUNUMLER)
        self.gorunum.setMinimumWidth(185)
        self.gorunum.activated.connect(lambda _: self.degis())
        self.lf = ListeFiltreleri(None, self.degis)
        self._filtre_kontrolleri = [
            self._ara_cift,
            etiket_ustu("Görünüm", self.gorunum),
            etiket_ustu("İşlem", self.lf.cb["islem"]),
            etiket_ustu("Müellif", self.lf.cb["muellif"]),
            etiket_ustu("Mahalle", self.lf.cb["mahalle"]),
            etiket_ustu("Durum", self.lf.cb["onay"]),
        ]
        for col, widget in enumerate(self._filtre_kontrolleri):
            f2.addWidget(widget, 0, col)
            f2.setColumnStretch(col, 145 if col == 0 else 100)
        kapat = QtWidgets.QPushButton()
        kapat.setObjectName("v3FiltreKapat")
        kapat.setIcon(ikon_ata("close"))
        kapat.setProperty("_v11_ikon", "close")
        kapat.setIconSize(QtCore.QSize(12, 12))
        kapat.setFixedSize(26, 26)
        kapat.setFlat(True)
        kapat.setCursor(Qt.CursorShape.PointingHandCursor)
        kapat.setToolTip("Filtre panelini kapat")
        kapat.clicked.connect(lambda _=False: self.filtre_panel_degis(False))
        f2.addWidget(kapat, 0, 6, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)
        temizle_dugme = self._dugme("Filtreleri Temizle", self.fil_temizle, ikon_adi="filter")
        self.eksik = QtWidgets.QCheckBox("Dosyası eksik olanlar (✗)")
        self.eksik.setObjectName("v3EksikDosyaFiltresi")
        self.eksik.toggled.connect(lambda _: self.degis())
        self.parsel_f = QtWidgets.QCheckBox("Pasif parsel")
        self.parsel_f.setToolTip("Pasif parsel (onay bekliyor) kayıtlarını filtrele.")
        self.parsel_f.setObjectName("v3PasifParselFiltresi")
        self.parsel_f.toggled.connect(lambda _: self.degis())
        # Temizle düğmesi ve iki onay kutusu tek grup: alt satıra birlikte geçer, kutu tek başına kalmaz
        # Buton ve işaret kutuları tarih satırına ait; filtre satırında boşluk yaratma.
        self._filtre_temizle = temizle_dugme
        fp.addWidget(satir2)

        # --- tarih aralığı + gecikme + kayıtlı filtreler
        self.ta = TarihAraligi(self.degis)
        self.ta.setObjectName("v3KayitTarihFiltreleri")
        self.ta.duzen.setHorizontalSpacing(10)
        self.gecik = QtWidgets.QCheckBox("Geciken işler")
        self.gecik.setObjectName("v3GecikenIsFiltresi")
        self.gecik.toggled.connect(lambda _: self.degis())
        self.esik_kutu = QtWidgets.QSpinBox()
        self.esik_kutu.setObjectName("v3GecikmeEsigi")
        self.esik_kutu.setMinimumHeight(29)
        self.esik_kutu.setRange(1, 365)
        self.esik_kutu.setKeyboardTracking(False)
        try:
            self.esik_kutu.setValue(int(ek.ayar("gecikme_gun") or 30))
        except ValueError:
            self.esik_kutu.setValue(30)
        self.esik_kutu.valueChanged.connect(lambda _: self._esik_zaman.start())
        # Referans görsel düzeni: Eşik | işaret kutuları | Filtreleri Temizle | Parsel Sorgu | Pasif Parseller | Kayıtlı filtreler
        self.esik_kutu.setFixedWidth(72)
        self._filtre_secimleri = cift(self.gecik, self.eksik, self.parsel_f, bosluk=14)
        self._filtre_secimleri.setMinimumHeight(32)
        self.gm = QtWidgets.QMenu(self)
        self.gm.aboutToShow.connect(self.gm_doldur)
        alt_hiza = Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignLeft
        d = self.ta.duzen
        d.addWidget(etiket_ustu("Geciken İşler Eşik (gün)", self.esik_kutu), 0, 5, alt_hiza)
        d.addWidget(self._filtre_secimleri, 0, 6, alt_hiza)
        d.addWidget(self._filtre_temizle, 0, 7, alt_hiza)
        d.addWidget(self._dugme("Parsel Sorgu", self.parsel_sorgu_ac, ikon_adi="map"), 0, 8, alt_hiza)
        d.addWidget(self._dugme("Pasif Parseller", self.pasif_liste_ac, ikon_adi="gear"), 0, 9, alt_hiza)
        d.addWidget(self._menu_dugme("Kayıtlı filtreler", self.gm, "filter"), 0, 10, alt_hiza)
        d.setColumnStretch(11, 1)
        fp.addWidget(self.ta)
        self.filtre_panel_degis(ek.ayar("filtre_panel") != "0", animasyon=False, kaydet=False)   # son durum (varsayılan: açık)

        # --- tablo + detay paneli
        self.model = KayitModel(self)
        self.tablo = QtWidgets.QTableView()
        self.tablo.setObjectName("v3KayitTablosu")
        self.tablo.setModel(self.model)
        self.delegate = HucreDelegate(self)
        self.tablo.setItemDelegate(self.delegate)
        self.tablo.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tablo.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.tablo.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.ExtendedSelection)
        self.tablo.setShowGrid(False)
        self.tablo.setAlternatingRowColors(True)
        self.tablo.setWordWrap(False)
        self.tablo.verticalHeader().setVisible(False)
        self.tablo.setHorizontalScrollMode(QtWidgets.QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.tablo.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollMode.ScrollPerPixel)
        hdr = self.tablo.horizontalHeader()
        hdr.setSectionsClickable(True)
        hdr.setSectionsMovable(False)
        hdr.setStretchLastSection(False)
        hdr.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for k, i in KOLON_NO.items():
            self.tablo.setColumnWidth(i, self._gen[k])
        hdr.sectionResized.connect(self._kolon_boyut)
        hdr.sectionClicked.connect(self.baslik_tikla)
        self.tablo.pressed.connect(self._basildi)
        self.tablo.clicked.connect(self.durum_hizli_secim)
        self.tablo.doubleClicked.connect(self.cift)
        self.tablo.selectionModel().selectionChanged.connect(lambda *_: self.secim_sayisi_guncelle())
        self.tablo.selectionModel().selectionChanged.connect(lambda *_: self.detay_guncelle())
        self.tablo.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tablo.customContextMenuRequested.connect(self.sag)
        self.tablo.viewport().installEventFilter(self)
        self.tablo.viewport().setMouseTracking(True)
        self._hover_satir = -1

        self.menu = QtWidgets.QMenu(self)
        self.menu.setObjectName("v3KayitSagTikMenusu")
        self._eylem(self.menu, "Bu hücreyi düzenle (F2)", self.f2)
        self._eylem(self.menu, "Satırı formda düzenle", self.duzenle)
        self._eylem(self.menu, "Seçili satırları toplu güncelle...", self.toplu)
        self._eylem(self.menu, "Satırı çoğalt (aynı parsele yeni işlem)", self.cogalt)
        self._eylem(self.menu, "Hücreyi / seçili satırları kopyala (Ctrl+C)", self.kopyala)
        self._eylem(self.menu, "Parsel sonucunu onayla (uyarıyı kaldır)", self.parsel_onayla)
        self._eylem(self.menu, "Kararı aç", lambda: self.ac("karar"))
        self._eylem(self.menu, "Makbuzu aç", lambda: self.ac("makbuz"))
        self._eylem(self.menu, "Karar dosyasını seç / değiştir...", lambda: self.dosya_sec("karar"))
        self._eylem(self.menu, "Makbuz dosyasını seç / değiştir...", lambda: self.dosya_sec("makbuz"))
        self._eylem(self.menu, "Satırı sil", self.sil)

        self.detay = QtWidgets.QTextEdit()
        self.detay.setObjectName("v3KayitDetayPanel")
        self.detay.setReadOnly(True)
        self.detay.setMinimumWidth(260)
        self.detay.setMaximumWidth(520)
        self.detay.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.detay.document().setDocumentMargin(14)
        self.detay.setPlaceholderText("Bir kayıt seçtiğinizde ayrıntıları burada görüntülenir.")
        self.bolme = QtWidgets.QSplitter(Qt.Orientation.Horizontal)
        self.bolme.addWidget(self.tablo)
        self.bolme.addWidget(self.detay)
        self.bolme.setStretchFactor(0, 1)
        self.bolme.setStretchFactor(1, 0)
        self.bolme.setSizes([1000, 320])
        self.bolme.setChildrenCollapsible(False)
        self.detay.setVisible(False)
        self.detay_acik = False
        ana_duzen.addWidget(self.bolme, 1)

        # --- durum satırı + renk açıklaması
        durum_satiri = QtWidgets.QHBoxLayout()
        durum_satiri.setSpacing(10)
        self.durum_etiket = QtWidgets.QLabel()
        self.durum_etiket.setObjectName("v3KayitDurumSatiri")
        durum_satiri.addWidget(self.durum_etiket, 1)
        self.secim_durum = QtWidgets.QLabel("0 kayıt seçili")
        self.secim_durum.setObjectName("v3KayitSecimRozeti")
        self.secim_durum.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.secim_durum.setMinimumWidth(112)
        self.secim_durum.setToolTip("Ctrl ile tek tek, Shift ile aralık seçebilirsiniz.")
        durum_satiri.addWidget(self.secim_durum)
        ana_duzen.addLayout(durum_satiri)
        lejant_cerceve = QtWidgets.QFrame()
        lejant_cerceve.setObjectName("v3KayitLejant")
        lg = QtWidgets.QHBoxLayout(lejant_cerceve)
        lg.setContentsMargins(8, 5, 8, 5)
        lg.setSpacing(8)
        lejant_baslik = QtWidgets.QLabel("Durumlar:")
        lejant_baslik.setObjectName("v3KayitLejantBaslik")
        lg.addWidget(lejant_baslik)
        self.lejant = {}
        for ad in ek.DURUM_RENK:
            e = QtWidgets.QLabel(ad)
            e.setObjectName("hap")
            self.lejant[ad] = e
            lg.addWidget(e)
        dosya_legend = QtWidgets.QLabel("Dosya:  ✓ var   ✗ yok   ? klasöre ulaşılamıyor")
        dosya_legend.setObjectName("v3KayitDosyaLejant")
        lg.addWidget(dosya_legend)
        lg.addStretch(1)
        ana_duzen.addWidget(lejant_cerceve)

        self.tablo_yazi_uygula()
        self._v3_nav_guncelle(self.nb.currentIndex())

    def _v3_sidebar_qss(self):
        """Sol menü stili. Mica açıkken zemin yarı saydam olur (arkadaki Mica sızar); değilse düz koyu lacivert."""
        zemin = "rgba(13,35,66,205)" if getattr(self, "_mica", False) else "#0D2342"
        return """
            QFrame#v3Sidebar { background:%s; border:0; border-radius:14px; }
            QLabel#v3Brand { color:#FFFFFF; font-size:15px; font-weight:800; padding:5px 4px 2px; letter-spacing:0.4px; background:transparent; }
            QLabel#v3BrandSub { color:#B9CBE7; font-size:10px; padding:0 4px 16px 4px; background:transparent; }
            QLabel#v3Section { color:#829FC9; font-size:9px; font-weight:800; padding:17px 12px 6px 12px; background:transparent; }
            QPushButton#v3Nav { color:#DCE8FA; background:transparent; border:1px solid transparent;
                border-radius:9px; text-align:left; padding:12px 14px; font-size:11px; font-weight:650; }
            QPushButton#v3Nav:hover { background:rgba(255,255,255,20); border-color:rgba(255,255,255,26); }
            QPushButton#v3Nav:checked { color:#FFFFFF; background:rgba(59,158,255,46); border-color:rgba(59,158,255,70); font-weight:800; }
            QLabel#v3Footer { color:#91A9CB; font-size:10px; padding:12px; background:transparent; }
            QPushButton#v3Backup { color:#FFFFFF; background:rgba(255,255,255,24); border:1px solid rgba(255,255,255,38);
                border-radius:9px; text-align:left; padding:10px 14px; font-size:11px; font-weight:700; }
            QPushButton#v3Backup:hover { background:rgba(255,255,255,46); border-color:rgba(255,255,255,80); }
        """ % zemin

    def _v3_sidebar_toggle(self):
        self.v3_sidebar_collapsed = not self.v3_sidebar_collapsed
        self._v3_sidebar_uygula()

    def _v3_sidebar_uygula(self):
        """Menüyü animasyonla (QPropertyAnimation, OutCubic) daraltır/genişletir. Metinler daralırken animasyon sonunda,
        genişlerken başında değişir; böylece yazılar animasyon sırasında sıkışıp bozuk görünmez."""
        dar = self.v3_sidebar_collapsed
        sb = self.v3_sidebar
        hedef = 76 if dar else 238
        eski = getattr(self, "_v3_sb_anim", None)
        if eski is not None:
            eski.stop()
        if not self.isVisible():   # pencere henüz görünmüyorsa animasyonsuz uygula
            sb.setFixedWidth(hedef)
            self._v3_sidebar_icerik(dar)
            return
        if not dar:
            self._v3_sidebar_icerik(False)
        grup = QtCore.QParallelAnimationGroup(self)
        for ozellik in (b"minimumWidth", b"maximumWidth"):
            an = QtCore.QPropertyAnimation(sb, ozellik, grup)
            an.setDuration(240)
            an.setStartValue(sb.width())
            an.setEndValue(hedef)
            an.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
            grup.addAnimation(an)
        def bitti():
            sb.setFixedWidth(hedef)
            if dar:
                self._v3_sidebar_icerik(True)
        grup.finished.connect(bitti)
        self._v3_sb_anim = grup
        grup.start()

    def _v3_sidebar_icerik(self, dar):
        self.v3_sidebar.layout().setContentsMargins(8 if dar else 12, 14, 8 if dar else 12, 14)
        self.v3_sidebar_toggle.setText("☰" if dar else "☰  Menüyü daralt")
        self.v3_sidebar_toggle.setToolTip("Menüyü genişlet" if dar else "Menüyü daralt")
        self.v3_sidebar_toggle.setStyleSheet("""
            QPushButton#v3SidebarToggle { color:#E7EFFD; background:#1C3C68;
                border:1px solid #365782; border-radius:8px; padding:7px 8px;
                text-align:center; font-weight:700; }
            QPushButton#v3SidebarToggle:hover { background:#285486; border-color:#6C91C2; }
        """)
        self.v3_sidebar_brand.setText("◈" if dar else "◈  MUSTAFAKEMALPAŞA")
        self.v3_sidebar_brand.setAlignment(Qt.AlignmentFlag.AlignCenter if dar else Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.v3_sidebar_brand_sub.setVisible(not dar)
        for bolum in self.v3_sidebar_sections:
            bolum.setVisible(not dar)
        for dugme, _hedef in self.v3_nav_buttons:
            dugme.setText(str(dugme.property("v3Icon")) if dar else str(dugme.property("v3FullText")))
            dugme.setToolTip(str(dugme.property("v3FullText")).split("  ", 1)[-1] if dar else "")
            dugme.setStyleSheet("text-align:center; padding:10px 2px;" if dar else "")
        self.v3_sidebar_backup.setText("↓" if dar else str(self.v3_sidebar_backup.property("v3FullText")))
        self.v3_sidebar_backup.setToolTip("Yedek Al")
        self.v3_sidebar_backup.setStyleSheet("text-align:center; padding:8px 2px;" if dar else "")
        self.v3_sidebar_footer.setVisible(not dar)

    def _v3_navigate(self, hedef):
        if hedef == "parsel":
            self._v3_nav_sec("parsel")
            self.parsel_sorgu_ac()
            return
        self.nb.setCurrentIndex(int(hedef))
        self._v3_nav_guncelle(int(hedef))

    def _v3_nav_sec(self, hedef):
        for dugme, hedef_dugme in getattr(self, "v3_nav_buttons", []):
            dugme.blockSignals(True)
            dugme.setChecked(hedef_dugme == hedef)
            dugme.blockSignals(False)

    def _v3_nav_guncelle(self, indeks):
        self._v3_nav_sec(indeks)

    def _kisayollar(self):
        def ks(tus, fonk, baglam=Qt.ShortcutContext.WindowShortcut, ust=None):
            s = QtGui.QShortcut(QtGui.QKeySequence(tus), ust or self)
            s.setContext(baglam)
            s.activated.connect(fonk)
            return s
        ks("Ctrl+F", lambda: (self.nb.setCurrentIndex(0), self.filtre_panel_degis(True), self.ara.setFocus(), self.ara.selectAll()))
        ks("Ctrl+Z", self.geri_al)
        ks("Ctrl+N", self.yeni)
        ks("F5", lambda: (ek.dosya_cache_temizle(), self.load()))
        ks("F3", lambda: self.detay_eylem.setChecked(not self.detay_eylem.isChecked()))
        for t in ("Ctrl++", "Ctrl+="):
            ks(t, lambda: self.yazi_boyut(1))
        ks("Ctrl+-", lambda: self.yazi_boyut(-1))
        ks("Ctrl+0", lambda: self.yazi_boyut(None))
        ks("F2", self.f2, Qt.ShortcutContext.WidgetShortcut, self.tablo)
        ks("Delete", self.sil, Qt.ShortcutContext.WidgetShortcut, self.tablo)
        ks("Ctrl+C", self.kopyala, Qt.ShortcutContext.WidgetShortcut, self.tablo)

    def eventFilter(self, nesne, olay):
        if nesne is self.tablo.viewport() and olay.type() in (QtCore.QEvent.Type.MouseMove, QtCore.QEvent.Type.Leave):
            self._hover_ata(self.tablo.indexAt(olay.position().toPoint()).row() if olay.type() == QtCore.QEvent.Type.MouseMove else -1)
        if nesne is self.tablo.viewport() and olay.type() == QtCore.QEvent.Type.Wheel:
            if olay.modifiers() & Qt.KeyboardModifier.ControlModifier:
                self.yazi_boyut(1 if olay.angleDelta().y() > 0 else -1)
                return True
        return super().eventFilter(nesne, olay)

    def filtre_sayisi(self):
        """Seçili (etkin) filtre sayısı; yalnızca widget durumlarını okur, filtre mantığı uygun()/load() içinde aynen durur."""
        n = 1 if self.ara.text().strip() else 0
        n += 1 if self.gorunum.currentIndex() > 0 else 0
        n += sum(1 for k in self.lf.cb if self.lf.aktif(k))
        n += 1 if (self.ta.bas or self.ta.bit) else 0
        n += sum(1 for c in (self.eksik, self.parsel_f, self.gecik) if c.isChecked())
        return n

    def filtre_dugme_yaz(self):
        n = self.filtre_sayisi()
        acik = self.filtre_dugme.isChecked()
        self.filtre_dugme.setText("Filtreler (Açık)" if acik else "Filtreler (Kapalı)" + (f" · {n} aktif" if n else ""))
        rozet = getattr(self, "_filtre_rozet", None)
        if rozet is not None:
            rozet.setText(str(n))
            rozet.setVisible(n > 0)

    def filtre_panel_degis(self, ac, animasyon=True, kaydet=True):
        """Filtre panelini QPropertyAnimation ile açar/kapatır. Paneldeki hiçbir kutunun değeri/sinyali değişmez."""
        panel = self.filtre_panel
        self.filtre_dugme.blockSignals(True)
        self.filtre_dugme.setChecked(bool(ac))
        self.filtre_dugme.blockSignals(False)
        self.filtre_dugme_yaz()
        if kaydet:
            ayar_yaz("filtre_panel", "1" if ac else "0")
        eski = getattr(self, "_filtre_anim", None)
        if eski is not None:
            eski.stop()
        SINIRSIZ = 16777215
        if not animasyon or not self.isVisible():
            panel.setMaximumHeight(SINIRSIZ)
            panel.setVisible(bool(ac))
            return
        genislik = panel.width() if panel.width() > 100 else max(300, self.width() - 280)
        tam = max(panel.layout().totalHeightForWidth(genislik), panel.sizeHint().height())
        an = QtCore.QPropertyAnimation(panel, b"maximumHeight", self)
        an.setDuration(220)
        an.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        if ac:
            panel.setMaximumHeight(max(panel.height(), 0) if panel.isVisible() else 0)
            panel.setVisible(True)
            an.setStartValue(panel.maximumHeight())
            an.setEndValue(tam)
            an.finished.connect(lambda: panel.setMaximumHeight(SINIRSIZ))   # açılınca sınır kalkar: dar ekranda satır sarması çalışır
        else:
            an.setStartValue(panel.height())
            an.setEndValue(0)
            def kapandi():
                panel.setVisible(False)
                panel.setMaximumHeight(SINIRSIZ)
            an.finished.connect(kapandi)
        self._filtre_anim = an
        an.start()

    def _hover_ata(self, satir):
        """Fare altındaki satırı kaydeder ve yalnızca eski/yeni satır alanını yeniden çizdirir."""
        if satir == getattr(self, "_hover_satir", -1):
            return
        eski, self._hover_satir = getattr(self, "_hover_satir", -1), satir
        vp = self.tablo.viewport()
        for r in (eski, satir):
            if r >= 0:
                ix = self.model.index(r, 0)
                if ix.isValid():
                    g = self.tablo.visualRect(ix)
                    vp.update(QtCore.QRect(0, g.top(), vp.width(), g.height()))

    def resizeEvent(self, olay):
        super().resizeEvent(olay)
        if not hasattr(self, "_ust_akisi") or not hasattr(self, "_filtre_akisi"):
            return
        genis = self.width() >= 1500
        # Araç ve filtre satırları QHBoxLayout/QGridLayout kullanır; AkisDuzeni
        # olmayan bu düzenlerde _bosluk alanı bulunmaz. Bu nedenle burada
        # yerleşim nesnelerinin iç alanlarına müdahale edilmez.
        if genis != getattr(self, "_v11_genis_mod", None):
            # Stil değişimi yeniden resizeEvent tetikleyebilir. Durumu önce
            # işaretleyerek iç içe çağrıda sonsuz stil güncellemesini önle.
            self._v11_genis_mod = genis
            app = QtWidgets.QApplication.instance()
            if app is not None:
                app.setStyleSheet(qss_yap(tema(), genis))

    def _genel_ara_git(self):
        """Üst arama: metni Kayıtlar sekmesindeki mevcut aramaya aktarır (arama/filtre mantığı aynı kalır)."""
        self.nb.setCurrentIndex(0)
        self.ara.setText(self.genel_ara.text())
        self.ara.setFocus()

    def _sayfa_gecis(self, i):
        """Sayfa değişince hafif belirme animasyonu (pencere görünürken); sayfa açma/navigasyon mantığı değişmez."""
        w = self.nb.widget(i)
        if w is not None and self.isVisible():
            v11g.solma_gecisi(w)

    def _sekme_degisti(self, i):
        if i == 1:
            self.grafikler.ciz_hepsi()
        elif i == 2:
            self.fen.sekme_acildi()

    # ------------------------------------------------ tema ve yazı
    def tema_uygula(self):
        et.ek_renk_uygula(ek, ek.KOYU, TEMA_ANAHTAR)  # sekmelerin okuduğu ek.METIN/KART/VURGU... yeni jetonlara çekilir
        t = tema()
        app = QtWidgets.QApplication.instance()
        app.setPalette(palet_yap(t))
        genis = self.width() >= 1500
        app.setStyleSheet(qss_yap(t, genis))
        self._v11_genis_mod = genis
        v11g.font_ata(app)
        if getattr(self, "_mica", False):   # Mica açıkken sağ alan yarı saydam: arkadaki Mica hafifçe görünür, kartlar/tablolar opak kalır
            c = QtGui.QColor(t["BG"])
            self.v3_sag.setStyleSheet(f"QWidget#v3Sag {{ background: rgba({c.red()},{c.green()},{c.blue()},200); }}")
            self.v3_sidebar.setStyleSheet(self._v3_sidebar_qss())
            v11g.mica_koyu(self, ek.KOYU)
        # Tema değişince mevcut ikonları da yeni metin rengine göre yeniden çiz.
        for w in self.findChildren(QtWidgets.QAbstractButton):
            anahtar = w.property("_v11_ikon")
            if anahtar:
                w.setIcon(ikon_ata(anahtar))
        for a in self.findChildren(QtGui.QAction):
            anahtar = a.property("_v11_ikon")
            if anahtar:
                a.setIcon(ikon_ata(anahtar, boyut=16))
        self.nb.setTabIcon(0, ikon_ata("building", boyut=17))
        self.nb.setTabIcon(1, ikon_ata("chart", boyut=17))
        self.nb.setTabIcon(2, ikon_ata("folder", boyut=17))
        
        self.ara_ikon_eylem.setIcon(ikon_ata("search", boyut=16))
        self.tema_dugme.setText("◐  " + et.tema_adi(TEMA_ANAHTAR))  # tıklayınca sıradaki temaya geçer
        self.tema_dugme.setToolTip("Temayı değiştir (Ekran > Tema ile doğrudan seçebilirsiniz)")
        for k, a in self.tema_eylem.items():
            a.blockSignals(True)
            a.setChecked(k == TEMA_ANAHTAR)
            a.blockSignals(False)
        for ad, e in self.lejant.items():
            zemin, yazi = et.hap_renkleri(ek.DURUM_UI[ad], ek.KOYU)
            e.setStyleSheet(f"background:{zemin}; color:{yazi};")
        self.tablo_yazi_uygula()
        self.model.layoutChanged.emit()
        self.detay_guncelle()
        self.grafikler.ciz_hepsi()
        self.fen.tema_degisti()

    def tema_degistir(self):
        """Bant düğmesi: sıradaki temaya geçer."""
        self.tema_sec(et.sonraki_tema(TEMA_ANAHTAR))

    def tema_sec(self, anahtar):
        self.edit_kapat()
        tema_ata(anahtar)
        ayar_yaz("tema_adi", TEMA_ANAHTAR)
        ayar_yaz("tema", "koyu" if ek.KOYU else "acik")  # eski program açık/koyu ayarını okumaya devam eder
        self.tema_uygula()
        self.kart_guncelle(self.tum_kayitlar())  # kart sayılarının kırmızı rengi temaya göre yenilenir

    def tablo_yazi_uygula(self):
        # V3 okunabilirlik: varsayılan yazıyı ve satır yüksekliğini sıkışık eski
        # tablo ölçülerinden çıkar; kullanıcı Ctrl+/Ctrl- ile yine değiştirebilir.
        n = max(9.5, float(ek.TABLO_PUNTO))
        self.tablo.setFont(et.font_yap(n))
        self.tablo.horizontalHeader().setFont(et.font_yap(max(9.0, round(n * 0.92, 1)), kalin=True, aralik=0.2))
        self.tablo.verticalHeader().setDefaultSectionSize(max(37, round(n * 3.9)))   # ferah satır yüksekliği
        self.tablo.horizontalHeader().setMinimumHeight(38)
        self.tablo.horizontalHeader().setDefaultSectionSize(112)

    def yazi_boyut(self, d):
        self.edit_kapat()
        n = 10 if d is None else max(8, min(20, ek.TABLO_PUNTO + d))
        if n == ek.TABLO_PUNTO:
            return
        ek.punto_ata(n)
        self.tablo_yazi_uygula()
        ayar_yaz("yazi_boyut", str(n))
        self.bildir(f"Tablo yazı boyutu: {n}", 1500)

    def bildir(self, metin, ms=4000):
        self.bildirim.setText(metin)
        self._bildir_zaman.start(ms)

    # ------------------------------------------------ sütunlar, detay paneli, pencere ayarları
    def _kolon_boyut(self, i, eski, yeni):
        if self._gen_yukleniyor or yeni <= 0 or self.tablo.isColumnHidden(i):
            return
        self._gen[ek.TV_COLS[i]] = int(yeni)

    def sutun_uygula(self, kaydet=True):
        self.edit_kapat()
        gor = [k for k in ek.TV_COLS[1:] if self.sutun_eylem[k].isChecked()]
        if not gor:  # hiç sütun kalmasın
            for a in self.sutun_eylem.values():
                a.blockSignals(True)
                a.setChecked(True)
                a.blockSignals(False)
            gor = list(ek.TV_COLS[1:])
        self._gen_yukleniyor = True
        for k, i in KOLON_NO.items():
            self.tablo.setColumnHidden(i, k != "sira" and k not in gor)
            if not self.tablo.isColumnHidden(i):
                self.tablo.setColumnWidth(i, self._gen[k])
        self._gen_yukleniyor = False
        if kaydet:
            ayar_yaz("gizli_sutun", json.dumps([k for k in ek.TV_COLS[1:] if not self.sutun_eylem[k].isChecked()]))

    def detay_ac_kapa(self, kaydet=True):
        self.detay_acik = self.detay_eylem.isChecked()
        self.detay.setVisible(self.detay_acik)
        if self.detay_acik:
            # Paneli pencere genişliğine göre aç; dar ekranlarda tabloya da yeterli alan bırak.
            toplam = max(self.bolme.width(), 620)
            panel = min(420, max(280, int(toplam * 0.34)))
            panel = min(panel, toplam - 340)
            self.bolme.setSizes([toplam - panel, panel])
            self.detay_guncelle()
        if kaydet:
            ayar_yaz("detay", "1" if self.detay_acik else "0")

    def detay_guncelle(self):
        if not getattr(self, "detay_acik", False):
            return
        t = tema()
        sec = self.secili_satirlar()
        renk = lambda k: t.get(k, t["METIN"])
        stil = (
            f"body{{font-family:'Segoe UI',Arial,sans-serif;color:{renk('METIN')};"
            f"background:{renk('KART')};font-size:9pt;}}"
            f".ust{{font-size:15pt;font-weight:700;color:{renk('METIN')};padding-bottom:3px;}}"
            f".alt{{color:{renk('SOLUK')};font-size:9pt;padding-bottom:10px;}}"
            f".bolum{{color:{renk('VURGU')};font-size:9pt;font-weight:700;padding:12px 2px 5px 2px;}}"
            f".alan{{background:{renk('BASLIK')};border:1px solid {renk('KENAR')};"
            f"border-radius:7px;padding:8px;}}"
            f".etiket{{color:{renk('SOLUK')};font-size:8pt;font-weight:600;}}"
            f".deger{{color:{renk('METIN')};font-size:10pt;font-weight:600;padding-top:3px;}}"
            f".durum{{background:{renk('SEC')};color:{renk('VURGU')};padding:5px 9px;"
            f"border-radius:8px;font-weight:700;}}"
            f".bos{{color:{renk('SOLUK')};font-size:10pt;padding:18px 8px;}}"
        )
        h = [f"<html><head><style>{stil}</style></head><body>"]
        if not sec:
            h.append("<div class='ust'>Kayıt ayrıntıları</div>"
                     "<div class='bos'>Ayrıntılarını görüntülemek için tablodan bir kayıt seçin.</div>")
        elif len(sec) > 1:
            h.append(f"<div class='ust'>{len(sec)} kayıt seçili</div>"
                     "<div class='alt'>Seçili kayıtlar üzerinde toplu işlem yapmak için "
                     "‘Toplu Güncelle’ komutunu kullanabilirsiniz.</div>")
            h.append(f"<div class='alan'><span class='etiket'>SEÇİM</span>"
                     f"<div class='deger'>{len(sec)} satır seçildi</div></div>")
        else:
            iid, d = sec[0]

            def deger(k):
                v = d.get(k) if hasattr(d, "get") else d[k]
                return str(v).strip() if v not in (None, "") else "–"

            def alan(k, baslik=None, v=None):
                ad = baslik or ek.LAB.get(k, k.replace("_", " ").title())
                val = deger(k) if v is None else (str(v).strip() or "–")
                return (f"<td width='50%' valign='top'><div class='alan'>"
                        f"<div class='etiket'>{ek.hesc(ad)}</div>"
                        f"<div class='deger'>{ek.hesc(val)}</div></div></td>")

            def bolum(baslik, anahtarlar):
                h.append(f"<div class='bolum'>{ek.hesc(baslik)}</div><table width='100%' cellspacing='5'>")
                for i in range(0, len(anahtarlar), 2):
                    h.append("<tr>")
                    h.append(alan(anahtarlar[i]))
                    h.append(alan(anahtarlar[i + 1]) if i + 1 < len(anahtarlar) else "<td width='50%'></td>")
                    h.append("</tr>")
                h.append("</table>")

            h.append("<div class='ust'>Kayıt ayrıntıları</div>")
            mahalle = deger("mahalle")
            parsel = deger("ada_parsel")
            h.append(f"<div class='alt'>{ek.hesc(mahalle)} · Ada/Parsel: {ek.hesc(parsel)}</div>")
            durum = deger("onay")
            if durum != "–":
                h.append(f"<p><span class='durum'>{ek.hesc(durum)}</span></p>")

            bolum("İŞLEM BİLGİLERİ", ["mahalle", "ada_parsel", "islem", "muellif",
                                     "encumen_tarihi", "karar_no", "karar_tarihi"])
            bolum("ÜCRET VE ÖDEME", ["alinan_ucret", "makbuz_tarihi", "makbuz_no"])
            bolum("SÜREÇ VE BELGELER", ["onay", "bekleme", "karar_ok", "makbuz_ok"])

            aciklama = deger("aciklama")
            h.append("<div class='bolum'>AÇIKLAMALAR</div>"
                     f"<div class='alan'><div class='deger' style='font-weight:400'>{ek.hesc(aciklama)}</div></div>")

            pk = self.pk.get(iid)
            if pk:
                h.append("<div class='bolum'>TKGM PARSEL BİLGİLERİ</div><table width='100%' cellspacing='5'><tr>")
                tk = [
                    ("Parsel durumu", d["parsel_durum"]),
                    ("Sorgulanan parsel", pk["parsel_no"]),
                    ("Alan / nitelik", f"{pk['alan'] or '–'} m² · {pk['nitelik'] or '–'}"),
                    ("Yeni aktif parseller", d["parsel_yeni"]),
                    ("TKGM açıklaması", pk["aciklama"]),
                    ("Son kontrol", (pk["son_kontrol"] or "").replace("T", " ")[:16]),
                ]
                for i, (ad, val) in enumerate(tk):
                    h.append("<td width='50%' valign='top'><div class='alan'>"
                             f"<div class='etiket'>{ek.hesc(ad)}</div>"
                             f"<div class='deger'>{ek.hesc(str(val or '–'))}</div></div></td>")
                    if i % 2 == 1 and i < len(tk) - 1:
                        h.append("</tr><tr>")
                if len(tk) % 2:
                    h.append("<td width='50%'></td>")
                h.append("</tr></table>")
        h.append("</body></html>")
        self.detay.setHtml("".join(h))

    def ayar_kaydet(self):
        zoom = self.isMaximized()
        ayar_yaz("pencere_durum", "zoomed" if zoom else "normal")
        if not zoom:
            g = self.geometry()
            ayar_yaz("pencere", f"{g.width()}x{g.height()}+{g.x()}+{g.y()}")
        ayar_yaz("sutunlar", json.dumps({c: int(self._gen[c]) for c in ek.TV_COLS}))

    def ayar_yukle(self):
        try:
            m = re.match(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)$", ek.ayar("pencere"))
            if m:
                w, h, x, y = map(int, m.groups())
                ekran = QtGui.QGuiApplication.primaryScreen().geometry()
                sw, sh = ekran.width(), ekran.height()
                w, h = min(w, sw), min(h, sh)
                x, y = min(max(x, 0), max(sw - w, 0)), min(max(y, 0), max(sh - h - 40, 0))
                self.setGeometry(x, y, w, h)
            for c, w in json.loads(ek.ayar("sutunlar") or "{}").items():
                if c in self._gen and isinstance(w, int) and 20 <= w <= 900:
                    self._gen[c] = w
        except Exception:
            pass
        try:
            gizli = json.loads(ek.ayar("gizli_sutun") or "[]")
            for k, a in self.sutun_eylem.items():
                a.blockSignals(True)
                a.setChecked(k not in gizli)
                a.blockSignals(False)
        except Exception:
            pass
        self.sutun_uygula(kaydet=False)
        try:
            self.detay_eylem.blockSignals(True)
            self.detay_eylem.setChecked(ek.ayar("detay") == "1")
            self.detay_eylem.blockSignals(False)
            self.detay_ac_kapa(kaydet=False)
        except Exception:
            pass
        try:
            self._buyut = ek.ayar("pencere_durum") == "zoomed"
        except Exception:
            pass

    def closeEvent(self, e):
        self.edit_kapat()
        try:
            self.ayar_kaydet()
        except Exception:
            pass
        try:
            yedekle_hepsi()
        except Exception:
            pass
        e.accept()

    # ------------------------------------------------ liste / filtre / sıralama
    def degis(self):
        if not self._sessiz:
            self.load(hizli=True)

    def load_gecikmeli(self, ms=250):
        if not self._sessiz:
            self._yuk_zaman.start(ms)

    def fil_yenile(self):
        self.lf.yenile()
        self.grafikler.glf.yenile()

    def filtre_sifirla(self):
        self._sessiz = True
        try:
            self.lf.temizle()
            self.ta.temizle()
            self.gorunum.setCurrentText(ek.GORUNUMLER[0])
            self.eksik.setChecked(False)
            self.gecik.setChecked(False)
            self.parsel_f.setChecked(False)
            self.ara.setText("")
        finally:
            self._sessiz = False

    def fil_temizle(self):
        self.filtre_sifirla()
        self.load()

    def esik(self):
        return max(self.esik_kutu.value(), 0)

    def esik_degisti(self):
        ayar_yaz("gecikme_gun", str(self.esik()))
        self.load()

    def geciken(self, d):
        b = d.get("bekleme")
        return bool(b) and int(b) > self.esik()

    def uygun(self, d, gorunum=True):
        if not self.lf.uygun(d) or not self.ta.uygun(d):
            return False
        g = self.gorunum.currentText()
        if gorunum and not self.lf.aktif("onay"):  # Durum seçilmişse o seçim geçerli
            if g == ek.GORUNUMLER[0] and ek.arsiv_mi(d["onay"]):
                return False
            if g == ek.GORUNUMLER[2] and not ek.arsiv_mi(d["onay"]):
                return False
            if g == ek.GORUNUMLER[3] and ek.tescil_takibi_disinda_mi(d["onay"]):
                return False
        if self.eksik.isChecked() and "✗" not in (d["karar_ok"], d["makbuz_ok"]):
            return False
        if self.gecik.isChecked() and not self.geciken(d):
            return False
        if self.parsel_f.isChecked() and not d.get("parsel_onay"):
            return False
        n = ek.tr_lower(self.ara.text().strip())
        return not n or n in ek.tr_lower(" ".join(d[k] for k in ek.KEYS))

    def tum_kayitlar(self):
        idx = {tur: ek.dosya_indeksi(ek.ayar(tur + "_klasor")) for tur in ("karar", "makbuz")}
        sonuc, onb, bugun = [], {}, datetime.date.today()
        self.pk = pk = ek.parsel_kontrol_oku()
        oto = ek.parsel_otomatik_onay(pk)
        if oto:
            self.bildir(f"{oto} pasif parsel uyarısı onaylandı (iş 'Tescillendi' olduğu için)")
        for r in ek.q(f"SELECT id,{','.join(ek.KEYS)},durum_tarihi FROM kayit ORDER BY id"):
            d = dict(zip(ek.KEYS, [x or "" for x in r[1:-1]]))
            d["durum_tarihi"] = r[-1] or ""
            d["bekleme"] = ek.bekleme_gun(d, bugun)
            d.update(ek.parsel_gosterim(pk.get(r[0])))
            d["karar_ok"] = ek.dosya_isaret("karar", d, idx["karar"], onb)
            d["makbuz_ok"] = ek.dosya_isaret("makbuz", d, idx["makbuz"], onb)
            sonuc.append((r[0], d))
        return sonuc

    def load(self, hizli=False):
        """Veriyi yeniler; model sıfırlansa da seçili kayıt kimliklerini korur."""
        # Model reseti seçimi düşürür. Önce seçili kayıtların kimliklerini ve odaktaki satırı sakla.
        secili_ids = self.sel_ids() if hasattr(self, "model") else []
        odak_iid = None
        if hasattr(self, "tablo") and self.tablo.currentIndex().isValid():
            rr = self.tablo.currentIndex().row()
            if 0 <= rr < len(self.model.rows):
                odak_iid = self.model.rows[rr][0]
        kaydirma = self.tablo.verticalScrollBar().value() if hasattr(self, "tablo") else 0

        self.edit_kapat()
        onbellek = getattr(self, "_tum_onbellek", None)
        hizli = bool(hizli and onbellek is not None)
        if not hizli:
            self.fil_yenile()
            onbellek = self._tum_onbellek = self.tum_kayitlar()
        tum = onbellek
        rows = [r for r in tum if self.uygun(r[1])]
        self.gecik_say = sum(1 for _, d in rows if self.geciken(d))
        self.gizli = 0
        if self.gorunum.currentText() == ek.GORUNUMLER[0] and not self.lf.aktif("onay"):
            self.gizli = sum(1 for _, d in tum if ek.arsiv_mi(d["onay"]) and self.uygun(d, False))
        if self.siralama:
            k, ters = self.siralama
            dolu = [r for r in rows if r[1][k]]
            bos = [r for r in rows if not r[1][k]]
            dolu.sort(key=lambda r: ek.sort_key(k, r[1][k]), reverse=ters)
            rows = dolu + bos

        self.model.veri_ata(rows)

        # Aynı kayıt hâlâ görünüyorsa seçimini geri yükle; sıralama değiştiyse yeni yerine odaklan.
        sm = self.tablo.selectionModel()
        blocker = QtCore.QSignalBlocker(sm)
        for iid in secili_ids:
            rr = self.model.satir_bul(iid)
            if rr >= 0:
                sm.select(self.model.index(rr, 0),
                          QtCore.QItemSelectionModel.SelectionFlag.Select |
                          QtCore.QItemSelectionModel.SelectionFlag.Rows)
        hedef = odak_iid if odak_iid in secili_ids else (secili_ids[0] if secili_ids else None)
        hedef_satir = self.model.satir_bul(hedef) if hedef is not None else -1
        if hedef_satir >= 0:
            ix = self.model.index(hedef_satir, 0)
            self.tablo.setCurrentIndex(ix)
            self.tablo.scrollTo(ix, QtWidgets.QAbstractItemView.ScrollHint.PositionAtCenter)
        else:
            self.tablo.verticalScrollBar().setValue(kaydirma)
        del blocker

        self.secim_sayisi_guncelle()
        self.model.headerDataChanged.emit(Qt.Orientation.Horizontal, 0, len(ek.TV_COLS) - 1)
        self.durum_guncelle()
        if hizli:
            self.detay_guncelle()
            return
        self.kart_guncelle(tum)
        self.detay_guncelle()
        self.grafikler.guncelle(tum)
        try:
            ek.fen_senkronla()
        except Exception:
            pass
        if self.nb.currentIndex() == 2:
            self.fen.sekme_acildi()

    def yenile_koru(self, iid=None):
        self.load()
        if iid:
            r = self.model.satir_bul(iid)
            if r >= 0:
                ix = self.model.index(r, 0)
                self.tablo.selectRow(r)
                self.tablo.setCurrentIndex(ix)
                self.tablo.scrollTo(ix, QtWidgets.QAbstractItemView.ScrollHint.PositionAtCenter)

    def secim_sayisi_guncelle(self):
        """Ana kayıt tablosundaki çoklu seçimi daima görünür bir sayaçla bildir."""
        if not hasattr(self, "secim_durum"):
            return
        adet = len(self.secili_satirlar())
        self.secim_durum.setText(f"{adet} kayıt seçili")
        self.secim_durum.setProperty("secimVar", adet > 0)
        self.secim_durum.style().unpolish(self.secim_durum)
        self.secim_durum.style().polish(self.secim_durum)
        self.secim_durum.setToolTip(
            "Seçili kayıtlar için Toplu Güncelle veya sağ tık menüsünü kullanabilirsiniz."
            if adet else "Ctrl ile tek tek, Shift ile aralık seçin. Çoklu işlem için Toplu Güncelle'yi kullanın."
        )

    def durum_guncelle(self):
        if hasattr(self, "filtre_dugme"):
            self.filtre_dugme_yaz()
        toplam = sum(ek.para(d["alinan_ucret"]) for _, d in self.model.rows)
        gz = f"    ·  {self.gizli} arşiv iş gizli (Görünüm: Tümü ile görürsünüz)" if self.gizli else ""
        gc = f"    ·  ⚠ {self.gecik_say} geciken iş" if self.gecik_say else ""
        self.durum_etiket.setText(f"{len(self.model.rows)} kayıt    Toplam Alınan Ücret: {ek.para_yaz(toplam)}{gz}{gc}    "
                                  "(Çift tıkla: hücre düzenle · Ctrl/Shift ile çoklu seçim → Toplu Güncelle · başlığa tıkla: sırala)")

    def baslik_tikla(self, i):
        k = ek.TV_COLS[i]
        if k == "sira":
            self.siralama = None
            self.load(hizli=True)
        elif k in SIRALANABILIR:
            if self.siralama and self.siralama[0] == k:
                self.siralama = (k, not self.siralama[1])
            else:
                self.siralama = (k, False)
            self.load(hizli=True)

    def kart_guncelle(self, tum):
        bg = datetime.date.today()
        acik = encumen = gecik = parsel = 0
        harc = 0.0
        for _, d in tum:
            if not ek.arsiv_mi(d["onay"]):
                acik += 1
            t = ek.tarih_oku(d["encumen_tarihi"])
            if t and (t.year, t.month) == (bg.year, bg.month):
                encumen += 1
            if self.geciken(d):
                gecik += 1
            if d.get("parsel_onay"):
                parsel += 1
            t = ek.tarih_oku(d["makbuz_tarihi"])
            if ek.harc_tahsil_edildi_mi(d.get("onay")) and t and (t.year, t.month) == (bg.year, bg.month):
                harc += ek.para(d["alinan_ucret"])
        self.kartlar["acik"].yaz(str(acik))
        self.kartlar["encumen"].yaz(str(encumen))
        self.kartlar["gecik"].yaz(str(gecik), bool(gecik))
        self.kartlar["harc"].yaz(ek.para_yaz(harc, 0))
        self.kartlar["parsel"].yaz(str(parsel), bool(parsel))
        self.anasayfa.guncelle(tum, {k: kt.sayi.text() for k, kt in self.kartlar.items()})

    def kart_tikla(self, a):
        self.filtre_sifirla()
        if a in ("encumen", "harc"):
            self._sessiz = True
            self.gorunum.setCurrentText(ek.GORUNUMLER[1])
            self.ta.alan.setCurrentText("Encümen Tarih" if a == "encumen" else "Ödeme Makbuz Tarih")
            self._sessiz = False
            self.ta.hizli("Bu ay")  # listeyi de yeniler
        else:
            self._sessiz = True
            if a == "gecik":
                self.gecik.setChecked(True)
            elif a == "parsel":
                self.parsel_f.setChecked(True)
            self._sessiz = False
            self.load()

    # ------------------------------------------------ kayıtlı filtreler
    def gorunum_al(self):
        return {"gorunum": self.gorunum.currentText(), "lf": {k: cb.currentText() for k, cb in self.lf.cb.items()},
                "alan": self.ta.alan.currentText(), "bas": self.ta.bas, "bit": self.ta.bit, "preset": self.ta.preset,
                "ara": self.ara.text(), "eksik": bool(self.eksik.isChecked()), "gecik": bool(self.gecik.isChecked()),
                "siralama": list(self.siralama) if self.siralama else None}

    def gorunum_uygula(self, v):
        self.filtre_sifirla()
        self._sessiz = True
        try:
            if v.get("gorunum") in ek.GORUNUMLER:
                self.gorunum.setCurrentText(v["gorunum"])
            for k, val in v.get("lf", {}).items():
                if k in self.lf.cb:
                    self.lf.cb[k].setEditText(val)
            if v.get("alan") in ek.TARIH_ALANLARI:
                self.ta.alan.setCurrentText(v["alan"])
            self.ara.setText(v.get("ara", ""))
            self.eksik.setChecked(bool(v.get("eksik")))
            self.gecik.setChecked(bool(v.get("gecik")))
            sr = v.get("siralama")
            self.siralama = tuple(sr) if sr else None
        finally:
            self._sessiz = False
        if v.get("preset"):
            self.ta.hizli(v["preset"])  # "Bu ay" gibi göreli aralıklar her seferinde güncel hesaplanır; listeyi de yeniler
        else:
            self.ta.ayarla(v.get("bas", ""), v.get("bit", ""))
            self.load()

    def gm_doldur(self):
        m = self.gm
        m.clear()
        self._eylem(m, "Geçerli filtreyi kaydet...", self.gorunum_kaydet)
        m.addSeparator()
        for ad, v in ek.BAZI_GORUNUM.items():
            self._eylem(m, ad, lambda v=v: self.gorunum_uygula(v))
        kayitli = sorted(ek.q("SELECT ad, veri FROM gorunum"), key=lambda r: ek.tr_sira(r[0]))
        if kayitli:
            m.addSeparator()
            for ad, veri in kayitli:
                self._eylem(m, ad, lambda veri=veri: self.gorunum_uygula(json.loads(veri)))
            sm = m.addMenu("Kayıtlı filtreyi sil")
            for ad, _ in kayitli:
                self._eylem(sm, ad, lambda ad=ad: self.gorunum_sil(ad))

    def gorunum_kaydet(self):
        ad, tamam = QtWidgets.QInputDialog.getText(self, "Filtreyi kaydet", "Bu filtre kombinasyonuna bir ad verin:")
        if not tamam or not ad.strip():
            return
        ad = ad.strip()
        if ek.q("SELECT 1 FROM gorunum WHERE ad=?", (ad,)) and not self.sor("Kayıtlı filtre", f"“{ad}” adlı filtre zaten var. Üzerine yazılsın mı?"):
            return
        ek.q("INSERT OR REPLACE INTO gorunum VALUES (?,?)", (ad, json.dumps(self.gorunum_al(), ensure_ascii=False)))
        self.bildir(f"Filtre kaydedildi: {ad}")

    def gorunum_sil(self, ad):
        if self.sor("Kayıtlı filtreyi sil", f"“{ad}” silinsin mi?"):
            ek.q("DELETE FROM gorunum WHERE ad=?", (ad,))
            self.bildir(f"Filtre silindi: {ad}")

    # ------------------------------------------------ mesaj kutuları
    def bilgi(self, baslik, metin):
        QtWidgets.QMessageBox.information(self, baslik, metin)

    def uyari(self, baslik, metin):
        QtWidgets.QMessageBox.warning(self, baslik, metin)

    def hata(self, baslik, metin):
        QtWidgets.QMessageBox.critical(self, baslik, metin)

    def sor(self, baslik, metin):
        B = QtWidgets.QMessageBox.StandardButton
        return QtWidgets.QMessageBox.question(self, baslik, metin, B.Yes | B.No, B.No) == B.Yes

    # ------------------------------------------------ geri alma
    def undo_push(self, ad, onceki, silinme=None):
        self.undo.append({"ad": ad, "onceki": onceki, "silinme": silinme})
        del self.undo[:-50]

    def undo_onceki(self, ad, ids):
        self.undo_push(ad, ek.kayit_snapshot(ids))

    def undo_ekle(self, ad, yeni_ids):
        self.undo_push(ad, {i: None for i in yeni_ids})

    def undo_temizle(self):
        self.undo.clear()

    def geri_al(self):
        if not self.undo:
            self.bildir("Geri alınacak işlem yok")
            return
        e = self.undo.pop()
        ek.undo_uygula(e)
        self.yenile_koru()
        self.bildir("Geri alındı: " + e["ad"])

    # ------------------------------------------------ seçim, hücre düzenleme
    def secili_satirlar(self):
        sat = sorted({i.row() for i in self.tablo.selectionModel().selectedRows()})
        return [self.model.rows[r] for r in sat if r < len(self.model.rows)]

    def sel_ids(self):
        return [i for i, _ in self.secili_satirlar()]

    def sec(self):
        x = self.sel_ids()
        if not x:
            self.bilgi("Uyarı", "Önce bir satır seçin.")
            return None
        if len(x) > 1:
            self.bilgi("Uyarı", "Bu işlem için tek bir satır seçin.")
            return None
        return x[0]

    def ebys_ustyazi_ac(self):
        """Seçili satırdaki kayıttan, durumuna bakmadan EBYS aktarım kodu üretir."""
        iid = self.sec()
        if iid is None:
            return
        satirlar = ek.q(f"SELECT {','.join(ek.KEYS)} FROM kayit WHERE id=?", (iid,))
        if not satirlar:
            self.bilgi("EBYS Üstyazı", "Seçilen kayıt bulunamadı. Listeyi yenileyip tekrar deneyin.")
            return
        kayit = dict(zip(ek.KEYS, [v or "" for v in satirlar[0]]))
        try:
            parseller = ek.parselleri_coz(kayit.get("ada_parsel", ""))
            pencere = eu.UstyaziDialog(self, kayit, iid, parseller)
        except ValueError as ex:
            self.bilgi("EBYS Üstyazı", str(ex))
            return
        pencere.exec()

    def _basildi(self, index):
        self.edit_kapat()
        if index.isValid():
            self.son = (self.model.rows[index.row()][0], ek.TV_COLS[index.column()])

    def durum_hizli_secim(self, index):
        """Liste hücrelerine tek tıklamayla seçim açar; mahalle ve müellifte klavyeli arama sunar."""
        if not index.isValid():
            return
        alan = ek.TV_COLS[index.column()]
        tur = ek.LISTE_ALAN.get(alan)
        if not tur:
            return
        iid = self.model.rows[index.row()][0]
        konum = self.tablo.viewport().mapToGlobal(self.tablo.visualRect(index).bottomLeft())

        # Mahalle ve müellif için büyük yazılı, klavye ile kullanılabilen arama menüsü.
        if alan in ("mahalle", "muellif"):
            menu = QtWidgets.QMenu(self)
            menu.setMinimumWidth(390)
            govde = QtWidgets.QWidget(menu)
            duzen = QtWidgets.QVBoxLayout(govde)
            duzen.setContentsMargins(10, 10, 10, 10)
            duzen.setSpacing(8)

            arama = QtWidgets.QLineEdit(govde)
            arama.setClearButtonEnabled(True)
            arama.setPlaceholderText(
                "Mahalle ara..." if alan == "mahalle" else "Müellif adı veya soyadı yaz..."
            )
            arama.setMinimumHeight(40)
            yazi = QtGui.QFont(arama.font())
            yazi.setPointSize(11)
            arama.setFont(yazi)

            liste = QtWidgets.QListWidget(govde)
            liste.setMinimumWidth(360)
            liste.setMinimumHeight(230)
            liste.setMaximumHeight(360)
            liste.setUniformItemSizes(True)
            liste.setSpacing(2)
            liste.setFont(yazi)
            liste.setStyleSheet(
                "QListWidget::item { min-height: 30px; padding: 5px 8px; }"
                "QListWidget::item:selected { background: palette(highlight); color: palette(highlighted-text); }"
            )
            liste.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            bilgi = QtWidgets.QLabel(govde)
            bilgi.setFont(yazi)
            bilgi.setStyleSheet("color: palette(mid); padding-left: 3px;")
            duzen.addWidget(arama)
            duzen.addWidget(liste)
            duzen.addWidget(bilgi)

            secim = {"deger": None}
            # ek.tr_sira Türk alfabesini (C-Ç-D, G-Ğ, I-İ, S-Ş, O-Ö, U-Ü) doğru sıralar.
            degerler = sorted(
                dict.fromkeys(str(x).strip() for x in ek.liste(tur) if str(x).strip()),
                key=ek.tr_sira
            )
            # Müelliflerde toplam iş sayısı değil, son 90 kaydın azalan ağırlıklı kullanımı esas alınır.
            if alan == "muellif":
                degerler = ek.muellif_oncelik_sirasi(degerler)

            def sonuclari_goster(metin=""):
                aranan = ek.tr_lower(metin.strip())
                liste.clear()
                bulunan = [x for x in degerler if aranan in ek.tr_lower(x)]
                for deger in bulunan:
                    liste.addItem(deger)
                bilgi.setText(
                    f"{len(bulunan)} mahalle" if alan == "mahalle" and not aranan
                    else f"{len(bulunan)} müellif" if alan == "muellif" and not aranan
                    else f"{len(bulunan)} sonuç" if bulunan
                    else "Eşleşen kayıt bulunamadı"
                )
                if bulunan:
                    liste.setCurrentRow(0)

            def secimi_yap(item=None):
                if item is None:
                    item = liste.currentItem()
                if item is not None:
                    secim["deger"] = item.text()
                    menu.close()

            class AramaKlavye(QtCore.QObject):
                def eventFilter(self, watched, event):
                    if event.type() != QtCore.QEvent.Type.KeyPress:
                        return False
                    tus = event.key()
                    if watched is arama:
                        if tus in (Qt.Key.Key_Down, Qt.Key.Key_Up):
                            adet = liste.count()
                            if adet:
                                satir = liste.currentRow()
                                if satir < 0:
                                    satir = 0
                                else:
                                    satir = max(0, min(adet - 1, satir + (1 if tus == Qt.Key.Key_Down else -1)))
                                liste.setCurrentRow(satir)
                                liste.scrollToItem(liste.currentItem())
                            return True
                        if tus in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                            secimi_yap()
                            return True
                        if tus == Qt.Key.Key_Escape:
                            menu.close()
                            return True
                    elif watched is liste:
                        if tus in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                            secimi_yap()
                            return True
                        if tus == Qt.Key.Key_Escape:
                            menu.close()
                            return True
                    return False

            klavye = AramaKlavye(menu)
            arama.installEventFilter(klavye)
            liste.installEventFilter(klavye)
            arama.textChanged.connect(sonuclari_goster)
            liste.itemClicked.connect(secimi_yap)
            liste.itemActivated.connect(secimi_yap)
            sonuclari_goster()
            widget_eylem = QtWidgets.QWidgetAction(menu)
            widget_eylem.setDefaultWidget(govde)
            menu.addAction(widget_eylem)
            menu.aboutToShow.connect(lambda: QtCore.QTimer.singleShot(0, arama.setFocus))
            menu.exec(konum)
            if secim["deger"] is not None:
                self.kaydet(iid, alan, secim["deger"])
            return

        # İşlem ve Onay Durumu mevcut seçim menüsünü kullanmaya devam eder.
        menu = QtWidgets.QMenu(self)
        for deger in ek.liste(tur):
            eylem = menu.addAction(deger)
            eylem.setData(deger)
            if alan == "onay":
                eylem.setIcon(self._durum_ikonu(ek.DURUM_UI.get(deger, "#808080")))
        secilen = menu.exec(konum)
        if secilen is not None:
            self.kaydet(iid, alan, secilen.data())

    @staticmethod
    def _durum_ikonu(renk):
        pix = QtGui.QPixmap(12, 12)
        pix.fill(QtCore.Qt.GlobalColor.transparent)
        painter = QtGui.QPainter(pix)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        painter.setBrush(QtGui.QColor(renk))
        painter.setPen(QtGui.QPen(QtGui.QColor("#777777"), 1))
        painter.drawEllipse(1, 1, 10, 10)
        painter.end()
        return QtGui.QIcon(pix)

    def sag(self, poz):
        index = self.tablo.indexAt(poz)
        if not index.isValid():
            return
        self.son = (self.model.rows[index.row()][0], ek.TV_COLS[index.column()])
        if not self.tablo.selectionModel().isRowSelected(index.row(), QtCore.QModelIndex()):
            self.tablo.selectRow(index.row())
        self.menu.exec(self.tablo.viewport().mapToGlobal(poz))

    def cift(self, index):
        if not index.isValid():
            return
        iid, k = self.model.rows[index.row()][0], ek.TV_COLS[index.column()]
        self.son = (iid, k)
        self.tablo.selectRow(index.row())
        if k in ek.LISTE_ALAN:
            return  # Liste alanları tek tıklamayla açılan seçim menüsünden değiştirilir.
        if k in ("karar_no", "karar_ok"):
            self.ac("karar")
        elif k in ("makbuz_no", "makbuz_ok"):
            self.ac("makbuz")
        else:
            QtCore.QTimer.singleShot(50, lambda: self.hucre(iid, k))

    def f2(self):
        if self.son and self.model.satir_bul(self.son[0]) >= 0:
            self.hucre(*self.son)
        else:
            self.bilgi("Uyarı", "Önce bir hücreye tıklayın.")

    def edit_kapat(self):
        w = self.delegate.aktif if hasattr(self, "delegate") else None
        if w is not None:
            self.delegate.aktif = None
            try:
                self.delegate.closeEditor.emit(w, QtWidgets.QAbstractItemDelegate.EndEditHint.RevertModelCache)
            except RuntimeError:
                pass

    def hucre(self, iid, k):
        self.edit_kapat()
        if k in DUZENLENEMEZ:
            return
        r = self.model.satir_bul(iid)
        if r < 0:
            return
        if k in ek.DATES:  # tarih hücreleri takvimle düzenlenir (eski programdaki gibi)
            s = sek.takvim_sec(self, self.model.rows[r][1].get(k, ""), ek.DATES[k])
            if s is not None:
                self.kaydet(iid, k, s)
            return
        index = self.model.index(r, KOLON_NO[k])
        self.tablo.setCurrentIndex(index)
        self.tablo.edit(index)

    def kaydet(self, iid, k, v):
        iid = int(iid)
        v = (ek.para_bicim(v) if k == "alinan_ucret" else
             (ek.tarih_bicim(v) if k in ek.DATES else (ek.islem_kanon(v) if k == "islem" else v.strip())))
        r = self.model.satir_bul(iid)
        d = self.model.rows[r][1] if r >= 0 else None
        tum = getattr(self, "_tum_onbellek", None)
        onbellek_kaydi = next((x[1] for x in tum or [] if x[0] == iid), None)
        if d is None:
            d = onbellek_kaydi
        eski = (d or {}).get(k, "")
        if eski == v:
            return

        self.undo_onceki("Hücre düzenleme: " + ek.LAB.get(k, k), [iid])

        # Tek UPDATE: durum tarihi ve alan aynı veritabanı işleminde kaydedilir.
        if k == "onay":
            ek.q(f"UPDATE kayit SET {k}=?, durum_tarihi=? WHERE id=?", (v, ek.bugun_str(), iid))
        else:
            ek.q(f"UPDATE kayit SET {k}=? WHERE id=?", (v, iid))

        # Ekran ve önbellek güncellenir; tüm veritabanı ve dosya indeksleri yeniden okunmaz.
        hedefler = [x[1] for x in tum or [] if x[0] == iid]
        if d is not None and all(d is not x for x in hedefler):
            hedefler.append(d)
        for kayit in hedefler:
            kayit[k] = v
            if k == "onay":
                kayit["durum_tarihi"] = ek.bugun_str()
                kayit["bekleme"] = ek.bekleme_gun(kayit, datetime.date.today())
            if k in ("karar_no", "makbuz_no"):
                tur = k[:-3]
                yol = kayit.get(tur + "_dosya", "")
                kayit[tur + "_ok"] = ek.dosya_isaret(
                    tur, {tur + "_no": v, tur + "_dosya": yol},
                    ek.dosya_indeksi(ek.ayar(tur + "_klasor")))

        t = ek.LISTE_ALAN.get(k)
        if t and v:
            ek.q("INSERT OR IGNORE INTO liste VALUES (?,?)", (t, v))
            self.fil_yenile()

        # Sadece filtreyi/sıralamayı etkileyen değişikliklerde listeyi önbellekten yeniden süz.
        siralama_degisti = bool(self.siralama and self.siralama[0] == k)
        if k == "onay" or t or siralama_degisti:
            self.load(hizli=True)
        elif r >= 0:
            self.model.dataChanged.emit(
                self.model.index(r, 0), self.model.index(r, len(ek.TV_COLS) - 1))

        # Kartlar ve ana sayfa her hücre düzenlemesinde değil, ilgili alan değişince güncellensin.
        kart_etkileyen = {"onay", "encumen_tarihi", "makbuz_tarihi", "alinan_ucret", "parsel_onay"}
        if tum is not None and k in kart_etkileyen:
            self.kart_guncelle(tum)
        if iid in self.sel_ids():
            self.detay_guncelle()
        if k == "onay" and tum is not None:
            self.grafikler.guncelle(tum)

    # ------------------------------------------------ 2. aşama pencereleri
    def liste_combo(self, tur):
        """Formlardaki seçim kutusu (tıklayınca liste açılır, yazdıkça daralır). Değerler 'liste' tablosundan gelir."""
        return ListeKutu(ek.liste(tur))

    def takvim_sec(self, ust, metin=""):
        """None: iptal, '': temizle, 'gg.aa.yyyy': seçilen tarih."""
        return sek.takvim_sec(ust, metin)

    def zincir_detay(self, k):
        """Fen ve Pasif Parseller ekranlarından kayıtlı TKGM detaylarını açar."""
        # Fen kaydı zincir özetini tutar; geometri ve ham parsel yanıtı parsel_kayitlari.db'dedir.
        # Aynı kayıt bulunduğunda Parsel Sorgu'nun tam detay penceresini kullan (Özet/Harita/Hareketler/Grafik).
        try:
            import sqlite3
            import parsel_sorgu_modulu as ps

            z = ek.zincir_coz(k.get("zincir"))
            kok_no = (z or {}).get("kok", {}).get("no") or k.get("parsel_no") or ""
            adaylar = []
            for a, p in (k.get("eski") or []):
                adaylar.append(ps.parsel_kimligi(a, p))
            if kok_no and kok_no not in adaylar:
                adaylar.insert(0, kok_no)

            satir = None
            if os.path.exists(str(ps.DB_PATH)):
                con = sqlite3.connect(str(ps.DB_PATH), timeout=8)
                con.row_factory = sqlite3.Row
                try:
                    bulunanlar = []
                    if k.get("work_id"):
                        try:
                            bulunanlar = con.execute(
                                "SELECT DISTINCT p.* FROM parcels p "
                                "JOIN is_parsel_bag b ON p.il=b.il AND p.ilce=b.ilce AND "
                                "p.mahalle=b.mahalle AND p.ada=b.ada AND p.parsel=b.parsel "
                                "WHERE b.work_id=? ORDER BY p.updated DESC",
                                (k["work_id"],)
                            ).fetchall()
                        except sqlite3.Error:
                            bulunanlar = []
                    if not bulunanlar and kok_no:
                        if "/" in str(kok_no):
                            ada, parsel = str(kok_no).split("/", 1)
                        else:
                            ada, parsel = "0", str(kok_no)
                        bulunanlar = con.execute(
                            "SELECT * FROM parcels WHERE ada=? AND parsel=? "
                            "AND (mahalle=? OR tkgm_mahalle=?) ORDER BY updated DESC",
                            (ada, parsel, k.get("mahalle") or "", k.get("mahalle") or "")
                        ).fetchall()
                    if not bulunanlar and adaylar:
                        for no in adaylar:
                            if "/" in str(no):
                                ada, parsel = str(no).split("/", 1)
                            else:
                                ada, parsel = "0", str(no)
                            bulunanlar = con.execute(
                                "SELECT * FROM parcels WHERE ada=? AND parsel=? "
                                "AND (mahalle=? OR tkgm_mahalle=?) ORDER BY updated DESC",
                                (ada, parsel, k.get("mahalle") or "", k.get("mahalle") or "")
                            ).fetchall()
                            if bulunanlar:
                                break
                    if bulunanlar:
                        if kok_no:
                            satir = next((dict(x) for x in bulunanlar
                                          if ps.parsel_kimligi(x["ada"], x["parsel"]) == kok_no), None)
                        if satir is None:
                            satir = dict(bulunanlar[0])
                finally:
                    con.close()

            if satir and not k.get("manuel_duzeltme"):
                ilgili = [ps.parsel_kimligi(a, p) for a, p in (k.get("eski") or [])]
                ps.Detay(self, satir, ilgili=ilgili).exec()
                return
            # Elle düzeltilmiş Fen kaydı varsa ham TKGM hareket penceresini açma;
            # aşağıdaki Fen detay penceresi düzeltilmiş eski/yeni listelerinden grafik kurar.
        except Exception as ex:
            # Tam TKGM kaydı yoksa veya eski bir Fen girdisiyse mevcut Fen detayını açmaya devam et.
            try:
                self.bildir(f"TKGM harita verisi bulunamadı; kayıtlı Fen detayları açılıyor ({ex})", 5000)
            except Exception:
                pass
        sek.ZincirDetay(self, k).exec()

    def sec_idler(self, idler):
        self.tablo.clearSelection()
        for i in idler:
            r = self.model.satir_bul(i)
            if r >= 0:
                self.tablo.selectionModel().select(
                    self.model.index(r, 0), QtCore.QItemSelectionModel.SelectionFlag.Select | QtCore.QItemSelectionModel.SelectionFlag.Rows)

    def yeni(self):
        self.edit_kapat()
        pen.Form(self).exec()

    def duzenle(self):
        i = self.sec()
        if i:
            pen.Form(self, i).exec()

    def cogalt(self):
        """Seçili satırdan yeni kayıt: yalnızca mahalle, ada/parsel ve müellif taşınır; diğer alanlar boş gelir."""
        i = self.sec()
        if i:
            pen.Form(self, kopya=i).exec()

    def toplu(self):
        ids = self.sel_ids()
        if not ids:
            self.bilgi("Uyarı", "Önce satırları seçin (Ctrl veya Shift tuşuyla birden çok satır seçebilirsiniz).")
            return
        pen.TopluGuncelle(self, ids).exec()

    def listeler_ac(self):
        pen.Listeler(self).exec()

    def silinenler_ac(self):
        pen.Silinenler(self).exec()

    def pasif_liste_ac(self):
        pen.PasifListe(self).exec()

    def rapor_ayar_ac(self):
        pen.RaporAyar(self).exec()

    def kopyala(self):
        sec = self.secili_satirlar()
        if not sec:
            return
        if len(sec) == 1 and self.son and self.son[0] == sec[0][0]:
            k = self.son[1]
            d = sec[0][1]
            metin = d.get(k)
            if metin is None:
                metin = str(self.model.data(self.model.index(self.model.satir_bul(sec[0][0]), KOLON_NO[k])) or "")
            metin = str(metin)
        else:  # birden çok satır: Excel'e yapıştırılabilir (sekmeyle ayrılmış)
            metin = "\n".join("\t".join(d[k] for k in ek.SHOWN) for _, d in sec)
        QtWidgets.QApplication.clipboard().setText(metin)

    # ------------------------------------------------ satır işlemleri
    def sil(self):
        ids = self.sel_ids()
        if not ids:
            self.bilgi("Uyarı", "Önce silinecek satır(lar)ı seçin.")
            return
        msg = ("Kayıt silinsin mi?" if len(ids) == 1 else f"{len(ids)} kayıt silinsin mi?") + \
            "\n\n(Veri > Son silinenler bölümünden 90 gün içinde geri getirebilirsiniz.)"
        if self.sor("Sil", msg):
            snap = ek.kayit_snapshot(ids)
            zaman = pen.kayit_sil_idli(ids)  # eski numarayı da saklar (geri getirmede TKGM bağlantısı korunur)
            self.undo_push(f"Silme ({len(ids)} kayıt)", snap, zaman)
            self.load()

    def parsel_onay_kaldir(self, ids):
        """Onaylanan pasif parsel veya Yola terk alan azalması kaydındaki işi Tescillendi yapar."""
        n = 0
        for i in ids:
            if (self.pk.get(i) or {}).get("onay"):
                ek.q("UPDATE parsel_kontrol SET onay_bekliyor=0 WHERE work_id=?", (i,))
                ek.q("UPDATE kayit SET onay='Tescillendi', durum_tarihi=? WHERE id=?",
                     (ek.bugun_str(), i))
                n += 1
        self.load()
        return n

    def parsel_onayla(self):
        """Pasif parseli onaylar; bağlı işin durumunu Tescillendi yapar."""
        ids = self.sel_ids()
        if not ids:
            self.bilgi("Uyarı", "Önce satır(lar)ı seçin.")
            return
        n = self.parsel_onay_kaldir(ids)
        self.bildir(f"{n} kayıt için parsel uyarısı kaldırıldı" if n else "Seçili kayıtlarda onay bekleyen parsel uyarısı yok")

    def ok_yenile(self, iid, tur):
        r = self.model.satir_bul(iid)
        if r >= 0:
            x = ek.q(f"SELECT {tur}_no,{tur}_dosya FROM kayit WHERE id=?", (iid,))[0]
            self.model.rows[r][1][tur + "_ok"] = ek.dosya_isaret(
                tur, {tur + "_no": x[0] or "", tur + "_dosya": x[1] or ""}, ek.dosya_indeksi(ek.ayar(tur + "_klasor")))
            self.model.dataChanged.emit(self.model.index(r, 0), self.model.index(r, len(ek.TV_COLS) - 1))

    def dosya_sec_dialog(self, tur):
        """Karar ve makbuz için ayrı ayrı son seçilen klasörü hatırlar. Dosyayı yüklemez, yolunu döndürür."""
        ad = "Karar" if tur == "karar" else "Makbuz (dekont)"
        baslangic = ""
        for k in (f"son_{tur}_klasoru", f"{tur}_klasor"):
            d = ek.ayar(k)
            if d and os.path.isdir(d):
                baslangic = d
                break
        p, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, f"{ad} dosyasını seçin (PDF veya resim)", baslangic,
            "PDF ve resimler (*.pdf *.jpg *.jpeg *.png *.tif *.tiff);;Tüm dosyalar (*.*)")
        if not p:
            return ""
        p = os.path.normpath(p)
        ayar_yaz(f"son_{tur}_klasoru", os.path.dirname(p))
        return p

    def dosya_sec(self, tur, i=None):
        """Dosyayı yüklemez; yalnızca seçilen dosyanın yolunu kayda işler."""
        i = i or self.sec()
        if not i:
            return None
        p = self.dosya_sec_dialog(tur)
        if not p:
            return None
        self.undo_onceki("Dosya yolu seçimi", [i])
        if tur == "makbuz":
            mevcut = ek.q("SELECT onay FROM kayit WHERE id=?", (i,))
            durum = ek.tr_lower((mevcut[0][0] if mevcut else "") or "").strip()
            if durum in ("", "ödeme bekleniyor"):
                ek.q("UPDATE kayit SET makbuz_dosya=?, onay='Ödeme Alındı', durum_tarihi=? WHERE id=?",
                     (p, ek.bugun_str(), i))
            else:
                ek.q("UPDATE kayit SET makbuz_dosya=? WHERE id=?", (p, i))
        else:
            ek.q(f"UPDATE kayit SET {tur}_dosya=? WHERE id=?", (p, i))
        ek.dosya_cache_temizle()
        self.ok_yenile(i, tur)
        if tur == "makbuz":
            # Makbuz seçimi veritabanını günceller. hizli=True eski _tum_onbellek
            # listesini kullandığı için yeni dosya yolu ve otomatik ödeme durumu
            # ekranda görünmüyordu; burada veriyi DB'den yeniden okuyarak yenile.
            self.load()
        return p

    def ac(self, tur):
        i = self.sec()
        if not i:
            return
        ad = "Karar" if tur == "karar" else "Makbuz"
        no, dosya = ek.q(f"SELECT {tur}_no,{tur}_dosya FROM kayit WHERE id=?", (i,))[0]
        no, dosya = no or "", dosya or ""
        p = dosya if dosya and os.path.exists(dosya) else ek.find_file(ek.ayar(tur + "_klasor"), no)
        if p:
            ek.open_file(p)
            return
        if dosya:
            mesaj = f"Kayıtlı dosya bulunamadı (taşınmış, silinmiş veya ağa ulaşılamıyor olabilir):\n{dosya}\n\nYeni dosya seçmek ister misiniz?"
        else:
            mesaj = (f"Bu kayıt için {ad.lower()} dosyası tanımlı değil.\n\nŞimdi bir dosya seçmek ister misiniz? "
                     "(Dosya yüklenmez, sadece yolu kaydedilir.)")
        if self.sor(f"{ad} dosyası", mesaj):
            yeni = self.dosya_sec(tur, i)
            if yeni:
                ek.open_file(yeni)

    def klasorler(self):
        for tur, ad in [("karar", "Karar dosyalarının klasörü"), ("makbuz", "Makbuz dosyalarının klasörü")]:
            self.bilgi("Klasör (isteğe bağlı)", ad + " seçilecek.\nBu ayar yalnızca dosya yolu elle seçilmemiş kayıtlar için, "
                       "dosya adı karar/makbuz numarasıyla (ör. 599.pdf) eşleşirse kullanılır.")
            p = QtWidgets.QFileDialog.getExistingDirectory(self, ad)
            if p:
                ayar_yaz(tur + "_klasor", p)
        ek.dosya_cache_temizle()
        self.load()

    # ------------------------------------------------ rapor, CSV
    def gorunen(self):
        tum = dict(self.tum_kayitlar())
        return [tum[i] for i, _ in self.model.rows if i in tum]

    def filtre_ozeti(self):
        p = ["Görünüm: " + self.gorunum.currentText()]
        for k, ad in ListeFiltreleri.ALANLAR:
            if self.lf.aktif(k):
                p.append(f"{ad}: {self.lf.cb[k].currentText()}")
        b, e = self.ta.bas, self.ta.bit
        if b or e:
            p.append(f"{self.ta.alan.currentText()}: {b or '...'} - {e or '...'}")
        if self.ara.text().strip():
            p.append(f"Arama: {self.ara.text().strip()}")
        if self.eksik.isChecked():
            p.append("Dosyası eksik olanlar")
        if self.gecik.isChecked():
            p.append(f"Geciken işler (>{self.esik()} gün)")
        return " | ".join(p) + "   —   Düzenlenme: " + datetime.datetime.now().strftime("%d.%m.%Y %H:%M")

    def rapor_liste(self):
        sat = self.gorunen()
        if not sat:
            self.bilgi("Rapor", "Listede kayıt yok.")
            return
        ek.rapor_ac(ek.rapor_sayfasi("İmar Uygulamaları - Kayıt Listesi", self.filtre_ozeti(), ek.liste_html(sat)))

    def rapor_muellif(self):
        sat = self.gorunen()
        if not sat:
            self.bilgi("Rapor", "Listede kayıt yok.")
            return
        ek.rapor_ac(ek.rapor_sayfasi("Müellife Göre Harç Dökümü", self.filtre_ozeti(), ek.muellif_html(sat)))

    def excel_aktar(self):
        sat = self.gorunen()
        if not sat:
            self.bilgi("Rapor", "Listede kayıt yok.")
            return
        p, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Excel'e aktar", "", "Excel'de açılır (CSV) (*.csv)")
        if p:
            if not p.lower().endswith(".csv"):
                p += ".csv"
            with open(p, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f, delimiter=";")
                w.writerow(["Sıra"] + [ek.LAB[k] for k in ek.SHOWN] + [ek.LAB["bekleme"], ek.LAB["parsel_durum"], ek.LAB["parsel_yeni"]])
                for n, d in enumerate(sat, 1):
                    w.writerow([n] + [d[k] for k in ek.SHOWN] + [d["bekleme"], d["parsel_durum"], d["parsel_yeni"]])
            self.bilgi("Tamam", f"{len(sat)} kayıt aktarıldı:\n{p}")

    def csv_aktar(self):
        p, _ = QtWidgets.QFileDialog.getSaveFileName(self, "CSV Aktar", "", "CSV (*.csv)")
        if p:
            if not p.lower().endswith(".csv"):
                p += ".csv"
            with open(p, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f, delimiter=";")
                w.writerow([ek.LAB[k] for k in ek.KEYS])
                w.writerows(ek.q(f"SELECT {','.join(ek.KEYS)} FROM kayit ORDER BY id"))

    def csv_al(self):
        p, _ = QtWidgets.QFileDialog.getOpenFileName(self, "CSV Al", "", "CSV (*.csv)")
        if not p:
            return
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
        idx = {}
        for i, h in enumerate(rows[0] if rows else []):
            k = ek.HDR.get(ek.tr_lower(ek.temiz(h)))
            if k and k not in idx:
                idx[k] = i
        if "mahalle" not in idx:
            self.hata("Hata", "Başlık satırı bulunamadı (MAHALLE sütunu yok).")
            return
        if ek.q("SELECT 1 FROM kayit LIMIT 1") and self.sor(
                "CSV Al", "Mevcut kayıtlar silinip dosyadaki kayıtlar yeniden yüklensin mi?\n(Hayır: mevcut kayıtlara eklenir)"):
            pen.kayit_sil_idli([r[0] for r in ek.q("SELECT id FROM kayit")])
        n = 0
        for r in rows[1:]:
            d = {k: (ek.temiz(r[i]) if i < len(r) else "") for k, i in idx.items()}
            if d.get("alinan_ucret"):
                d["alinan_ucret"] = ek.para_bicim(d["alinan_ucret"])
            for dk in ek.DATES:
                if d.get(dk):
                    d[dk] = ek.tarih_bicim(d[dk])
            if not any(d.values()):
                continue
            ek.q(f"INSERT INTO kayit ({','.join(d)}) VALUES ({','.join('?' * len(d))})", list(d.values()))
            for tur in ek.LT:
                if d.get(tur):
                    ek.q("INSERT OR IGNORE INTO liste VALUES (?,?)", (tur, d[tur]))
            n += 1
        g = ek.benzer_gruplar("islem", "islem", True)
        if g:
            ek.benzer_uygula("islem", "islem", g)
        self.undo_temizle()
        self.load()
        self.bilgi("Tamam", f"{n} kayıt aktarıldı." + (f"\n{len(g)} yinelenen işlem adı birleştirildi." if g else ""))

    # ------------------------------------------------ yedek
    def acilis(self):
        self.acilis_yedek()
        if not ek.ayar("ucret_bicim_v1"):  # eski kayıtlardaki ücretleri bir kez tek biçime çevir
            n = 0
            for i, u in ek.q("SELECT id, alinan_ucret FROM kayit"):
                yeni = ek.para_bicim(u or "")
                if yeni != (u or ""):
                    ek.q("UPDATE kayit SET alinan_ucret=? WHERE id=?", (yeni, i))
                    n += 1
            ayar_yaz("ucret_bicim_v1", "1")
            if n:
                self.load()
                self.bilgi("Ücret biçimi", f"{n} kaydın alınan ücreti tek biçime (9.500,00 ₺) çevrildi.")
        if not ek.ayar("tarih_bicim_v1"):  # eski kayıtlardaki tarihleri bir kez tek biçime çevir
            n = bozuk = 0
            sut = list(ek.DATES) + ["durum_tarihi"]
            for r in ek.q(f"SELECT id,{','.join(sut)} FROM kayit"):
                eski = [x or "" for x in r[1:]]
                yeni = [ek.tarih_bicim(x) for x in eski]
                bozuk += sum(1 for x in yeni if x and not ek.tarih_oku(x))
                if yeni != eski:
                    ek.q(f"UPDATE kayit SET {','.join(k + '=?' for k in sut)} WHERE id=?", yeni + [r[0]])
                    n += 1
            ayar_yaz("tarih_bicim_v1", "1")
            if n or bozuk:
                self.load()
                msg = f"{n} kaydın tarihleri tek biçime (13.10.2026) çevrildi."
                if bozuk:
                    msg += f"\n\n{bozuk} tarih anlaşılamadığı için olduğu gibi bırakıldı; tabloda gözle kontrol etmenizi öneririm."
                self.bilgi("Tarih biçimi", msg)
        if not ek.ayar("islem_birlestir_v1"):  # yinelenen işlem adlarını bir kez birleştir
            g = ek.benzer_gruplar("islem", "islem", True)
            ayar_yaz("islem_birlestir_v1", "1")
            if g:
                ek.benzer_uygula("islem", "islem", g)
                self.load()
                self.bilgi("İşlem adları", "Yinelenen işlem adları birleştirildi, kayıtlar güncellendi:\n\n" + ek.benzer_ozet(g))

    def acilis_yedek(self):
        kl = ek.yedek_klasor()
        bugun = os.path.join(kl, f"imar_kayitlari_{datetime.date.today():%Y-%m-%d}.db")
        bugun_parsel = os.path.join(kl, f"parsel_kayitlari_{datetime.date.today():%Y-%m-%d}.db")
        parsel_var = os.path.exists(os.path.join(ek.BASE, "parsel_kayitlari.db"))
        if not os.path.exists(bugun) or (parsel_var and not os.path.exists(bugun_parsel)):
            try:
                _, _, phata = yedekle_hepsi()
                if phata:
                    self.uyari("Parsel yedeği alınamadı", f"parsel_kayitlari.db yedeği alınamadı:\n{phata}")
            except Exception as ex:
                self.uyari("Yedek alınamadı", f"Otomatik yedek alınamadı:\n{ex}\n\nYedek klasörünü Yedek menüsünden değiştirebilirsiniz.")

    def yedek_simdi(self):
        try:
            yol, pyol, phata = yedekle_hepsi()
            msg = "Yedek alındı:\n" + yol
            if pyol:
                msg += "\n" + pyol
            if phata:
                msg += f"\n\nUyarı: parsel_kayitlari.db yedeği alınamadı:\n{phata}"
            self.bilgi("Yedek", msg)
        except Exception as ex:
            self.hata("Hata", f"Yedek alınamadı:\n{ex}")

    def yedek_klasoru_sec(self):
        p = QtWidgets.QFileDialog.getExistingDirectory(self, "Yedek klasörü (örn. ağdaki bir klasör)", ek.yedek_klasor())
        if p:
            ayar_yaz("yedek_klasor", p)
            self.bilgi("Yedek", "Yedek klasörü ayarlandı:\n" + p)

    def yedek_geri_yukle(self):
        kl = ek.yedek_klasor()
        p, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Geri yüklenecek yedeği seçin", kl if os.path.isdir(kl) else ek.BASE,
                                                     "Veritabanı (*.db)")
        if not p:
            return
        try:
            c = sqlite3.connect(p)
            try:
                c.execute("SELECT COUNT(*) FROM kayit").fetchone()
            finally:
                c.close()
        except Exception:
            self.hata("Hata", "Seçilen dosya geçerli bir kayıt yedeği değil.")
            return
        if not self.sor("Geri yükle", "Şu anki kayıtların yerine seçtiğiniz yedek yüklenecek.\n"
                        "(Mevcut hâliniz önce ayrı bir dosya olarak saklanır.) Devam edilsin mi?"):
            return
        try:
            yedekle_hepsi("geri_yukleme_oncesi_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
            ek.db_kopyala(p, ek.DB)
            ek.init_db()
            pen.silinen_hazirla()
            self.undo_temizle()
            self.load()
            self.bilgi("Tamam", "Yedek geri yüklendi.")
        except Exception as ex:
            self.hata("Hata", f"Geri yükleme başarısız:\n{ex}")

    # ------------------------------------------------ TKGM (Parsel Sorgu) köprüsü
    def parsel_sorgu_ac(self):
        """İş Takip'teki AÇIK işleri parsel sorgu penceresine aktarır; sonuçlar 'parsel_kontrol' tablosuna yazılır.
        Parsel Sorgu penceresi (PySide6) ayrı bir süreçte açılır (parsel_baslat.py)."""
        for modul in ("parsel_sorgu_modulu", "requests", "openpyxl"):
            if importlib.util.find_spec(modul) is None:
                self.hata("Parsel Sorgu", "Parsel Sorgu modülü yüklenemedi.\n\nparsel_sorgu_modulu.py bu programla aynı klasörde "
                          "olmalı ve 'pip install requests openpyxl' ile kütüphaneler kurulu olmalı.\n\nAyrıntı: “" + modul + "” bulunamadı.")
                return
        p = self._parsel_proc
        if p is not None and p.poll() is None:
            self.bildir("Parsel Sorgu penceresi zaten açık (görev çubuğuna bakın)", 5000)
            return
        # Hafif sorgu: tum_kayitlar() kullanılmaz (ağ klasörlerindeki dosyaları taramaz, bu yüzden pencere donmaz)
        kaynak = [(i, mh, ap) for i, mh, ap, onay in ek.q("SELECT id, mahalle, ada_parsel, onay FROM kayit")
                  if not ek.arsiv_mi(onay) and (mh or "").strip() and (ap or "").strip()]
        try:
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
                json.dump(kaynak, f, ensure_ascii=False)
                kaynak_yolu = f.name
            self._parsel_log = os.path.join(tempfile.gettempdir(), "parsel_baslat.log")
            log = open(self._parsel_log, "w", encoding="utf-8")
            if getattr(sys, "frozen", False):
                komut = [sys.executable, "--parsel-baslat", kaynak_yolu, ek.DB]
            else:
                komut = [sys.executable, os.path.abspath(__file__), "--parsel-baslat", kaynak_yolu, ek.DB]
            try:
                self._parsel_proc = subprocess.Popen(komut, cwd=ek.BASE, stdout=log, stderr=log)
            finally:
                log.close()
        except Exception as ex:
            self.hata("Parsel Sorgu", f"Parsel Sorgu penceresi başlatılamadı:\n{ex}")
            return
        self._parsel_imza = self._parsel_imza_al()
        self._parsel_zaman.start()
        self.bildir("Parsel Sorgu açılıyor...", 3000)

    def _parsel_imza_al(self):
        try:
            return ek.q("SELECT COUNT(*), COALESCE(MAX(son_kontrol),''), COALESCE(SUM(onay_bekliyor),0) FROM parsel_kontrol")[0]
        except sqlite3.Error:
            return None

    def _parsel_izle(self):
        """Parsel Sorgu sonuç yazdıkça tabloyu yeniler (eski 'sonuc_geri_cagir' karşılığı)."""
        imza = self._parsel_imza_al()
        if imza != self._parsel_imza:
            self._parsel_imza = imza
            self.load_gecikmeli(700)  # birçok sonuç art arda gelir: tabloyu tek seferde yenile
        p = self._parsel_proc
        if p is not None and p.poll() is not None:
            self._parsel_zaman.stop()
            self.load_gecikmeli(300)
            if p.returncode != 0:
                ayr = ""
                try:
                    with open(self._parsel_log, encoding="utf-8", errors="replace") as f:
                        ayr = f.read()[-1500:]
                except OSError:
                    pass
                self.uyari("Parsel Sorgu", "Parsel Sorgu penceresi beklenmedik şekilde kapandı veya açılamadı.\n\n"
                           f"Ayrıntı ({self._parsel_log}):\n{ayr}")
            self._parsel_proc = None


def main():
    ek.init_db()
    pen.silinen_hazirla()  # 'silinen' tablosuna eski_id sütunu (yoksa) eklenir; var olan veriye dokunulmaz
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(et.font_yap(10))
    pencere = AnaPencere()
    if pencere._buyut:
        pencere.showMaximized()
    else:
        pencere.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
