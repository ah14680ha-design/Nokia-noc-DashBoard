import streamlit as st
import pandas as pd
from datetime import datetime
import urllib.parse
import time

# إعدادات الواجهة الاحترافية
st.set_page_config(page_title="NOKIA NOC - PRO VERSION", layout="wide", initial_sidebar_state="collapsed")

# ستايل سايبر بانك مطور (Cyberpunk CSS)
st.markdown("""
    <style>
    .main { background-color: #050505; color: #00f2ff; font-family: 'Segoe UI', sans-serif; }
    .stApp { background: linear-gradient(180deg, #050505 0%, #0a0a12 100%); }
    .metric-card { background: rgba(0, 242, 255, 0.05); border: 1px solid #00f2ff; border-radius: 10px; padding: 15px; text-align: center; box-shadow: 0 0 10px #00f2ff; }
    .violation-card { background: rgba(255, 0, 85, 0.1); border: 1px solid #ff0055; border-radius: 10px; padding: 15px; text-align: center; box-shadow: 0 0 10px #ff0055; animation: blinker 1.5s linear infinite; }
    @keyframes blinker { 50% { opacity: 0.6; } }
    h1 { color: #ff0055; text-shadow: 0 0 20px #ff0055; font-weight: bold; text-align: center; }
    .stDataFrame { border: 1px solid #00f2ff; border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

# دالة الإنذار الصوتي
def trigger_siren():
    siren_html = """
        <audio autoplay>
            <source src="https://www.soundjay.com/buttons/beep-01a.mp3" type="audio/mpeg">
        </audio>
    """
    st.markdown(siren_html, unsafe_allow_html=True)

st.markdown("<h1>⚡ NOKIA NOC ULTIMATE DASHBOARD</h1>", unsafe_allow_html=True)

# رفع الملف
uploaded_file = st.file_uploader("📂 Drop Nokia Excel Report Here", type=['xlsx'])

if uploaded_file:
    df = pd.read_excel(uploaded_file)
    df['Alarm Time'] = pd.to_datetime(df['Alarm Time'])
    now = datetime.now()
    df['Duration (Min)'] = ((now - df['Alarm Time']).dt.total_seconds() / 60).astype(int)

    # --- منطق الـ Mass Outage ---
    # بنشوف لو فيه أكتر من موقع في نفس العنوان وقعوا في وقت متقارب
    mass_outage_check = df.groupby(['Site Address', pd.Grouper(key='Alarm Time', freq='10T')]).size().reset_index(name='count')
    mass_outages = mass_outage_check[mass_outage_check['count'] >= 3]

    # --- منطق الـ SLA ---
    sla_violations = df[df['Duration (Min)'] >= 60]

    # عرض العدادات في الأعلى
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="metric-card"><h3>Total Alarms</h3><h2>{len(df)}</h2></div>', unsafe_allow_html=True)
    with c2:
        violation_style = "violation-card" if len(sla_violations) > 0 else "metric-card"
        st.markdown(f'<div class="{violation_style}"><h3>SLA Violations (>60m)</h3><h2>{len(sla_violations)}</h2></div>', unsafe_allow_html=True)
    with c3:
        outage_style = "violation-card" if len(mass_outages) > 0 else "metric-card"
        st.markdown(f'<div class="{outage_style}"><h3>Mass Outages</h3><h2>{len(mass_outages)}</h2></div>', unsafe_allow_html=True)

    # تشغيل الإنذار لو فيه خطر
    if len(sla_violations) > 0 or len(mass_outages) > 0:
        trigger_siren()
        st.warning("🚨 CRITICAL: SLA Violation or Mass Outage Detected!")

    # الجدول الرئيسي بتنسيق ألوان
    st.write("### 📊 Live Network Status")
    
    def color_rows(row):
        if row['Duration (Min)'] >= 60:
            return ['background-color: rgba(255, 0, 85, 0.2)'] * len(row)
        return [''] * len(row)

    st.dataframe(df.style.apply(color_rows, axis=1), use_container_width=True)

    # --- قسم الواتساب ---
    st.markdown("---")
    if st.button("📱 Generate & Send WhatsApp Summary"):
        # تجهيز نص الرسالة
        msg = f"🚀 *NOC STATUS REPORT*\n\n"
        if len(sla_violations) > 0:
            msg += f"⚠️ *SLA Violations:* {len(sla_violations)} sites exceeded 1 hour.\n"
            msg += f"Sites: {', '.join(sla_violations['Site Name'].astype(str).tolist())}\n\n"
        if len(mass_outages) > 0:
            msg += f"🔥 *MASS OUTAGE ALERT:* {len(mass_outages)} clusters affected!\n"
        
        msg += "Please check the dashboard for details."
        
        # لينك الواتساب (هنا تقدر تشيله وتحط رقمك أو يفتح الواتساب وأنت تختار الجروب)
        encoded_msg = urllib.parse.quote(msg)
        whatsapp_url = f"https://wa.me/?text={encoded_msg}"
        st.markdown(f'<meta http-equiv="refresh" content="0;URL={whatsapp_url}">', unsafe_allow_html=True)

else:
    st.info("Waiting for Excel file upload... The system will monitor SLA & Mass Outages automatically.")
