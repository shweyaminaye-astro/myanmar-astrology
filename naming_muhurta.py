import streamlit as st
import numpy as np
from datetime import datetime, date, time, timezone, timedelta
from skyfield.api import load

@st.cache_resource
def load_nm_ephemeris():
    ts = load.timescale()
    planets = load('de421.bsp')
    return ts, planets

ZODIAC_SIGNS = ["မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်"]
WEEKDAYS_MM = ["တနင်္လာ", "အင်္ဂါ", "ဗုဒ္ဓဟူး", "ကြာသပတေး", "သောကြာ", "စနေ", "တနင်္ဂနွေ"]

MUHURTA_CITIES = {
    "မန္တလေး (Mandalay)": (21.9588, 96.0891), "ရန်ကုန် (Yangon)": (16.8409, 96.1735),
    "ကသာ (Katha)": (24.1754, 96.3414), "နေပြည်တော် (Naypyidaw)": (19.7633, 96.0785),
    "တောင်ကြီး (Taunggyi)": (20.7892, 97.0378), "မော်လမြိုင် (Mawlamyine)": (16.4905, 97.6283),
    "ပုသိမ် (Pathein)": (16.7792, 94.7321), "မြစ်ကြီးနား (Myitkyina)": (25.3833, 97.4000),
    "စစ်ကိုင်း (Sagaing)": (21.8787, 95.9797), "မုံရွာ (Monywa)": (22.1086, 95.1358),
    "မကွေး (Magway)": (20.1496, 94.9325), "ပဲခူး (Bago)": (17.3352, 96.4814)
}

nakshatras = (
    "အဿဝဏီ", "ဘရဏီ", "ကြတ္တိကာ", "ရောဟဏီ", "မိဂသီ", "အဒြ", "ပုဏ္ဏဖုသျှု", "ဖုသျှ", "အသလိဿ",
    "မာဃ", "ပြုဗ္ဗာဖလဂုနီ", "ဥတ္တရာဖလဂုနီ", "ဟဿတ", "စိတြ", "သွာတိ", "ဝိသာခါ", "အနုရာဓ", "ဇေဋ္ဌ",
    "မူလ", "ပြုဗ္ဗာသဠ်", "ဥတ္တရာသဠ်", "သရဝဏ်", "ဓနသိဒ္ဓ", "သတ္တဘိသျှ", "ပြုဗ္ဗာဘဒြပိုဒ်", "ဥတ္တရာဘဒြပိုဒ်", "ရေဝတီ"
)

pada_syllables = (
    ("စု / ချူ", "စေ / ချေ", "စော / ချော", "လ"), ("လီ", "လူ", "လေ", "လော"),
    ("အ", "အီ", "ဥ / ဦ", "ဧ / အေ"), ("ဩ / အော", "ဝ / ဗ", "ဝီ / ဗီ", "ဝူ / ဗူ"),
    ("ဝေ / ဗေ", "ဝေါ / ဗော", "က", "ကီ"), ("ကူ", "ဃ / င", "ဆ / ည", "ကေ"),
    ("ကော", "ဟ", "ဟီ", "ဟူ"), ("ဟေ", "ဟော", "ဍ / ဒ", "ဍီ / ဒီ"),
    ("ဍူ / ဒူ", "ဍေ / ဒေ", "ဍော / ဒေါ", "မ"), ("မာ / မီ", "မူ", "မေ", "မော"),
    ("မို", "တ / ဋ", "တီ / ဋီ", "တူ / ဋူ"), ("တေ / ဋေ", "တော / ဋော", "ပ", "ပီ"),
    ("ပူ", "ၑ / သ", "ဏ / န", "ဌ / ထ"), ("ပေ", "ပေါ", "ရ", "ရီ"),
    ("ရူ", "ရေ", "ရော", "တ / သ"), ("တီ / သီ", "တူ / သူ", "တေ / သေ", "တော / သော"),
    ("န", "နီ", "နူ", "နေ"), ("နော", "ယ", "ယီ", "ယူ"),
    ("ယေ", "ယော", "ဘ", "ဘီ"), ("ဘူ", "ဓ", "ဖ", "ဋ / ဍ"),
    ("ဘေ", "ဘော", "ဇ", "ဇီ"), ("ဇူ / ခီ", "ဇေ / ခူ", "ဇော / ခေ", "ဂ / ခေါ"),
    ("ဂါ / ဂီ", "ဂူ", "ဂေ", "ဂေါ"), ("ဂို", "သ", "သီ", "သူ"),
    ("သေ", "သော", "ဒ", "ဒီ"), ("ဒူ", "သ / ဇ", "ည", "ဒေ / ဋေ"),
    ("ဒေ", "ဒေါ", "စ", "စီ")
)

def get_astro_snapshot(dt, lat=21.9588, lon=96.0891):
    ts, planets = load_nm_ephemeris()
    t = ts.from_datetime(dt.astimezone(timezone.utc))
    d = t.tt - 2451545.0
    ayanamsa = (23.8569 + (d / 36525.0) * 1.396971) % 360.0

    def p_lon(key):
        if key == 'rahu':
            return ((125.04452 - 0.0529537648 * d) - ayanamsa) % 360.0
        if key == 'ketu':
            return (p_lon('rahu') + 180.0) % 360.0
        _, pl, _ = planets['earth'].at(t).observe(planets[key]).apparent().ecliptic_latlon()
        return (pl.degrees - ayanamsa) % 360.0

    ramc = np.radians(((t.gmst + lon / 15.0) % 24.0) * 15.0)
    eps = np.radians(23.4392911 - 0.0130042 * (d / 36525.0))
    phi = np.radians(lat)
    lagna = (np.degrees(np.arctan2(np.cos(ramc), -(np.sin(ramc) * np.cos(eps) + np.tan(phi) * np.sin(eps)))) - ayanamsa) % 360.0

    p_degs = {
        "sun": p_lon("sun"), "moon": p_lon("moon"), "mars": p_lon("mars"),
        "mercury": p_lon("mercury"), "jupiter": p_lon("jupiter barycenter"),
        "venus": p_lon("venus"), "saturn": p_lon("saturn barycenter"),
        "rahu": p_lon("rahu"), "ketu": p_lon("ketu")
    }
    tithi = int(((p_degs["moon"] - p_degs["sun"]) % 360.0) // 12.0) + 1
    return lagna, p_degs, tithi

def show_naming():
    st.header("👶 နက္ခတ်အမည်ပေး စနစ်")
    mmt = timezone(timedelta(hours=6, minutes=30))
    st.write("မွေးသက္ကရာဇ်")
    col_y, col_m, col_d = st.columns(3)
    with col_y:
        b_year = st.selectbox("ခုနှစ်", list(range(2026, 1899, -1)), index=0, key="naming_y")
    with col_m:
        b_month = st.selectbox("လ", list(range(1, 13)), index=0, key="naming_m")
    with col_d:
        b_day = st.selectbox("ရက်", list(range(1, 32)), index=0, key="naming_d")

    b_time = st.time_input("မွေးဖွားချိန် (MMT)", value=time(6, 0), key="naming_time")

    try:
        birth_date = date(b_year, b_month, b_day)
    except ValueError:
        st.error("ရွေးချယ်ထားသော လတွင် ထိုရက် မရှိပါ။")
        st.stop()

    if st.button("✨ နက္ခတ်အမည်အက္ခရာ ရှာဖွေမည်", use_container_width=True, type="primary"):
        dt = datetime.combine(birth_date, b_time, tzinfo=mmt)
        _, p_degs, _ = get_astro_snapshot(dt)
        m_deg = p_degs["moon"]
        nak_span = 360.0 / 27.0
        nak_idx = int(m_deg // nak_span)
        pada = int((m_deg % nak_span) // (nak_span / 4.0)) + 1
        syllable = pada_syllables[nak_idx][pada - 1]
        day_name = WEEKDAYS_MM[birth_date.weekday()]

        st.divider()
        c1, c2, c3 = st.columns(3)
        c1.metric("မွေးနေ့ (မြန်မာနေ့နံ)", f"{day_name}နေ့")
        c2.metric("မွေးနက္ခတ်", f"{nakshatras[nak_idx]} ({pada} ပါဒ်)")
        c3.metric("တနင်္လာ ဒီဂရီ", f"{m_deg:.2f}°")
        st.success(f"🌟 **နက္ခတ်အရ အမည်အစ အက္ခရာ:** 【 **{syllable}** 】 ဖြင့် စတင်မှည့်ခေါ်သင့်ပါသည်။")

def show_muhurta():
    st.header("✨ အခါပေး (Muhurta) တွက်ချက်မှု စနစ်")
    mmt = timezone(timedelta(hours=6, minutes=30))
    now_mmt = datetime.now(mmt)

    city_name = st.selectbox("တည်နေရာ မြို့ရွေးချယ်ပါ", list(MUHURTA_CITIES.keys()), index=0)
    lat, lon = MUHURTA_CITIES[city_name]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**၁။ ကာယကံရှင် မွေးသက္ကရာဇ်**")
        cy1, cm1, cd1 = st.columns(3)
        by = cy1.selectbox("ခုနှစ်", list(range(2026, 1899, -1)), index=26, key="muh_by")
        bm = cm1.selectbox("လ", list(range(1, 13)), index=0, key="muh_bm")
        bd = cd1.selectbox("ရက်", list(range(1, 32)), index=0, key="muh_bd")
        b_time = st.time_input("ကာယကံရှင် မွေးချိန် (MMT)", value=time(6, 0), key="muh_bt")

    with col2:
        st.markdown("**၂။ အခါရွေးလိုသော နေ့ရက်နှင့် အချိန်**")
        cy2, cm2, cd2 = st.columns(3)
        my = cy2.selectbox("ခုနှစ်", list(range(2030, 2020, -1)), index=4, key="muh_my")
        mm = cm2.selectbox("လ", list(range(1, 13)), index=now_mmt.month - 1, key="muh_mm")
        md = cd2.selectbox("ရက်", list(range(1, 32)), index=now_mmt.day - 1, key="muh_md")
        m_time = st.time_input("အခါရွေးလိုသော အချိန် (MMT)", value=time(9, 0), key="muh_mt")

    if st.button("📅 အခါကောင်း/မကောင်း အသေးစိတ် စစ်ဆေးမည်", use_container_width=True, type="primary"):
        try:
            b_dt = datetime.combine(date(by, bm, bd), b_time, tzinfo=mmt)
            m_dt = datetime.combine(date(my, mm, md), m_time, tzinfo=mmt)
        except ValueError:
            st.error("ရွေးချယ်ထားသော လတွင် ထိုရက် မရှိပါ။")
            st.stop()

        _, b_degs, _ = get_astro_snapshot(b_dt, lat, lon)
        lagna_deg, m_degs, tithi = get_astro_snapshot(m_dt, lat, lon)

        b_nak = int(b_degs["moon"] // (360.0 / 27.0))
        m_nak = int(m_degs["moon"] // (360.0 / 27.0))
        lagna_idx = int(lagna_deg // 30.0)

        tara_num = ((m_nak - b_nak) % 27) % 9 + 1
        tara_info = {
            1: ("ဇန္မတာရာ", False, "ကိုယ်စိတ်ပင်ပန်းတတ်သဖြင့် အရေးကြီးကိစ္စ ရှောင်သင့်သည်။"),
            2: ("သမ္ပတ္တိတာရာ", True, "လာဘ်လာဘရွှင်လန်းပြီး ငွေကြေးစီးပွား အကျိုးပေးမည့် အခါကောင်းဖြစ်သည်။"),
            3: ("ဝိပတ္တိတာရာ", False, "အခက်အခဲနှင့် အနှောင့်အယှက် ကြုံတတ်သဖြင့် ရှောင်ကြဉ်သင့်သည်။"),
            4: ("ခေမတာရာ", True, "စိတ်ချမ်းသာ အေးချမ်းပြီး အစစအရာရာ ချောမွေ့အောင်မြင်မည့် အခါကောင်းဖြစ်သည်။"),
            5: ("ပစ္စက္ခတာရာ", False, "အတိုက်အခံနှင့် ငြင်းခုံမှုများ ဖြစ်တတ်သဖြင့် ရှောင်ကြဉ်သင့်သည်။"),
            6: ("သာဓကတာရာ", True, "အကြံအစည်မှန်သမျှ ထမြောက်အောင်မြင်မည့် အလွန်ကောင်းသော အခါဖြစ်သည်။"),
            7: ("ဝဓတာရာ", False, "ဆုံးရှုံးမှုနှင့် ဘေးအန္တရာယ် ရှိတတ်သဖြင့် အထူးရှောင်ကြဉ်ရမည့် အခါဖြစ်သည်။"),
            8: ("မိတြတာရာ", True, "မိတ်ဆွေကောင်းများ၏ အကူအညီရရှိပြီး အောင်မြင်မည့် အခါကောင်းဖြစ်သည်။"),
            9: ("ပရမမိတြတာရာ", True, "အထူးကံကောင်း အကျိုးပေးမည့် အမြင့်မြတ်ဆုံး အခါကောင်းဖြစ်သည်။")
        }
        t_name, tara_good, tara_desc = tara_info[tara_num]

        # အဋ္ဌမအိမ် (House 8) နှင့် ရိတ္တာတိထီ စစ်ဆေးခြင်း
        house8_planets = [k for k, v in m_degs.items() if ((int(v // 30.0) - lagna_idx) % 12) + 1 == 8]
        is_rikta = tithi in [4, 9, 14, 19, 24, 29, 30]

        st.divider()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("အခါလဂ်", f"{ZODIAC_SIGNS[lagna_idx]} ({lagna_deg % 30:.1f}°)")
        c2.metric("တိထီ (Tithi)", f"{tithi} ရက်မြောက်")
        c3.metric("စန်းယှဉ်နက္ခတ်", nakshatras[m_nak])
        c4.metric("တာရာ", t_name)

        if tara_good and not is_rikta and len(house8_planets) == 0:
            st.success(f"✅ **အလွန်ကောင်းမွန်သော မင်္ဂလာအခါ ဖြစ်ပါသည် ({t_name}):** {tara_desc}")
        else:
            st.warning("⚠️ **သတိပြုဆင်ခြင်ရမည့် အချက်များ တွေ့ရှိရပါသည်-**")
            if not tara_good:
                st.write(f"• ❌ **{t_name}:** {tara_desc}")
            if is_rikta:
                st.write(f"• ❌ **တိထီ {tithi} ရက်မြောက်:** ရိတ္တာ/ကွယ်ရက် ဖြစ်၍ အရေးကြီးကိစ္စ ရှောင်ကြဉ်သင့်ပါသည်။")
            if len(house8_planets) > 0:
                st.write(f"• ❌ **အဋ္ဌမအိမ် (House 8) မစင်ကြယ်ပါ:** ၈ တန့်အိမ်တွင် ဂြိုဟ် ({', '.join(house8_planets)}) ရပ်တည်နေပါသည်။")

        # အဘိဇိတ္တ မုဟုတ္တ နှင့် တြိဗလ စစ်ဆေးချက်
        solar_noon = m_dt.replace(hour=12, minute=0, second=0) + timedelta(minutes=(97.5 - lon) * 4.0)
        ab_start = solar_noon - timedelta(minutes=24)
        ab_end = solar_noon + timedelta(minutes=24)
        is_wed = (m_dt.weekday() == 2)

        st.markdown("#### ⏱️ အဘိဇိတ္တ မုဟုတ္တ (Abhijit Muhurta) နှင့် တြိဗလ (Tri-Bala)")
        if is_wed:
            st.info(f"ℹ️ ထိုနေ့သည် **ဗုဒ္ဓဟူးနေ့** ဖြစ်သဖြင့် အဘိဇိတ္တ မုဟုတ္တ ({ab_start.strftime('%H:%M')} - {ab_end.strftime('%H:%M')}) ကို အသုံးမပြုသင့်ပါ။")
        elif ab_start <= m_dt <= ab_end:
            st.success(f"🌟 အဘိဇိတ္တ မုဟုတ္တ အချိန်ကောင်း ကျရောက်နေပါသည် ({ab_start.strftime('%H:%M')} မှ {ab_end.strftime('%H:%M')}) — အညံ့အဆိုးများကို ပယ်ဖျက်နိုင်ပါသည်။")
        else:
            st.info(f"ℹ️ ထိုနေ့အတွက် အဘိဇိတ္တ မုဟုတ္တ အချိန်ပိုင်းမှာ {ab_start.strftime('%H:%M')} မှ {ab_end.strftime('%H:%M')} ဖြစ်ပါသည်။")
            sun_h = ((int(m_degs["sun"] // 30.0) - lagna_idx) % 12) + 1
            moon_h = ((int(m_degs["moon"] // 30.0) - lagna_idx) % 12) + 1
            jup_h = ((int(m_degs["jupiter"] // 30.0) - lagna_idx) % 12) + 1
            t1, t2, t3 = st.columns(3)
            t1.metric("တနင်္ဂနွေ (ဂုဏ်သိက္ခာအား)", f"{sun_h} တန့်", "✅ အားကောင်း" if sun_h in [3, 6, 10, 11] else "⚠️ သာမန်")
            t2.metric("တနင်္လာ (စန်းအား)", f"{moon_h} တန့်", "✅ အားကောင်း" if moon_h not in [6, 8, 12] else "⚠️ ၆/၈/၁၂ တန့်")
            t3.metric("ကြာသပတေး (ကံအား)", f"{jup_h} တန့်", "✅ အားကောင်း" if jup_h not in [6, 8, 12] else "⚠️ ၆/၈/၁၂ တန့်")
