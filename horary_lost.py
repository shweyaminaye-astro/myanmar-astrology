import math
import streamlit as st
from datetime import datetime, timezone, timedelta
from skyfield.api import load
from astro_db import myanmar_cities

@st.cache_resource
def load_horary_ephemeris():
    ts = load.timescale()
    planets = load('de421.bsp')
    return ts, planets

def show_horary():
    st.header("🔍 ပစ္စည်းပျောက် / လူပျောက် ပုစ္ဆာနက္ခတ်")
    ts, planets = load_horary_ephemeris()
    earth = planets['earth']

    mmt = timezone(timedelta(hours=6, minutes=30))
    now_mmt = datetime.now(mmt)

    question_types = {
        "ပစ္စည်းပျောက် (ဆွဲကြိုး၊ ဖုန်း၊ ငွေကြေး)": 2,
        "ညီ/ညီမ အငယ် (သို့) အစ်ကို/အစ်မ အကြီး၏ သားသမီး (တူ/တူမ)": 3,
        "သား / သမီး (သို့) စာသင်တပည့်": 5,
        "အလုပ်တပည့် / လက်အောက်ငယ်သား / အိမ်မွေးတိရစ္ဆာန်": 6,
        "ဇနီး / ခင်ပွန်း (သို့) ညီ/ညီမ အငယ်၏ သားသမီး (တူ/တူမ)": 7,
        "မိတ်ဆွေ / သူငယ်ချင်း / အစ်ကို/အစ်မ အကြီး": 11
    }

    q_choice = st.selectbox("မေးမြန်းလိုသော အမျိုးအစား ရွေးချယ်ပါ-", list(question_types.keys()))
    
    col1, col2, col3 = st.columns(3)
    with col1:
        q_date = st.date_input("မေးမြန်းသည့် နေ့ရက်-", value=now_mmt.date())
    with col2:
        q_time = st.time_input("မေးမြန်းသည့် အချိန်-", value=now_mmt.time())
    with col3:
        city_name = st.selectbox("မေးမြန်းသူ ရှိနေသည့် မြို့-", list(myanmar_cities.keys()))

    if st.button("🧭 ပုစ္ဆာနက္ခတ် တွက်ချက်မည်", use_container_width=True):
        target_house = question_types[q_choice]
        lat, lon = myanmar_cities[city_name]
        query_time = datetime.combine(q_date, q_time, tzinfo=mmt)

        t = ts.from_datetime(query_time.astimezone(timezone.utc))
        d = t.ut1 - 2451545.0
        ayanamsa = 23.857092 + (d / 36525.0) * 1.396971

        planet_objects = {
            "တနင်္ဂနွေ": planets['sun'], "တနင်္လာ": planets['moon'], "အင်္ဂါ": planets['mars'],
            "ဗုဒ္ဓဟူး": planets['mercury'], "ကြာသပတေး": planets['jupiter barycenter'],
            "သောကြာ": planets['venus'], "စနေ": planets['saturn barycenter']
        }

        sidereal_pos, daily_speed = {}, {}
        t_next = ts.ut1_jd(t.ut1 + 1.0)

        for name, body in planet_objects.items():
            _, p_lon, _ = earth.at(t).observe(body).apparent().ecliptic_latlon()
            _, p_lon_next, _ = earth.at(t_next).observe(body).apparent().ecliptic_latlon()
            deg_now = (p_lon.degrees - ayanamsa) % 360
            deg_next = (p_lon_next.degrees - ayanamsa) % 360
            sidereal_pos[name] = deg_now
            daily_speed[name] = (deg_next - deg_now + 180) % 360 - 180

        gst = t.gast
        lst = (gst + lon / 15.0) % 24
        ramc = math.radians(lst * 15.0)
        eps = math.radians(23.4393 - 0.0000004 * d)
        lat_rad = math.radians(lat)
        tropical_asc = (math.degrees(math.atan2(-math.cos(ramc), math.sin(ramc) * math.cos(eps) + math.tan(lat_rad) * math.sin(eps))) + 180) % 360
        lagna_deg = (tropical_asc - ayanamsa) % 360
        lagna_sign = int(lagna_deg // 30)

        zodiacs = ("မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်")
        sign_lords = ("အင်္ဂါ", "သောကြာ", "ဗုဒ္ဓဟူး", "တနင်္လာ", "တနင်္ဂနွေ", "ဗုဒ္ဓဟူး", "သောကြာ", "အင်္ဂါ", "ကြာသပတေး", "စနေ", "စနေ", "ကြာသပတေး")

        target_sign = (lagna_sign + target_house - 1) % 12
        lagna_lord = sign_lords[lagna_sign]
        target_lord = sign_lords[target_sign]

        l_deg = sidereal_pos[lagna_lord]
        t_deg = sidereal_pos[target_lord]
        t_sign = int(t_deg // 30)
        t_current_house = ((t_sign - lagna_sign) % 12) + 1

        house_directions = {
            1: "အရှေ့အရပ် (အနီးအနား / အိမ်ရှေ့)", 2: "အရှေ့မြောက်အရပ်", 3: "မြောက်-အရှေ့မြောက်အရပ်",
            4: "မြောက်အရပ် (အိမ်တွင်း / မိခင်ဘက်ဆွေမျိုးအိမ်)", 5: "အနောက်မြောက်အရပ်", 6: "အနောက်-အနောက်မြောက်အရပ်",
            7: "အနောက်အရပ် (ခရီးဝေး / မြို့ပြင်)", 8: "အနောက်တောင်အရပ်", 9: "တောင်-အနောက်တောင်အရပ်",
            10: "တောင်အရပ် (အလုပ်နေရာ / လူစည်ကားရာနေရာ)", 11: "အရှေ့တောင်အရပ်", 12: "အရှေ့-အရှေ့တောင်အရပ်"
        }

        st.divider()
        st.subheader("【 ပုစ္ဆာနက္ခတ် တွက်ချက်မှု ရလဒ် 】")
        st.write(f"• **မေးမြန်းချိန် လဂ်:** {zodiacs[lagna_sign]} လဂ် (လဂ်သခင် - {lagna_lord})")
        st.write(f"• **ကိုယ်စားပြုဂြိုဟ် ({target_lord}):** {zodiacs[t_sign]} ရာသီ ({t_current_house} တန့်ဘာဝ)")
        st.info(f"🧭 **ရှာဖွေရမည့် အရပ်မျက်နှာ:** {house_directions[t_current_house]}")

        # ဘေးကင်းမှုနှင့် ပြန်တွေ့နိုင်ခြေ
        if t_current_house in (1, 2, 4, 5, 7, 9, 10, 11):
            st.success("✅ **အခြေအနေ:** ဘေးကင်းလုံခြုံစွာ ရှိနေပြီး ပြန်လည်တွေ့ရှိရန် အလားအလာ အလွန်ကောင်းပါသည်။")
        else:
            st.warning("⚠️ **အခြေအနေ:** ဖုံးကွယ်နေခြင်း သို့မဟုတ် အခက်အခဲ/အဆက်အသွယ်ပြတ်တောက်မှု ရှိနေနိုင်သဖြင့် အမြန်ရှာဖွေသင့်ပါသည်။")

        # Timing တွက်ချက်ခြင်း
        deg_diff = abs((l_deg - t_deg + 180) % 360 - 180)
        future_diff = abs(((l_deg + daily_speed[lagna_lord] * 0.1) - (t_deg + daily_speed[target_lord] * 0.1) + 180) % 360 - 180)
        time_val = max(1, round(deg_diff))
        unit = "နာရီ သို့မဟုတ် ရက်" if t_sign in (0, 3, 6, 9) else ("အပတ် သို့မဟုတ် လ" if t_sign in (1, 4, 7, 10) else "ရက် သို့မဟုတ် အပတ်")

        if lagna_lord == target_lord or future_diff < deg_diff:
            st.write(f"⏳ **ခန့်မှန်းကြာချိန်:** ဂြိုဟ်နှစ်လုံး နီးကပ်လာနေသဖြင့် **{time_val} {unit}** အတွင်း ပြန်တွေ့နိုင်ပါသည်။")
        else:
            st.write(f"⏳ **ခန့်မှန်းကြာချိန်:** ဂြိုဟ်နှစ်လုံး ဝေးကွာနေဆဲ ({deg_diff:.1f}°) ဖြစ်သဖြင့် အချိန်အနည်းငယ် စောင့်ဆိုင်းရှာဖွေရပါမည်။")
