# -*- coding: utf-8 -*-
"""Encümen / TKGM ortak görünüm jetonları (lacivert-mavi-beyaz kurumsal tema, referans: Google AI Studio taslağı).

YALNIZCA görünüm: renkler, QSS ve palet üretir. İş mantığı, veritabanı ve ek.* işlevleri burada YOKTUR.
"""

ACIK = {
    "BG": "#EEF2F8", "KART": "#FFFFFF", "BASLIK": "#F4F6FA", "BHOV": "#E6ECF5",
    "METIN": "#1E293B", "SOLUK": "#7B8798", "KENAR": "#DDE3EC",
    "VURGU": "#1F5BFF", "VURGU_K": "#1448D6", "SEC": "#E3ECFF", "KIRMIZI": "#E11D48",
    "LACIVERT": "#1E3A8A", "LACIVERT_YAZI": "#DCE6FF", "LACIVERT_SOLUK": "#AFC3F2",
    "YESIL": "#0E9F6E", "YESIL_ZEMIN": "#DDF3E7", "TURUNCU": "#D97706", "TURUNCU_ZEMIN": "#FFEBCC",
    "KIRMIZI_ZEMIN": "#FBE0E0", "GRI": "#64748B", "GRI_ZEMIN": "#E8ECF2", "MAVI_ZEMIN": "#DCE9FB",
    "SAYI_MAVI": "#2563EB", "SAYI_YESIL": "#10A56B", "SAYI_KIRMIZI": "#F43F5E", "SAYI_TURUNCU": "#F59E0B",
    "SAYI_MOR": "#A855F7",
}
KOYU = {
    "BG": "#0B1220", "KART": "#141F33", "BASLIK": "#1A2840", "BHOV": "#22345A",
    "METIN": "#E6EDF7", "SOLUK": "#93A4BC", "KENAR": "#26364F",
    "VURGU": "#3B7BFF", "VURGU_K": "#5C93FF", "SEC": "#1F3866", "KIRMIZI": "#FF7B8F",
    "LACIVERT": "#172B63", "LACIVERT_YAZI": "#DCE6FF", "LACIVERT_SOLUK": "#9DB3E6",
    "YESIL": "#4CC38A", "YESIL_ZEMIN": "#173C30", "TURUNCU": "#F0B04A", "TURUNCU_ZEMIN": "#4A3817",
    "KIRMIZI_ZEMIN": "#4A2323", "GRI": "#9AA9BD", "GRI_ZEMIN": "#26364E", "MAVI_ZEMIN": "#1F3A63",
    "SAYI_MAVI": "#5B9BFF", "SAYI_YESIL": "#34D399", "SAYI_KIRMIZI": "#FB7185", "SAYI_TURUNCU": "#FBBF24",
    "SAYI_MOR": "#C084FC",
}
# grafik serisi: mavi ailesi (açık, koyu)
SERI = {
    False: ["#1F5BFF", "#3B82F6", "#60A5FA", "#1E3A8A", "#93C5FD", "#2563EB", "#1E40AF", "#7DA7E8"],
    True: ["#3B7BFF", "#6AA0F8", "#93C5FD", "#2F5FB3", "#BFDBFE", "#3B82F6", "#1E3A8A", "#7DA7E8"],
}

# ---- ek temalar: açık ya da koyu TABANDAN türetilir; yalnızca renkler değişir (anahtar kümesi hep aynıdır)
def _turet(taban, **degisen):
    t = dict(taban)
    t.update(degisen)
    return t


OKYANUS = _turet(ACIK, BG="#E9F4F7", BASLIK="#F1F8FA", BHOV="#DCEDF2", METIN="#12303B", SOLUK="#62808B", KENAR="#CFE3EA",
                 VURGU="#0A7F9E", VURGU_K="#07627A", SEC="#D4EEF5", LACIVERT="#0B4F6C", LACIVERT_YAZI="#D6F1F8",
                 LACIVERT_SOLUK="#9BD0E0", MAVI_ZEMIN="#D4EBF3", GRI_ZEMIN="#E3EEF2", SAYI_MAVI="#0891B2")
ZUMRUT = _turet(ACIK, BG="#EDF4F0", BASLIK="#F3F8F5", BHOV="#E2EEE7", METIN="#1C2B24", SOLUK="#677C71", KENAR="#D5E3DA",
                VURGU="#0B8A5F", VURGU_K="#087148", SEC="#DCF1E4", LACIVERT="#0F4C3A", LACIVERT_YAZI="#D6F2E4",
                LACIVERT_SOLUK="#9CD3B7", MAVI_ZEMIN="#D9EEE3", GRI_ZEMIN="#E4EDE8", SAYI_MAVI="#0B7285")
KUM = _turet(ACIK, BG="#F4EFE6", KART="#FFFDF8", BASLIK="#F8F3EA", BHOV="#EDE4D3", METIN="#2B2418", SOLUK="#7E735F",
             KENAR="#E3D9C6", VURGU="#C2410C", VURGU_K="#9A3412", SEC="#FBE9D6", LACIVERT="#5B3A1E", LACIVERT_YAZI="#F5E6D0",
             LACIVERT_SOLUK="#D1B48C", MAVI_ZEMIN="#F1E6D3", GRI_ZEMIN="#EEE8DB", SAYI_MAVI="#8C5A2B")
BORDO = _turet(ACIK, BG="#F6EEF0", BASLIK="#FAF3F5", BHOV="#EFE0E5", METIN="#2D1B22", SOLUK="#836C78", KENAR="#E8D8DE",
               VURGU="#9F1239", VURGU_K="#7F0F2E", SEC="#F8DCE5", KIRMIZI="#DC2626", LACIVERT="#5F1233",
               LACIVERT_YAZI="#FBE3EA", LACIVERT_SOLUK="#D9A0B5", MAVI_ZEMIN="#F3E1E8", GRI_ZEMIN="#EEE6E9",
               SAYI_MAVI="#8E2B52")
GRAFIT = _turet(KOYU, BG="#16171B", KART="#202126", BASLIK="#27282F", BHOV="#31323B", METIN="#ECECF1", SOLUK="#9A9CAB",
                KENAR="#33343D", VURGU="#7C4DEB", VURGU_K="#A78BFA", SEC="#3A2F63", LACIVERT="#1F1F27",
                LACIVERT_YAZI="#E4E4EC", LACIVERT_SOLUK="#9A9CAB", MAVI_ZEMIN="#2E2A4D", GRI_ZEMIN="#2C2D36",
                YESIL_ZEMIN="#1D3B30", TURUNCU_ZEMIN="#47361A", KIRMIZI_ZEMIN="#4A2527", SAYI_MAVI="#A78BFA",
                SAYI_MOR="#F0ABFC")

# Alternatif-tema dalından uyarlanan üç tasarım. Var olan renk anahtarları korunur;
# böylece grafikler, durum etiketleri ve alt pencereler aynı tema altyapısını kullanır.
KADASTRO = _turet(KUM, BG="#EDE7DB", KART="#FBF8F1", BASLIK="#F3EEE3", BHOV="#F7F2E8",
                  METIN="#26211A", SOLUK="#6E6556", KENAR="#DDD5C4", VURGU="#1F5F5B",
                  VURGU_K="#194F4C", SEC="#DCE9E6", LACIVERT="#1F5F5B", LACIVERT_YAZI="#FBFAF7",
                  LACIVERT_SOLUK="#D4E3DF", YESIL="#2F6B4F", YESIL_ZEMIN="#DDEBE3",
                  TURUNCU="#9A6410", TURUNCU_ZEMIN="#F4E7CE", KIRMIZI="#A33A2A",
                  KIRMIZI_ZEMIN="#F5E0DB", GRI="#6B6459", GRI_ZEMIN="#E7E2D8",
                  MAVI_ZEMIN="#DEE8F2", SAYI_MAVI="#2A5C8A", SAYI_YESIL="#2F6B4F",
                  SAYI_KIRMIZI="#A33A2A", SAYI_TURUNCU="#9A6410", SAYI_MOR="#7A5AA8")
GECE = _turet(KOYU, BG="#14181F", KART="#1B2029", BASLIK="#222833", BHOV="#252C38",
              METIN="#E8EBF0", SOLUK="#9AA5B4", KENAR="#2C3441", VURGU="#087F8C",
              VURGU_K="#086D78", SEC="#1E3B3C", LACIVERT="#1B2029", LACIVERT_YAZI="#E8EBF0",
              LACIVERT_SOLUK="#9AA5B4", YESIL="#54C08A", YESIL_ZEMIN="#1D3A2E",
              TURUNCU="#D9A441", TURUNCU_ZEMIN="#3D3220", KIRMIZI="#E2685C",
              KIRMIZI_ZEMIN="#432523", GRI="#9AA5B4", GRI_ZEMIN="#2A313C",
              MAVI_ZEMIN="#1E3348", SAYI_MAVI="#5B9DD9", SAYI_YESIL="#54C08A",
              SAYI_KIRMIZI="#E2685C", SAYI_TURUNCU="#D9A441", SAYI_MOR="#A88CD4")
MUREKKEP = _turet(ACIK, BG="#E4E6E4", KART="#FFFFFF", BASLIK="#F1F2F1", BHOV="#EBECEB",
                  METIN="#111110", SOLUK="#565854", KENAR="#CBCCC9", VURGU="#1C3F94",
                  VURGU_K="#16357E", SEC="#E1E7F7", LACIVERT="#1C3F94", LACIVERT_YAZI="#FFFFFF",
                  LACIVERT_SOLUK="#DCE6FF", YESIL="#1F6B45", YESIL_ZEMIN="#DCEBE2",
                  TURUNCU="#8C5A08", TURUNCU_ZEMIN="#F3E6CB", KIRMIZI="#96281C",
                  KIRMIZI_ZEMIN="#F3DED9", GRI="#5A564E", GRI_ZEMIN="#E6E3DC",
                  MAVI_ZEMIN="#E1E7F7", SAYI_MAVI="#1C3F94", SAYI_YESIL="#1F6B45",
                  SAYI_KIRMIZI="#96281C", SAYI_TURUNCU="#8C5A08", SAYI_MOR="#6B4DA8")


# Seçenek listesi (sıra menüde görünen sıradır): anahtar -> (görünen ad, koyu tabanlı mı, jeton sözlüğü).
# "koyu tabanlı" bayrağı durum renklerinin (pastel / koyu) ve okunaklı yazı tonlarının hangisinden türeyeceğini belirler.
TEMALAR = {
    "acik": ("Açık", False, ACIK),
    "koyu": ("Koyu", True, KOYU),
    "okyanus": ("Okyanus", False, OKYANUS),
    "zumrut": ("Zümrüt", False, ZUMRUT),
    "kum": ("Kum", False, KUM),
    "bordo": ("Bordo", False, BORDO),
    "grafit": ("Grafit", True, GRAFIT),
    "kadastro": ("Kadastro", False, KADASTRO),
    "gece": ("Gece", True, GECE),
    "murekkep": ("Mürekkep", False, MUREKKEP),
}


def tema_anahtarlari():
    return list(TEMALAR)


def tema_adi(anahtar):
    return TEMALAR[anahtar][0] if anahtar in TEMALAR else TEMALAR["acik"][0]


def tema_koyu_mu(anahtar):
    return bool(TEMALAR[anahtar][1]) if anahtar in TEMALAR else False


def sonraki_tema(anahtar):
    liste = tema_anahtarlari()
    return liste[(liste.index(anahtar) + 1) % len(liste)] if anahtar in liste else liste[0]


EK_RENK_ANAHTARLARI = ("BG", "KART", "BASLIK", "BHOV", "METIN", "SOLUK", "KENAR", "VURGU", "VURGU_K", "SEC", "KIRMIZI")


# ---- yazı sistemi
FONT_AILELER = ["Segoe UI Variable", "Segoe UI", "Arial"]   # Variable yoksa Segoe UI'ye düşer
MONO_AILELER = ["Consolas", "Courier New"]                  # karar no, tarih, alan (m²) gibi sayısal sütunlar


def font_yap(punto=10, kalin=False, yari=False, mono=False, aralik=0.0):
    """Tutarlı QFont üretir. kalin: Bold, yari: DemiBold (yarı kalın), mono: eşit genişlikli, aralik: harf aralığı (px)."""
    from PySide6 import QtGui
    f = QtGui.QFont()
    f.setFamilies(MONO_AILELER if mono else FONT_AILELER)
    f.setPointSizeF(float(punto))
    if kalin:
        f.setWeight(QtGui.QFont.Weight.Bold)
    elif yari:
        f.setWeight(QtGui.QFont.Weight.DemiBold)
    if aralik:
        f.setLetterSpacing(QtGui.QFont.SpacingType.AbsoluteSpacing, aralik)
    return f


def jetonlar(koyu, anahtar=None):
    """anahtar verilirse o temanın jetonları, verilmezse açık/koyu jetonlar."""
    if anahtar in TEMALAR:
        return TEMALAR[anahtar][2]
    return KOYU if koyu else ACIK


def birlestir(ek_tema, koyu, anahtar=None):
    """ek'in kendi tema sözlüğü + yeni jetonlar (yeni jetonlar kazanır; ek'te olup burada olmayan anahtarlar korunur)."""
    t = dict(ek_tema or {})
    t.update(jetonlar(koyu, anahtar))
    return t


def ek_renk_uygula(ek, koyu, anahtar=None):
    """Sekmelerin doğrudan okuduğu ek.METIN/ek.KART... değişkenlerini yeni jetonlara çeker.
    Yalnızca ek'te ZATEN VAR OLAN renk adlarına dokunur; ek içindeki sözlük/işlev/ayar değişmez."""
    t = jetonlar(koyu, anahtar)
    for k in EK_RENK_ANAHTARLARI:
        if hasattr(ek, k):
            setattr(ek, k, t[k])


def tr_buyuk(metin):
    """Türkçe büyük harf (i -> İ, ı -> I) — tablo başlıkları için."""
    return str(metin).replace("i", "İ").replace("ı", "I").upper()


def _rgb(hexkod):
    h = hexkod.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def hap_renkleri(zemin_hex, koyu):
    """Durum hapında yazıyı zeminle aynı renk ailesinde, okunaklı koyu/açık tonda üretir."""
    import colorsys
    r, g, b = (v / 255.0 for v in _rgb(zemin_hex))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    # Rengi griye çevirmeden yalnızca açıklığı değiştir; tüm durumlar kendi renk ailesini korur.
    s = min(1.0, s * 1.12)
    l = 0.80 if koyu else 0.30
    rr, gg, bb = colorsys.hls_to_rgb(h, l, s)
    yazi = tuple(round(v * 255) for v in (rr, gg, bb))
    return zemin_hex, "#%02X%02X%02X" % yazi


def tamamlayici_popup_qss(t):
    """Ana ekrandaki QCompleter arama listelerini sağ tık menüsüyle aynı biçimde gösterir."""
    return f"""
QListView {{
    background:{t['BASLIK']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:9px;
    padding:5px; outline:0;
    font-family:'Segoe UI'; font-size:9pt;
}}
QListView::item {{
    background:{t['KART']}; color:{t['METIN']};
    padding:6px 11px; margin:2px 3px;
    min-height:17px; border:1px solid {t['KENAR']};
    border-radius:6px;
}}
QListView::item:hover {{
    background:{t['VURGU']}; color:#FFFFFF;
    border:1px solid {t['VURGU']}; font-weight:600;
}}
QListView::item:selected {{
    background:{t['VURGU']}; color:#FFFFFF;
    border:1px solid {t['VURGU']}; font-weight:600;
}}
"""


def qss_yap(t):
    """Tüm uygulama için ortak görünüm (buton, giriş, liste, menü, sekme, kaydırma, kart, tablo, diyalog)."""
    return f"""
QToolTip {{ background:{t['KART']}; color:{t['METIN']}; border:1px solid {t['KENAR']}; padding:4px 6px; }}

/* ---- başlık bandı */
QFrame#bant {{ background:{t['LACIVERT']}; }}
QFrame#bant QLabel {{ background:transparent; color:{t['LACIVERT_YAZI']}; }}
QLabel#bantBaslik {{ color:white; font-size:16pt; font-weight:600; padding:12px 0px 12px 20px; }}
QLabel#bantAlt {{ color:{t['LACIVERT_SOLUK']}; padding-left:12px; font-size:9pt; }}
QLabel#bildirim {{ color:#fbbf24; padding:0px 18px; }}
QLabel#temaDugme {{ color:white; background:rgba(255,255,255,38); border-radius:8px; padding:5px 12px; margin:10px 16px 10px 4px; }}
QLabel#temaDugme:hover {{ background:rgba(255,255,255,70); }}

/* ---- V3 sayfa hiyerarşisi */
QLabel#v3PageTitle {{ color:{t['METIN']}; font-size:16pt; font-weight:700; padding:2px 0px; }}
QLabel#v3PageSubtitle {{ color:{t['SOLUK']}; font-size:9pt; padding-top:5px; }}
/* ---- özet kartları */
QFrame#kart {{ background:{t['KART']}; border:1px solid {t['KENAR']}; border-radius:12px; }}
QFrame#kart:hover {{ border:1px solid {t['VURGU']}; }}
QFrame#kart QLabel {{ background:transparent; }}
QLabel#kartSayi {{ font-size:22pt; font-weight:bold; color:{t['SAYI_MAVI']}; }}
QLabel#kartSayi[vurgu="mavi"] {{ color:{t['SAYI_MAVI']}; }}
QLabel#kartSayi[vurgu="yesil"] {{ color:{t['SAYI_YESIL']}; }}
QLabel#kartSayi[vurgu="kirmizi"] {{ color:{t['SAYI_KIRMIZI']}; }}
QLabel#kartSayi[vurgu="turuncu"] {{ color:{t['SAYI_TURUNCU']}; }}
QLabel#kartSayi[vurgu="mor"] {{ color:{t['SAYI_MOR']}; }}
QLabel#kartBaslik {{ color:{t['SOLUK']}; font-size:9pt; }}

/* ---- butonlar */
QPushButton {{ background:{t['KART']}; color:{t['METIN']}; border:1px solid {t['KENAR']}; border-radius:8px; padding:6px 14px; font-size:9.5pt; font-weight:600; }}
QPushButton:hover {{ background:{t['BHOV']}; }}
QPushButton:pressed {{ background:{t['SEC']}; }}
QPushButton:disabled {{ color:{t['SOLUK']}; background:{t['BASLIK']}; }}
QPushButton::menu-indicator {{ subcontrol-position:right center; subcontrol-origin:padding; right:6px; }}
QPushButton#vurgu {{ background:{t['VURGU']}; color:white; border:1px solid {t['VURGU']}; font-weight:bold; }}
QPushButton#vurgu:hover {{ background:{t['VURGU_K']}; border:1px solid {t['VURGU_K']}; }}
QPushButton#vurgu:disabled {{ background:{t['BASLIK']}; color:{t['SOLUK']}; border:1px solid {t['KENAR']}; }}
QPushButton#tehlike {{ color:{t['KIRMIZI']}; }}

/* ---- giriş alanları */
QLineEdit, QSpinBox, QDateEdit, QComboBox, QTextEdit, QPlainTextEdit {{
    background:{t['KART']}; color:{t['METIN']}; border:1px solid {t['KENAR']}; border-radius:8px; padding:5px 8px;
    selection-background-color:{t['VURGU']}; selection-color:white; }}
QLineEdit:focus, QSpinBox:focus, QDateEdit:focus, QComboBox:focus, QTextEdit:focus, QPlainTextEdit:focus {{ border:1px solid {t['VURGU']}; }}
QLineEdit:disabled, QComboBox:disabled {{ background:{t['BASLIK']}; color:{t['SOLUK']}; }}
QComboBox {{ padding:4px 9px; min-height:22px; }}
/* Açılır listeler: sağ tık QMenu ile aynı renk, kenarlık ve satır vurgusu.
   Yalnızca ComboBox/Completer popup'larına uygulanır; tablo başlıklarına dokunmaz. */
QComboBox QAbstractItemView, QCompleter QAbstractItemView {{
    background:{t['BASLIK']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:9px;
    outline:0; padding:5px;
    selection-background-color:{t['VURGU']}; selection-color:#FFFFFF;
}}
QComboBox QAbstractItemView::item, QCompleter QAbstractItemView::item {{
    background:{t['KART']}; color:{t['METIN']};
    padding:6px 11px; margin:2px 3px;
    min-height:17px; border:1px solid {t['KENAR']};
    border-radius:6px;
}}
QComboBox QAbstractItemView::item:hover, QCompleter QAbstractItemView::item:hover {{
    background:{t['VURGU']}; color:#FFFFFF;
    border:1px solid {t['VURGU']}; font-weight:600;
}}
QComboBox QAbstractItemView::item:selected, QCompleter QAbstractItemView::item:selected {{
    background:{t['VURGU']}; color:#FFFFFF;
    border:1px solid {t['VURGU']}; font-weight:600;
}}
QTableView QLineEdit {{ border-radius:0px; padding:0px 4px; border:1px solid {t['VURGU']}; }}
QComboBox QLineEdit {{ border:none; background:transparent; padding:0px; }}
/* Ok işaretini elle çizmek yerine Qt'nin yerel oku kullanılır.
   Önceki CSS üçgeni bazı Windows ölçeklendirmelerinde kısa çizgi gibi görünüyordu. */
QComboBox::drop-down {{ subcontrol-origin:padding; subcontrol-position:right center; border:none; width:28px; }}
QComboBox::down-arrow {{ }}
QSpinBox::up-button, QSpinBox::down-button {{ width:20px; border:none; background:transparent; subcontrol-origin:border; }}
QSpinBox::up-button {{ subcontrol-position:top right; }}
QSpinBox::down-button {{ subcontrol-position:bottom right; }}
QSpinBox::up-arrow {{ image:none; width:0px; height:0px; border-left:4px solid transparent; border-right:4px solid transparent;
    border-bottom:5px solid {t['SOLUK']}; }}
QSpinBox::down-arrow {{ image:none; width:0px; height:0px; border-left:4px solid transparent; border-right:4px solid transparent;
    border-top:5px solid {t['SOLUK']}; }}
QCheckBox {{ spacing:7px; }}
QCheckBox::indicator {{ width:16px; height:16px; border:1px solid {t['SOLUK']}; border-radius:4px; background:{t['KART']}; }}
QCheckBox::indicator:hover {{ border:1px solid {t['VURGU']}; }}
QCheckBox::indicator:checked {{ background:{t['VURGU']}; border:1px solid {t['VURGU']}; }}
QCheckBox:disabled {{ color:{t['SOLUK']}; }}
QGroupBox {{ background:{t['KART']}; border:1px solid {t['KENAR']}; border-radius:10px; margin-top:14px; padding:10px; }}
QGroupBox::title {{ subcontrol-origin:margin; left:14px; padding:0px 6px; color:{t['VURGU']}; font-weight:bold; }}

/* ---- modern sag tik ve acilir menuler (acik/koyu tema jetonlariyla) */
QMenu {{
    background:{t['BASLIK']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:9px;
    padding:5px; font-family:'Segoe UI'; font-size:9pt;
}}
QMenu::item {{
    background:{t['KART']}; color:{t['METIN']};
    padding:6px 28px 6px 11px; margin:2px 3px;
    min-height:17px; border:1px solid {t['KENAR']}; border-radius:6px;
}}
QMenu::item:selected {{
    background:{t['VURGU']}; color:#FFFFFF;
    border:1px solid {t['VURGU']}; border-left:3px solid {t['VURGU_K']};
    padding-left:9px; font-weight:600;
}}
QMenu::item:disabled {{ color:{t['SOLUK']}; background:transparent; }}
QMenu::icon {{ margin-left:4px; }}
QMenu::indicator {{ width:14px; height:14px; left:6px; }}
QMenu::separator {{
    height:1px; background:{t['KENAR']};
    margin:4px 7px; padding:0px;
}}

/* ---- sekmeler (hap biçimli) */
QTabWidget::pane {{ border:none; top:4px; }}
QTabBar {{ qproperty-drawBase:0; }}
QTabBar::tab {{ background:transparent; color:{t['SOLUK']}; padding:8px 18px; margin:0px 4px 0px 0px; border-radius:8px; font-weight:600; }}
QTabBar::tab:hover {{ background:{t['BHOV']}; color:{t['METIN']}; }}
QTabBar::tab:selected {{ background:{t['VURGU']}; color:white; }}

/* ---- tablo */
QTableView, QTableWidget {{ background:{t['KART']}; border:1px solid {t['KENAR']}; border-radius:10px; gridline-color:{t['KENAR']};
              selection-background-color:{t['SEC']}; selection-color:{t['METIN']}; }}
QTableView::item {{ padding:3px 6px; border-bottom:1px solid {t['KENAR']}; }}
QHeaderView {{ background:transparent; }}
QHeaderView::section {{ background:{t['BASLIK']}; color:{t['SOLUK']}; padding:10px 8px; border:none; border-bottom:1px solid {t['KENAR']}; }}
QHeaderView::section:hover {{ background:{t['BHOV']}; }}
QTableCornerButton::section {{ background:{t['BASLIK']}; border:none; }}
QTextEdit#detay {{ background:{t['KART']}; border:1px solid {t['KENAR']}; border-radius:10px; }}
QTextEdit#v3KayitDetayPanel {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:12px;
    padding:3px;
}}

/* ---- V3 özel pencere yüzeyleri */
QDialog#v3TakvimDialog, QDialog#v3ZincirDetayDialog, QDialog#v3FenIslemDialog,
QDialog#v3ParselHareketDetay, QDialog#v3GeometrisizDialog,
QDialog#v3HareketAyarDialog, QDialog#v3MahalleEslesmeDialog,
QDialog#v3KayitFormu, QDialog#v3TopluGuncelle, QDialog#v3SecimListeleri,
QDialog#v3SonSilinenler, QDialog#v3PasifParseller, QDialog#v3RaporAyar {{
    background:{t['BG']}; color:{t['METIN']};
}}
QLabel#v3ZincirDetayBaslik, QLabel#v3DetayBaslik {{
    border-radius:8px; font-weight:600;
}}
QLabel#v3DialogAciklama {{
    color:{t['METIN']}; background:{t['BASLIK']};
    border:1px solid {t['KENAR']}; border-radius:8px; padding:10px 12px;
}}
QCalendarWidget#v3TakvimAlan {{
    background:{t['KART']}; color:{t['METIN']};
}}
QPushButton#v3TakvimGezinme {{
    padding:5px 8px; font-weight:600;
}}
QTableWidget#v3ZincirHareketTablosu {{
    border-radius:9px; alternate-background-color:{t['BASLIK']};
}}

/* ---- V3 imar kayıt araçları ve filtre yüzeyleri */
QLineEdit#v3KayitArama {{
    background:{t['KART']}; border:1px solid {t['KENAR']};
    border-radius:8px; padding:7px 10px; min-height:22px;
}}
QLineEdit#v3KayitArama:focus {{
    border:1px solid {t['VURGU']}; background:{t['KART']};
}}
QComboBox#v3KayitGorunum {{
    background:{t['KART']}; border:1px solid {t['KENAR']};
    border-radius:8px; padding:6px 10px; min-height:22px;
}}
QWidget#v3KayitAracCubugu, QWidget#v3KayitFiltreCubugu,
QWidget#v3KayitTarihFiltreleri {{
    background:transparent;
}}
/* Ana kayıt ekranı: dikey alanı tabloya bırak, araçları kompakt tut. */
QWidget#v3KayitAracCubugu QPushButton,
QWidget#v3KayitAracCubugu QToolButton,
QWidget#v3KayitFiltreCubugu QPushButton,
QWidget#v3KayitTarihFiltreleri QPushButton,
QWidget#v3KayitTarihFiltreleri QToolButton {{
    min-height:27px; max-height:30px; padding:3px 8px;
    border-radius:6px; font-size:8.5pt;
}}
QWidget#v3KayitAracCubugu QLineEdit,
QWidget#v3KayitFiltreCubugu QComboBox,
QWidget#v3KayitTarihFiltreleri QComboBox,
QWidget#v3KayitTarihFiltreleri QLineEdit,
QWidget#v3KayitTarihFiltreleri QSpinBox {{
    min-height:26px; max-height:30px; padding:3px 6px;
    border-radius:6px; font-size:8.5pt;
}}
QWidget#v3KayitFiltreCubugu QCheckBox,
QWidget#v3KayitTarihFiltreleri QCheckBox {{
    spacing:5px; padding:1px 2px; font-size:8.5pt;
}}
QLabel#v3KayitSecimRozeti {{
    background:{t['BASLIK']}; color:{t['SOLUK']};
    border:1px solid {t['KENAR']}; border-radius:9px;
    padding:7px 12px; font-size:8.5pt; font-weight:750;
}}
QLabel#v3KayitSecimRozeti[secimVar="true"] {{
    background:{t['VURGU']}; color:#FFFFFF; border-color:{t['VURGU']};
}}
QTableView#v3KayitTablosu {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:12px;
    alternate-background-color:{t['BASLIK']};
    selection-background-color:{t['SEC']}; selection-color:{t['METIN']};
    font-size:9.5pt;
}}
QTableView#v3KayitTablosu::item {{
    padding:5px 8px;
    border-bottom:1px solid {t['KENAR']};
}}
QTableView#v3KayitTablosu::item:hover {{
    background:{t['BHOV']};
}}
QTableView#v3KayitTablosu QHeaderView::section {{
    background:{t['BASLIK']}; color:{t['METIN']};
    padding:10px 9px; min-height:34px;
    border:none; border-bottom:2px solid {t['KENAR']};
    font-size:9pt; font-weight:700;
}}
QDialog#v3KayitFormu QLineEdit, QDialog#v3KayitFormu QComboBox,
QDialog#v3TopluGuncelle QLineEdit, QDialog#v3TopluGuncelle QComboBox,
QDialog#v3RaporAyar QLineEdit {{
    min-height:25px; padding:5px 9px; border-radius:7px;
}}
QDialog#v3KayitFormu QPushButton, QDialog#v3TopluGuncelle QPushButton,
QDialog#v3SecimListeleri QPushButton, QDialog#v3SonSilinenler QPushButton,
QDialog#v3PasifParseller QPushButton, QDialog#v3RaporAyar QPushButton {{
    min-height:30px; padding:5px 12px;
}}
QDialog#v3KayitFormu QLabel, QDialog#v3TopluGuncelle QLabel {{
    color:{t['METIN']};
}}
QLabel#v3TopluBaslik {{
    color:{t['METIN']}; font-size:18px; font-weight:700; padding-bottom:2px;
}}
QLineEdit#v3TopluAlan, QComboBox#v3TopluAlan {{
    background:{t['KART']}; border:1px solid {t['KENAR']};
    border-radius:8px; padding:6px 9px; min-height:23px;
}}
QLineEdit#v3TopluAlan:focus, QComboBox#v3TopluAlan:focus {{
    border:1px solid {t['VURGU']};
}}
QCheckBox#v3TopluAlanSecimi {{
    spacing:8px; font-weight:600; padding:4px 2px;
}}
QPushButton#v3TopluUygula {{
    min-height:36px; padding:7px 18px; font-weight:700;
}}
QTableWidget#v3SilinenTablo {{
    border-radius:10px; alternate-background-color:{t['BASLIK']};
}}
QLabel#v3FormBaslik {{
    color:{t['METIN']}; font-size:18px; font-weight:700;
    padding-bottom:2px;
}}
QLabel#v3FormAciklama {{
    color:{t['SOLUK']}; padding-bottom:8px;
}}
QLabel#v3FormEtiket {{
    color:{t['METIN']}; font-weight:600; padding-right:5px;
}}
QLineEdit#v3FormAlani, QComboBox#v3FormAlani {{
    background:{t['KART']}; border:1px solid {t['KENAR']};
    border-radius:8px; padding:7px 10px; min-height:24px;
}}
QLineEdit#v3FormAlani:focus, QComboBox#v3FormAlani:focus {{
    border:1px solid {t['VURGU']};
}}
QLabel#v3FormIpucu {{
    color:{t['SOLUK']}; font-size:11px; padding:4px 7px;
    background:{t['BASLIK']}; border-radius:6px;
}}
QFrame#v3FormAyirici {{
    color:{t['KENAR']}; background:{t['KENAR']}; max-height:1px;
}}
QPushButton#v3FormKaydet {{
    min-height:36px; padding:7px 18px; font-weight:700;
}}
QMenu#v3KayitSagTikMenusu {{
    padding:7px; border-radius:10px;
}}

/* ---- V3 pasif parsel ve rapor ayarları */
QLabel#v3PasifBaslik, QLabel#v3RaporBaslik {{
    color:{t['METIN']}; font-size:19px; font-weight:700; padding-bottom:2px;
}}
QLabel#v3PasifAciklama, QLabel#v3RaporAciklama {{
    color:{t['SOLUK']}; padding-bottom:5px;
}}
QFrame#v3PasifAracCubugu {{
    background:{t['BASLIK']}; border:1px solid {t['KENAR']}; border-radius:11px;
}}
QLabel#v3PasifEtiket, QLabel#v3RaporEtiket {{
    color:{t['METIN']}; font-weight:600;
}}
QLineEdit#v3PasifArama, QLineEdit#v3RaporAlani {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:8px;
    padding:7px 10px; min-height:23px;
}}
QLineEdit#v3PasifArama:focus, QLineEdit#v3RaporAlani:focus {{
    border:1px solid {t['VURGU']};
}}
QLabel#v3PasifIpucu {{
    color:{t['SOLUK']}; font-size:11px;
}}
QLabel#v3PasifSayac {{
    color:{t['VURGU_K']}; background:{t['SEC']};
    border:1px solid {t['KENAR']}; border-radius:8px;
    padding:6px 11px; font-weight:700;
}}
QCheckBox#v3PasifOnayFiltresi, QCheckBox#v3RaporImza {{
    color:{t['METIN']}; font-weight:600; spacing:8px;
}}
QTableWidget#v3PasifTablo {{
    border-radius:11px; alternate-background-color:{t['BASLIK']};
}}
QDialog#v3RaporAyar QGroupBox#v3RaporGrup {{
    background:{t['KART']}; border:1px solid {t['KENAR']};
    border-radius:11px; margin-top:13px; padding:10px;
}}
QDialog#v3RaporAyar QGroupBox#v3RaporGrup::title {{
    color:{t['VURGU_K']}; font-weight:700; padding:0px 7px;
}}

/* ---- V3 TKGM yardımcı pencereleri */
QDialog#v3HareketAyarDialog QLineEdit#v3HareketAdres,
QDialog#v3MahalleEslesmeDialog QComboBox#v3MahalleEslesmeSecim {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:8px;
    padding:7px 10px; min-height:24px;
}}
QDialog#v3HareketAyarDialog QLineEdit#v3HareketAdres:focus,
QDialog#v3MahalleEslesmeDialog QComboBox#v3MahalleEslesmeSecim:focus {{
    border:1px solid {t['VURGU']};
}}
QDialog#v3HareketAyarDialog QPushButton#v3HareketIslem,
QDialog#v3MahalleEslesmeDialog QPushButton#v3MahalleEslesmeUygula {{
    min-height:31px; padding:6px 13px; font-weight:600;
}}
QDialog#v3FenIslemDialog QLabel {{
    color:{t['METIN']};
}}
QDialog#v3FenIslemDialog QLineEdit,
QDialog#v3FenIslemDialog QComboBox {{
    min-height:24px; padding:6px 9px; border-radius:8px;
}}
QDialog#v3FenIslemDialog QPushButton {{
    min-height:32px; padding:6px 14px;
}}

/* ---- V3 harita ve parsel yardımcı yüzeyleri */
QDialog#v3GeometrisizDialog QTableWidget#v3GeometrisizTablo {{
    border-radius:10px; alternate-background-color:{t['BASLIK']};
}}
QDialog#v3GeometrisizDialog QPushButton#v3GeometrisizKapat {{
    min-height:32px; padding:6px 18px; font-weight:600;
}}
QGroupBox#v3ParselForm {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:11px;
    margin-top:13px; padding:10px;
}}
QGroupBox#v3ParselForm::title {{
    color:{t['VURGU_K']}; font-weight:700; padding:0px 7px;
}}
QLabel#v3ParselFormEtiket {{
    color:{t['SOLUK']}; font-weight:600;
}}
QGroupBox#v3ParselForm QLineEdit,
QGroupBox#v3ParselForm QComboBox {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:8px;
    padding:6px 9px; min-height:24px;
}}
QGroupBox#v3ParselForm QLineEdit:focus,
QGroupBox#v3ParselForm QComboBox:focus {{
    border:1px solid {t['VURGU']};
}}
QFrame#v3ParselDetayPanel {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:12px;
}}
QLabel#v3ParselPanelTitle {{
    color:{t['METIN']}; font-size:14px; font-weight:700;
}}

/* ---- V3 Fen Klasörü filtre, tablo ve zincir alanı */
QLineEdit#v3FenAda, QLineEdit#v3FenParsel,
QComboBox#v3FenMahalle {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:8px;
    padding:6px 9px; min-height:22px;
}}
QLineEdit#v3FenAda:focus, QLineEdit#v3FenParsel:focus,
QComboBox#v3FenMahalle:focus {{
    border:1px solid {t['VURGU']};
}}
QLabel#v3FenEtiket {{
    color:{t['METIN']}; font-weight:600;
}}
QLabel#v3FenBilgi {{
    color:{t['SOLUK']}; background:{t['BASLIK']};
    border:1px solid {t['KENAR']}; border-radius:9px;
    padding:9px 11px;
}}
QTableWidget#v3FenTablo {{
    border-radius:11px; alternate-background-color:{t['BASLIK']};
}}
QLabel#v3FenSayac {{
    color:{t['VURGU_K']}; font-weight:700; padding:5px 2px;
}}
QWidget#v3FenZincirGrafik {{
    background:{t['KART']}; border:1px solid {t['KENAR']};
    border-radius:11px;
}}

/* ---- V3 grafikler ve parsel zincir detay görünümü */
QWidget#v3GrafikKutu {{
    background:{t['KART']}; border:1px solid {t['KENAR']}; border-radius:11px;
}}
QTabWidget#v3GrafikSekmeleri::pane,
QTabWidget#v3ZincirDetaySekmeler::pane {{
    border:1px solid {t['KENAR']}; border-radius:10px;
    background:{t['KART']}; top:-1px;
}}
QTabWidget#v3GrafikSekmeleri QTabBar::tab,
QTabWidget#v3ZincirDetaySekmeler QTabBar::tab {{
    background:{t['BASLIK']}; color:{t['SOLUK']};
    border:1px solid {t['KENAR']}; border-bottom:0;
    padding:8px 16px; margin-right:4px;
    border-top-left-radius:8px; border-top-right-radius:8px;
}}
QTabWidget#v3GrafikSekmeleri QTabBar::tab:selected,
QTabWidget#v3ZincirDetaySekmeler QTabBar::tab:selected {{
    background:{t['KART']}; color:{t['VURGU_K']}; font-weight:700;
}}
QLabel#v3GrafikBilgi {{
    color:{t['SOLUK']}; background:{t['BASLIK']};
    border:1px solid {t['KENAR']}; border-radius:8px; padding:8px 11px;
}}
QComboBox#v3GrafikDonem {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:8px;
    padding:6px 10px; min-height:22px;
}}
QComboBox#v3GrafikDonem:focus {{ border:1px solid {t['VURGU']}; }}
QLabel#v3ZincirOzetMesaj {{
    background:{t['BASLIK']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:10px; padding:14px;
}}
QLabel#v3ZincirOzetEtiket {{ color:{t['VURGU_K']}; font-weight:700; padding:5px 4px; }}
QLabel#v3ZincirOzetDeger {{ color:{t['METIN']}; padding:5px 4px; }}
QTableWidget#v3ZincirHareketTablosu {{
    border-radius:10px; alternate-background-color:{t['BASLIK']};
}}

/* ---- V3 kayıt filtreleri ve durum lejantı */
QWidget#v3KayitFiltreCubugu QCheckBox,
QWidget#v3KayitTarihFiltreleri QCheckBox {{
    color:{t['METIN']}; spacing:7px; padding:3px 2px;
    font-weight:600;
}}
QWidget#v3KayitFiltreCubugu QCheckBox:hover,
QWidget#v3KayitTarihFiltreleri QCheckBox:hover {{
    color:{t['VURGU_K']};
}}
QSpinBox#v3GecikmeEsigi {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:7px;
    padding:5px 8px; min-width:58px;
}}
QSpinBox#v3GecikmeEsigi:focus {{
    border:1px solid {t['VURGU']};
}}
QFrame#v3KayitLejant {{
    background:{t['BASLIK']}; border:1px solid {t['KENAR']};
    border-radius:9px;
}}
QLabel#v3KayitLejantBaslik {{
    color:{t['VURGU_K']}; font-weight:700; padding:2px 5px;
}}
QLabel#v3KayitDurumSatiri {{
    color:{t['SOLUK']}; padding:4px 2px; font-weight:600;
}}
QLabel#v3KayitDosyaLejant {{
    color:{t['SOLUK']}; padding-left:10px;
}}

/* ---- kaydırma çubukları */
QScrollBar:vertical {{ background:transparent; width:11px; margin:2px; }}
QScrollBar:horizontal {{ background:transparent; height:11px; margin:2px; }}
QScrollBar::handle:vertical {{ background:{t['KENAR']}; border-radius:4px; min-height:30px; }}
QScrollBar::handle:horizontal {{ background:{t['KENAR']}; border-radius:4px; min-width:30px; }}
QScrollBar::handle:hover {{ background:{t['SOLUK']}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width:0px; height:0px; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background:transparent; }}

QSplitter::handle {{ background:{t['KENAR']}; border-radius:2px; }}
QSplitter::handle:horizontal {{ width:5px; margin:3px 1px; }}
QSplitter::handle:vertical {{ height:5px; margin:1px 3px; }}
QSplitter::handle:hover {{ background:{t['VURGU']}; }}
QProgressBar {{ background:{t['KENAR']}; border:none; border-radius:5px; }}
QProgressBar::chunk {{ background:{t['VURGU']}; border-radius:5px; }}
QLabel#hap {{ border-radius:9px; padding:2px 10px; font-weight:bold; }}

/* ---- V3 bütün ekranlarda ortak okunabilirlik ve boşluk standardı */
QWidget {{ font-family:"Segoe UI"; font-size:9.5pt; }}
QPushButton {{
    min-height:32px; padding:7px 13px; border-radius:8px;
}}
QLineEdit, QComboBox, QSpinBox, QDateEdit {{
    min-height:27px; padding:6px 10px; border-radius:8px;
}}
QCheckBox {{ padding:3px 4px; spacing:8px; }}
QTableWidget, QTableView {{
    border-radius:12px; alternate-background-color:{t['BASLIK']};
}}
QTableWidget::item, QTableView::item {{
    padding:6px 8px; border-bottom:1px solid {t['KENAR']};
}}
QTableWidget QHeaderView::section, QTableView QHeaderView::section {{
    background:{t['BASLIK']}; color:{t['METIN']};
    padding:10px 9px; min-height:32px;
    border:none; border-bottom:2px solid {t['KENAR']};
    font-weight:700;
}}
/* Ana kayıt ekranı araç ve filtre satırları çerçevesiz; alanı arka planla bütünleştir. */
QWidget#v3KayitAracCubugu, QWidget#v3KayitFiltreCubugu,
QWidget#v3KayitTarihFiltreleri {{
    background:transparent; border:none; border-radius:0; padding:0;
}}
QLabel#v3PageTitle {{ font-size:17pt; padding:3px 0px; }}
QLabel#v3PageSubtitle {{ font-size:9.5pt; }}
QLabel#kartSayi {{ font-size:24pt; }}
QLabel#kartBaslik {{ font-size:9.5pt; font-weight:600; }}
QFrame#kart {{ border-radius:14px; }}
QFrame#v3GrafikKutu {{
    background:{t['KART']}; border:1px solid {t['KENAR']};
    border-radius:13px;
}}
QTableWidget#v3FenTablo, QTableWidget#v3ZincirHareketTablosu,
QTableWidget#v3SilinenTablo, QTableWidget#v3PasifTablo {{
    background:{t['KART']}; alternate-background-color:{t['BASLIK']};
    border:1px solid {t['KENAR']}; border-radius:12px;
}}
QLabel#v3FenEtiket, QLabel#v3FenBilgi {{
    color:{t['METIN']}; font-weight:600;
}}
QLineEdit#v3FenMahalle, QLineEdit#v3FenAda, QLineEdit#v3FenParsel {{
    min-height:29px; padding:6px 10px;
}}

QLabel#v3KayitSecimRozeti {{
    background:{t['BASLIK']}; color:{t['SOLUK']};
    border:1px solid {t['KENAR']}; border-radius:9px;
    padding:7px 12px; font-size:8.5pt; font-weight:750;
}}
QLabel#v3KayitSecimRozeti[secimVar="true"] {{
    background:{t['VURGU']}; color:#FFFFFF; border-color:{t['VURGU']};
}}
/* ---- V3 premium ortak arayüz standardı: tüm modüller ve diyaloglar */
QMainWindow, QDialog {{
    background:{t['BG']}; color:{t['METIN']};
}}
QDialog {{
    border:1px solid {t['KENAR']};
}}
QGroupBox {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:13px;
    margin-top:14px; padding:16px 12px 12px 12px;
    font-weight:700;
}}
QGroupBox::title {{
    subcontrol-origin:margin; left:14px; padding:0 7px;
    color:{t['VURGU_K']}; background:{t['BG']};
}}
QPushButton {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:8px;
    padding:7px 13px; min-height:30px; font-weight:600;
}}
QPushButton:hover {{
    background:{t['BASLIK']}; border-color:{t['VURGU']};
}}
QPushButton:pressed {{
    background:{t['VURGU']}; color:#FFFFFF;
}}
QPushButton:disabled {{
    color:{t['SOLUK']}; background:{t['BG']}; border-color:{t['KENAR']};
}}
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QDateTimeEdit {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:8px;
    padding:7px 10px; selection-background-color:{t['VURGU']};
    selection-color:#FFFFFF; min-height:25px;
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus, QDateTimeEdit:focus {{
    border:1px solid {t['VURGU']};
}}
QComboBox::drop-down {{ border:0; width:25px; }}
QComboBox QAbstractItemView {{
    background:{t['KART']}; color:{t['METIN']};
    selection-background-color:{t['VURGU']}; selection-color:#FFFFFF;
    border:1px solid {t['KENAR']}; padding:5px;
}}
QMenu {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:9px; padding:5px;
}}
QMenu::item {{ padding:8px 24px; border-radius:5px; }}
QMenu::item:selected {{ background:{t['VURGU']}; color:#FFFFFF; }}
QTabWidget::pane {{
    border:1px solid {t['KENAR']}; border-radius:10px; top:-1px;
    background:{t['KART']};
}}
QTabBar::tab {{
    background:{t['BASLIK']}; color:{t['SOLUK']};
    padding:9px 15px; margin-right:4px;
    border:1px solid {t['KENAR']}; border-bottom:0;
    border-top-left-radius:8px; border-top-right-radius:8px;
    font-weight:600;
}}
QTabBar::tab:selected {{
    background:{t['KART']}; color:{t['VURGU_K']};
    border-color:{t['VURGU']}; border-bottom:2px solid {t['VURGU']};
}}
QTableWidget, QTableView, QTreeWidget, QTreeView {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:11px;
    gridline-color:{t['KENAR']}; alternate-background-color:{t['BASLIK']};
    selection-background-color:{t['VURGU']}; selection-color:#FFFFFF;
    outline:0; padding:3px;
}}
QTableWidget::item, QTableView::item, QTreeWidget::item, QTreeView::item {{
    padding:7px 8px; border-bottom:1px solid {t['KENAR']};
}}
QTableWidget::item:selected, QTableView::item:selected,
QTreeWidget::item:selected, QTreeView::item:selected {{
    background:{t['VURGU']}; color:#FFFFFF;
}}
QHeaderView::section {{
    background:{t['BASLIK']}; color:{t['METIN']};
    padding:10px 9px; min-height:32px;
    border:0; border-bottom:2px solid {t['KENAR']};
    font-weight:700;
}}
QCheckBox, QRadioButton {{ color:{t['METIN']}; spacing:8px; padding:3px; }}
QCheckBox::indicator, QRadioButton::indicator {{ width:17px; height:17px; }}
QProgressBar {{
    background:{t['BASLIK']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:6px;
    text-align:center; min-height:12px;
}}
QProgressBar::chunk {{ background:{t['VURGU']}; border-radius:5px; }}
QLabel#v3PageTitle {{ color:{t['METIN']}; font-size:19pt; font-weight:750; }}
QLabel#v3PageSubtitle {{ color:{t['SOLUK']}; font-size:9.5pt; }}
QFrame#v3ParselHero {{
    background:{t['BASLIK']}; border:1px solid {t['KENAR']};
    border-left:5px solid {t['VURGU']}; border-radius:13px;
}}
QLabel#v3ParselHeroTitle {{ color:{t['METIN']}; font-size:17pt; font-weight:750; }}
QLabel#v3ParselHeroSub {{ color:{t['SOLUK']}; font-size:9pt; }}
QLabel#v3ParselSayac {{
    background:{t['KART']}; color:{t['METIN']};
    border:1px solid {t['KENAR']}; border-radius:10px;
    padding:9px 13px; font-weight:700;
}}
QFrame#v3ParselDetayPanel {{
    background:{t['BASLIK']}; border:1px solid {t['KENAR']}; border-radius:13px;
}}
QTableView#v3ParselTablo::item:selected {{
    background:#1769D2; color:#FFFFFF;
}}
QTableView#v3ParselTablo QHeaderView::section {{
    padding:11px 8px; font-weight:750;
}}
/* ---- V3 raporlama KPI kartlari */
QFrame#v3RaporOzetKarti {{
    background:{t['KART']}; border:1px solid {t['KENAR']};
    border-radius:12px;
}}
QFrame#v3RaporOzetKarti[vurgu="mavi"] {{ border-top:4px solid {t['SAYI_MAVI']}; }}
QFrame#v3RaporOzetKarti[vurgu="mor"] {{ border-top:4px solid {t['SAYI_MOR']}; }}
QFrame#v3RaporOzetKarti[vurgu="yesil"] {{ border-top:4px solid {t['SAYI_YESIL']}; }}
QFrame#v3RaporOzetKarti[vurgu="turuncu"] {{ border-top:4px solid {t['SAYI_TURUNCU']}; }}
QLabel#v3RaporOzetEtiket {{
    color:{t['SOLUK']}; font-size:8pt; font-weight:700;
}}
QLabel#v3RaporOzetDeger {{
    color:{t['METIN']}; font-size:18pt; font-weight:750;
}}
/* ---- V3 Fen Klasörü çalışma alanı */
QFrame#v3FenFiltreKarti, QFrame#v3FenIslemKarti {{
    background:{t['KART']}; border:1px solid {t['KENAR']};
    border-radius:12px;
}}
QLabel#v3FenBolumEtiketi {{
    color:{t['VURGU_K']}; font-size:8pt; font-weight:800;
    letter-spacing:1px; padding:3px 4px;
}}
QLineEdit#v3FenSonucArama {{
    min-height:31px; padding:6px 11px; border-radius:9px;
}}
QLabel#v3FenSayac {{
    background:{t['BASLIK']}; color:{t['SOLUK']};
    border:1px solid {t['KENAR']}; border-radius:8px;
    padding:7px 10px; font-weight:650;
}}
/* Kompakt araç çubukları: ortak genel QPushButton ölçülerini bu alanlarda geçersiz kıl. */
QWidget#v3KayitAracCubugu QPushButton,
QWidget#v3KayitAracCubugu QToolButton,
QWidget#v3KayitFiltreCubugu QPushButton,
QWidget#v3KayitTarihFiltreleri QPushButton,
QWidget#v3KayitTarihFiltreleri QToolButton {{
    min-height:25px; max-height:29px; padding:3px 8px;
    border-radius:6px; font-size:8.5pt;
}}
QWidget#v3KayitAracCubugu QLineEdit,
QWidget#v3KayitFiltreCubugu QComboBox,
QWidget#v3KayitTarihFiltreleri QComboBox,
QWidget#v3KayitTarihFiltreleri QLineEdit,
QWidget#v3KayitTarihFiltreleri QSpinBox {{
    min-height:25px; max-height:29px; padding:3px 7px;
    border-radius:6px; font-size:8.5pt;
}}
QWidget#v3KayitFiltreCubugu QCheckBox,
QWidget#v3KayitTarihFiltreleri QCheckBox {{
    padding:1px 2px; spacing:5px; font-size:8.5pt;
}}
QFrame#v3FenFiltreKarti QPushButton,
QFrame#v3FenIslemKarti QPushButton#v3FenIslemDugmesi {{
    min-height:25px; max-height:28px; padding:3px 8px;
    border-radius:6px; font-size:8.5pt;
}}
QFrame#v3FenFiltreKarti QLineEdit,
QFrame#v3FenFiltreKarti QComboBox {{
    min-height:25px; max-height:29px; padding:3px 7px;
    border-radius:6px; font-size:8.5pt;
}}
QFrame#v3ParselAracKarti QPushButton {{
    min-height:26px; max-height:30px; padding:3px 9px;
    border-radius:6px; font-size:8.5pt;
}}
QFrame#v3ParselFiltreKarti QPushButton,
QFrame#v3ParselForm QPushButton {{
    min-height:26px; max-height:30px; padding:3px 9px;
    border-radius:6px; font-size:8.5pt;
}}
"""


def palet_yap(t):
    from PySide6 import QtGui  # tembel import: modül PySide6 olmadan da (jeton/QSS testi için) yüklenebilir
    p = QtGui.QPalette()
    R = QtGui.QPalette.ColorRole
    G = QtGui.QPalette.ColorGroup
    for rol, anahtar in ((R.Window, "BG"), (R.WindowText, "METIN"), (R.Base, "KART"), (R.AlternateBase, "BASLIK"),
                         (R.Text, "METIN"), (R.Button, "KART"), (R.ButtonText, "METIN"), (R.ToolTipBase, "KART"),
                         (R.ToolTipText, "METIN"), (R.PlaceholderText, "SOLUK"), (R.BrightText, "KIRMIZI")):
        p.setColor(rol, QtGui.QColor(t[anahtar]))
    p.setColor(R.Highlight, QtGui.QColor(t["VURGU"]))
    p.setColor(R.HighlightedText, QtGui.QColor("white"))
    for rol in (R.WindowText, R.Text, R.ButtonText):
        p.setColor(G.Disabled, rol, QtGui.QColor(t["SOLUK"]))
    return p
