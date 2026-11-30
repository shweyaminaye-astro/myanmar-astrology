import streamlit as st
import pandas as pd
import math
from datetime import datetime, date, time, timezone, timedelta
from skyfield.api import load
from skyfield.framelib import ecliptic_frame

# ၁။ စာမျက်နှာ အပြင်အဆင် သတ်မှတ်ခြင်း
st.set_page_config(page_title="မြန်မာ့နက္ခတ်ဗေဒင် စနစ်", page_icon="🪐", layout="wide")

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
    "တောင်ကြီး (Taunggyi)": (20.7892, 97.0378),
    "နေပြည်တော် (Naypyidaw)": (19.7633, 96.0785),
    "မော်လမြိုင် (Mawlamyine)": (16.4905, 97.6283),
    "ပုသိမ် (Pathein)": (16.7792, 94.7321),
    "မြစ်ကြီးနား (Myitkyina)": (25.3833, 97.4000),
    "မုံရွာ(Monywa)":(22.1216,95.1536),
    "မုံရွာ(Monywa)":(22.1216,95.1536)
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
st.title("🪐 လာဟီရီ နက္ခတ်ဗေဒင်နှင့် ဇာတာတွက်ချက်မှု စနစ်")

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
    
    with tab1:
        df_houses = pd.DataFrame(house_list)
        st.dataframe(df_houses, use_container_width=True, hide_index=True)
        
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
            
        st.info(f"**ယနေ့အတွက် ဟောကိန်း:** {MOON_TRANSIT_HOUSES[moon_house]}")
else:
    st.info("👈 ဘယ်ဘက်အကွက်တွင် အချက်အလက်များ ထည့်သွင်းပြီး **'ဇာတာ တွက်ချက်မည်'** ခလုတ်ကို နှိပ်ပါ။")
