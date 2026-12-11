import streamlit as st
import pandas as pd
import math
from datetime import datetime, date, time, timezone, timedelta
from skyfield.api import load
from skyfield.framelib import ecliptic_frame

# ၁။ စာမျက်နှာ အပြင်အဆင် သတ်မှတ်ခြင်း
st.set_page_config(page_title="သိပ္ပံနည်းကျ မြန်မာ့နက္ခတ်ဗေဒင် စနစ်", page_icon="🪐", layout="wide")

# Skyfield ဒေတာများကို Cache လုပ်၍ ခေါ်ယူခြင်း (ဝက်ဘ်ဆိုက် မြန်ဆန်စေရန်)
@st.cache_resource
def load_ephemeris():
    planets = load('de421.bsp')
    ts = load.timescale()
    return planets, planets['earth'], ts

planets, earth, ts = load_ephemeris()

# ၂။ မြန်မာနိုင်ငံ မြို့ကြီးများ၏ လတ္တီတွဒ်နှင့် လောင်ဂျီတွဒ်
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

ZODIACS = [
    "Aries (မိဿ)", "Taurus (ပြိဿ)", "Gemini (မေထုန်)", "Cancer (ကရကဋ်)", 
    "Leo (သိဟ်)", "Virgo (ကန်)", "Libra (တူ)", "Scorpio (ဗြိစ္ဆာ)", 
    "Sagittarius (ဓနု)", "Capricorn (မကာရ)", "Aquarius (ကုမ်)", "Pisces (မိန်)"
]

NAKSHATRAS = [
    "အဿဝဏီ", "ဘရဏီ", "ကြတ္တိကာ", "ရောဟဏီ", "မိဂသီ", "အဒြ", 
    "ပုဏ္ဏဖုသျှု", "ဖုသျှ", "အသလိဿ", "မာဃ", "ပြုဗ္ဗဖလဂုနီ", "ဥတ္တရဖလဂုနီ", 
    "ဟဿဒ", "စိတြ", "သွာတိ", "ဝိသာခါ", "အနုရာဓ", "ဇေဋ္ဌ", 
    "မူလ", "ပြုဗ္ဗာသဠ်", "ဥတ္တရာသဠ်", "သရဝဏ်", "ဓနသိဒ္ဓ", "သတ္တဘိသျှ", 
    "ပြုဗ္ဗဘဒြပိုဒ်", "ဥတ္တရဘဒြပိုဒ်", "ရေဝတီ"
]

TARA_INFO = {
    1: ("ဇမ္မတာရာ", "အသင့်အတင့် (ကိုယ်ရေးကိုယ်တာ ကိစ္စများ ဦးစားပေးပါ)"),
    2: ("သမ္ပတ္တိတာရာ", "အလွန်ကောင်း (ငွေကြေးလာဘ်လာဘ ဝင်မည်)"),
    3: ("ဝိပတ္တိတာရာ", "သတိထားရန် (အနှောင့်အယှက် ကြုံတတ်သည်)"),
    4: ("ခေမာတာရာ", "အလွန်ကောင်း (စိတ်ချမ်းသာရမည်)"),
    5: ("ပစ္စက္ခတာရာ", "သတိထားရန် (အတိုက်အခံ ကြုံတတ်သည်)"),
    6: ("သာဓကတာရာ", "အလွန်ကောင်း (ကြံစည်သမျှ အောင်မြင်မည်)"),
    7: ("ဝဓတာရာ", "အထူးသတိထားရန် (အရေးကြီးကိစ္စ ရှောင်ပါ)"),
    8: ("မိတ္တတာရာ", "ကောင်းမွန် (မိတ်ဆွေကောင်း အကူအညီ ရမည်)"),
    9: ("ပရမမိတ္တတာရာ", "အထူးကောင်းမွန် (အောင်မြင်မှု ရရှိမည်)")
}

MOON_TRANSIT_HOUSES = {
    1: "စိတ်ကြည်လင် လန်းဆန်းမည်၊ ကိုယ်တိုင်ဦးဆောင် လုပ်ကိုင်ရမည်။",
    2: "ငွေကြေးကိစ္စ စကားပြောဆိုရမည်၊ အသုံးအစွဲ သတိပြုပါ။",
    3: "သတင်းကောင်း ကြားရမည်၊ ရဲရင့်တက်ကြွစွာ လုပ်ဆောင်နိုင်မည်။ (ကောင်း)",
    4: "မိသားစုနှင့် အိမ်တွင်းရေး ကိစ္စများ အာရုံစိုက်ရမည်။",
    5: "ဉာဏ်ပညာ အကြံအစည်သစ်များ ထွက်ပေါ်မည်၊ စိတ်ရှုပ်ထွေးမှု အနည်းငယ်ရှိနိုင်။",
    6: "အခက်အခဲနှင့် ပြိုင်ဘက်များကို အနိုင်ယူ ကျော်ဖြတ်နိုင်မည်။ (ကောင်း)",
    7: "လူအများနှင့် ဆက်ဆံရေး ကောင်းမွန်မည်၊ အကျိုးရှိသော တွေ့ဆုံမှု ကြုံမည်။ (ကောင်း)",
    8: "စန္ဒြအဋ္ဌမ ကျနေသည် - စိတ်ရှုပ်ထွေးလွယ်သဖြင့် အရေးကြီး ဆုံးဖြတ်ချက်များ ရှောင်ပါ။ (သတိပြုရန်)",
    9: "ကံတရား အထောက်အပံ့ ပေးမည်၊ ဘာသာရေးနှင့် ပညာရေး ကောင်းမွန်မည်။",
    10: "အလုပ်အကိုင် တိုးတက်မည်၊ လုပ်ငန်းဆောင်တာများ အောင်မြင်မည်။ (ကောင်း)",
    11: "မထင်မှတ်ထားသော လာဘ်လာဘနှင့် အကျိုးအမြတ်များ ရရှိမည်။ (အလွန်ကောင်း)",
    12: "အနားယူရန် လိုအပ်သည်၊ အကုန်အကျ များတတ်သဖြင့် ငွေကြေးထိန်းသိမ်းပါ။"
}

# ၃။ နက္ခတ်တွက်ချက်မှု Function များ
def get_lahiri_ayanamsa(time_obj):
    years_since_j2000 = (time_obj.tt - 2451545.0) / 365.25
    return 23.856944 + (years_since_j2000 * 0.01396944)

def get_sidereal_lon(planet_name, time_obj, ayanamsha_val):
    target = planets[planet_name]
    astrometric = earth.at(time_obj).observe(target)
    _, lon, _ = astrometric.frame_latlon(ecliptic_frame)
    return (lon.degrees - ayanamsha_val) % 360.0

def get_mean_rahu_ketu(time_obj, ayanamsha_val):
    # Mean Lunar Node တွက်ချက်ခြင်း
    T = (time_obj.tt - 2451545.0) / 36525.0
    omega = (125.04452 - 1934.136261 * T) % 360.0
    rahu_sidereal = (omega - ayanamsha_val) % 360.0
    ketu_sidereal = (rahu_sidereal + 180.0) % 360.0
    return rahu_sidereal, ketu_sidereal

def calculate_exact_lagna(time_obj, lat, lon, ayanamsha_val):
    gmst_hours = time_obj.gmst
    lst_hours = (gmst_hours + (lon / 15.0)) % 24.0
    ramc = math.radians(lst_hours * 15.0)
    eps = math.radians(23.43929)
    lat_rad = math.radians(lat)
    y = math.cos(ramc)
    x = - (math.sin(ramc) * math.cos(eps) + math.tan(lat_rad) * math.sin(eps))
    tropical_asc = math.degrees(math.atan2(y, x)) % 360.0
    return (tropical_asc - ayanamsha_val) % 360.0

def find_zodiac(degree):
    return ZODIACS[int(degree // 30) % 12]

def find_nakshatra(degree):
    return NAKSHATRAS[int(degree // (360.0 / 27.0)) % 27]

# ၄။ Web App မျက်နှာပြင် (UI)
st.subheader("🪐 Shweyamin Astro သိပ္ပံနည်းဖြင့် လာဟီရီ နက္ခတ်ဗေဒင်နှင့် ဇာတာတွက်ချက်မှု စနစ်")
with st.sidebar:
    st.header("📋 ဇာတာရှင် အချက်အလက်")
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
    calculate_btn = st.button("🔮 ဇာတာ တွက်ချက်မည်", use_container_width=True)

if calculate_btn:
    # မြန်မာစံတော်ချိန်မှ UTC ပြောင်းခြင်း (-6:30)
    mm_dt = datetime.combine(birth_date, birth_time)
    utc_dt = mm_dt - timedelta(hours=6, minutes=30)
    t_birth = ts.utc(utc_dt.year, utc_dt.month, utc_dt.day, utc_dt.hour, utc_dt.minute)
    
    lat_val, lon_val = CITIES[city]
    ayanamsha_birth = get_lahiri_ayanamsa(t_birth)
    lagna_deg = calculate_exact_lagna(t_birth, lat_val, lon_val, ayanamsha_birth)
    
    st.success(f"**{name}** ({birth_date} | {birth_time.strftime('%I:%M %p')} | {city}) — **လဂ်ရာသီ: {find_zodiac(lagna_deg)} ({lagna_deg:.2f}°)**")
    
    # ဂြိုဟ် ၉ လုံးလုံး တွက်ချက်ခြင်း
    mapping = {
        'တနင်္ဂနွေ (Sun)': 'sun', 'တနင်္လာ (Moon)': 'moon', 'အင်္ဂါ (Mars)': 'mars',
        'ဗုဒ္ဓဟူး (Mercury)': 'mercury', 'ကြာသပတေး (Jupiter)': 'jupiter_barycenter',
        'သောကြာ (Venus)': 'venus', 'စနေ (Saturn)': 'saturn_barycenter'
    }
    
    house_list = []
    natal_moon_deg = 0.0
    
    # လဂ်ကို ထိပ်ဆုံးမှ ထည့်ခြင်း
    house_list.append({
        'ဂြိုဟ် (Planet)': 'လဂ် (Ascendant)',
        'အံသာ (Longitude)': f"{lagna_deg:.2f}°",
        'ရာသီ (Zodiac)': find_zodiac(lagna_deg),
        'နက္ခတ် (Nakshatra)': find_nakshatra(lagna_deg),
        'ဘာဝ (House)': "အိမ်အမှတ် (၁)"
    })
    
    for display_name, internal_name in mapping.items():
        lon = get_sidereal_lon(internal_name, t_birth, ayanamsha_birth)
        if internal_name == 'moon':
            natal_moon_deg = lon
        h_idx = int((lon - lagna_deg) // 30) % 12 + 1
        house_list.append({
            'ဂြိုဟ် (Planet)': display_name,
            'အံသာ (Longitude)': f"{lon:.2f}°",
            'ရာသီ (Zodiac)': find_zodiac(lon),
            'နက္ခတ် (Nakshatra)': find_nakshatra(lon),
            'ဘာဝ (House)': f"အိမ်အမှတ် ({h_idx})"
        })
        
    # ရာဟု နှင့် ကိတ် ထည့်ခြင်း
    rahu_lon, ketu_lon = get_mean_rahu_ketu(t_birth, ayanamsha_birth)
    for r_name, r_lon in [('ရာဟု (Rahu)', rahu_lon), ('ကိတ် (Ketu)', ketu_lon)]:
        h_idx = int((r_lon - lagna_deg) // 30) % 12 + 1
        house_list.append({
            'ဂြိုဟ် (Planet)': r_name,
            'အံသာ (Longitude)': f"{r_lon:.2f}°",
            'ရာသီ (Zodiac)': find_zodiac(r_lon),
            'နက္ခတ် (Nakshatra)': find_nakshatra(r_lon),
            'ဘာဝ (House)': f"အိမ်အမှတ် ({h_idx})"
        })

    tab1, tab2 = st.tabs(["📊 ဂြိုဟ်သွားဂြိုဟ်လာ နှင့် ဘာဝဇယား (အပြည့်အစုံ)", "🌟 ယနေ့ နေ့စဉ်ဟောစာတမ်း"])
    import streamlit.components.v1 as components

def render_myanmar_rasi_chart(lagna_zodiac, lagna_deg, planets_data):
    # မိဿ (0) မှ မိန် (11) အထိ ၁၂ ရာသီ အစဉ်လိုက်
    zodiac_list = ["မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်"]
    
    # ရာသီတစ်ခုချင်းစီအတွက် ဂြိုဟ်စာရင်း စုစည်းခြင်း
    box_items = {z: [] for z in zodiac_list}
    
    # လဂ် (I) ထည့်သွင်းခြင်း
    if lagna_zodiac in box_items:
        box_items[lagna_zodiac].append(f"<span style='color:#d32f2f; font-weight:bold;'>လဂ် {int(lagna_deg)}°</span>")
        
    # ဂြိုဟ်များ (ဂဏန်းသင်္ကေတနှင့် ဒီဂရီ) ထည့်သွင်းခြင်း
    planet_short = {
        "တနင်္ဂနွေ (Sun)": "၁", "တနင်္လာ (Moon)": "၂", "အင်္ဂါ (Mars)": "၃",
        "ဗုဒ္ဓဟူး (Mercury)": "၄", "ကြာသပတေး (Jupiter)": "၅", "သောကြာ (Venus)": "၆",
        "စနေ (Saturn)": "၀", "ရာဟု (Rahu)": "၈", "ကိတ် (Ketu)": "၉"
    }
    
    for p in planets_data:
        p_name = p.get("ဂြိုဟ်", "")
        z_name = p.get("ရာသီ", "")
        deg_val = p.get("ဒီဂရီ", 0)
        short_lbl = planet_short.get(p_name, p_name[:2])
        if z_name in box_items:
            box_items[z_name].append(f"{short_lbl} ({int(deg_val)}°)")

    def get_txt(z):
        return "<br>".join(box_items[z])

    html_code = f"""
    <div style="display:flex; justify-content:center; margin:10px 0; font-family:sans-serif;">
      <svg width="340" height="340" viewBox="0 0 360 360" style="background:#fffdf7; border:2px solid #d4af37; border-radius:6px;">
        <!-- ဇယားကွက် မျဉ်းကြောင်းများ -->
        <line x1="120" y1="0" x2="120" y2="360" stroke="#d4af37" stroke-width="2"/>
        <line x1="240" y1="0" x2="240" y2="360" stroke="#d4af37" stroke-width="2"/>
        <line x1="0" y1="120" x2="360" y2="120" stroke="#d4af37" stroke-width="2"/>
        <line x1="0" y1="240" x2="360" y2="240" stroke="#d4af37" stroke-width="2"/>
        
        <!-- ထောင့်ဖြတ်မျဉ်း ၄ ကြောင်း -->
        <line x1="0" y1="0" x2="120" y2="120" stroke="#4caf50" stroke-width="1.5"/>
        <line x1="360" y1="0" x2="240" y2="120" stroke="#4caf50" stroke-width="1.5"/>
        <line x1="0" y1="360" x2="120" y2="240" stroke="#4caf50" stroke-width="1.5"/>
        <line x1="360" y1="360" x2="240" y2="240" stroke="#4caf50" stroke-width="1.5"/>

        <!-- အလယ်ကွက် ခေါင်းစဉ် -->
        <text x="180" y="175" text-anchor="middle" font-size="16" font-weight="bold" fill="#8d6e63">ရာသီစက်</text>
        <text x="180" y="198" text-anchor="middle" font-size="12" fill="#a1887f">(Rasi Chart)</text>

        <!-- ၁။ မိဿ (အပေါ်အလယ်) -->
        <foreignObject x="122" y="4" width="116" height="112">
          <div style="font-size:12px; text-align:center; color:#222;"><b style="color:#9e9e9e; font-size:10px;">မိဿ</b><br>{get_txt("မိဿ")}</div>
        </foreignObject>

        <!-- ၂။ ပြိဿ (ဘယ်အပေါ် အထက်ခြမ်း) -->
        <foreignObject x="35" y="2" width="82" height="75">
          <div style="font-size:11px; text-align:right; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ပြိဿ</b><br>{get_txt("ပြိဿ")}</div>
        </foreignObject>

        <!-- ၃။ မေထုန် (ဘယ်အပေါ် အောက်ခြမ်း) -->
        <foreignObject x="4" y="38" width="78" height="80">
          <div style="font-size:11px; text-align:left; color:#222;"><b style="color:#9e9e9e; font-size:10px;">မေထုန်</b><br>{get_txt("မေထုန်")}</div>
        </foreignObject>

        <!-- ၄။ ကရကဋ် (ဘယ်အလယ်) -->
        <foreignObject x="4" y="124" width="112" height="112">
          <div style="font-size:12px; text-align:center; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ကရကဋ်</b><br>{get_txt("ကရကဋ်")}</div>
        </foreignObject>

        <!-- ၅။ သိဟ် (ဘယ်အောက် အထက်ခြမ်း) -->
        <foreignObject x="4" y="242" width="78" height="80">
          <div style="font-size:11px; text-align:left; color:#222;"><b style="color:#9e9e9e; font-size:10px;">သိဟ်</b><br>{get_txt("သိဟ်")}</div>
        </foreignObject>

        <!-- ၆။ ကန် (ဘယ်အောက် အောက်ခြမ်း) -->
        <foreignObject x="35" y="280" width="82" height="76">
          <div style="font-size:11px; text-align:right; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ကန်</b><br>{get_txt("ကန်")}</div>
        </foreignObject>

        <!-- ၇။ တူ (အောက်အလယ်) -->
        <foreignObject x="122" y="244" width="116" height="112">
          <div style="font-size:12px; text-align:center; color:#222;"><b style="color:#9e9e9e; font-size:10px;">တူ</b><br>{get_txt("တူ")}</div>
        </foreignObject>

        <!-- ၈။ ဗြိစ္ဆာ (ညာအောက် အောက်ခြမ်း) -->
        <foreignObject x="242" y="280" width="82" height="76">
          <div style="font-size:11px; text-align:left; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ဗြိစ္ဆာ</b><br>{get_txt("ဗြိစ္ဆာ")}</div>
        </foreignObject>

        <!-- ၉။ ဓနု (ညာအောက် အထက်ခြမ်း) -->
        <foreignObject x="278" y="242" width="78" height="80">
          <div style="font-size:11px; text-align:right; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ဓနု</b><br>{get_txt("ဓနု")}</div>
        </foreignObject>

        <!-- ၁၀။ မကာရ (ညာအလယ်) -->
        <foreignObject x="244" y="124" width="112" height="112">
          <div style="font-size:12px; text-align:center; color:#222;"><b style="color:#9e9e9e; font-size:10px;">မကာရ</b><br>{get_txt("မကာရ")}</div>
        </foreignObject>

        <!-- ၁၁။ ကုမ် (ညာအပေါ် အောက်ခြမ်း) -->
        <foreignObject x="278" y="38" width="78" height="80">
          <div style="font-size:11px; text-align:right; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ကုမ်</b><br>{get_txt("ကုမ်")}</div>
        </foreignObject>

        <!-- ၁၂။ မိန် (ညာအပေါ် အထက်ခြမ်း) -->
        <foreignObject x="242" y="2" width="82" height="75">
          <div style="font-size:11px; text-align:left; color:#222;"><b style="color:#9e9e9e; font-size:10px;">မိန်</b><br>{get_txt("မိန်")}</div>
        </foreignObject>
      </svg>
    </div>
    """
    with tab1:
        import streamlit.components.v1 as components

        # house_list ထဲမှ လဂ်နှင့် ဂြိုဟ်တည်နေရာများကို လေးထောင့်ဇာတာခွင်အတွက် စုစည်းခြင်း
        zodiac_list = ["မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်"]
        box_items = {z: [] for z in zodiac_list}
        
        planet_short = {
            "လဂ်": "လဂ်", "တနင်္ဂနွေ": "၁", "တနင်္လာ": "၂", "အင်္ဂါ": "၃",
            "ဗုဒ္ဓဟူး": "၄", "ကြာသပတေး": "၅", "သောကြာ": "၆",
            "စနေ": "၀", "ရာဟု": "၈", "ကိတ်": "၉"
        }

        for row in house_list:
            row_vals = [str(v) for v in row.values()]
            row_text = " ".join(row_vals)
            
            # ဂြိုဟ်အမည် ရှာဖွေခြင်း
            lbl = ""
            for k, v in planet_short.items():
                if k in row_text:
                    lbl = v
                    break
            
            # ရာသီအမည် ရှာဖွေခြင်း
            found_z = ""
            for z in zodiac_list:
                if z in row_text:
                    found_z = z
                    break
            
            # ဒီဂရီ ဂဏန်း ရှာဖွေခြင်း
            deg_str = ""
            for v in row_vals:
                if "°" in v:
                    deg_str = v.split("°")[0].strip().split()[-1] + "°"
                    break
                    
            if found_z and lbl:
                if lbl == "လဂ်":
                    box_items[found_z].insert(0, f"<span style='color:#d32f2f; font-weight:bold;'>လဂ် {deg_str}</span>")
                else:
                    box_items[found_z].append(f"{lbl} ({deg_str})")

        def get_txt(z):
            return "<br>".join(box_items[z])

        html_code = f"""
        <div style="display:flex; justify-content:center; margin:5px 0 15px 0; font-family:sans-serif;">
          <svg width="340" height="340" viewBox="0 0 360 360" style="background:#fffdf7; border:2px solid #d4af37; border-radius:6px;">
            <line x1="120" y1="0" x2="120" y2="360" stroke="#d4af37" stroke-width="2"/>
            <line x1="240" y1="0" x2="240" y2="360" stroke="#d4af37" stroke-width="2"/>
            <line x1="0" y1="120" x2="360" y2="120" stroke="#d4af37" stroke-width="2"/>
            <line x1="0" y1="240" x2="360" y2="240" stroke="#d4af37" stroke-width="2"/>
            
            <line x1="0" y1="0" x2="120" y2="120" stroke="#4caf50" stroke-width="1.5"/>
            <line x1="360" y1="0" x2="240" y2="120" stroke="#4caf50" stroke-width="1.5"/>
            <line x1="0" y1="360" x2="120" y2="240" stroke="#4caf50" stroke-width="1.5"/>
            <line x1="360" y1="360" x2="240" y2="240" stroke="#4caf50" stroke-width="1.5"/>

            <text x="180" y="175" text-anchor="middle" font-size="16" font-weight="bold" fill="#8d6e63">ရာသီစက်</text>
            <text x="180" y="198" text-anchor="middle" font-size="12" fill="#a1887f">(Rasi Chart)</text>

            <foreignObject x="122" y="4" width="116" height="112">
              <div style="font-size:12px; text-align:center; color:#222;"><b style="color:#9e9e9e; font-size:10px;">မိဿ</b><br>{get_txt("မိဿ")}</div>
            </foreignObject>
            <foreignObject x="35" y="2" width="82" height="75">
              <div style="font-size:11px; text-align:right; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ပြိဿ</b><br>{get_txt("ပြိဿ")}</div>
            </foreignObject>
            <foreignObject x="4" y="38" width="78" height="80">
              <div style="font-size:11px; text-align:left; color:#222;"><b style="color:#9e9e9e; font-size:10px;">မေထုန်</b><br>{get_txt("မေထုန်")}</div>
            </foreignObject>
            <foreignObject x="4" y="124" width="112" height="112">
              <div style="font-size:12px; text-align:center; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ကရကဋ်</b><br>{get_txt("ကရကဋ်")}</div>
            </foreignObject>
            <foreignObject x="4" y="242" width="78" height="80">
              <div style="font-size:11px; text-align:left; color:#222;"><b style="color:#9e9e9e; font-size:10px;">သိဟ်</b><br>{get_txt("သိဟ်")}</div>
            </foreignObject>
            <foreignObject x="35" y="280" width="82" height="76">
              <div style="font-size:11px; text-align:right; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ကန်</b><br>{get_txt("ကန်")}</div>
            </foreignObject>
            <foreignObject x="122" y="244" width="116" height="112">
              <div style="font-size:12px; text-align:center; color:#222;"><b style="color:#9e9e9e; font-size:10px;">တူ</b><br>{get_txt("တူ")}</div>
            </foreignObject>
            <foreignObject x="242" y="280" width="82" height="76">
              <div style="font-size:11px; text-align:left; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ဗြိစ္ဆာ</b><br>{get_txt("ဗြိစ္ဆာ")}</div>
            </foreignObject>
            <foreignObject x="278" y="242" width="78" height="80">
              <div style="font-size:11px; text-align:right; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ဓနု</b><br>{get_txt("ဓနု")}</div>
            </foreignObject>
            <foreignObject x="244" y="124" width="112" height="112">
              <div style="font-size:12px; text-align:center; color:#222;"><b style="color:#9e9e9e; font-size:10px;">မကာရ</b><br>{get_txt("မကာရ")}</div>
            </foreignObject>
            <foreignObject x="278" y="38" width="78" height="80">
              <div style="font-size:11px; text-align:right; color:#222;"><b style="color:#9e9e9e; font-size:10px;">ကုမ်</b><br>{get_txt("ကုမ်")}</div>
            </foreignObject>
            <foreignObject x="242" y="2" width="82" height="75">
              <div style="font-size:11px; text-align:left; color:#222;"><b style="color:#9e9e9e; font-size:10px;">မိန်</b><br>{get_txt("မိန်")}</div>
            </foreignObject>
          </svg>
        </div>
        """
        components.html(html_code, height=365)

        df_houses = pd.DataFrame(house_list)
        st.dataframe(df_houses, use_container_width=True, hide_index=True)
           

       
             
