import streamlit as st
import numpy as np
from datetime import datetime, date, time, timezone, timedelta
from skyfield.api import load
from astro_db import myanmar_cities as CITIES

st.set_page_config(page_title="တစ်နှစ်စာ မုဒ္ဒါဒသာ ဟောစာတမ်း", page_icon="📅", layout="wide")
st.subheader("📅 တစ်နှစ်စာ ရက်ပိုင်းအလိုက် ကံကြမ္မာ ဟောစာတမ်း (ဝါရရှဖလ နှင့် မုဒ္ဒါဒသာ)")

@st.cache_resource
def load_varsha_eph():
    return load.timescale(), load('de421.bsp')

ts, eph = load_varsha_eph()

ZODIAC_SIGNS = ["မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်"]
NAKSHATRAS = [
    "အဿဝဏီ", "ဘရဏီ", "ကြတ္တိကာ", "ရောဟဏီ", "မိဂသီ", "အဒြ", "ပုဏ္ဏဖုသျှု", "ဖုသျှ", "အသလိဿ",
    "မာဃ", "ပြုဗ္ဗာဖလဂုနီ", "ဥတ္တရာဖလဂုနီ", "ဟဿတ", "စိတြ", "သွာတိ", "ဝိသာခါ", "အနုရာဓ", "ဇေဋ္ဌ",
    "မူလ", "ပြုဗ္ဗာသဠ်", "ဥတ္တရာသဠ်", "သရဝဏ်", "ဓနသိဒ္ဓ", "သတ္တဘိသျှ", "ပြုဗ္ဗာဘဒြပိုဒ်", "ဥတ္တရာဘဒြပိုဒ်", "ရေဝတီ"
]

MUDDA_LORDS = [
    ("ကိတ် (Ketu)", 7, "ဘာသာရေး အားထုတ်မှု၊ စိတ်အေးချမ်းမှု၊ အဟောင်းစွန့် အသစ်ပြုလုပ်ခြင်းနှင့် ခရီးတိုကိစ္စများ ကြုံမည်။"),
    ("သောကြာ (Venus)", 20, "ငွေကြေးစီးပွား၊ အနုပညာ/အလှအပ၊ မိသားစုနှင့် လူမှုဆက်ဆံရေး ကိစ္စများ အဓိက ဖြစ်ပေါ်မည်။"),
    ("တနင်္ဂနွေ (Sun)", 6, "ဂုဏ်သိက္ခာ၊ အကြီးအကဲ၊ အစိုးရ/ဥပဒေရေးရာ ကိစ္စများနှင့် အဓိက ပတ်သက်ရမည်။"),
    ("တနင်္လာ (Moon)", 10, "စိတ်ခံစားချက်၊ ခရီးသွားလာခြင်း၊ မိခင်/အမျိုးသမီးကိစ္စနှင့် ငွေကြေးအဝင်အထွက် များမည်။"),
    ("အင်္ဂါ (Mars)", 7, "လုပ်ငန်းကိုင်ငန်း ရဲရင့်စွာ လုပ်ဆောင်ရခြင်း၊ စက်ပစ္စည်းနှင့် စိတ်မြန်ဒေါသထွက်မှု သတိပြုရမည်။"),
    ("ရာဟု (Rahu)", 18, "မထင်မှတ်သော အပြောင်းအလဲ/အခွင့်အလမ်းများ ကြုံတွေ့ရမည်။ အလောတကြီး ဆုံးဖြတ်မှု ရှောင်ပါ။"),
    ("ကြာသပတေး (Jupiter)", 16, "ပညာဉာဏ် တိုးပွားခြင်း၊ ဘာသာရေးနှင့် ဆရာသမား/မိတ်ဆွေကောင်း အကြံဉာဏ် ရရှိမည်။"),
    ("စနေ (Saturn)", 19, "တာဝန်ဝတ္တရား ကြီးလေးခြင်း၊ ပင်ပန်းရုန်းကန်ရခြင်းနှင့် အမှုဟောင်း/ကိစ္စဟောင်းများ ဖြေရှင်းရမည်။"),
    ("ဗုဒ္ဓဟူး (Mercury)", 17, "စာချုပ်စာတမ်း၊ ဆက်သွယ်ရေး၊ ငွေကြေးစာရင်းဇယားနှင့် စကားအပြောအဆို ကိစ္စများ ကြုံမည်။")
]

MUNTHA_HOUSES = {
    1: "ကိုယ်ရည်ကိုယ်သွေး တောက်ပမည်၊ ရာထူးဂုဏ်သိန် တိုးတက်မည်၊ ကျန်းမာရွှင်လန်းမည်။",
    2: "ငွေကြေးစုဆောင်းမိမည်၊ မိသားစုနှင့် အဆင်ပြေမည်၊ စကားအောင်မြင်မည်။",
    3: "ရဲစွမ်းသတ္တိရှိမည်၊ ညီအစ်ကိုမောင်နှမ အကူအညီရမည်၊ အကျိုးရှိသော ခရီးသွားရမည်။",
    4: "အိမ်ခြံမြေ ယာဉ်ကား ဝင်တတ်သည်၊ သို့သော် စိတ်ပူပန်မှု အနည်းငယ် ရှိတတ်သည်။",
    5: "ပညာရေးနှင့် အကြံအစည်သစ်များ အောင်မြင်မည်၊ သားသမီးကြောင့် ဂုဏ်တက်မည်။",
    6: "ရန်သူကို အောင်နိုင်မည်၊ အကြွေးဟောင်းများ ပြန်ရတတ်သည်၊ ကျန်းမာရေး ဂရုစိုက်ပါ။",
    7: "အိမ်ထောင်ရေးနှင့် အစုစပ်လုပ်ငန်း အဆင်ပြေမည်၊ အဝေးခရီး သွားရတတ်သည်။",
    8: "ကျန်းမာရေးနှင့် မတော်တဆ ထိခိုက်မှု အထူးသတိပြုရမည့် နှစ်ဖြစ်သည်၊ ကုသိုလ်များများပြုပါ။",
    9: "ကံတရား အထူးမျက်နှာသာပေးမည်၊ ဘာသာရေးနှင့် အဆင့်မြင့်ပညာ ထူးချွန်မည်။",
    10: "အလုပ်အကိုင် အကြီးအကျယ် အောင်မြင်မည်၊ လုပ်ငန်းသစ် တိုးချဲ့နိုင်မည်။",
    11: "ဝင်ငွေလာဘ်လာဘ အထူးရွှင်လန်းမည်၊ ရည်မှန်းချက်များ ပြည့်ဝမည်။",
    12: "ကုန်ကျစရိတ် များတတ်သည်၊ နိုင်ငံရပ်ခြား ခရီးသွားရတတ်သည်၊ အလှူအတန်း ပြုလုပ်ပါ။"
}

def get_sun_moon_lagna(t, lat, lon):
    d = t.tt - 2451545.0
    ayan = (23.8569 + (d / 36525.0) * 1.396971) % 360.0
    _, s_lon, _ = eph['earth'].at(t).observe(eph['sun']).apparent().ecliptic_latlon()
    _, m_lon, _ = eph['earth'].at(t).observe(eph['moon']).apparent().ecliptic_latlon()
    sun_deg = (s_lon.degrees - ayan) % 360.0
    moon_deg = (m_lon.degrees - ayan) % 360.0

    ramc = np.radians(((t.gmst + lon / 15.0) % 24.0) * 15.0)
    eps = np.radians(23.4392911 - 0.0130042 * (d / 36525.0))
    phi = np.radians(lat)
    lagna_deg = (np.degrees(np.arctan2(np.cos(ramc), -(np.sin(ramc) * np.cos(eps) + np.tan(phi) * np.sin(eps)))) - ayan) % 360.0
    return sun_deg, moon_deg, lagna_deg

def find_solar_return(natal_sun_deg, target_year, b_month, b_day, lat, lon):
    # မွေးနေ့ ဝန်းကျင်တွင် ကောဇာတနင်္ဂနွေ မူလမွေးဒီဂရီပေါ် ပြန်ရောက်သည့် အချိန်အတိအကျ ရှာခြင်း
    approx_dt = datetime(target_year, b_month, min(b_day, 28), 12, 0, tzinfo=timezone.utc)
    t_curr = ts.from_datetime(approx_dt)
    for _ in range(15):
        s_deg, _, _ = get_sun_moon_lagna(t_curr, lat, lon)
        diff = (natal_sun_deg - s_deg + 180.0) % 360.0 - 180.0
        if abs(diff) < 1e-6:
            break
        t_curr = ts.tt_jd(t_curr.tt + (diff / 0.985647))
    return t_curr

mmt = timezone(timedelta(hours=6, minutes=30))
now_mmt = datetime.now(mmt)

col1, col2 = st.columns(2)
with col1:
    name = st.text_input("ဇာတာရှင် အမည်", value="ဇာတာရှင်")
    cy, cm, cd = st.columns(3)
    by = cy.selectbox("မွေးခုနှစ်", list(range(2026, 1930, -1)), index=26, key="v_by")
    bm = cm.selectbox("မွေးလ", list(range(1, 13)), index=0, key="v_bm")
    bd = cd.selectbox("မွေးရက်", list(range(1, 32)), index=0, key="v_bd")
    bt = st.time_input("မွေးဖွားချိန် (MMT)", value=time(6, 0), key="v_bt")

with col2:
    city = st.selectbox("တည်နေရာ မြို့ရွေးချယ်ပါ", list(CITIES.keys()), index=0, key="v_city")
    target_year = st.selectbox("ဟောစာတမ်း ကြည့်လိုသော ခုနှစ်", list(range(2025, 2032)), index=2)

if st.button("🔮 တစ်နှစ်စာ မုဒ္ဒါဒသာ ဟောစာတမ်း ထုတ်မည်", type="primary", use_container_width=True):
    try:
        b_dt = datetime.combine(date(by, bm, bd), bt, tzinfo=mmt)
    except ValueError:
        st.error("ရွေးချယ်ထားသော လတွင် ထိုရက် မရှိပါ။")
        st.stop()

    lat, lon = CITIES[city][0], CITIES[city][1]
    t_natal = ts.from_datetime(b_dt.astimezone(timezone.utc))
    natal_sun, _, natal_lagna = get_sun_moon_lagna(t_natal, lat, lon)
    natal_lagna_rasi = int(natal_lagna // 30.0) % 12

    # နှစ်သစ် ဇာတာခွင် (Solar Return) တွက်ချက်ခြင်း
    t_sr = find_solar_return(natal_sun, target_year, bm, bd, lat, lon)
    sr_dt_mmt = t_sr.utc_datetime().astimezone(mmt)
    _, sr_moon, sr_lagna = get_sun_moon_lagna(t_sr, lat, lon)
    sr_lagna_rasi = int(sr_lagna // 30.0) % 12

    # နောက်တစ်နှစ် Solar Return ရှာ၍ တစ်နှစ်စာ ရက်အတိအကျ တွက်ခြင်း
    t_sr_next = find_solar_return(natal_sun, target_year + 1, bm, bd, lat, lon)
    total_year_days = t_sr_next.tt - t_sr.tt

    # မုန္ထာ (Muntha) တွက်ချက်ခြင်း (တစ်နှစ် တစ်ရာသီ ရွေ့သည်)
    age_years = max(0, target_year - by)
    muntha_rasi = (natal_lagna_rasi + age_years) % 12
    muntha_house = ((muntha_rasi - sr_lagna_rasi) % 12) + 1

    st.divider()
    st.success(f"🌟 **{name}** ၏ {target_year} - {target_year + 1} တစ်နှစ်စာ ဝါရရှဖလ (Solar Return) ဇာတာ")
    c1, c2, c3 = st.columns(3)
    c1.metric("နှစ်သစ် စတင်ချိန်", sr_dt_mmt.strftime("%Y-%m-%d %H:%M"))
    c2.metric("တစ်နှစ်စာ လဂ် (Varsha Lagna)", f"{ZODIAC_SIGNS[sr_lagna_rasi]} ({sr_lagna % 30:.1f}°)")
    c3.metric("မုန္ထာ (Muntha) တည်နေရာ", f"{ZODIAC_SIGNS[muntha_rasi]} ({muntha_house} တန့်)")

    st.info(f"**📌 တစ်နှစ်စာ မုန္ထာ (Muntha) အနှစ်ချုပ် ဟောကိန်း:** {MUNTHA_HOUSES[muntha_house]}")

    # မုဒ္ဒါဒသာ ၉ ပိုင်း တွက်ချက်ခြင်း (SR Moon Nakshatra မှ စတင်သည်)
    sr_nak_idx = int(sr_moon // (360.0 / 27.0)) % 27
    start_lord_idx = sr_nak_idx % 9

    st.markdown(f"### ⏳ ရက်ပိုင်းအလိုက် မုဒ္ဒါဒသာ ကံကြမ္မာ ဟောစာတမ်း (စတင်နက္ခတ် - {NAKSHATRAS[sr_nak_idx]})")
    curr_dt = sr_dt_mmt
    for i in range(9):
        idx = (start_lord_idx + i) % 9
        lord_name, weight, desc = MUDDA_LORDS[idx]
        span_days = (weight / 120.0) * total_year_days
        end_dt = curr_dt + timedelta(days=span_days)

        is_active = (curr_dt <= now_mmt <= end_dt)
        date_range = f"• {curr_dt.strftime('%d.%m.%Y')} မှ {end_dt.strftime('%d.%m.%Y')} အထိ ({lord_name} မုဒ္ဒါဒသာ)"
        if is_active:
            st.warning(f"**{date_range} ◀◀ (လက်ရှိ ရောက်ဆဲကာလ)**\n\n{desc}")
        else:
            st.write(f"**{date_range}**\n\n{desc}")
            st.divider()
        curr_dt = end_dt
