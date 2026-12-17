# -*- coding: utf-8 -*-
"""İş Takip V1.1 — alternatif-tema tasarım dilinin mevcut uygulamaya uyarlanmış katmanı.

Bu modül yalnızca görünümü etkiler. Veritabanı, kayıt iş akışları, TKGM ve iş kuralları
encumen_qt.py / encumen_kayit.py içinde kalır. Alternatif dalın demo kayıtları kullanılmaz.
"""
import sys
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import Qt


def _font_aileleri(tercihler):
    """Kurulu fontlar arasından ilk uygun aileyi seç; eksik fontta güvenli geri dönüş."""
    mevcut = set(QtGui.QFontDatabase.families())
    return next((ad for ad in tercihler if ad in mevcut), tercihler[-1])


def font_ata(app):
    """IBM Plex Sans varsa kullan; kurulu değilse Windows/Qt güvenli fontlarına düş."""
    f = QtGui.QFont()
    f.setFamilies(["IBM Plex Sans", "Segoe UI Variable", "Segoe UI", "Arial"])
    f.setPointSizeF(9.5)
    app.setFont(f)


def qss_ek(t, genis=False):
    """Mevcut QSS'in üzerine alternatif-tema görsel dilini uygular.

    Yarım ekranda eski sıkı ölçüler korunur; geniş ekranda boşluklar otomatik artar.
    """
    body = _font_aileleri(["IBM Plex Sans", "Segoe UI Variable", "Segoe UI", "Arial"])
    display = _font_aileleri(["Space Grotesk", "Segoe UI", "Arial"])
    mono = _font_aileleri(["IBM Plex Mono", "Consolas", "Courier New"])
    dugme_bosluk = "8px 15px" if genis else "6px 12px"
    kontrol_bosluk = "7px 10px" if genis else "5px 9px"
    font_boyut = "9.5pt" if genis else "9pt"
    sekme_bosluk = "9px 20px" if genis else "8px 17px"
    sekme_aralik = "0 7px 0 0" if genis else "0 4px 0 0"
    return f"""
/* V1.1 — tipografi ve yüzey dili */
QWidget {{ font-family: {body}; }}
QToolTip {{
    background: {t['KART']}; color: {t['METIN']};
    border: 1px solid {t['KENAR']}; border-radius: 5px;
    padding: 6px 9px; font-size: 9pt;
}}

/* Üst bant: ağır renk bloğu yerine sakin, modern başlık yüzeyi */
QFrame#bant {{
    background: {t['KART']};
    border-bottom: 1px solid {t['KENAR']};
}}
QFrame#bant QLabel {{ background: transparent; color: {t['METIN']}; }}
QLabel#bantBaslik {{
    color: {t['METIN']}; font-family: {display};
    font-size: 16pt; font-weight: 650; padding: 12px 0 12px 20px;
}}
QLabel#bantAlt {{ color: {t['SOLUK']}; padding-left: 12px; font-size: 9pt; }}
QLabel#bildirim {{ color: {t['TURUNCU']}; padding: 0 18px; }}
QLabel#temaDugme {{
    color: {t['VURGU']}; background: {t['SEC']};
    border: 1px solid {t['KENAR']}; border-radius: 8px;
    padding: 5px 12px; margin: 10px 16px 10px 4px; font-weight: 600;
}}
QLabel#temaDugme:hover {{ background: {t['BHOV']}; }}

/* KPI kartları: ince kenar, sol vurgu çizgisi, daha belirgin rakam */
QFrame#kart {{
    background: {t['KART']}; border: 1px solid {t['KENAR']};
    border-left: 3px solid {t['VURGU']}; border-radius: 9px;
}}
QFrame#kart[vurgu="yesil"] {{ border-left-color: {t['YESIL']}; }}
QFrame#kart[vurgu="kirmizi"] {{ border-left-color: {t['KIRMIZI']}; }}
QFrame#kart[vurgu="turuncu"] {{ border-left-color: {t['TURUNCU']}; }}
QFrame#kart[vurgu="mor"] {{ border-left-color: {t['SAYI_MOR']}; }}
QFrame#kart QLabel {{ background: transparent; }}
QLabel#kartSayi {{
    font-family: {display}; font-size: 24pt; font-weight: 650;
    color: {t['SAYI_MAVI']};
}}
QLabel#kartBaslik {{ color: {t['SOLUK']}; font-size: 9pt; font-weight: 500; }}

/* Eylemler ve giriş alanları */
QPushButton {{
    font-family: {body}; font-size: {font_boyut}; font-weight: 550;
    border-radius: 8px; padding: {dugme_bosluk};
    margin: 1px 2px;
}}
QPushButton#vurgu {{ border-radius: 8px; font-weight: 650; }}
QToolButton {{
    font-family: {body}; font-size: {font_boyut}; font-weight: 550;
    border-radius: 8px; padding: {dugme_bosluk};
    margin: 1px 2px;
}}
QLineEdit, QComboBox, QSpinBox, QDateEdit, QTextEdit, QPlainTextEdit {{
    font-family: {body}; font-size: {font_boyut}; border-radius: 8px;
    padding: {kontrol_bosluk};
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDateEdit:focus,
QTextEdit:focus, QPlainTextEdit:focus {{
    border: 1px solid {t['VURGU']};
}}

/* Açılır listeler ve sağ tık menüsü aynı görsel ailede */
QComboBox QAbstractItemView, QCompleter QAbstractItemView {{
    background: {t['BASLIK']}; color: {t['METIN']};
    border: 1px solid {t['KENAR']}; border-radius: 8px;
    padding: 4px; outline: none;
    selection-background-color: {t['VURGU']}; selection-color: #FFFFFF;
}}
QComboBox QAbstractItemView::item, QCompleter QAbstractItemView::item {{
    background: {t['KART']}; color: {t['METIN']};
    padding: 6px 9px; margin: 2px; border-radius: 5px;
}}
QComboBox QAbstractItemView::item:hover, QComboBox QAbstractItemView::item:selected,
QCompleter QAbstractItemView::item:hover, QCompleter QAbstractItemView::item:selected {{
    background: {t['VURGU']}; color: #FFFFFF;
}}
QMenu {{
    background: {t['BASLIK']}; color: {t['METIN']};
    border: 1px solid {t['KENAR']}; border-radius: 8px;
    padding: 5px; font-family: {body}; font-size: 9pt;
}}
QMenu::item {{
    background: {t['KART']}; color: {t['METIN']};
    padding: 8px 28px 8px 12px; margin: 3px;
    border: 1px solid {t['KENAR']}; border-radius: 5px;
}}
QMenu::item:selected {{
    background: {t['VURGU']}; color: #FFFFFF;
    border-color: {t['VURGU']}; font-weight: 600;
}}
QMenu::separator {{ height: 1px; background: {t['KENAR']}; margin: 4px 7px; }}

/* Sekmeler, tablo ve detay alanı */
QTabBar::tab {{
    background: transparent; color: {t['SOLUK']};
    padding: {sekme_bosluk}; margin: {sekme_aralik};
    border: 1px solid transparent; border-radius: 7px;
    font-family: {body}; font-weight: 600;
}}
QTabBar::tab:hover {{ background: {t['BHOV']}; color: {t['METIN']}; }}
QTabBar::tab:selected {{
    background: {t['SEC']}; color: {t['VURGU']};
    border-color: {t['KENAR']};
}}
QTableView, QTableWidget {{
    background: {t['KART']}; border: 1px solid {t['KENAR']};
    border-radius: 8px; gridline-color: {t['KENAR']};
    selection-background-color: {t['SEC']}; selection-color: {t['METIN']};
    font-family: {body};
}}
QTableView::item, QTableWidget::item {{
    padding: 3px 7px; border-bottom: 1px solid {t['KENAR']};
}}
QHeaderView::section {{
    background: {t['BASLIK']}; color: {t['SOLUK']};
    padding: 8px 7px; border: none;
    border-bottom: 1px solid {t['KENAR']};
    font-family: {body}; font-size: 8pt; font-weight: 700;
}}
QHeaderView::section:hover {{ background: {t['BHOV']}; color: {t['METIN']}; }}
QTextEdit#detay {{
    background: {t['KART']}; border: 1px solid {t['KENAR']};
    border-radius: 8px;
}}

/* Daha sakin kaydırma çubukları */
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:vertical, QScrollBar::handle:horizontal {{
    background: {t['KENAR']}; border-radius: 4px; min-height: 28px; min-width: 28px;
}}
QScrollBar::handle:hover {{ background: {t['SOLUK']}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

/* ---- Örnek görsel kalitesi: dolu renkli KPI kartları (yalnızca görünüm; Kart sınıfı/tıklama mantığı aynı) */
QFrame#kart {{ border: none; border-radius: 14px; min-height: 84px; }}
QFrame#kart:hover {{ border: 2px solid rgba(255,255,255,0.55); }}
QFrame#kart[vurgu="mavi"]    {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #2B7FF0, stop:1 #0B4DB3); }}
QFrame#kart[vurgu="yesil"]   {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #22B866, stop:1 #0B8043); }}
QFrame#kart[vurgu="turuncu"] {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #FFA21F, stop:1 #E0620A); }}
QFrame#kart[vurgu="kirmizi"] {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #F0524C, stop:1 #B91C1C); }}
QFrame#kart[vurgu="mor"]     {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #9B6AE8, stop:1 #5B2DB5); }}
QLabel#kartSayi, QLabel#kartSayi[vurgu="mavi"], QLabel#kartSayi[vurgu="yesil"], QLabel#kartSayi[vurgu="turuncu"],
QLabel#kartSayi[vurgu="kirmizi"], QLabel#kartSayi[vurgu="mor"] {{ color: #FFFFFF; font-size: 24pt; font-weight: 800; }}
QLabel#kartBaslik {{ color: rgba(255,255,255,0.92); font-size: 9.5pt; font-weight: 600; }}

/* Ana Sayfa panelleri, üst genel arama ve düğme hizası */
QFrame#anaPanel {{ background: {t['KART']}; border: 1px solid {t['KENAR']}; border-radius: 12px; }}
QFrame#anaPanel QLabel {{ background: transparent; }}
QLabel#anaPanelBaslik {{ color: {t['METIN']}; font-size: 11pt; font-weight: 700; }}
QLineEdit#v3GenelArama {{ border-radius: 16px; padding: 6px 14px; min-height: 22px; }}
QPushButton, QToolButton {{ margin: 0px; }}

/* ---- Araç çubuğu ve filtre satırları: tek tip ölçü (yükseklik 34px, yazı 10pt) */
QWidget#v3AracSatir QPushButton, QWidget#v3AracSatir QToolButton,
QWidget#v3KayitTarihFiltreleri QPushButton, QWidget#v3KayitTarihFiltreleri QToolButton {{
    min-height: 32px; max-height: 34px; padding: 0px 14px; margin: 0px;
    border-radius: 8px; font-size: 10pt; font-weight: 600;
}}
QWidget#v3AracSatir QToolButton[popupMode="2"], QWidget#v3KayitTarihFiltreleri QToolButton[popupMode="2"] {{ padding-right: 28px; }}
QWidget#v3AracSatir QToolButton::menu-indicator, QWidget#v3KayitTarihFiltreleri QToolButton::menu-indicator {{
    subcontrol-origin: padding; subcontrol-position: center right; right: 9px; width: 10px; height: 10px;
}}
QWidget#v3AracSatir QLineEdit, QWidget#v3AracSatir QComboBox,
QWidget#v3KayitTarihFiltreleri QLineEdit, QWidget#v3KayitTarihFiltreleri QComboBox, QWidget#v3KayitTarihFiltreleri QSpinBox {{
    min-height: 32px; max-height: 34px; padding: 0px 10px; border-radius: 8px; font-size: 10pt;
}}
QWidget#v3AracSatir QLabel, QWidget#v3KayitTarihFiltreleri QLabel {{ font-size: 10pt; font-weight: 600; background: transparent; }}
QWidget#v3AracSatir QCheckBox, QWidget#v3KayitTarihFiltreleri QCheckBox {{
    font-size: 10pt; font-weight: 600; spacing: 7px; padding: 0px 2px;
}}

/* ---- Modernizasyon: filtre paneli, tablo ferahlığı, kart ikonu */
QFrame#v3FiltrePanel {{ background: {t['KART']}; border: 1px solid {t['KENAR']}; border-radius: 12px; }}
QPushButton#v3FiltreDugme {{ min-height: 32px; max-height: 34px; padding: 0px 14px; border-radius: 8px; font-size: 10pt; font-weight: 700; }}
QPushButton#v3FiltreDugme:checked {{ background: {t['SEC']}; color: {t['VURGU']}; border: 1px solid {t['VURGU']}; }}
QTableView#v3KayitTablosu::item {{ padding: 6px 12px; }}
QTableView#v3KayitTablosu QHeaderView::section {{ padding: 11px 12px; }}
QLabel#kartIkon {{ background: rgba(255,255,255,0.22); border-radius: 12px; }}

/* ---- Kayıtlar: araç çubuğu + filtre paneli (referans görsel); yalnızca bu nesne adlarına bağlı */
QWidget#v3KayitAracCubugu QPushButton, QWidget#v3KayitAracCubugu QToolButton,
QWidget#v3KayitTarihFiltreleri QPushButton, QWidget#v3KayitTarihFiltreleri QToolButton {{
    min-height: 28px; max-height: 30px; padding: 0px 12px; margin: 0px; border-radius: 8px; font-size: 10pt; font-weight: 600;
}}
QWidget#v3KayitAracCubugu QPushButton[menuBtn="1"], QWidget#v3KayitTarihFiltreleri QPushButton[menuBtn="1"] {{ padding-right: 26px; }}
QWidget#v3KayitFiltreCubugu QLineEdit, QWidget#v3KayitFiltreCubugu QComboBox {{ min-height: 29px; border-radius: 8px; font-size: 10.5pt; }}
QWidget#v3KayitTarihFiltreleri QLineEdit, QWidget#v3KayitTarihFiltreleri QComboBox, QWidget#v3KayitTarihFiltreleri QSpinBox {{
    min-height: 29px; max-height: 30px; padding: 0px 10px; border-radius: 8px; font-size: 10.5pt;
}}
QWidget#v3KayitTarihFiltreleri QCheckBox {{ font-size: 10.5pt; }}
QFrame#v3FiltrePanel QLabel#v3AlanEtiketi, QWidget#v3KayitTarihFiltreleri QLabel#v3AlanEtiketi, QFrame#v3FiltrePanel QLabel#v3KayitAraEtiket {{
    color: {t['SOLUK']}; font-size: 9pt; font-weight: 500; background: transparent;
}}
QLabel#v3TarihAyrac {{ color: {t['SOLUK']}; background: transparent; font-size: 10pt; }}
QPushButton#v3FiltreDugme {{ padding: 0px 28px 0px 14px; min-height: 28px; max-height: 30px; }}
QPushButton#v3FiltreKapat {{ border: none; background: transparent; padding: 0px; margin: 0px; border-radius: 6px; }}
QPushButton#v3FiltreKapat:hover {{ background: {t['SEC']}; }}
QLabel#v3FiltreRozet {{ background: {t['VURGU']}; color: #FFFFFF; border-radius: 9px; font-size: 8pt; font-weight: 700; }}
"""


# =====================================================================================================
# Modernizasyon yardımcıları (YALNIZCA görünüm; veri, SQL ve iş mantığı içermez)
# =====================================================================================================

def mica_destekli():
    """Windows 11 (derleme 22621+) ise True. Başka sistemde Mica denenmez; uygulama normal koyu/açık zeminle çalışır."""
    if sys.platform != "win32":
        return False
    try:
        return sys.getwindowsversion().build >= 22621
    except Exception:
        return False


def mica_koyu(pencere, koyu):
    """Başlık çubuğunu temanın açık/koyu durumuna uydurur. Hata olursa sessizce geçer."""
    if not mica_destekli():
        return False
    try:
        import ctypes
        deger = ctypes.c_int(1 if koyu else 0)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(int(pencere.winId()), 20, ctypes.byref(deger), 4)  # IMMERSIVE_DARK_MODE
        return True
    except Exception:
        return False


def mica_uygula(pencere, koyu=True, acrylic=False):
    """DWM Mica (varsayılan) veya Acrylic arka planını açar. Başarılıysa True; başarısızsa False (pencere değişmeden kalır)."""
    if not mica_destekli():
        return False
    try:
        import ctypes
        hwnd = int(pencere.winId())
        dwm = ctypes.windll.dwmapi
        mica_koyu(pencere, koyu)
        tip = ctypes.c_int(3 if acrylic else 2)      # 2 = Mica, 3 = Acrylic
        sonuc = dwm.DwmSetWindowAttribute(hwnd, 38, ctypes.byref(tip), 4)   # SYSTEMBACKDROP_TYPE
        if sonuc != 0:
            return False

        class _Marj(ctypes.Structure):
            _fields_ = [("sol", ctypes.c_int), ("sag", ctypes.c_int), ("ust", ctypes.c_int), ("alt", ctypes.c_int)]
        m = _Marj(-1, -1, -1, -1)
        dwm.DwmExtendFrameIntoClientArea(hwnd, ctypes.byref(m))
        return True
    except Exception:
        return False


class NavDugme(QtWidgets.QPushButton):
    """Sol menü düğmesi: seçili iken solunda parlak mavi dikey gösterge çizer (düğmenin diğer davranışı aynıdır)."""

    def paintEvent(self, olay):
        super().paintEvent(olay)
        if self.isChecked():
            p = QtGui.QPainter(self)
            p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QtGui.QColor("#3B9EFF"))
            h = self.height() * 0.58
            p.drawRoundedRect(QtCore.QRectF(0.5, (self.height() - h) / 2, 3.5, h), 1.75, 1.75)
            p.end()


def _duzen_ogesi_bul(duzen, widget):
    """İç içe düzenlerde widget'ın düzen öğesini bulur (kartın düzenin verdiği asıl konumunu öğrenmek için)."""
    for i in range(duzen.count()):
        o = duzen.itemAt(i)
        if o is None:
            continue
        if o.widget() is widget:
            return o
        if o.layout() is not None:
            r = _duzen_ogesi_bul(o.layout(), widget)
            if r is not None:
                return r
    return None


class KartEfekti(QtCore.QObject):
    """Karta yumuşak gölge verir; fare üzerine gelince gölge büyür ve kart hafifçe yukarı kalkar (OutCubic)."""

    YUKSELME = 3   # piksel

    def __init__(self, kart):
        super().__init__(kart)
        self.kart = kart
        self.golge = QtWidgets.QGraphicsDropShadowEffect(kart)
        self.golge.setColor(QtGui.QColor(0, 0, 0, 80))
        self.v = 0.0
        self.taban = None   # kartın düzendeki asıl konumu (yalnızca hover sırasında tutulur)
        self._yaz(0.0)
        kart.setGraphicsEffect(self.golge)
        self.anim = QtCore.QVariantAnimation(self)
        self.anim.setDuration(160)
        self.anim.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self.anim.valueChanged.connect(self._anim_degeri)
        self.anim.finished.connect(self._bitti)
        kart.installEventFilter(self)

    def _anim_degeri(self, v):
        self.v = float(v)
        self._yaz(self.v)

    def _bitti(self):
        if self.v <= 0.001 and self.taban is not None:
            self.kart.move(self.taban)
            self.taban = None

    def _yaz(self, v):
        self.golge.setBlurRadius(16 + 18 * v)
        self.golge.setOffset(0, 4 + 6 * v)
        self.golge.setColor(QtGui.QColor(0, 0, 0, int(70 + 40 * v)))
        if self.taban is not None:   # konum, fare üstüne girildiği andaki yerden hesaplanır (kayma olmaz)
            self.kart.move(self.taban.x(), self.taban.y() - int(round(self.YUKSELME * v)))

    def eventFilter(self, nesne, olay):
        t = olay.type()
        if nesne is self.kart and t in (QtCore.QEvent.Type.Enter, QtCore.QEvent.Type.Leave):
            giris = t == QtCore.QEvent.Type.Enter
            if giris:
                if self.v < 0.001 or self.taban is None:
                    self.taban = self.kart.pos()
                self.kart.raise_()
            self.anim.stop()
            self.anim.setStartValue(self.v)
            self.anim.setEndValue(1.0 if giris else 0.0)
            self.anim.start()
        return False


def kart_efekti(kart):
    """Kart widget'ına gölge + hover yükselme efekti ekler; efekt nesnesini döndürür (kartta saklanır)."""
    kart._kart_efekti = KartEfekti(kart)
    return kart._kart_efekti


def solma_gecisi(sayfa, ms=180):
    """Sayfa açılırken hafif belirme animasyonu. Bitince efekt kaldırılır (tablo çizimi yavaşlamasın)."""
    try:
        if sayfa.graphicsEffect() is not None:
            return
        efekt = QtWidgets.QGraphicsOpacityEffect(sayfa)
        efekt.setOpacity(0.0)
        sayfa.setGraphicsEffect(efekt)
        anim = QtCore.QPropertyAnimation(efekt, b"opacity", sayfa)
        anim.setDuration(ms)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        anim.finished.connect(lambda: sayfa.setGraphicsEffect(None))
        sayfa._gecis_anim = anim
        anim.start()
    except RuntimeError:
        pass
