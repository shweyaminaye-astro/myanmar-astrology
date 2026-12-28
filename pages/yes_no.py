import streamlit as st
from datetime import datetime, timezone, timedelta
from skyfield.api import load

st.set_page_config(page_title="KP Yes/No မေးခွန်းဗေဒင်", page_icon="🎯", layout="wide")
st.subheader("🎯 KP (၁ မှ ၂၄၉) ဂဏန်းရွေး Yes / No မေးခွန်းဗေဒင် စနစ်")
st.write("စိတ်ထဲမှ သိလိုသော မေးခွန်းတစ်ခုကို အာရုံပြုပြီး ၁ မှ ၂၄၉ အတွင်း စိတ်ထဲပေါ်လာသော ဂဏန်းတစ်ခုကို ရွေးချယ်ပါ။")

@st.cache_resource
def load_ephemeris():
    return load.timescale(), load('de421.bsp')

ts, eph = load_ephemeris()

SUB_LORDS = [
    ("ကိတ် (Ketu)", 7), ("သောကြာ (Venus)", 20), ("တနင်္ဂနွေ (Sun)", 6),
    ("တနင်္လာ (Moon)", 10), ("အင်္ဂါ (Mars)", 7), ("ရာဟု (Rahu)", 18),
    ("ကြာသပတေး (Jupiter)", 16), ("စနေ (Saturn)", 19), ("ဗုဒ္ဓဟူး (Mercury)", 17)
]

ZODIAC_SIGNS = ["မိဿ", "ပြိဿ", "မေထုန်", "ကရကဋ်", "သိဟ်", "ကန်", "တူ", "ဗြိစ္ဆာ", "ဓနု", "မကာရ", "ကုမ်", "မိန်"]
SIGN_LORDS = ["အင်္ဂါ (Mars)", "သောကြာ (Venus)", "ဗုဒ္ဓဟူး (Mercury)", "တနင်္လာ (Moon)", "တနင်္ဂနွေ (Sun)", "ဗုဒ္ဓဟူး (Mercury)", "သောကြာ (Venus)", "အင်္ဂါ (Mars)", "ကြာသပတေး (Jupiter)", "စနေ (Saturn)", "စနေ (Saturn)", "ကြာသပတေး (Jupiter)"]

NAKSHATRAS = [
    "အဿဝဏီ", "ဘရဏီ", "ကြတ္တိကာ", "ရောဟဏီ", "မိဂသီ", "အဒြ", "ပုဏ္ဏဖုသျှု", "ဖုသျှ", "အသလိဿ",
    "မာဃ", "ပြုဗ္ဗာဖလဂုနီ", "ဥတ္တရာဖလဂုနီ", "ဟဿဒ", "စိတြ", "သွာတိ", "ဝိသာခါ", "အနုရာဓ", "ဇေဋ္ဌ",
    "မူလ", "ပြုဗ္ဗာသဠ်", "ဥတ္တရာသဠ်", "သရဝဏ်", "ဓနသိဒ္ဓ", "သတ္တဘိသျှ", "ပြုဗ္ဗာဘဒြပိုဒ်", "ဥတ္တရာဘဒြပိုဒ်", "ရေဝတီ"
]

def build_kp_249():
    table = []
    nak_len = 360.0 / 27.0
    curr_deg = 0.0
    num = 1
    for n_idx in range(27):
        nak_name = NAKSHATRAS[n_idx]
        star_lord, _ = SUB_LORDS[n_idx % 9]
        start_sub = n_idx % 9
        for s_offset in range(9):
            sub_lord, years = SUB_LORDS[(start_sub + s_offset) % 9]
            sub_span = (nak_len * years) / 120.0
            end_deg = curr_deg + sub_span
            s_start = int(curr_deg // 30.0)
            s_end = int((end_deg - 1e-9) // 30.0)
            if s_start != s_end and s_end < 12:
                boundary = s_end * 30.0
                table.append((num, curr_deg, boundary, ZODIAC_SIGNS[s_start], SIGN_LORDS[s_start], nak_name, star_lord, sub_lord))
                num += 1
                table.append((num, boundary, end_deg, ZODIAC_SIGNS[s_end], SIGN_LORDS[s_end], nak_name, star_lord, sub_lord))
                num += 1
            else:
                r_idx = s_start % 12
                table.append((num, curr_deg, end_deg, ZODIAC_SIGNS[r_idx], SIGN_LORDS[r_idx], nak_name, star_lord, sub_lord))
                num += 1
            curr_deg = end_deg
    return table

KP_TABLE = build_kp_249()

def get_current_moon_rasi():
    t_now = ts.from_datetime(datetime.now(timezone.utc))
    ayan = (23.8569 + 1.396971 * ((t_now.tt - 2451545.0) / 36525.0)) % 360.0
    _, lon, _ = eph['earth'].at(t_now).observe(eph['moon']).apparent().ecliptic_latlon()
    moon_deg = (lon.degrees - ayan) % 360.0
    return int(moon_deg // 30.0) % 12, moon_deg

col1, col2 = st.columns([2, 1])
with col1:
    question = st.text_input("❓ သိလိုသော မေးခွန်းကို ရေးထည့်ပါ (ဥပမာ - ဤအလုပ် အောင်မြင်မည်လား)", placeholder="မေးခွန်း ရေးထည့်ပါ...")
with col2:
    kp_num = st.number_input("🔢 စိတ်ကြိုက် ဂဏန်းရွေးပါ (၁ မှ ၂၄၉)", min_value=1, max_value=249, value=108, step=1)

if st.button("🔮 Yes / No အဖြေ တွက်ချက်မည်", type="primary", use_container_width=True):
    entry = KP_TABLE[kp_num - 1]
    _, s_deg, e_deg, rasi_name, sign_lord, nak_name, star_lord, sub_lord = entry
    
    # မေးမြန်းချိန် စန်းတည်နေရာနှင့် KP နံပါတ် လဂ်တို့၏ ဘာဝဆက်သွယ်မှု တွက်ချက်ခြင်း
    kp_rasi_idx = ZODIAC_SIGNS.index(rasi_name)
    moon_rasi_idx, moon_deg = get_current_moon_rasi()
    bhava_rel = ((moon_rasi_idx - kp_rasi_idx) % 12) + 1

    # အကျိုးပေး ဘာဝနှင့် Sub-Lord သဘာဝပေါ် မူတည်၍ Yes / No ဆုံးဖြတ်ခြင်း
    favorable_bhavas = [1, 2, 3, 6, 10, 11]
    delay_bhavas = [4, 5, 7, 9]
    unfavorable_bhavas = [8, 12]

    benefic_lords = ["ကြာသပတေး (Jupiter)", "သောကြာ (Venus)", "ဗုဒ္ဓဟူး (Mercury)", "တနင်္လာ (Moon)"]

    score = 50
    if bhava_rel in favorable_bhavas:
        score += 30
    elif bhava_rel in delay_bhavas:
        score += 10
    else:
        score -= 25

    if sub_lord in benefic_lords:
        score += 15
    elif sub_lord in ["တနင်္ဂနွေ (Sun)", "အင်္ဂါ (Mars)", "ရာဟု (Rahu)"]:
        score += 5
    else:
        score -= 10

    if question.strip():
        st.markdown(f"**မေးခွန်း:** {question}")

    if score >= 70:
        st.success(f"### ✅ YES (ဖြစ်မြောက် အောင်မြင်နိုင်ခြေ များပါသည် — {score}%)")
        verdict = "အခွင့်အလမ်းကောင်းများ ပွင့်လန်းနေပြီး ကြိုးစားဆောင်ရွက်ပါက အောင်မြင်မှု ရရှိပါမည်။"
    elif score >= 45:
        st.warning(f"### ⏳ YES / DELAY (ဖြစ်မြောက်နိုင်သော်လည်း အချိန်အနည်းငယ် နှောင့်နှေးနိုင်ပါသည် — {score}%)")
        verdict = "ချက်ချင်း လက်ငင်း မဖြစ်သေးဘဲ အတားအဆီးအနည်းငယ် ကျော်ဖြတ်ပြီးမှ အဆင်ပြေပါမည်။"
    else:
        st.error(f"### ❌ NO (လက်ရှိအခြေအနေတွင် ဖြစ်မြောက်ရန် ခက်ခဲပါသည် — {score}%)")
        verdict = "ယခုအချိန်တွင် အခက်အခဲနှင့် အနှောင့်အယှက် များနေသဖြင့် ခေတ္တစောင့်ဆိုင်းသင့်ပါသည်။"

    st.info(f"**ဟောပြောချက် အနှစ်ချုပ်:** {verdict}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("KP နံပါတ် / ရာသီ", f"#{kp_num} ({rasi_name})")
    c2.metric("နက္ခတ်သခင် (Star Lord)", star_lord)
    c3.metric("အပိုင်းခွဲသခင် (Sub-Lord)", sub_lord)
    c4.metric("ကောဇာစန်း ဘာဝ", f"{bhava_rel} တန့်မြောက်")
