import math
import streamlit as st
import uuid
from datetime import datetime, date, time, timezone, timedelta
from skyfield.api import load
from astro_db import *

@st.cache_resource
def load_skyfield_data():
    ts = load.timescale()
    planets = load('de421.bsp')
    return ts, planets

def show_natal_chart():
    st.header("📜 ဇာတာခွင်နှင့် အသေးစိတ် ဟောစာတမ်း")
    
    ts, planets = load_skyfield_data()
    earth = planets['earth']

    # အသုံးပြုသူ ရွေးချယ်ရန် UI အကွက်များ
    col1, col2, col3 = st.columns(3)
    with st.form("natal_chart_form"):
        st.write("မွေးသက္ကရာဇ်")
        col_y, col_m, col_d = st.columns(3)
        with col_y:
            b_year = st.selectbox("ခုနှစ်", list(range(2026, 1899, -1)), index=26)
        with col_m:
            b_month = st.selectbox("လ", list(range(1, 13)), index=0)
        with col_d:
            b_day = st.selectbox("ရက်", list(range(1, 32)), index=0)

        b_time = st.time_input("မွေးဖွားချိန် (MMT)", value=time(6, 0))
        city_name = st.selectbox("မွေးဖွားရာ မြို့အမည် ရွေးချယ်ပါ-", list(myanmar_cities.keys()))
        
        # Form ထဲတွင် st.button အစား st.form_submit_button ကို သုံးရပါမည်
        submitted = st.form_submit_button("🔮 ဇာတာတွက်ချက်မည်", use_container_width=True)

    if submitted:
        # (ဒီအောက်တွင် ယခင် if st.button(...) အောက်က တွက်ချက်မှုကုဒ်များ အားလုံး ဆက်ထည့်ပါ)

    try:
        birth_date = date(b_year, b_month, b_day)
    except ValueError:
        st.error("ရွေးချယ်ထားသော လတွင် ထိုရက် မရှိပါ။")
        st.stop()

    b_time = st.time_input("မွေးဖွားချိန် (MMT)", value=time(6, 0), key="natal_time")
    city_name = st.selectbox("မွေးဖွားရာ မြို့အမည် ရွေးချယ်ပါ-", list(myanmar_cities.keys()), key="natal_city")

    # ၂။ ပြီးမှ birth_date နှင့် b_time ကို ပေါင်းစပ်ပါ
    if st.button("🔮 ဇာတာတွက်ချက်မည်", use_container_width=True, key="natal_btn"):
        lat, lon = myanmar_cities[city_name]
        mmt = timezone(timedelta(hours=6, minutes=30))
        birth_time = datetime.combine(birth_date, b_time, tzinfo=mmt)


        # Skyfield တွက်ချက်မှု (ဤအောက်မှ စာကြောင်းများ အားလုံး Space 8 ချက် ရှိနေရပါမည်)
        t = ts.from_datetime(birth_time.astimezone(timezone.utc))
        d = t.ut1 - 2451545.0
        ayanamsa = 23.857092 + (d / 36525.0) * 1.396971

        # လဂ် တွက်ချက်ခြင်း
        gst = t.gast
        lst = (gst + lon / 15.0) % 24
        ramc = math.radians(lst * 15.0)
        eps = math.radians(23.4393 - 0.0000004 * d)
        lat_rad = math.radians(lat)

        y_asc = -math.cos(ramc)
        x_asc = math.sin(ramc) * math.cos(eps) + math.tan(lat_rad) * math.sin(eps)
        tropical_asc = (math.degrees(math.atan2(y_asc, x_asc)) + 180) % 360
        lagna_deg = (tropical_asc - ayanamsa) % 360
        lagna_idx = int(lagna_deg // 30)

        mm_zodiacs = ("မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", 
                      "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်")
        eng_zodiacs = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                       "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")

        calculated_lagna = mm_zodiacs[lagna_idx]

        # ဂြိုဟ် ၉ လုံးနှင့် ဘာဝများ တွက်ချက်ခြင်း
        planet_bodies = {
            "တနင်္ဂနွေ": planets['sun'], "တနင်္လာ": planets['moon'], "အင်္ဂါ": planets['mars'],
            "ဗုဒ္ဓဟူး": planets['mercury'], "ကြာသပတေး": planets['jupiter barycenter'],
            "သောကြာ": planets['venus'], "စနေ": planets['saturn barycenter']
        }

        calculated_planet_houses = {}
        moon_deg = 0.0

        for name, body in planet_bodies.items():
            _, p_lon, _ = earth.at(t).observe(body).apparent().ecliptic_latlon()
            deg = (p_lon.degrees - ayanamsa) % 360
            if name == "တနင်္လာ":
                moon_deg = deg
            s_idx = int(deg // 30)
            calculated_planet_houses[name] = ((s_idx - lagna_idx) % 12) + 1

        rahu_deg = ((125.04452 - 0.05295376 * d) - ayanamsa) % 360
        calculated_planet_houses["ရာဟု"] = ((int(rahu_deg // 30) - lagna_idx) % 12) + 1
        ketu_deg = (rahu_deg + 180) % 360
        calculated_planet_houses["ကိတ်"] = ((int(ketu_deg // 30) - lagna_idx) % 12) + 1

        moon_sign_idx = int(moon_deg // 30) % 12
        calculated_moon_sign = eng_zodiacs[moon_sign_idx]

        # ဟောစာတမ်း ရလဒ်များ ပြသခြင်း
        st.divider()
        st.subheader(f"【 {calculated_lagna}လဂ် ဇာတာရှင်၏ ပင်ကိုစရိုက် ဟောစာတမ်း 】")
        st.info(lagna_predictions.get(calculated_lagna, "လဂ်အဟော အချက်အလက် မရှိသေးပါ"))

        st.subheader(f"🌙 မွေးစန်း ({mm_zodiacs[moon_sign_idx]}စန်း) အဟော")
        st.success(moon_nature.get(calculated_moon_sign, "စန်းအဟော အချက်အလက် မရှိသေးပါ"))

        st.subheader("【 ဂြိုဟ် (၉) လုံး၏ တည်နေရာ အကျိုးပေးအဟော 】")
        planet_house_dict = astro_data.get("planet_house", {})
        for planet, house in calculated_planet_houses.items():
            key = f"{planet}_{house}"
            msg = planet_house_dict.get(key, "အဟောစာသား ထည့်သွင်းရန် ကျန်ရှိနေပါသည်။")
            st.write(f"• **{planet} ({house} တန့်):** {msg}")

        # ဝိံသောတ္တရီ ဒသာ တွက်ချက်မှု
        dasha_lords = ("ကိတ်", "သောကြာ", "တနင်္ဂနွေ", "တနင်္လာ", "အင်္ဂါ", "ရာဟု", "ကြာသပတေး", "စနေ", "ဗုဒ္ဓဟူး")
        dasha_years = (7, 20, 6, 10, 7, 18, 16, 19, 17)
        nak_span = 360.0 / 27.0
        nak_index = int(moon_deg // nak_span)
        rem_fraction = (nak_span - (moon_deg % nak_span)) / nak_span
        start_idx = nak_index % 9
        elapsed_years = (datetime.now(mmt) - birth_time).total_seconds() / (365.2425 * 86400.0)

        total_y = 0.0
        active_maha, active_antar = "", ""
        antar_end_date = birth_time

        for i in range(9):
            idx = (start_idx + i) % 9
            m_dur = dasha_years[idx] * (rem_fraction if i == 0 else 1.0)
            if total_y <= elapsed_years < total_y + m_dur:
                active_maha = dasha_lords[idx]
                maha_start_y = total_y - (dasha_years[idx] * (1.0 - rem_fraction) if i == 0 else 0.0)
                sub_y = maha_start_y
                for j in range(9):
                    sub_idx = (idx + j) % 9
                    a_dur = (dasha_years[idx] * dasha_years[sub_idx]) / 120.0
                    if sub_y <= elapsed_years < sub_y + a_dur:
                        active_antar = dasha_lords[sub_idx]
                        antar_end_date = birth_time + timedelta(days=(sub_y + a_dur) * 365.2425)
                        break
                    sub_y += a_dur
                break
            total_y += m_dur

        st.subheader("【 လက်ရှိ ကျရောက်နေသော ဒသာနှင့် အဟော 】")
        st.warning(f"🌟 **ဒသာကာလ:** {active_maha} မဟာဒသာ — {active_antar} အန္တရဒသာ ({antar_end_date.strftime('%Y-%m-%d')} အထိ)")
        st.write(dasha_predictions.get(active_maha, "ဒသာအဟော ထည့်သွင်းရန် ကျန်ရှိနေပါသည်။"))
