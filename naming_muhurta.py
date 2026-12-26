import streamlit as st
from datetime import datetime, date, time, timezone, timedelta
from skyfield.api import load

@st.cache_resource
def load_nm_ephemeris():
    ts = load.timescale()
    planets = load('de421.bsp')
    return ts, planets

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

def get_moon_deg(dt):
    ts, planets = load_nm_ephemeris()
    t = ts.from_datetime(dt.astimezone(timezone.utc))
    d = t.ut1 - 2451545.0
    ayanamsa = 23.857092 + (d / 36525.0) * 1.396971
    _, moon_lon, _ = planets['earth'].at(t).observe(planets['moon']).apparent().ecliptic_latlon()
    return (moon_lon.degrees - ayanamsa) % 360

def show_naming():
    st.header("👶 နက္ခတ်အမည်ပေး စနစ်")
    mmt = timezone(timedelta(hours=6, minutes=30))
    st.write("မွေးသက္ကရာဇ်")
    col_y, col_m, col_d = st.columns(3)
    
    with col_y:
        b_year = st.selectbox("ခုနှစ်", list(range(2026, 1899, -1)), index=26, key="naming_y")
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
    birth_time = st.time_input("မွေးဖွားချိန် (MMT)", value=time(6, 0))

    if st.button("✨ နက္ခတ်အမည်အက္ခရာ ရှာဖွေမည်", use_container_width=True):
        dt = datetime.combine(date(b_year, b_month, b_day), b_time, tzinfo=mmt)
        m_deg = get_moon_deg(dt)
        nak_span = 360.0 / 27.0
        nak_idx = int(m_deg // nak_span)
        pada = int((m_deg % nak_span) // (nak_span / 4.0)) + 1
        syllable = pada_syllables[nak_idx][pada - 1]

        st.divider()
        st.write(f"• **တနင်္လာဂြိုဟ် ဒီဂရီ:** {m_deg:.2f}°")
        st.write(f"• **မွေးဖွားရာ နက္ခတ်:** {nakshatras[nak_idx]} နက္ခတ် ({pada} ပါဒ်)")
        st.success(f"🌟 **နက္ခတ်အရ အမည်အစ အက္ခရာ:** 【 **{syllable}** 】 ဖြင့် စတင်မှည့်ခေါ်သင့်ပါသည်။")

def show_muhurta():
    st.header("✨ အခါပေး (Muhurta) တွက်ချက်မှု")
    mmt = timezone(timedelta(hours=6, minutes=30))
    now_mmt = datetime.now(mmt)

    col1, col2 = st.columns(2)
    with col1:
        b_date = st.date_input("ကာယကံရှင် မွေးသက္ကရာဇ်-", value=datetime(1978, 2, 3))
        b_time = st.time_input("ကာယကံရှင် မွေးချိန်-", value=datetime(1978, 2, 3, 7, 15).time())
    with col2:
        m_date = st.date_input("အခါရွေးလိုသော နေ့ရက်-", value=now_mmt.date())
        m_time = st.time_input("အခါရွေးလိုသော အချိန်-", value=now_mmt.time())

    if st.button("📅 အခါကောင်း/မကောင်း စစ်ဆေးမည်", use_container_width=True):
        b_dt = datetime.combine(b_date, b_time, tzinfo=mmt)
        m_dt = datetime.combine(m_date, m_time, tzinfo=mmt)

        b_nak = int(get_moon_deg(b_dt) // (360.0 / 27.0))
        m_nak = int(get_moon_deg(m_dt) // (360.0 / 27.0))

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

        t_name, is_good, desc = tara_info[tara_num]
        st.divider()
        st.write(f"• **မွေးနက္ခတ်:** {nakshatras[b_nak]} | **ရွေးချယ်ချိန် နက္ခတ်:** {nakshatras[m_nak]}")
        if is_good:
            st.success(f"✅ **အခါကောင်း ဖြစ်ပါသည် ({t_name}):** {desc}")
        else:
            st.error(f"❌ **ရှောင်ကြဉ်သင့်သော အခါဖြစ်ပါသည် ({t_name}):** {desc}")
