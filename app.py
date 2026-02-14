import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import time

# إعدادات الصفحة والستايل Cyberpunk
st.set_page_config(page_title="Nokia NOC Dashboard", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #0d1117; color: #00f2ff; }
    .stTable { border: 1px solid #00f2ff; }
    h1 { color: #ff0055; text-shadow: 2px 2px #000; }
    .sla-violation { background-color: #ff0055 !important; color: white; font-weight: bold; }
    .mass-outage { background-color: #ffaa00 !important; animation: blinker 1s linear infinite; }
    @keyframes blinker { 50% { opacity: 0; } }
    </style>
    """, unsafe_allow_html=True)

st.title("⚡ NOKIA NOC - CYBERPUNK REAL-TIME MONITOR")

# دالة لتشغيل السرينة (تنبيه صوتي)
def play_siren():
    audio_html = """
        <audio autoplay loop>
            <source src="https://www.soundjay.com/buttons/beep-01a.mp3" type="audio/mpeg">
        </audio>
    """
    st.markdown(audio_html, unsafe_allow_html=True)

# محاكاة لرفع الملف (لحد ما نربط الإيميل)
uploaded_file = st.file_uploader("Upload Nokia Alarm Excel", type=['xlsx', 'csv'])

if uploaded_file:
    df = pd.read_excel(uploaded_file)
    
    # تحويل الوقت
    df['Alarm Time'] = pd.to_datetime(df['Alarm Time'])
    now = datetime.now()

    # 1. حساب الـ SLA (أكثر من 60 دقيقة)
    df['Duration_Min'] = (now - df['Alarm Time']).dt.total_seconds() / 60
    df['SLA_Status'] = df['Duration_Min'].apply(lambda x: 'VIOLATED' if x > 60 else 'OK')

    # 2. كشف الـ Mass Outage (3 مواقع في نفس العنوان في 10 دقايق)
    mass_outage_sites = df.groupby(['Site Address', pd.Grouper(key='Alarm Time', freq='10T')]).size()
    mass_outage_sites = mass_outage_sites[mass_outage_sites >= 3].reset_index()

    # عرض التنبيهات الخطيرة
    if not df[df['SLA_Status'] == 'VIOLATED'].empty or not mass_outage_sites.empty:
        st.error("🚨 CRITICAL ALERTS DETECTED!")
        play_siren()
        if st.button("Mute Alarm"):
            st.rerun()

    # عرض الجدول الرئيسي بستايل شيك
    st.subheader("Current Alarms Status")
    
    # تنسيق الجدول للألوان
    def highlight_rows(row):
        if row['SLA_Status'] == 'VIOLATED':
            return ['background-color: #ff0055; color: white'] * len(row)
        return [''] * len(row)

    st.dataframe(df.style.apply(highlight_rows, axis=1))

    # زرار الواتساب
    if st.button("📱 Send Summary to WhatsApp Group"):
        summary = f"NOC Update: {len(df[df['SLA_Status']=='VIOLATED'])} SLA Violations detected."
        st.write(f"Directing to WhatsApp... [Summary: {summary}]")
        # هنا بنحط لينك الـ API بتاع الواتساب