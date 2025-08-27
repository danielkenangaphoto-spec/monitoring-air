import streamlit as st
import pandas as pd
from streamlit_folium import st_folium
import folium

st.set_page_config(page_title="Monitoring Kualitas Air", page_icon="💧", layout="wide")
st.title("💧 Monitoring Kualitas Air dengan Lokasi GPS")

# --- State ---
if "latitude" not in st.session_state:
    st.session_state.latitude = ""
if "longitude" not in st.session_state:
    st.session_state.longitude = ""

# --- JavaScript untuk ambil lokasi ---
get_location_button = """
<script>
function getLocation() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            (pos) => {
                const lat = pos.coords.latitude;
                const lon = pos.coords.longitude;
                var inputLat = window.parent.document.querySelector('input[aria-label="Latitude"]');
                var inputLon = window.parent.document.querySelector('input[aria-label="Longitude"]');
                if(inputLat && inputLon){
                    inputLat.value = lat;
                    inputLat.dispatchEvent(new Event('input', { bubbles: true }));
                    inputLon.value = lon;
                    inputLon.dispatchEvent(new Event('input', { bubbles: true }));
                }
                var status = window.parent.document.getElementById("status-loc");
                if(status){ status.innerText = "✅ Lokasi berhasil terdeteksi!"; }
            },
            (err) => {
                var status = window.parent.document.getElementById("status-loc");
                if(status){ status.innerText = "❌ Gagal: " + err.message; }
            }
        );
    } else {
        var status = window.parent.document.getElementById("status-loc");
        if(status){ status.innerText = "❌ Browser tidak mendukung geolocation."; }
    }
}
</script>
<button onclick="getLocation()" style="padding:10px; font-size:16px; border-radius:8px; background:#4CAF50; color:white;">
    📍 Deteksi Lokasi
</button>
<p id="status-loc"></p>
"""
st.components.v1.html(get_location_button, height=100)

# --- Form Input ---
with st.form("water_form"):
    st.subheader("📌 Input Data Kualitas Air")
    ph = st.number_input("pH", min_value=0.0, max_value=14.0, step=0.1)
    suhu = st.number_input("Suhu Air (°C)", min_value=0.0, step=0.1)
    tds = st.number_input("TDS (ppm)", min_value=0.0, step=1.0)
    salinitas = st.number_input("Salinitas (ppt)", min_value=0.0, step=0.1)
    turbiditas = st.number_input("Turbiditas (NTU)", min_value=0.0, step=0.1)

    lat = st.text_input("Latitude", value=st.session_state.latitude)
    lon = st.text_input("Longitude", value=st.session_state.longitude)

    submitted = st.form_submit_button("💾 Simpan Data")

# --- Simpan Data ---
if submitted:
    data = {
        "pH": ph,
        "Suhu (°C)": suhu,
        "TDS (ppm)": tds,
        "Salinitas (ppt)": salinitas,
        "Turbiditas (NTU)": turbiditas,
        "Latitude": lat,
        "Longitude": lon
    }
    df = pd.DataFrame([data])
    df.to_csv("data_kualitas_air.csv", mode="a", header=not st.session_state.get("saved", False), index=False)
    st.session_state["saved"] = True
    st.success("✅ Data berhasil disimpan!")

# --- Peta Lokasi ---
if lat and lon:
    try:
        m = folium.Map(location=[float(lat), float(lon)], zoom_start=15)
        folium.Marker([float(lat), float(lon)], popup="Lokasi Pengambilan").add_to(m)
        st.subheader("🗺️ Lokasi di Peta")
        st_folium(m, width=700, height=400)
    except:
        st.warning("⚠️ Lokasi belum valid.")
