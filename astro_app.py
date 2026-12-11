import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date, time, timedelta, timezone
from skyfield.api import load, Topos
import streamlit.components.v1 as components

st.set_page_config(page_title="Shweyamin Astro - မြန်မာ့နက္ခတ်ဗေဒင်", page_icon="🪐", layout="wide")

st.subheader("🪐 Shweyamin Astro - မြန်မာ့နက္ခတ်ဗေဒင်နှင့် ဇာတာတွက်ချက်မှု စနစ်")

CITIES = {
    "မန္တလေး (Mandalay)": (21.9588, 96.0891),
    "ရန်ကုန် (Yangon)": (16.8409, 96.1735),
    "ကသာ (Katha)": (24.1754, 96.3414),
    "အင်းတော် (Indaw)": (24.2214, 96.1433),
    "ဗန်းမောက် (Banmauk)": (24.4008, 95.8578),
    "ကောလင်း (Kawlin)": (23.7901, 95.6802),
    "ဝန်းသို (Wuntho)": (23.8932, 95.6748),
    "ပင်လည်ဘူး (Pinlebu)": (24.0904, 95.3812),
    "ထီးချိုင့် (Tigyaing)": (23.7558, 96.1461),
    "ရွှေကူ (Shwegu)": (24.2267, 96.7909),
    "ဗန်းမော် (Bhamo)": (24.2526, 97.2336),
    "မိုးညှင်း (Mohnyin)": (24.7791, 96.3732),
    "မဘိမ်း (Mabein)": (23.4833, 96.6167),
    "နေပြည်တော် (Naypyidaw)": (19.7633, 96.0785),
    "တောင်ကြီး (Taunggyi)": (20.7892, 97.0378),
    "မော်လမြိုင် (Mawlamyine)": (16.4905, 97.6283),
    "ပုသိမ် (Pathein)": (16.7792, 94.7321),
    "မြစ်ကြီးနား (Myitkyina)": (25.3833, 97.4000),
    "စစ်ကိုင်း (Sagaing)": (21.8787, 95.9797),
    "မုံရွာ (Monywa)": (22.1086, 95.1358),
    "ရွှေဘို (Shwebo)": (22.5693, 95.6982),
    "ကလေးမြို့ (Kalay)": (23.1888, 94.0512),
    "တမူး (Tamu)": (24.2189, 94.3106),
    "မိုးကုတ် (Mogok)": (22.9177, 96.5060),
    "ပြင်ဦးလွင် (Pyin Oo Lwin)": (22.0350, 96.4568),
    "မိတ္ထီလာ (Meiktila)": (20.8778, 95.8584),
    "မြင်းခြံ (Myingyan)": (21.4600, 95.3884),
    "ညောင်ဦး / ပုဂံ (Nyaung-U / Bagan)": (21.1717, 94.8585),
    "ကျောက်ဆည် (Kyaukse)": (21.6056, 96.1350),
    "မကွေး (Magway)": (20.1496, 94.9325),
    "ပခုက္ကူ (Pakokku)": (21.3349, 95.0844),
    "မင်းဘူး (Minbu)": (20.1811, 94.8769),
    "သရက် (Thayet)": (19.3208, 95.1828),
    "အောင်လံ (Aunglan)": (19.3667, 95.2167),
    "ပဲခူး (Bago)": (17.3352, 96.4814),
    "ပြည် (Pyay)": (18.8246, 95.2222),
    "တောင်ငူ (Taungoo)": (18.9429, 96.4341),
    "လားရှိုး (Lashio)": (22.9359, 97.7498),
    "ကျိုင်းတုံ (Kengtung)": (21.2936, 99.6078),
    "တာချီလိတ် (Tachileik)": (20.4475, 99.8808),
    "မူဆယ် (Muse)": (23.9961, 97.9014),
    "ကလော (Kalaw)": (20.6333, 96.5667),
    "လွိုင်ကော် (Loikaw)": (19.6742, 97.2094),
    "ဘားအံ (Hpa-An)": (16.8895, 97.6348),
    "မြဝတီ (Myawaddy)": (16.6891, 98.5089),
    "ထားဝယ် (Dawei)": (14.0823, 98.1915),
    "မြိတ် (Myeik)": (12.4395, 98.6003),
    "ကော့သောင်း (Kawthaung)": (9.9825, 98.5503),
    "စစ်တွေ (Sittwe)": (20.1462, 92.8984),
    "ကျောက်ဖြူ (Kyaukpyu)": (19.4326, 93.5488),
    "သံတွဲ (Thandwe)": (18.4608, 94.3667),
    "ဟင်္သာတ (Hinthada)": (17.6494, 95.4571),
    "မအူပင် (Maubin)": (16.7314, 95.6544),
    "ဖျာပုံ (Pyapon)": (16.2854, 95.6788),
    "ဟားခါး (Hakha)": (22.6445, 93.6108)
}

ZODIAC_SIGNS = [
    "မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်",
    "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်"
]

NAKSHATRAS = [
    "အဿဝဏီ", "ဘရဏီ", "ကြတ္တိကာ", "ရောဟဏီ", "မိဂသီ", "အဒြ",
    "ပုဏ္ဏဖုသျှု", "ဖုသျှ", "အသလိဿ", "မာဃ", "ပြုဗ္ဗာဖလဂုနီ", "ဥတ္တရာဖလဂုနီ",
    "ဟဿဒ", "စိတြ", "သွာတိ", "ဝိသာခါ", "အနုရာဓ", "ဇေဋ္ဌ",
    "မူလ", "ပြုဗ္ဗာသဠ်", "ဥတ္တရာသဠ်", "သရဝဏ်", "ဓနသိဒ္ဓ", "သတ္တဘိသျှ",
    "ပြုဗ္ဗာဘဒြပိုဒ်", "ဥတ္တရာဘဒြပိုဒ်", "ရေဝတီ"
]

TARA_INFO = {
    1: ("ဇನ್မတာရာ", "သတိထားဆင်ခြင်သင့်သောနေ့"),
    2: ("သမ္ပတ္တတာရာ", "လာဘ်လာဘနှင့် စည်းစိမ်တိုးပွားမည့်နေ့"),
    3: ("ဝိပတ္တတာရာ", "အခက်အခဲနှင့် အနှောင့်အယှက် ကြုံနိုင်သောနေ့"),
    4: ("ခေမတာရာ", "ဘေးကင်းလုံခြုံပြီး စိတ်ချမ်းသာရမည့်နေ့"),
    5: ("ပစ္စရီတာရာ", "ရန်သူနှင့် အတိုက်အခံ သတိပြုရမည့်နေ့"),
    6: ("သာဓကတာရာ", "လုပ်ငန်းဆောင်တာများ အောင်မြင်ပြီးမြောက်မည့်နေ့"),
    7: ("ဝဓတာရာ", "အရေးကြီးကိစ္စများ ရှောင်ကြဉ်သင့်သောနေ့"),
    8: ("မိတ္တတာရာ", "မိတ်ဆွေကောင်းများ၏ အကူအညီရမည့်နေ့"),
    9: ("ပရမမိတ္တတာရာ", "အထူးကံကောင်းပြီး အကျိုးကျေးဇူးများမည့်နေ့")
}

MOON_TRANSIT_HOUSES = {
    1: "ကိုယ်စိတ်နှစ်ပါး လန်းဆန်းမည်၊ အခွင့်အလမ်းသစ်များ ပေါ်မည်။",
    2: "ငွေကြေးကိစ္စ သတိထားရမည်၊ စကားအပြောအဆို ဆင်ခြင်ပါ။",
    3: "ရဲစွမ်းသတ္တိရှိမည်၊ ခရီးတိုသွားရတတ်သည်၊ လာဘ်ရွှင်မည်။",
    4: "စိတ်ပူပန်ရတတ်သည်၊ မိသားစုနှင့် အိမ်တွင်းရေး ဂရုစိုက်ပါ။",
    5: "အကြံအစည်များ နှောင့်နှေးတတ်သည်၊ စိတ်အေးအေးထားပါ။",
    6: "ရန်သူကို အောင်နိုင်မည်၊ ကျန်းမာရေး ကောင်းမွန်ပြီး လာဘ်ရမည်။",
    7: "မိတ်ဆွေ၊ အိမ်ထောင်ဖက်နှင့် အဆင်ပြေမည်၊ ခရီးသွားရတတ်သည်။",
    8: "ကျန်းမာရေးနှင့် ဘေးအန္တရာယ် အထူးဂရုစိုက်သင့်သော နေ့ဖြစ်သည်။",
    9: "ကံတရား အထောက်အပံ့ ပေးမည်၊ ဘာသာရေးနှင့် ပညာရေး ကောင်းမွန်မည်။",
    10: "အလုပ်အကိုင် အောင်မြင်မည်၊ ရာထူးဂုဏ်သိန် တိုးတက်မည်။",
    11: "ဝင်ငွေတိုးမည်၊ မိတ်ဆွေများထံမှ အကျိုးအမြတ် ရရှိမည်။",
    12: "ကုန်ကျစရိတ် များတတ်သည်၊ အနားယူ အပန်းဖြေသင့်သော နေ့ဖြစ်သည်။"
}

@st.cache_resource
def load_ephemeris():
    ts = load.timescale()
    eph = load('de421.bsp')
    return ts, eph

ts, eph = load_ephemeris()

def get_lahiri_ayanamsa(t):
    jd = t.tt
    t_cent = (jd - 2451545.0) / 36525.0
    ayan = 23.8569 + 1.396971 * t_cent
    return ayan % 360.0

def get_sidereal_lon(planet_key, t, ayanamsa):
    earth = eph['earth']
    if planet_key == 'rahu':
        jd = t.tt
        d = jd - 2451545.0
        omega = (125.04452 - 0.0529537648 * d) % 360.0
        return (omega - ayanamsa) % 360.0
    elif planet_key == 'ketu':
        rahu_lon = get_sidereal_lon('rahu', t, ayanamsa)
        return (rahu_lon + 180.0) % 360.0
    else:
        target = eph[planet_key]
        astrometric = earth.at(t).observe(target)
        _, lon, _ = astrometric.apparent().ecliptic_latlon()
        return (lon.degrees - ayanamsa) % 360.0

def calculate_lagna(t, lat, lon, ayanamsa):
    gmst = t.gmst
    lst_hours = (gmst + lon / 15.0) % 24.0
    ramc = np.radians(lst_hours * 15.0)
    eps = np.radians(23.4392911 - 0.0130042 * ((t.tt - 2451545.0) / 36525.0))
    phi = np.radians(lat)
    y = np.cos(ramc)
    x = -(np.sin(ramc) * np.cos(eps) + np.tan(phi) * np.sin(eps))
    asc_trop = np.degrees(np.arctan2(y, x)) % 360.0
    return (asc_trop - ayanamsa) % 360.0

def find_zodiac(deg):
    idx = int(deg // 30.0) % 12
    return ZODIAC_SIGNS[idx]

def find_nakshatra(deg):
    idx = int(deg // (360.0 / 27.0)) % 27
    pada = int((deg % (360.0 / 27.0)) // (360.0 / 108.0)) + 1
    return f"{NAKSHATRAS[idx]} ({pada} ပါဒ်)"

def format_deg(deg):
    d_in_sign = deg % 30.0
    d = int(d_in_sign)
    m = int((d_in_sign - d) * 60)
    return f"{d}° {m:02d}'"

with st.sidebar:
    st.header("📝 ဇာတာရှင် အချက်အလက်")
    name = st.text_input("အမည်", value="ဇာတာရှင်")
    
    st.write("မွေးသက္ကရာဇ်")
    col_y, col_m, col_d = st.columns(3)
    with col_y:
        b_year = st.selectbox("ခုနှစ်", list(range(2026, 1899, -1)), index=48)
    with col_m:
        b_month = st.selectbox("လ", list(range(1, 13)), index=1)
    with col_d:
        b_day = st.selectbox("ရက်", list(range(1, 32)), index=2)
    try:
        birth_date = date(b_year, b_month, b_day)
    except ValueError:
        st.error("ရွေးချယ်ထားသော လတွင် ထိုရက် မရှိပါ။")
        st.stop()
        
    birth_time = st.time_input("မွေးဖွားချိန် (MMT)", value=time(7, 15))
    city = st.selectbox("မွေးဖွားရာမြို့", list(CITIES.keys()), index=2)
    calc_btn = st.button("🔮 ဇာတာ တွက်ချက်မည်", use_container_width=True, type="primary")

if calc_btn or True:
    lat, lon = CITIES[city]
    mmt_dt = datetime.combine(birth_date, birth_time)
    utc_dt = mmt_dt - timedelta(hours=6, minutes=30)
    utc_dt = utc_dt.replace(tzinfo=timezone.utc)
    
    t_birth = ts.from_datetime(utc_dt)
    ayanamsha = get_lahiri_ayanamsa(t_birth)
    lagna_deg = calculate_lagna(t_birth, lat, lon, ayanamsha)
    lagna_rasi_idx = int(lagna_deg // 30.0)
    
    planets = [
        ("တနင်္ဂနွေ (Sun)", "sun", "၁"),
        ("တနင်္လာ (Moon)", "moon", "၂"),
        ("အင်္ဂါ (Mars)", "mars", "၃"),
        ("ဗုဒ္ဓဟူး (Mercury)", "mercury", "၄"),
        ("ကြာသပတေး (Jupiter)", "jupiter barycenter", "၅"),
        ("သောကြာ (Venus)", "venus", "၆"),
        ("စနေ (Saturn)", "saturn barycenter", "၀"),
        ("ရာဟု (Rahu)", "rahu", "၈"),
        ("ကိတ် (Ketu)", "ketu", "၉")
    ]
    
    house_list = []
    box_items = {z: [] for z in ZODIAC_SIGNS}
    
    lagna_z = find_zodiac(lagna_deg)
    box_items[lagna_z].append(f"<span style='color:#d32f2f; font-weight:bold;'>လဂ် {int(lagna_deg % 30)}°</span>")
    
    house_list.append({
        "ဂြိုဟ် / လဂ်": "လဂ် (Ascendant)",
        "ရာသီ": lagna_z,
        "ဘာဝ": "၁ တန့် (တနု)",
        "ဒီဂရီ": format_deg(lagna_deg),
        "နက္ခတ်": find_nakshatra(lagna_deg)
    })
    
    natal_moon_deg = 0.0
    for p_name, p_key, p_num in planets:
        p_deg = get_sidereal_lon(p_key, t_birth, ayanamsha)
        if p_key == "moon":
            natal_moon_deg = p_deg
        p_rasi_idx = int(p_deg // 30.0)
        bhava_num = ((p_rasi_idx - lagna_rasi_idx) % 12) + 1
        p_z = find_zodiac(p_deg)
        
        box_items[p_z].append(f"{p_num} ({int(p_deg % 30)}°)")
        house_list.append({
            "ဂြိုဟ် / လဂ်": p_name,
            "ရာသီ": p_z,
            "ဘာဝ": f"{bhava_num} တန့်",
            "ဒီဂရီ": format_deg(p_deg),
            "နက္ခတ်": find_nakshatra(p_deg)
        })

    st.success(f"**{name}** | မွေးရက်: {birth_date} {birth_time} | မြို့: {city} | အယနံသ: {ayanamsha:.4f}°")
    
    tab1, tab2 = st.tabs(["📊 ရာသီစက်နှင့် ဂြိုဟ်တည်နေရာ", "🌙 ယနေ့ တာရာနှင့် စန်းကောဇာ ဟောစာတမ်း"])
    
    with tab1:
        def get_txt(z):
            return "<br>".join(box_items[z])

        html_code = f"""
        <div style="display:flex; justify-content:center; margin:5px 0 15px 0; font-family:sans-serif;">
          <svg width="340" height="340" viewBox="0 0 360 360" style="background:#fffdf7; border:2px solid #d4af37; border-radius:6px;">
            <line x1="120" y1="0" x2="120" y2="360" stroke="#d4af37" stroke-width="2"/>
            <line x1="240" y1="0" x2="240" y2="360" stroke="#d4af37" stroke-width="2"/>
   မိဿ
{get_txt("မိဿ")}


ပြိဿ
{get_txt("ပြိဿ")}


မေထုန်
{get_txt("မေထုန်")}


ကရကဋ်
{get_txt("ကရကဋ်")}


သိဟ်
{get_txt("သိဟ်")}


ကန်
{get_txt("ကန်")}


တူ
{get_txt("တူ")}


ဗြိစ္ဆာ
{get_txt("ဗြိစ္ဆာ")}


ဓနု
{get_txt("ဓနု")}


မကာရ
{get_txt("မကာရ")}


ကုမ်
{get_txt("ကုမ်")}


မိန်
{get_txt("မိန်")}



"""
components.html(html_code, height=365)
df_houses = pd.DataFrame(house_list)
st.dataframe(df_houses, use_container_width=True, hide_index=True)
csv_data = df_houses.to_csv(index=False).encode('utf-8-sig')
st.download_button("📥 ဇာတာအချက်အလက် (CSV) ဒေါင်းလုဒ်ဆွဲရန်", data=csv_data, file_name=f"{name}_astrology.csv", mime="text/csv")
with tab2:
now_utc = datetime.now(timezone.utc)
t_now = ts.from_datetime(now_utc)
ayanamsha_now = get_lahiri_ayanamsa(t_now)
transit_moon_deg = get_sidereal_lon('moon', t_now, ayanamsha_now)
natal_nak_idx = int(natal_moon_deg // (360.0 / 27.0))
transit_nak_idx = int(transit_moon_deg // (360.0 / 27.0))
tara_num = (((transit_nak_idx - natal_nak_idx) % 27) % 9) + 1
tara_name, tara_desc = TARA_INFO[tara_num]
natal_rasi = int(natal_moon_deg // 30.0)
transit_rasi = int(transit_moon_deg // 30.0)
moon_house = ((transit_rasi - natal_rasi) % 12) + 1
col1, col2 = st.columns(2)
with col1:
st.metric("မွေးနက္ခတ်", NAKSHATRAS[natal_nak_idx], f"{natal_moon_deg:.2f}°")
st.metric("ယနေ့ ကျရောက်သော တာရာ", tara_name, tara_desc)
with col2:
st.metric("ယနေ့ ကောဇာနက္ခတ်", NAKSHATRAS[transit_nak_idx], f"{transit_moon_deg:.2f}°")
st.metric("စန်းကောဇာ တည်နေရာ", f"မွေးစန်းမှ {moon_house} တန့်မြောက်", find_zodiac(transit_moon_deg))
st.info(f"ယနေ့အတွက် ဟောကိန်း: {MOON_TRANSIT_HOUSES[moon_house]}")         
