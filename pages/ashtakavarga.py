import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date, time, timezone, timedelta
from skyfield.api import load
from astro_db import myanmar_cities as CITIES

st.set_page_config(page_title="အဋ္ဌကဝဂ္ဂဇယားနှင့် ကောဇာ", page_icon="🔢", layout="wide")
st.subheader("🔢 အဋ္ဌကဝဂ္ဂဇယား (Ashtakavarga - 337 Bindus) နှင့် ကောဇာဂြိုဟ် အကျိုးပေး")

@st.cache_resource
def load_av_eph():
    return load.timescale(), load('de421.bsp')

ts, eph = load_av_eph()

ZODIAC_SIGNS = ["မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်"]
HOUSE_NAMES = [
    "၁ တန့် (ကိုယ်ရည်ကိုယ်သွေး/ကျန်းမာရေး)", "၂ တန့် (ငွေကြေးစုဆောင်းမှု/မိသားစု)",
    "၃ တန့် (ရဲစွမ်းသတ္တိ/ခရီးတို)", "၄ တန့် (အိမ်ခြံမြေ/ယာဉ်ကား/စိတ်ချမ်းသာမှု)",
    "၅ တန့် (ပညာဉာဏ်/သားသမီး/အကြံအစည်)", "၆ တန့် (ရန်သူ/ရောဂါ/အကြွေး)",
    "၇ တန့် (အိမ်ထောင်ရေး/အစုစပ်လုပ်ငန်း)", "၈ တန့် (အသက်ရှည်မှု/အခက်အခဲ)",
    "၉ တန့် (ကံတရား/ဘာသာရေး/ဆရာသမား)", "၁၀ တန့် (အလုပ်အကိုင်/ရာထူးဂုဏ်သိန်)",
    "၁၁ တန့် (ဝင်ငွေလာဘ်လာဘ/ရည်မှန်းချက်)", "၁၂ တန့် (ကုန်ကျစရိတ်/ဆုံးရှုံးမှု/နိုင်ငံခြား)"
]

AV_RULES = {
    "တနင်္ဂနွေ (Sun)": {
        "sun": (1, 2, 4, 7, 8, 9, 10, 11), "moon": (3, 6, 10, 11), "mars": (1, 2, 4, 7, 8, 9, 10, 11),
        "mercury": (3, 5, 6, 9, 10, 11, 12), "jupiter": (5, 6, 9, 11), "venus": (6, 7, 12),
        "saturn": (1, 2, 4, 7, 8, 9, 10, 11), "lagna": (3, 4, 6, 10, 11, 12)
    },
    "တနင်္လာ (Moon)": {
        "sun": (3, 6, 7, 8, 10, 11), "moon": (1, 3, 6, 7, 10, 11), "mars": (2, 3, 5, 6, 9, 10, 11),
        "mercury": (1, 3, 4, 5, 7, 8, 10, 11), "jupiter": (1, 4, 7, 8, 10, 11, 12), "venus": (3, 4, 5, 7, 9, 10, 11),
        "saturn": (3, 5, 6, 11), "lagna": (3, 6, 10, 11)
    },
    "အင်္ဂါ (Mars)": {
        "sun": (3, 5, 6, 10, 11), "moon": (3, 6, 11), "mars": (1, 2, 4, 7, 8, 10, 11),
        "mercury": (3, 5, 6, 11), "jupiter": (6, 10, 11, 12), "venus": (6, 8, 11, 12),
        "saturn": (1, 4, 7, 8, 9, 10, 11), "lagna": (1, 3, 6, 10, 11)
    },
    "ဗုဒ္ဓဟူး (Mercury)": {
        "sun": (5, 6, 9, 11, 12), "moon": (2, 4, 6, 8, 10, 11), "mars": (1, 2, 4, 7, 8, 9, 10, 11),
        "mercury": (1, 3, 5, 6, 9, 10, 11, 12), "jupiter": (6, 8, 11, 12), "venus": (1, 2, 3, 4, 5, 8, 9, 11),
        "saturn": (1, 2, 4, 7, 8, 9, 10, 11), "lagna": (1, 2, 4, 6, 8, 10, 11)
    },
    "ကြာသပတေး (Jupiter)": {
        "sun": (1, 2, 3, 4, 7, 8, 9, 10, 11), "moon": (2, 5, 7, 9, 11), "mars": (1, 2, 4, 7, 8, 10, 11),
        "mercury": (1, 2, 4, 5, 6, 9, 10, 11), "jupiter": (1, 2, 3, 4, 7, 8, 10, 11), "venus": (2, 5, 6, 9, 10, 11),
        "saturn": (3, 5, 6, 12), "lagna": (1, 2, 4, 5, 6, 7, 9, 10, 11)
    },
    "သောကြာ (Venus)": {
        "sun": (8, 11, 12), "moon": (1, 2, 3, 4, 5, 8, 9, 11, 12), "mars": (3, 5, 6, 9, 11, 12),
        "mercury": (3, 5, 6, 9, 11), "jupiter": (5, 8, 9, 10, 11), "venus": (1, 2, 3, 4, 5, 8, 9, 10, 11),
        "saturn": (3, 4, 5, 8, 9, 10, 11), "lagna": (1, 2, 3, 4, 5, 8, 9, 11)
    },
    "စနေ (Saturn)": {
        "sun": (1, 2, 4, 7, 8, 10, 11), "moon": (3, 6, 11), "mars": (3, 5, 6, 10, 11, 12),
        "mercury": (6, 8, 9, 10, 11, 12), "jupiter": (5, 6, 11, 12), "venus": (6, 11, 12),
        "saturn": (3, 5, 6, 11), "lagna": (1, 3, 4, 6, 10, 11)
    }
}

PLANET_KEYS = [
    ("တနင်္ဂနွေ (Sun)", "sun"), ("တနင်္လာ (Moon)", "moon"), ("အင်္ဂါ (Mars)", "mars"),
    ("ဗုဒ္ဓဟူး (Mercury)", "mercury"), ("ကြာသပတေး (Jupiter)", "jupiter"),
    ("သောကြာ (Venus)", "venus"), ("စနေ (Saturn)", "saturn")
]

def get_rasi_positions(dt, lat, lon):
    t = ts.from_datetime(dt.astimezone(timezone.utc))
    d = t.tt - 2451545.0
    ayan = (23.8569 + (d / 36525.0) * 1.396971) % 360.0

    p_map = {
        "sun": "sun", "moon": "moon", "mars": "mars",
        "mercury": "mercury", "jupiter": "jupiter barycenter",
        "venus": "venus", "saturn": "saturn barycenter"
    }
    rasis, degs = {}, {}
    for k, eph_k in p_map.items():
        _, pl, _ = eph['earth'].at(t).observe(eph[eph_k]).apparent().ecliptic_latlon()
        sid_deg = (pl.degrees - ayan) % 360.0
        degs[k] = sid_deg
        rasis[k] = int(sid_deg // 30.0) % 12

    ramc = np.radians(((t.gmst + lon / 15.0) % 24.0) * 15.0)
    eps = np.radians(23.4392911 - 0.0130042 * (d / 36525.0))
    phi = np.radians(lat)
    lagna_deg = (np.degrees(np.arctan2(np.cos(ramc), -(np.sin(ramc) * np.cos(eps) + np.tan(phi) * np.sin(eps)))) - ayan) % 360.0
    rasis["lagna"] = int(lagna_deg // 30.0) % 12
    return rasis, degs

def calculate_ashtakavarga(rasis):
    bav = {p_name: [0] * 12 for p_name in AV_RULES.keys()}
    sav = [0] * 12
    for p_name, contributors in AV_RULES.items():
        for ref_key, good_houses in contributors.items():
            ref_rasi = rasis[ref_key]
            for h in good_houses:
                target_rasi = (ref_rasi + h - 1) % 12
                bav[p_name][target_rasi] += 1
                sav[target_rasi] += 1
    return bav, sav

mmt = timezone(timedelta(hours=6, minutes=30))
now_mmt = datetime.now(mmt)

col1, col2 = st.columns(2)
with col1:
    name = st.text_input("ဇာတာရှင် အမည်", value="ဇာတာရှင်", key="av_name")
    cy, cm, cd = st.columns(3)
    by = cy.selectbox("မွေးခုနှစ်", list(range(2026, 1930, -1)), index=26, key="av_by")
    bm = cm.selectbox("မွေးလ", list(range(1, 13)), index=0, key="av_bm")
    bd = cd.selectbox("မွေးရက်", list(range(1, 32)), index=0, key="av_bd")
    bt = st.time_input("မွေးဖွားချိန် (MMT)", value=time(6, 0), key="av_bt")

with col2:
    city = st.selectbox("မွေးဖွားရာမြို့", list(CITIES.keys()), index=0, key="av_city")
    st.markdown("**ကောဇာ စစ်ဆေးလိုသော နေ့ရက် (မူလ = ယနေ့)**")
    tcy, tcm, tcd = st.columns(3)
    ty = tcy.selectbox("ခုနှစ်", list(range(2025, 2032)), index=now_mmt.year - 2025, key="av_ty")
    tm = tcm.selectbox("လ", list(range(1, 13)), index=now_mmt.month - 1, key="av_tm")
    td = tcd.selectbox("ရက်", list(range(1, 32)), index=now_mmt.day - 1, key="av_td")

if st.button("🔢 အဋ္ဌကဝဂ္ဂဇယားနှင့် ကောဇာဂြိုဟ် တွက်ချက်မည်", type="primary", use_container_width=True):
    try:
        b_dt = datetime.combine(date(by, bm, bd), bt, tzinfo=mmt)
        t_dt = datetime.combine(date(ty, tm, td), time(12, 0), tzinfo=mmt)
    except ValueError:
        st.error("ရွေးချယ်ထားသော လတွင် ထိုရက် မရှိပါ။")
        st.stop()

    lat, lon = CITIES[city][0], CITIES[city][1]
    rasis, _ = get_rasi_positions(b_dt, lat, lon)
    tr_rasis, tr_degs = get_rasi_positions(t_dt, lat, lon)
    bav, sav = calculate_ashtakavarga(rasis)
    lagna_r = rasis["lagna"]

    house_scores = [sav[(lagna_r + h) % 12] for h in range(12)]

    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric("စုစုပေါင်း SAV ရမှတ်", f"{sum(sav)} မှတ်", f"မွေးလဂ်: {ZODIAC_SIGNS[lagna_r]}")
    c2.metric("ဝင်ငွေ (၁၁ တန့်) vs ထွက်ငွေ (၁၂ တန့်)", f"{house_scores[10]} မှတ် vs {house_scores[11]} မှတ်",
              "ဝင်ငွေပိုများသည် (စုဆောင်းမိမည်)" if house_scores[10] > house_scores[11] else "အသုံးစရိတ် သတိပြုရန်")
    best_h = int(np.argmax(house_scores))
    c3.metric("အားအကောင်းဆုံး ဘာဝ", f"{best_h + 1} တန့် ({ZODIAC_SIGNS[(lagna_r + best_h) % 12]})", f"{house_scores[best_h]} မှတ်")

    # ၁။ ကောဇာဂြိုဟ် ၇ လုံးနှင့် အဋ္ဌကဝဂ္ဂ အကျိုးပေး ဇယား
    st.markdown(f"### 🪐 ကောဇာဂြိုဟ်များ တည်နေရာနှင့် အဋ္ဌကဝဂ္ဂ အကျိုးပေး ({t_dt.strftime('%Y-%m-%d')})")
    transit_rows = []
    for p_label, p_k in PLANET_KEYS:
        tr_r = tr_rasis[p_k]
        tr_h = ((tr_r - lagna_r) % 12) + 1
        b_score = bav[p_label][tr_r]
        s_score = sav[tr_r]
        if b_score >= 5:
            status = "🌟 အထူးအကျိုးပေးမည် (ကောင်း)"
        elif b_score == 4:
            status = "✅ ပုံမှန် အကျိုးပေးမည် (သင့်)"
        else:
            status = "⚠️ အားနည်းသည် / နှောင့်နှေးနိုင်သည် (သတိပြုရန်)"
        transit_rows.append({
            "ကောဇာဂြိုဟ်": p_label,
            "လက်ရှိရာသီ (ဒီဂရီ)": f"{ZODIAC_SIGNS[tr_r]} ({tr_degs[p_k] % 30:.1f}°)",
            "မွေးလဂ်မှ ဘာဝ": f"{tr_h} တန့်",
            "ဂြိုဟ်ရမှတ် (BAV)": f"{b_score} / 8 မှတ်",
            "ရာသီရမှတ် (SAV)": f"{s_score} မှတ်",
            "ကောဇာ အကျိုးပေး သုံးသပ်ချက်": status
        })
    st.dataframe(pd.DataFrame(transit_rows), use_container_width=True, hide_index=True)

    # ၂။ SAV ဘာဝ ၁၂ ခု ဇယား
    st.markdown("### 📊 သဗ္ဗာဋ္ဌကဝဂ္ဂ (Sarva Ashtakavarga - SAV) ဘာဝ ၁၂ ခု ဇယား")
    sav_rows = []
    for h_idx in range(12):
        r_idx = (lagna_r + h_idx) % 12
        pts = sav[r_idx]
        is_dusthana = (h_idx + 1) in (6, 8, 12)
        if is_dusthana:
            grade = "✅ ကောင်းမွန် (အနှောင့်အယှက်နည်း)" if pts <= 25 else "⚠️ သတိပြုရန် (အမှတ်များနေသည်)"
        else:
            grade = "🌟 အလွန်အားကောင်း" if pts >= 30 else ("✅ ပုံမှန်ကောင်းမွန်" if pts >= 25 else "⚠️ အားထုတ်မှု ပိုလိုအပ်")
        sav_rows.append({
            "ဘာဝ (အိမ်)": HOUSE_NAMES[h_idx],
            "ရာသီ": ZODIAC_SIGNS[r_idx],
            "SAV ရမှတ်": f"{pts} မှတ်",
            "အားကောင်းမှု သုံးသပ်ချက်": grade
        })
    st.dataframe(pd.DataFrame(sav_rows), use_container_width=True, hide_index=True)

    # ၃။ BAV ဇယားချုပ်
    st.markdown("### 📋 ဘိန္နာဋ္ဌကဝဂ္ဂ (Bhinna Ashtakavarga - BAV) ဂြိုဟ် ၇ လုံး ဇယား")
    bav_table = []
    for p_name, pts_list in bav.items():
        row_dict = {"ဂြိုဟ်အမည်": p_name, "စုစုပေါင်း": sum(pts_list)}
        for r_i, z_name in enumerate(ZODIAC_SIGNS):
            row_dict[z_name] = pts_list[r_i]
        bav_table.append(row_dict)
    sav_total_row = {"ဂြိုဟ်အမည်": "စုစုပေါင်း (SAV)", "စုစုပေါင်း": sum(sav)}
    for r_i, z_name in enumerate(ZODIAC_SIGNS):
        sav_total_row[z_name] = sav[r_i]
    bav_table.append(sav_total_row)
    st.dataframe(pd.DataFrame(bav_table), use_container_width=True, hide_index=True)
