import streamlit as st
import runpy
import os

st.set_page_config(page_title="ကိုယ်ပိုင် ဗေဒင်ပညာခန်း", page_icon="🔐", layout="wide")
st.subheader("🔐 ဆရာမ ကိုယ်ပိုင် သီးသန့် ဗေဒင်ပညာခန်း")

# လျှို့ဝှက် စကားဝှက် စစ်ဆေးခြင်း (မိမိကြိုက်ရာ စကားဝှက် ပြောင်းနိုင်သည်)
SECRET_PASS = "shweyamin123"

pwd = st.text_input("ဝင်ရောက်ရန် လျှို့ဝှက်စကားဝှက် (Password) ရိုက်ထည့်ပါ", type="password")
if pwd != SECRET_PASS:
    if pwd != "":
        st.error("❌ စကားဝှက် မှားယွင်းနေပါသည်။")
    st.info("ℹ️ ဤစာမျက်နှာသည် ဆရာမ၏ ကိုယ်ပိုင်သီးသန့် အသုံးပြုရန် ဖြစ်ပါသည်။")
    st.stop()

st.success("✅ ကြိုဆိုပါတယ်ခင်ဗျာ — အောက်ပါ ကဏ္ဍများကို ရွေးချယ်အသုံးပြုနိုင်ပါပြီ။")

# _pages ထဲမှ ဖိုင်များ ခေါ်သုံးရာတွင် st.set_page_config Error မတက်စေရန် ထိန်းချုပ်ခြင်း
def run_sub_page(filepath):
    if not os.path.exists(filepath):
        st.warning(f"⚠️ `{filepath}` ဖိုင်ကို ရှာမတွေ့သေးပါ။ `_pages` ဖိုလ်ဒါထဲတွင် ရှိမရှိ စစ်ဆေးပါ။")
        return
    orig_config = st.set_page_config
    st.set_page_config = lambda *args, **kwargs: None
    try:
        runpy.run_path(filepath, run_name="__main__")
    finally:
        st.set_page_config = orig_config

tool_choice = st.selectbox(
    "📌 အသုံးပြုလိုသော ကိုယ်ပိုင် ဗေဒင်ကဏ္ဍကို ရွေးချယ်ပါ-",
    [
        "၁။ 🔮 ကိုယ်ပိုင် ဆန်းကျမ်းစနစ် (San Kyan)",
        "၂။ 👶 နက္ခတ်အမည်ပေး စနစ်",
        "၃။ ⏰ အခါပေး တွက်ချက်မှု (Muhurta)",
        "၄။ 🔍 ပစ္စည်းပျောက် / လူပျောက် (Horary)",
        "၅။ 📜 မူလဇာတာခွင်နှင့် ဟောစာတမ်း",
        "၆။ 💑 အိမ်ထောင်ဖက် ဇာတာတိုက်စစ်ခြင်း (အဋ္ဌကူဋ ၃၆ မှတ်)",
        "၇။ 📅 တစ်နှစ်စာ မုဒ္ဒါဒသာ ဟောစာတမ်း (Varshaphala)",
        "၈။ 🔢 အဋ္ဌကဝဂ္ဂဇယားနှင့် ကောဇာ (၃၃၇ မှတ်)",
        "၉။ 🎯 KP (၁-၂၄၉) Yes / No မေးခွန်းဗေဒင်"
    ]
)

st.divider()

if tool_choice.startswith("၁။"):
    run_sub_page("_pages/san_kyan.py")
elif tool_choice.startswith("၂။"):
    from naming_muhurta import show_naming
    show_naming()
elif tool_choice.startswith("၃။"):
    from naming_muhurta import show_muhurta
    show_muhurta()
elif tool_choice.startswith("၄။"):
    from horary_lost import show_horary
    show_horary()
elif tool_choice.startswith("၅။"):
    from natal_chart import show_natal_chart
    show_natal_chart()
elif tool_choice.startswith("၆။"):
    run_sub_page("_pages/matching.py")
elif tool_choice.startswith("၇။"):
    run_sub_page("_pages/varshaphala.py")
elif tool_choice.startswith("၈။"):
    run_sub_page("_pages/ashtakavarga.py")
elif tool_choice.startswith("၉။"):
    run_sub_page("_pages/yes_no.py")
