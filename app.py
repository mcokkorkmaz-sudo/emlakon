import streamlit as st
import json
import urllib.request

# ---------------------------------------------------------------------------
# YAPILANDIRMA
# ---------------------------------------------------------------------------
APPS_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbyHMuoLBaGdeY5hKaAxEmrJfFndwhSQRq-V_z6MwSyo0O7ywDjAmWFL-ugKq_C_Ab6N/exec"
GIRIS_SIFRESI = "emlakon10"  # 👈 Sitenin giriş şifresini buradan değiştirebilirsiniz.

st.set_page_config(
    page_title="EMLAKON - Ortak İlan Portalı",
    page_icon="🏠",
    layout="wide"
)

# ---------------------------------------------------------------------------
# ŞİFRE İLE GİRİŞ KONTROLÜ
# ---------------------------------------------------------------------------
if "giris_yapildi" not in st.session_state:
    st.session_state["giris_yapildi"] = False

if not st.session_state["giris_yapildi"]:
    st.title("🔒 EMLAKON Portalı Girişi")
    sifre_input = st.text_input("Lütfen Portal Giriş Şifresini Giriniz:", type="password")
    if st.button("Giriş Yap"):
        if sifre_input == GIRIS_SIFRESI:
            st.session_state["giris_yapildi"] = True
            st.success("Giriş başarılı! Yükleniyor...")
            st.rerun()
        else:
            st.error("Hatalı şifre! Lütfen tekrar deneyiniz.")
    st.stop() # Şifre doğru girilene kadar alt kodlar çalışmaz.

# ---------------------------------------------------------------------------
# VERİ ÇEKME VE GÖNDERME FONKSİYONLARI
# ---------------------------------------------------------------------------
def verileri_getir():
    try:
        req = urllib.request.Request(APPS_SCRIPT_URL, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        st.error(f"Veri çekilirken hata oluştu: {e}")
        return []

def veri_gonder(veri):
    try:
        json_data = json.dumps(veri).encode('utf-8')
        req = urllib.request.Request(
            APPS_SCRIPT_URL,
            data=json_data,
            headers={'Content-Type': 'application/json'},
            method='POST'
        )
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode('utf-8'))
            return res.get("result") == "success"
    except Exception as e:
        st.error(f"Veri gönderilirken hata oluştu: {e}")
        return False

# ---------------------------------------------------------------------------
# DİNAMİK KONUM VERİSİ (İl / İlçe Örneği)
# ---------------------------------------------------------------------------
ILLER = ["Balıkesir", "İzmir", "İstanbul", "Ankara", "Bursa", "Çanakkale", "Diğer"]
ILCELER = {
    "Balıkesir": ["Ayvalık", "Edremit", "Burhaniye", "Bandırma", "Altıeylül", "Karesi", "Diğer"],
    "İzmir": ["Dikili", "Bergama", "Karşıyaka", "Alsancak", "Çeşme", "Urla", "Diğer"],
    "İstanbul": ["Kadıköy", "Beşiktaş", "Üsküdar", "Şişli", "Diğer"],
    "Diğer": ["Diğer"]
}

# ---------------------------------------------------------------------------
# ARAYÜZ (WEB DÜZENİ)
# ---------------------------------------------------------------------------
st.title("🏠 EMLAKON | Ortak İlan PortföY Havuzu")
st.caption("Gayrimenkul danışmanları ortak portföy paylaşım ağı")

# Düzenlenecek ilan durum hafızası
if "duzenlenecek_ilan" not in st.session_state:
    st.session_state["duzenlenecek_ilan"] = None

# Yan Menü (Sidebar) - Yeni İlan Ekleme ve Düzenleme Formu
with st.sidebar:
    duzenleme_modu = st.session_state["duzenlenecek_ilan"] is not None
    
    if duzenleme_modu:
        st.header("✏️ İlanı Düzenle")
        secili = st.session_state["duzenlenecek_ilan"]
    else:
        st.header("➕ Yeni İlan Ekle")
        secili = {}

    with st.form("ilan_formu", clear_on_submit=not duzenleme_modu):
        g_tipi = st.selectbox("Gayrimenkul Tipi", ["Konut", "Müstakil Ev / Villa", "Arsa / Tarla", "Ticari", "Diğer"])
        islem_tipi = st.selectbox("İşlem Tipi", ["Satılık", "Kiralık", "Devren", "Günlük Kiralık"])
        
        # Konum Seçimleri (3 Kutucuk)
        st.markdown("**Konum Bilgileri**")
        il = st.selectbox("İl", ILLER)
        ilce_listesi = ILCELER.get(il, ["Diğer"])
        ilce = st.selectbox("İlçe", ilce_listesi)
        mahalle = st.text_input("Mahalle / Bölge", value=secili.get("Mahalle", ""), placeholder="Örn: 150 Evler Mah.")
        
        fiyat = st.text_input("Fiyat", value=secili.get("Fiyat", ""), placeholder="Örn: 4.500.000 TL")
        m2 = st.text_input("M²", value=secili.get("M2", ""), placeholder="Örn: 120")
        oda = st.text_input("Oda Sayısı", value=secili.get("Oda Sayısı", ""), placeholder="Örn: 3+1")
        durum = st.selectbox("Durum", ["Aktif", "Pasif", "Satıldı", "Kiralandı"])
        
        # 4 Firma Seçeneği
        buro = st.selectbox("Emlak Bürosu", [
            "Çokkorkmaz Gayrimenkul",
            "Biret Emlak",
            "Platform Emlak",
            "Ayvalık Emlak Pazarı"
        ])
        
        link = st.text_input("Web İlan Linki", value=secili.get("Web İlan Linki", ""), placeholder="https://...")
        notlar = st.text_area("İlan Notları", value=secili.get("Not", ""), placeholder="İlave açıklamalar...")

        kaydet_btn = st.form_submit_button("🚀 İlanı Güncelle" if duzenleme_modu else "🚀 İlanı Kaydet")

    if duzenleme_modu and st.button("❌ Düzenlemeyi İptal Et"):
        st.session_state["duzenlenecek_ilan"] = None
        st.rerun()

    if kaydet_btn:
        if not mahalle or not fiyat:
            st.warning("Lütfen Mahalle ve Fiyat alanlarını doldurun.")
        else:
            tam_konum = f"{il} / {ilce} / {mahalle}"
            yeni_veri = {
                "Gayrimenkul Tipi": g_tipi,
                "İşlem Tipi": islem_tipi,
                "Konum (İlçe/Mahalle)": tam_konum,
                "Fiyat": fiyat,
                "M2": m2,
                "Oda Sayısı": oda,
                "Durum": durum,
                "Emlak Bürosu": buro,
                "Web İlan Linki": link,
                "Not": notlar
            }
            if veri_gonder(yeni_veri):
                st.success("İlan başarıyla kaydedildi!")
                st.session_state["duzenlenecek_ilan"] = None
                st.rerun()

# Ana Ekran - Veri Listeleme
ilanlar = verileri_getir()

if ilanlar:
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        arama = st.text_input("🔍 Kelime / Not Ara", placeholder="Aramak istediğiniz kelimeyi yazın...")
    with col2:
        f_islem = st.selectbox("İşlem Tipi Filtresi", ["Tümü", "Satılık", "Kiralık", "Devren", "Günlük Kiralık"])
    with col3:
        f_gtipi = st.selectbox("Gayrimenkul Tipi Filtresi", ["Tümü"] + list(set(x.get("Gayrimenkul Tipi", "") for x in ilanlar if x.get("Gayrimenkul Tipi"))))
    with col4:
        f_durum = st.selectbox("Durum Filtresi", ["Tümü", "Aktif", "Pasif", "Satıldı", "Kiralandı"])

    filtreli = []
    for item in ilanlar:
        if f_islem != "Tümü" and item.get("İşlem Tipi") != f_islem:
            continue
        if f_gtipi != "Tümü" and item.get("Gayrimenkul Tipi") != f_gtipi:
            continue
        if f_durum != "Tümü" and item.get("Durum") != f_durum:
            continue
        if arama:
            birlesik = f"{item.get('Konum (İlçe/Mahalle)', '')} {item.get('Not', '')} {item.get('Emlak Bürosu', '')}".lower()
            if arama.lower() not in birlesik:
                continue
        filtreli.append(item)

    st.subheader(f"📊 İlan Listesi ({len(filtreli)} İlan)")

    # İlan Düzenleme Özellikli Kart Görünümü
    for idx, item in enumerate(filtreli):
        with st.expander(f"🏠 {item.get('Gayrimenkul Tipi', '')} - {item.get('İşlem Tipi', '')} | {item.get('Konum (İlçe/Mahalle)', '')} | {item.get('Fiyat', '')}"):
            c1, c2, c3 = st.columns([2, 2, 1])
            with c1:
                st.write(f"**Emlak Bürosu:** {item.get('Emlak Bürosu', '')}")
                st.write(f"**M² / Oda:** {item.get('M2', '')} m² - {item.get('Oda Sayısı', '')}")
                st.write(f"**Durum:** {item.get('Durum', '')}")
            with c2:
                st.write(f"**Notlar:** {item.get('Not', '')}")
                if item.get("Web İlan Linki"):
                    st.markdown(f"[🔗 İlan Linkine Git]({item.get('Web İlan Linki')})")
            with c3:
                if st.button("✏️ Düzenle", key=f"edit_{idx}"):
                    st.session_state["duzenlenecek_ilan"] = item
                    st.rerun()

else:
    st.info("Henüz eklenmiş bir ilan bulunmuyor veya veriler yüklenemedi.")