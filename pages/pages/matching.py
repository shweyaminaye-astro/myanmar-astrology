import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date, time, timezone, timedelta
from skyfield.api import load
from astro_db import myanmar_cities

st.set_page_config(page_title="အိမ်ထောင်ဖက် ဇာတာတိုက်စစ်ခြင်း", page_icon="💑", layout="wide")
st.subheader("💑 အိမ်ထောင်ဖက် ဇာတာတိုက်စစ်ခြင်း (အဋ္ဌကူဋ ၃၆ မှတ် နှင့် အင်္ဂါဒေါသ)")

@st.cache_resource
def load_match_eph():
    return load.timescale(), load('de421.bsp')

ts, eph = load_match_eph()

CITIES = {
    "မန္တလေး (Mandalay)": (21.9588, 96.0891), "ရန်ကုန် (Yangon)": (16.8409, 96.1735),
    "ကသာ (Katha)": (24.1754, 96.3414), "နေပြည်တော် (Naypyidaw)": (19.7633, 96.0785),
    "တောင်ကြီး (Taunggyi)": (20.7892, 97.0378), "မော်လမြိုင် (Mawlamyine)": (16.4905, 97.6283),
    "ပုသိမ် (Pathein)": (16.7792, 94.7321), "မြစ်ကြီးနား (Myitkyina)": (25.3833, 97.4000),
    "စစ်ကိုင်း (Sagaing)": (21.8787, 95.9797), "မုံရွာ (Monywa)": (22.1086, 95.1358),
    "မကွေး (Magway)": (20.1496, 94.9325), "ပဲခူး (Bago)": (17.3352, 96.4814)
}

ZODIAC_SIGNS = ["မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်"]
NAKSHATRAS = [
    "အဿဝဏီ", "ဘရဏီ", "ကြတ္တိကာ", "ရောဟဏီ", "မိဂသီ", "အဒြ", "ပုဏ္ဏဖုသျှု", "ဖုသျှ", "အသလိဿ",
    "မာဃ", "ပြုဗ္ဗာဖလဂုနီ", "ဥတ္တရာဖလဂုနီ", "ဟဿတ", "စိတြ", "သွာတိ", "ဝိသာခါ", "အနုရာဓ", "ဇေဋ္ဌ",
    "မူလ", "ပြုဗ္ဗာသဠ်", "ဥတ္တရာသဠ်", "သရဝဏ်", "ဓနသိဒ္ဓ", "သတ္တဘိသျှ", "ပြုဗ္ဗာဘဒြပိုဒ်", "ဥတ္တရာဘဒြပိုဒ်", "ရေဝတီ"
]

# ရာသီအလိုက် ဝဏ္ဏ (0:သုဒ္ဒ, 1:ဝေဿ, 2:ခတ္တိယ, 3:ဗြာဟ္မဏ)
RASI_VARNA = [2, 1, 0, 3, 2, 1, 0, 3, 2, 1, 0, 3]
# ရာသီအလိုက် ဝသျှ (0:စတုပဒ, 1:မာနဝ, 2:ဇလစရ, 3:ဝနစရ, 4:ကီဋ)
RASI_VASHYA = [0, 0, 1, 2, 3, 1, 1, 4, 1, 2, 1, 2]
VASHYA_MATRIX = [
    [2, 1, 0.5, 1, 0, 0.5, 0.5, 1, 0.5, 1, 0.5, 1],
    [1, 2, 0.5, 1, 0, 0.5, 0.5, 1, 0.5, 1, 0.5, 1],
    [0.5, 0.5, 2, 1, 0, 2, 2, 0.5, 2, 1, 2, 1],
    [1, 1, 1, 2, 0.5, 1, 1, 1, 1, 2, 1, 2],
    [0, 0, 0, 0.5, 2, 0, 0, 0, 0, 0.5, 0, 0.5],
    [0.5, 0.5, 2, 1, 0, 2, 2, 0.5, 2, 1, 2, 1],
    [0.5, 0.5, 2, 1, 0, 2, 2, 0.5, 2, 1, 2, 1],
    [1, 1, 0.5, 1, 0, 0.5, 0.5, 2, 0.5, 1, 0.5, 1],
    [0.5, 0.5, 2, 1, 0, 2, 2, 0.5, 2, 1, 2, 1],
    [1, 1, 1, 2, 0.5, 1, 1, 1, 1, 2, 1, 2],
    [0.5, 0.5, 2, 1, 0, 2, 2, 0.5, 2, 1, 2, 1],
    [1, 1, 1, 2, 0.5, 1, 1, 1, 1, 2, 1, 2]
]

# နက္ခတ် ၂၇ လုံးအလိုက် ယောနိ (0..13)
NAK_YONI = [0, 1, 2, 3, 3, 4, 5, 2, 5, 6, 6, 7, 8, 9, 8, 9, 10, 10, 4, 11, 12, 11, 13, 0, 13, 7, 1]
YONI_ENEMIES = {(0, 8), (8, 0), (1, 13), (13, 1), (2, 11), (11, 2), (3, 12), (12, 3), (4, 10), (10, 4), (5, 6), (6, 5), (7, 9), (9, 7)}

# ရာသီအိမ်ရှင်ဂြိုဟ် (0:Sun, 1:Moon, 2:Mars, 3:Mer, 4:Jup, 5:Ven, 6:Sat)
RASI_LORD = [2, 5, 3, 1, 0, 3, 5, 2, 4, 6, 6, 4]
FRIENDSHIP = [
    [0, 1, 1, 0, 1, -1, -1], [1, 0, 0, 1, 0, 0, 0], [1, 1, 0, -1, 1, 0, 0],
    [1, -1, 0, 0, 0, 1, 0], [1, 1, 1, -1, 0, -1, 0], [-1, -1, 0, 1, 0, 0, 1], [-1, -1, -1, 1, 0, 1, 0]
]

# နက္ခတ်အလိုက် ဂဏ (0:ဒေဝ, 1:မနုဿ, 2:ရက္ခသ)
NAK_GANA = [0, 1, 2, 1, 0, 1, 0, 0, 2, 2, 1, 1, 0, 2, 0, 2, 0, 2, 2, 1, 1, 0, 2, 2, 1, 1, 0]
# နက္ခတ်အလိုက် နာဍီ (0:အာဒိ, 1:မဇ္ဈိမ, 2:အန္တျ)
NAK_NADI = [0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2]

def get_person_astro(dt, lat, lon):
    t = ts.from_datetime(dt.astimezone(timezone.utc))
    d = t.tt - 2451545.0
    ayan = (23.8569 + (d / 36525.0) * 1.396971) % 360.0

    _, moon_lon, _ = eph['earth'].at(t).observe(eph['moon']).apparent().ecliptic_latlon()
    _, mars_lon, _ = eph['earth'].at(t).observe(eph['mars']).apparent().ecliptic_latlon()
    moon_deg = (moon_lon.degrees - ayan) % 360.0
    mars_deg = (mars_lon.degrees - ayan) % 360.0

    ramc = np.radians(((t.gmst + lon / 15.0) % 24.0) * 15.0)
    eps = np.radians(23.4392911 - 0.0130042 * (d / 36525.0))
    phi = np.radians(lat)
    lagna_deg = (np.degrees(np.arctan2(np.cos(ramc), -(np.sin(ramc) * np.cos(eps) + np.tan(phi) * np.sin(eps)))) - ayan) % 360.0

    lagna_rasi = int(lagna_deg // 30.0) % 12
    moon_rasi = int(moon_deg // 30.0) % 12
    mars_rasi = int(mars_deg // 30.0) % 12
    nak_idx = int(moon_deg // (360.0 / 27.0)) % 27
    pada = int((moon_deg % (360.0 / 27.0)) // (360.0 / 108.0)) + 1

    # အင်္ဂါဒေါသ (Manglik) စစ်ဆေးခြင်း (လဂ်နှင့် စန်းမှ 1, 2, 4, 7, 8, 12 တန့်)
    h_lagna = ((mars_rasi - lagna_rasi) % 12) + 1
    h_moon = ((mars_rasi - moon_rasi) % 12) + 1
    is_manglik = (h_lagna in) or (h_moon in)
    return moon_rasi, nak_idx, pada, lagna_rasi, mars_rasi, is_manglik

def calc_ashtakoota(b_rasi, b_nak, b_pada, g_rasi, g_nak, g_pada):
    # ၁။ ဝဏ္ဏ (1)
    varna = 1.0 if RASI_VARNA[b_rasi] >= RASI_VARNA[g_rasi] else 0.0
    # ၂။ ဝသျှ (2)
    vashya = float(VASHYA_MATRIX[RASI_VASHYA[b_rasi]][RASI_VASHYA[g_rasi]])
    # ၃။ တာရာ (3)
    t1 = ((b_nak - g_nak) % 27) % 9 + 1
    t2 = ((g_nak - b_nak) % 27) % 9 + 1
    bad_t = [3, 5, 7]
    if t1 not in bad_t and t2 not in bad_t:
        tara = 3.0
    elif t1 not in bad_t or t2 not in bad_t:
        tara = 1.5
    else:
        tara = 0.0
    # ၄။ ယောနိ (4)
    by, gy = NAK_YONI[b_nak], NAK_YONI[g_nak]
    if by == gy:
        yoni = 4.0
    elif (by, gy) in YONI_ENEMIES:
        yoni = 0.0
    else:
        yoni = 2.0
    # ၅။ ဂြဟမိတ္တ (5)
    bl, gl = RASI_LORD[b_rasi], RASI_LORD[g_rasi]
    if bl == gl:
        maitri = 5.0
    else:
        f1, f2 = FRIENDSHIP[bl][gl], FRIENDSHIP[gl][bl]
        if f1 == 1 and f2 == 1:
            maitri = 5.0
        elif (f1 == 1 and f2 == 0) or (f1 == 0 and f2 == 1):
            maitri = 4.0
        elif f1 == 0 and f2 == 0:
            maitri = 3.0
        elif (f1 == 1 and f2 == -1) or (f1 == -1 and f2 == 1):
            maitri = 1.0
        elif (f1 == 0 and f2 == -1) or (f1 == -1 and f2 == 0):
            maitri = 0.5
        else:
            maitri = 0.0
    # ၆။ ဂဏ (6)
    bg, gg = NAK_GANA[b_nak], NAK_GANA[g_nak]
    if bg == gg:
        gana = 6.0
    elif (bg == 0 and gg == 1) or (bg == 1 and gg == 0):
        gana = 5.0
    elif bg == 2 and gg == 0:
        gana = 1.0
    else:
        gana = 0.0
    # ၇။ ဘကူဋ (7)
    dist = ((b_rasi - g_rasi) % 12) + 1
    if dist in:
        bhakoot = 7.0
    elif bl == gl or (FRIENDSHIP[bl][gl] == 1 and FRIENDSHIP[gl][bl] == 1):
        bhakoot = 7.0
    else:
        bhakoot = 0.0
    # ၈။ နာဍီ (8)
    if NAK_NADI[b_nak] != NAK_NADI[g_nak]:
        nadi = 8.0
    elif (b_rasi == g_rasi and b_nak != g_nak) or (b_nak == g_nak and b_pada != g_pada):
        nadi = 8.0
    else:
        nadi = 0.0

    rows = [
        ("၁။ ဝဏ္ဏ (Varna)", varna, 1.0, "စိတ်နေသဘောထား ကိုက်ညီမှု"),
        ("၂။ ဝသျှ (Vashya)", vashya, 2.0, "အပြန်အလှန် ဆွဲဆောင်လွှမ်းမိုးမှု"),
        ("၃။ တာရာ (Tara)", tara, 3.0, "ကံကြမ္မာ ကောင်းကျိုးပေးမှု"),
        ("၄။ ယောနိ (Yoni)", yoni, 4.0, "အိမ်ထောင်ရေး သုခနှင့် လိုက်ဖက်မှု"),
        ("၅။ ဂြဟမိတ္တ (Graha Maitri)", maitri, 5.0, "စန်းအိမ်ရှင်ချင်း ချစ်ခင်ကြင်နာမှု"),
        ("၆။ ဂဏ (Gana)", gana, 6.0, "စရိုက်လက္ခဏာ ကိုက်ညီမှု"),
        ("၇။ ဘကူဋ (Bhakoot)", bhakoot, 7.0, "မိသားစု စီးပွားရေးနှင့် တည်မြဲမှု"),
        ("၈။ နာဍီ (Nadi)", nadi, 8.0, "ကျန်းမာရေးနှင့် သားသမီးရတနာ")
    ]
    total = varna + vashya + tara + yoni + maitri + gana + bhakoot + nadi
    return rows, total

mmt = timezone(timedelta(hours=6, minutes=30))
col_b, col_g = st.columns(2)

with col_b:
    st.markdown("### 🤵 အမျိုးသား (သတို့သား) အချက်အလက်")
    b_name = st.text_input("အမျိုးသား အမည်", value="အမျိုးသား")
    cy1, cm1, cd1 = st.columns(3)
    by = cy1.selectbox("ခုနှစ်", list(range(2015, 1940, -1)), index=17, key="m_by")
    bm = cm1.selectbox("လ", list(range(1, 13)), index=0, key="m_bm")
    bd = cd1.selectbox("ရက်", list(range(1, 32)), index=0, key="m_bd")
    bt = st.time_input("မွေးချိန် (မသိပါက 12:00 ထားပါ)", value=time(12, 0), key="m_bt")
    b_city = st.selectbox("မွေးဖွားရာမြို့", list(CITIES.keys()), index=0, key="m_bc")

with col_g:
    st.markdown("### 👰 အမျိုးသမီး (သတို့သမီး) အချက်အလက်")
    g_name = st.text_input("အမျိုးသမီး အမည်", value="အမျိုးသမီး")
    cy2, cm2, cd2 = st.columns(3)
    gy = cy2.selectbox("ခုနှစ်", list(range(2015, 1940, -1)), index=19, key="m_gy")
    gm = cm2.selectbox("လ", list(range(1, 13)), index=0, key="m_gm")
    gd = cd2.selectbox("ရက်", list(range(1, 32)), index=0, key="m_gd")
    gt = st.time_input("မွေးချိန် (မသိပါက 12:00 ထားပါ)", value=time(12, 0), key="m_gt")
    g_city = st.selectbox("မွေးဖွားရာမြို့", list(CITIES.keys()), index=0, key="m_gc")

if st.button("💞 အဋ္ဌကူဋ ၃၆ မှတ် ဇာတာတိုက်စစ်မည်", type="primary", use_container_width=True):
    try:
        b_dt = datetime.combine(date(by, bm, bd), bt, tzinfo=mmt)
        g_dt = datetime.combine(date(gy, gm, gd), gt, tzinfo=mmt)
    except ValueError:
        st.error("ရွေးချယ်ထားသော လတွင် ထိုရက် မရှိပါ။")
        st.stop()

    b_rasi, b_nak, b_pada, b_lagna, b_mars, b_manglik = get_person_astro(b_dt, *CITIES[b_city])
    g_rasi, g_nak, g_pada, g_lagna, g_mars, g_manglik = get_person_astro(g_dt, *CITIES[g_city])

    rows, total = calc_ashtakoota(b_rasi, b_nak, b_pada, g_rasi, g_nak, g_pada)

    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric(f"🤵 {b_name}", f"{ZODIAC_SIGNS[b_rasi]}စန်း", f"{NAKSHATRAS[b_nak]} ({b_pada} ပါဒ်)")
    c2.metric(f"👰 {g_name}", f"{ZODIAC_SIGNS[g_rasi]}စန်း", f"{NAKSHATRAS[g_nak]} ({g_pada} ပါဒ်)")
    c3.metric("စုစုပေါင်း ရမှတ်", f"{total:.1f} / 36 မှတ်", f"{(total/36)*100:.0f}% ကိုက်ညီမှု")

    if total >= 25:
        st.success(f"🌟 **အလွန်ကောင်းမွန် လိုက်ဖက်ညီသော စုံတွဲ ဖြစ်ပါသည် ({total:.1f} / 36 မှတ်)** — ထိမ်းမြားလက်ထပ်ရန် အထူးသင့်လျော်ပါသည်။")
    elif total >= 18:
        st.info(f"✅ **သင့်လျော်ကောင်းမွန်သော အဆင့် ဖြစ်ပါသည် ({total:.1f} / 36 မှတ်)** — ထိမ်းမြားလက်ထပ်နိုင်ပါသည်။")
    else:
        st.error(f"⚠️ **ရမှတ် နည်းပါးနေပါသည် ({total:.1f} / 36 မှတ်)** — သဘောထားကွဲလွဲမှုနှင့် အခက်အခဲများ ရှိနိုင်သဖြင့် သေချာစဉ်းစားသင့်ပါသည်။")

        # အင်္ဂါဒေါသ စစ်ဆေးချက်
    if b_manglik == g_manglik:
        if b_manglik:
            st.success("🛡️ **အင်္ဂါဒေါသ စစ်ဆေးချက်:** နှစ်ဦးစလုံးတွင် အင်္ဂါဒေါသ ပါရှိနေသဖြင့် အပြန်အလှန် ဒေါသပြေပျောက် (Cancelled) ပါသည်။")
        else:
            st.success("🛡️ **အင်္ဂါဒေါသ စစ်ဆေးချက်:** နှစ်ဦးစလုံးတွင် အင်္ဂါဒေါသ လွတ်ကင်းပါသည်။")
    else:
        who = b_name if b_manglik else g_name
        st.warning(f"⚠️ **အင်္ဂါဒေါသ သတိပြုရန်:** **{who}** တစ်ဦးတည်းတွင်သာ အင်္ဂါဒေါသ (Manglik) တွေ့ရှိရသဖြင့် နဝင်းစက်နှင့် အိမ်ထောင်ရေးဘာဝကို အသေးစိတ် ထပ်မံစစ်ဆေးသင့်ပါသည်။")

    df = pd.DataFrame([{"ကူဋ အမျိုးအစား": r[0], "ရရှိမှတ်": f"{r[1]:.1f}", "အပြည့်မှတ်": f"{r[2]:.0f}", "စစ်ဆေးသော ကဏ္ဍ": r[3]} for r in rows])
    st.dataframe(df, use_container_width=True, hide_index=True)
