import streamlit as st
from natal_chart import show_natal_chart
from horary_lost import show_horary
from naming_muhurta import show_naming, show_muhurta

st.set_page_config(page_title="ကိုယ်ပိုင် ဗေဒင်ပညာခန်း", page_icon="🔐", layout="wide")
st.subheader("🔐 ကိုယ်ပိုင် သီးသန့် ဟောစာတမ်းနှင့် တွက်ချက်မှု စနစ်")

SECRET_PASS = "shweyamin123"
pwd = st.text_input("ဝင်ရောက်ရန် လျှို့ဝှက်စကားဝှက် (Password) ရိုက်ထည့်ပါ", type="password")

if pwd != SECRET_PASS:
    if pwd != "":
        st.error("❌ စကားဝှက် မှားယွင်းနေပါသည်။")
    st.info("ℹ️ ဤစာမျက်နှာသည် ကိုယ်ပိုင်သီးသန့် အသုံးပြုရန် ဖြစ်ပါသည်။")
    st.stop()

st.success("✅ ကြိုဆိုပါတယ်ခင်ဗျာ — အောက်ပါ ကဏ္ဍ ၄ ခုလုံးကို အသုံးပြုနိုင်ပါပြီ။")

tab1, tab2, tab3, tab4 = st.tabs([
    "👶 နက္ခတ်အမည်ပေး",
    "⏰ အခါပေး တွက်ချက်မှု",
    "🔍 ပစ္စည်းပျောက် / လူပျောက်",
    "📜 ဇာတာခွင်နှင့် ဟောစာတမ်း"
])

with tab1:
    show_naming()

with tab2:
    show_muhurta()

with tab3:
    show_horary()

with tab4:
    show_natal_chart()
