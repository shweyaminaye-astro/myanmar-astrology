import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date, time, timedelta, timezone
from skyfield.api import load
import streamlit.components.v1 as components

st.set_page_config(page_title="Shweyamin Astro - မြန်မာ့နက္ခတ်ဗေဒင်", page_icon="🪐", layout="wide")
st.subheader("🪐 Shweyamin Astro - မြန်မာ့နက္ခတ်ဗေဒင်နှင့် ဇာတာတွက်ချက်မှု စနစ်")

CITIES = {
    "မန္တလေး (Mandalay)": (21.9588, 96.0891), "ရန်ကုန် (Yangon)": (16.8409, 96.1735),
    "ကသာ (Katha)": (24.1754, 96.3414), "အင်းတော် (Indaw)": (24.2214, 96.1433),
    "ဗန်းမောက် (Banmauk)": (24.4008, 95.8578), "ကောလင်း (Kawlin)": (23.7901, 95.6802),
    "ဝန်းသို (Wuntho)": (23.8932, 95.6748), "ပင်လည်ဘူး (Pinlebu)": (24.0904, 95.3812),
    "ထီးချိုင့် (Tigyaing)": (23.7558, 96.1461), "ရွှေကူ (Shwegu)": (24.2267, 96.7909),
    "ဗန်းမော် (Bhamo)": (24.2526, 97.2336), "မိုးညှင်း (Mohnyin)": (24.7791, 96.3732),
    "မဘိမ်း (Mabein)": (23.4833, 96.6167), "နေပြည်တော် (Naypyidaw)": (19.7633, 96.0785),
    "တောင်ကြီး (Taunggyi)": (20.7892, 97.0378), "မော်လမြိုင် (Mawlamyine)": (16.4905, 97.6283),
    "ပုသိမ် (Pathein)": (16.7792, 94.7321), "မြစ်ကြီးနား (Myitkyina)": (25.3833, 97.4000),
    "စစ်ကိုင်း (Sagaing)": (21.8787, 95.9797), "မုံရွာ (Monywa)": (22.1086, 95.1358),
    "ရွှေဘို (Shwebo)": (22.5693, 95.6982), "ကလေးမြို့ (Kalay)": (23.1888, 94.0512),
    "တမူး (Tamu)": (24.2189, 94.3106), "မိုးကုတ် (Mogok)": (22.9177, 96.5060),
    "ပြင်ဦးလွင် (Pyin Oo Lwin)": (22.0350, 96.4568), "မိတ္ထီလာ (Meiktila)": (20.8778, 95.8584),
    "မြင်းခြံ (Myingyan)": (21.4600, 95.3884), "ညောင်ဦး / ပုဂံ (Bagan)": (21.1717, 94.8585),
    "ကျောက်ဆည် (Kyaukse)": (21.6056, 96.1350), "မကွေး (Magway)": (20.1496, 94.9325),
    "ပခုက္ကူ (Pakokku)": (21.3349, 95.0844), "မင်းဘူး (Minbu)": (20.1811, 94.8769),
    "သရက် (Thayet)": (19.3208, 95.1828), "အောင်လံ (Aunglan)": (19.3667, 95.2167),
    "ပဲခူး (Bago)": (17.3352, 96.4814), "ပြည် (Pyay)": (18.8246, 95.2222),
    "တောင်ငူ (Taungoo)": (18.9429, 96.4341), "လားရှိုး (Lashio)": (22.9359, 97.7498),
    "ကျိုင်းတုံ (Kengtung)": (21.2936, 99.6078), "တာချီလိတ် (Tachileik)": (20.4475, 99.8808),
    "မူဆယ် (Muse)": (23.9961, 97.9014), "ကလော (Kalaw)": (20.6333, 96.5667),
    "လွိုင်ကော် (Loikaw)": (19.6742, 97.2094), "ဘားအံ (Hpa-An)": (16.8895, 97.6348),
    "မြဝတီ (Myawaddy)": (16.6891, 98.5089), "ထားဝယ် (Dawei)": (14.0823, 98.1915),
    "မြိတ် (Myeik)": (12.4395, 98.6003), "ကော့သောင်း (Kawthaung)": (9.9825, 98.5503),
    "စစ်တွေ (Sittwe)": (20.1462, 92.8984), "ကျောက်ဖြူ (Kyaukpyu)": (19.4326, 93.5488),
    "သံတွဲ (Thandwe)": (18.4608, 94.3667), "ဟင်္သာတ (Hinthada)": (17.6494, 95.4571),
    "မအူပင် (Maubin)": (16.7314, 95.6544), "ဖျာပုံ (Pyapon)": (16.2854, 95.6788),
    "ဟားခါး (Hakha)": (22.6445, 93.6108)
}

ZODIAC_SIGNS = ["မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်"]
NAKSHATRAS = [
    "အဿဝဏီ", "ဘရဏီ", "ကြတ္တိကာ", "ရောဟဏီ", "မိဂသီ", "အဒြ", "ပုဏ္ဏဖုသျှု", "ဖုသျှ", "အသလိဿ",
    "မာဃ", "ပြုဗ္ဗာဖလဂုနီ", "ဥတ္တရာဖလဂုနီ", "ဟဿဒ", "စိတြ", "သွာတိ", "ဝိသာခါ", "အနုရာဓ", "ဇေဋ္ဌ",
    "မူလ", "ပြုဗ္ဗာသဠ်", "ဥတ္တရာသဠ်", "သရဝဏ်", "ဓနသိဒ္ဓ", "သတ္တဘိသျှ", "ပြုဗ္ဗာဘဒြပိုဒ်", "ဥတ္တရာဘဒြပိုဒ်", "ရေဝတီ"
]

TARA_INFO = {
    1: ("ဇန်မတာရာ", "သတိထားဆင်ခြင်သင့်သောနေ့"), 2: ("သမ္ပတ္တတာရာ", "လာဘ်လာဘနှင့် စည်းစိမ်တိုးပွားမည့်နေ့"),
    3: ("ဝိပတ္တတာရာ", "အခက်အခဲနှင့် အနှောင့်အယှက် ကြုံနိုင်သောနေ့"), 4: ("ခေမတာရာ", "ဘေးကင်းလုံခြုံပြီး စိတ်ချမ်းသာရမည့်နေ့"),
    5: ("ပစ္စရီတာရာ", "ရန်သူနှင့် အတိုက်အခံ သတိပြုရမည့်နေ့"), 6: ("သာဓကတာရာ", "လုပ်ငန်းဆောင်တာများ အောင်မြင်ပြီးမြောက်မည့်နေ့"),
    7: ("ဝဓတာရာ", "အရေးကြီးကိစ္စများ ရှောင်ကြဉ်သင့်သောနေ့"), 8: ("မိတ္တတာရာ", "မိတ်ဆွေကောင်းများ၏ အကူအညီရမည့်နေ့"),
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
    return load.timescale(), load('de421.bsp')

ts, eph = load_ephemeris()

def get_lahiri_ayanamsa(t):
    return (23.8569 + 1.396971 * ((t.tt - 2451545.0) / 36525.0)) % 360.0

def get_sidereal_lon(planet_key, t, ayanamsa):
    if planet_key == 'rahu':
        omega = (125.04452 - 0.0529537648 * (t.tt - 2451545.0)) % 360.0
        return (omega - ayanamsa) % 360.0
    if planet_key == 'ketu':
        return (get_sidereal_lon('rahu', t, ayanamsa) + 180.0) % 360.0
    _, lon, _ = eph['earth'].at(t).observe(eph[planet_key]).apparent().ecliptic_latlon()
    return (lon.degrees - ayanamsa) % 360.0

def calculate_lagna(t, lat, lon, ayanamsa):
    ramc = np.radians(((t.gmst + lon / 15.0) % 24.0) * 15.0)
    eps = np.radians(23.4392911 - 0.0130042 * ((t.tt - 2451545.0) / 36525.0))
    phi = np.radians(lat)
    asc_trop = np.degrees(np.arctan2(np.cos(ramc), -(np.sin(ramc) * np.cos(eps) + np.tan(phi) * np.sin(eps)))) % 360.0
    return (asc_trop - ayanamsa) % 360.0

def find_zodiac(deg):
    return ZODIAC_SIGNS[int(deg // 30.0) % 12]

def get_navamsa_zodiac(deg):
    return ZODIAC_SIGNS[int((deg * 9.0) // 30.0) % 12]

def get_bhava_zodiac(deg, lagna_deg):
    lagna_rasi = int(lagna_deg // 30.0) % 12
    bhava_offset = int(((deg - lagna_deg + 15.0) % 360.0) // 30.0) % 12
    return ZODIAC_SIGNS[(lagna_rasi + bhava_offset) % 12], bhava_offset + 1

def find_nakshatra(deg):
    idx = int(deg // (360.0 / 27.0)) % 27
    pada = int((deg % (360.0 / 27.0)) // (360.0 / 108.0)) + 1
    return f"{NAKSHATRAS[idx]} ({pada} ပါဒ်)"

def format_deg(deg):
    d_in_sign = deg % 30.0
    d = int(d_in_sign)
    return f"{d}° {int((d_in_sign - d) * 60):02d}'"
DASHA_LORDS = [
    ("ကိတ် (Ketu)", 7), ("သောကြာ (Venus)", 20), ("တနင်္ဂနွေ (Sun)", 6),
    ("တနင်္လာ (Moon)", 10), ("အင်္ဂါ (Mars)", 7), ("ရာဟု (Rahu)", 18),
    ("ကြာသပတေး (Jupiter)", 16), ("စနေ (Saturn)", 19), ("ဗုဒ္ဓဟူး (Mercury)", 17)
]

def calculate_vimshottari(moon_deg, birth_dt):
    nak_len = 360.0 / 27.0
    nak_idx = int(moon_deg // nak_len)
    rem_deg = nak_len - (moon_deg % nak_len)
    start_idx = nak_idx % 9
    
    dashas = []
    curr_dt = birth_dt
    for i in range(9):
        idx = (start_idx + i) % 9
        lord_name, years = DASHA_LORDS[idx]
        dur_years = (rem_deg / nak_len) * years if i == 0 else float(years)
        end_dt = curr_dt + timedelta(days=dur_years * 365.25)
        
        antars = []
        a_curr = curr_dt
        for j in range(9):
            a_idx = (idx + j) % 9
            a_name, a_years = DASHA_LORDS[a_idx]
            a_dur = (dur_years * a_years) / 120.0
            a_end = a_curr + timedelta(days=a_dur * 365.25)
            antars.append((a_name, a_curr, a_end))
            a_curr = a_end
            
        dashas.append((lord_name, curr_dt, end_dt, antars))
        curr_dt = end_dt
    return dashas    

def build_chart_svg(box_items, title="ရာသီစက်", sub="(Rasi Chart)"):
    O, C = chr(60), chr(62)
    BR = O + "br" + C
    boxes = [
        ("မိဿ", 122, 4, 116, 112, "center", "flex-start", 17),
        ("ပြိဿ", 25, 2, 92, 112, "right", "flex-start", 15),
        ("မေထုန်", 4, 12, 92, 105, "left", "flex-end", 15),
        ("ကရကဋ်", 4, 124, 112, 112, "center", "center", 17),
        ("သိဟ်", 4, 242, 92, 108, "left", "flex-start", 15),
        ("ကန်", 25, 246, 92, 112, "right", "flex-end", 15),
        ("တူ", 122, 244, 116, 112, "center", "flex-start", 17),
        ("ဗြိစ္ဆာ", 243, 246, 92, 112, "left", "flex-end", 15),
        ("ဓနု", 264, 242, 92, 108, "right", "flex-start", 15),
        ("မကာရ", 244, 124, 112, 112, "center", "center", 17),
        ("ကုမ်", 264, 12, 92, 105, "right", "flex-end", 15),
        ("မိန်", 243, 2, 92, 112, "left", "flex-start", 15),
    ]
    fo_all = "".join([
        f'{O}foreignObject x="{x}" y="{y}" width="{w}" height="{h}"{C}'
        f'{O}div style="height:100%; display:flex; flex-direction:column; justify-content:{va}; font-size:{fs}px; line-height:1.25; font-weight:700; text-align:{al}; color:#000;"'
        f'{C}{O}div{C}{O}span style="color:#555555; font-size:13px; font-weight:700;"{C}{zn}{O}/span{C}{BR}{BR.join(box_items[zn])}{O}/div{C}{O}/div{C}{O}/foreignObject{C}'
        for zn, x, y, w, h, al, va, fs in boxes
    ])
    return (
        f'{O}div style="display:flex; justify-content:center; margin:5px 0 15px 0; font-family:sans-serif;"{C}'
        f'{O}svg width="375" height="375" viewBox="0 0 360 360" style="max-width:100%; height:auto; background:#fffdf7; border:2px solid #d4af37; border-radius:6px;"{C}'
        f'{O}line x1="120" y1="0" x2="120" y2="360" stroke="#d4af37" stroke-width="2"/{C}'
        f'{O}line x1="240" y1="0" x2="240" y2="360" stroke="#d4af37" stroke-width="2"/{C}'
        f'{O}line x1="0" y1="120" x2="360" y2="120" stroke="#d4af37" stroke-width="2"/{C}'
        f'{O}line x1="0" y1="240" x2="360" y2="240" stroke="#d4af37" stroke-width="2"/{C}'
        f'{O}line x1="0" y1="0" x2="120" y2="120" stroke="#4caf50" stroke-width="1.5"/{C}'
        f'{O}line x1="360" y1="0" x2="240" y2="120" stroke="#4caf50" stroke-width="1.5"/{C}'
        f'{O}line x1="0" y1="360" x2="120" y2="240" stroke="#4caf50" stroke-width="1.5"/{C}'
        f'{O}line x1="360" y1="360" x2="240" y2="240" stroke="#4caf50" stroke-width="1.5"/{C}'
        f'{O}text x="180" y="175" text-anchor="middle" font-size="19" font-weight="bold" fill="#8d6e63"{C}{title}{O}/text{C}'
        f'{O}text x="180" y="200" text-anchor="middle" font-size="14" fill="#a1887f"{C}{sub}{O}/text{C}'
        + fo_all + f'{O}/svg{C}{O}/div{C}'
    )


with st.sidebar:
    st.header("📝 ဇာတာရှင် အချက်အလက်")
    name = st.text_input("အမည်", value="ဇာတာရှင်")
    st.write("မွေးသက္ကရာဇ်")
    col_y, col_m, col_d = st.columns(3)
    with col_y:
        b_year = st.selectbox("ခုနှစ်", list(range(2026, 1899, -1)), index=26)
    with col_m:
        b_month = st.selectbox("လ", list(range(1, 13)), index=0)
    with col_d:
        b_day = st.selectbox("ရက်", list(range(1, 32)), index=0)
    try:
        birth_date = date(b_year, b_month, b_day)
    except ValueError:
        st.error("ရွေးချယ်ထားသော လတွင် ထိုရက် မရှိပါ။")
        st.stop()
    birth_time = st.time_input("မွေးဖွားချိန် (MMT)", value=time(6, 0))
    city = st.selectbox("မွေးဖွားရာမြို့", list(CITIES.keys()), index=1)
    calc_btn = st.button("🔮 ဇာတာ တွက်ချက်မည်", use_container_width=True, type="primary")
if calc_btn:
    lat, lon = CITIES[city]
    utc_dt = (datetime.combine(birth_date, birth_time) - timedelta(hours=6, minutes=30)).replace(tzinfo=timezone.utc)
    t_birth = ts.from_datetime(utc_dt)
    ayanamsha = get_lahiri_ayanamsa(t_birth)
    lagna_deg = calculate_lagna(t_birth, lat, lon, ayanamsha)

    planets = [
        ("တနင်္ဂနွေ (Sun)", "sun", "၁"), ("တနင်္လာ (Moon)", "moon", "၂"), ("အင်္ဂါ (Mars)", "mars", "၃"),
        ("ဗုဒ္ဓဟူး (Mercury)", "mercury", "၄"), ("ကြာသပတေး (Jupiter)", "jupiter barycenter", "၅"),
        ("သောကြာ (Venus)", "venus", "၆"), ("စနေ (Saturn)", "saturn barycenter", "၀"),
        ("ရာဟု (Rahu)", "rahu", "၈"), ("ကိတ် (Ketu)", "ketu", "၉")
    ]

    house_list = []
    d1_box = {z: [] for z in ZODIAC_SIGNS}
    bhava_box = {z: [] for z in ZODIAC_SIGNS}
    d9_box = {z: [] for z in ZODIAC_SIGNS}

    O, C = chr(60), chr(62)
    lagna_z = find_zodiac(lagna_deg)
    lagna_nav_z = get_navamsa_zodiac(lagna_deg)

    d1_box[lagna_z].append(f"{O}b style='color:#d32f2f;'{C}လဂ် {int(lagna_deg % 30)}°{O}/b{C}")
    bhava_box[lagna_z].append(f"{O}b style='color:#d32f2f;'{C}လဂ် {int(lagna_deg % 30)}°{O}/b{C}")
    d9_box[lagna_nav_z].append(f"{O}b style='color:#d32f2f;'{C}လဂ်{O}/b{C}")

    house_list.append({
        "ဂြိုဟ် / လဂ်": "လဂ် (Ascendant)",
        "ရာသီ (D1)": lagna_z,
        "ဘာဝ": "၁ တန့် (တနု)",
        "နဝင်း (D9)": lagna_nav_z,
        "ဒီဂရီ": format_deg(lagna_deg),
        "နက္ခတ်": find_nakshatra(lagna_deg)
    })

    natal_moon_deg = 0.0
    for p_name, p_key, p_num in planets:
        p_deg = get_sidereal_lon(p_key, t_birth, ayanamsha)
        if p_key == "moon":
            natal_moon_deg = p_deg
        p_z = find_zodiac(p_deg)
        p_bhava_z, bhava_num = get_bhava_zodiac(p_deg, lagna_deg)
        p_nav_z = get_navamsa_zodiac(p_deg)

        d1_box[p_z].append(f"{p_num} ({int(p_deg % 30)}°)")
        bhava_box[p_bhava_z].append(f"{p_num} ({int(p_deg % 30)}°)")
        d9_box[p_nav_z].append(f"{p_num}")

        house_list.append({
            "ဂြိုဟ် / လဂ်": p_name,
            "ရာသီ (D1)": p_z,
            "ဘာဝ": f"{bhava_num} တန့်",
            "နဝင်း (D9)": p_nav_z,
            "ဒီဂရီ": format_deg(p_deg),
            "နက္ခတ်": find_nakshatra(p_deg)
        })

    st.success(f"**{name}** | မွေးရက်: {birth_date} {birth_time} | မြို့: {city} | အယနံသ: {ayanamsha:.4f}°")
       tab1, tab2, tab3 = st.tabs(["📊 ရာသီစက်၊ ဘာဝစက်နှင့် နဝင်းစက်", "🌙 ယနေ့ တာရာနှင့် စန်းကောဇာ", "⏳ မဟာဒသာနှင့် အန္တရဒသာ"])

    with tab1:
        c1, c2, c3 = st.columns(3)
        with c1:
            components.html(build_chart_svg(d1_box, "ရာသီစက်", "(Rasi Chart - D1)"), height=395)
        with c2:
            components.html(build_chart_svg(bhava_box, "ဘာဝစက်", "(Bhava Chart)"), height=395)
        with c3:
            components.html(build_chart_svg(d9_box, "နဝင်းစက်", "(Navamsa - D9)"), height=395)

        df_houses = pd.DataFrame(house_list)
        st.dataframe(df_houses, use_container_width=True, hide_index=True)
        st.download_button("📥 ဇာတာအချက်အလက် (CSV) ဒေါင်းလုဒ်ဆွဲရန်", data=df_houses.to_csv(index=False).encode('utf-8-sig'), file_name=f"{name}_astrology.csv", mime="text/csv")

    with tab2:
        t_now = ts.from_datetime(datetime.now(timezone.utc))
        transit_moon_deg = get_sidereal_lon('moon', t_now, get_lahiri_ayanamsa(t_now))
        natal_nak_idx = int(natal_moon_deg // (360.0 / 27.0))
        transit_nak_idx = int(transit_moon_deg // (360.0 / 27.0))
        tara_name, tara_desc = TARA_INFO[(((transit_nak_idx - natal_nak_idx) % 27) % 9) + 1]
        moon_house = ((int(transit_moon_deg // 30.0) - int(natal_moon_deg // 30.0)) % 12) + 1
        col1, col2 = st.columns(2)
        with col1:
            st.metric("မွေးနက္ခတ်", NAKSHATRAS[natal_nak_idx], f"{natal_moon_deg:.2f}°")
            st.metric("ယနေ့ ကျရောက်သော တာရာ", tara_name, tara_desc)
        with col2:
            st.metric("ယနေ့ ကောဇာနက္ခတ်", NAKSHATRAS[transit_nak_idx], f"{transit_moon_deg:.2f}°")
            st.metric("စန်းကောဇာ တည်နေရာ", f"မွေးစန်းမှ {moon_house} တန့်မြောက်", find_zodiac(transit_moon_deg))
        st.info(f"**ယနေ့အတွက် ဟောကိန်း:** {MOON_TRANSIT_HOUSES[moon_house]}")

    with tab3:
        birth_dt_full = datetime.combine(birth_date, birth_time)
        now_naive = (datetime.now(timezone.utc) + timedelta(hours=6, minutes=30)).replace(tzinfo=None)
        dasha_data = calculate_vimshottari(natal_moon_deg, birth_dt_full)

        curr_maha, curr_antar, antar_end_str = "-", "-", ""
        for m_name, m_start, m_end, antars in dasha_data:
            if m_start <= now_naive <= m_end:
                curr_maha = m_name
                for a_name, a_start, a_end in antars:
                    if a_start <= now_naive <= a_end:
                        curr_antar = a_name
                        antar_end_str = f"{a_end.strftime('%Y-%m-%d')} အထိ"
                        break
                break

        st.success(f"🌟 **လက်ရှိ ကျရောက်နေသော ဒသာ:** {curr_maha} မဟာဒသာ — {curr_antar} အန္တရဒသာ ({antar_end_str})")

        maha_rows = []
        for m_name, m_start, m_end, _ in dasha_data:
            status = "▶️ လက်ရှိ" if m_start <= now_naive <= m_end else ""
            maha_rows.append({
                "အခြေအနေ": status,
                "မဟာဒသာသခင်": m_name,
                "စတင်ရက်": m_start.strftime("%Y-%m-%d"),
                "ပြီးဆုံးရက်": m_end.strftime("%Y-%m-%d")
            })
        st.dataframe(pd.DataFrame(maha_rows), use_container_width=True, hide_index=True)

        st.markdown("#### 🔍 အန္တရဒသာ အသေးစိတ် ကြည့်ရှုရန်")
        for m_name, m_start, m_end, antars in dasha_data:
            is_curr = (m_start <= now_naive <= m_end)
            label = f"{'🟢 ' if is_curr else ''}{m_name} မဟာဒသာ ({m_start.strftime('%Y-%m-%d')} မှ {m_end.strftime('%Y-%m-%d')} အထိ)"
            with st.expander(label, expanded=is_curr):
                a_rows = []
                for a_name, a_start, a_end in antars:
                    a_stat = "▶️ လက်ရှိ" if a_start <= now_naive <= a_end else ""
                    a_rows.append({
                        "အခြေအနေ": a_stat,
                        "အန္တရဒသာသခင်": a_name,
                        "စတင်ရက်": a_start.strftime("%Y-%m-%d"),
                        "ပြီးဆုံးရက်": a_end.strftime("%Y-%m-%d")
                    })
                st.dataframe(pd.DataFrame(a_rows), use_container_width=True, hide_index=True)
else:
    st.info("👉 ဘယ်ဘက်အပေါ်ထောင့်ရှိ >> ခလုတ်ကို နှိပ်၍ မွေးသက္ကရာဇ် အချက်အလက်များ ထည့်သွင်းပြီး '🔮 ဇာတာ တွက်ချက်မည်' ကို နှိပ်ပါ"


