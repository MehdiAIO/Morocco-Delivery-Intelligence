import streamlit as st
import pandas as pd
import pickle
import json
import math
import folium
from streamlit_folium import st_folium

# ─── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Morocco Delivery Intelligence",
    page_icon="🚚",
    layout="wide",
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp { background-color: #0D0F14; color: #E2E8F0; overflow: hidden; }

/* ── Kill ALL Streamlit default spacing ── */
header[data-testid="stHeader"]          { display: none !important; }
#MainMenu                                { display: none !important; }
footer                                   { display: none !important; }
.block-container                         { padding: 0 !important; max-width: 100% !important; }
.stMainBlockContainer                    { padding: 0 20px !important; }
[data-testid="stAppViewContainer"]       { overflow: hidden !important; }

/* Remove ALL top spacing Streamlit injects */
[data-testid="stAppViewContainer"] > section { padding-top: 0 !important; }
[data-testid="stAppViewContainer"] > section > div { padding-top: 0 !important; margin-top: 0 !important; }
.stApp > div { padding-top: 0 !important; margin-top: 0 !important; }

/* Remove gap between map iframe and what comes after */
div[data-testid="stIFrame"]              { margin: 0 !important; padding: 0 !important; line-height: 0 !important; }
iframe                                   { display: block !important; margin: 0 !important; padding: 0 !important; }

/* Columns */
div[data-testid="stHorizontalBlock"]     { padding: 0 !important; gap: 20px !important; }

/* ── Top bar ── */
.topbar {
    background: #13161D;
    border-bottom: 1px solid #2A2F3D;
    padding: 10px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.topbar-left { display: flex; align-items: center; gap: 10px; }
.topbar-logo {
    width: 30px; height: 30px; background: #3B82F6;
    border-radius: 7px; display: flex; align-items: center;
    justify-content: center; font-size: 15px;
}
.topbar-title { font-size: 14px; font-weight: 700; color: #E2E8F0; }
.topbar-sub   { font-size: 9px; color: #94A3B8; font-family: 'JetBrains Mono', monospace; }
.topbar-badge {
    background: #1A1E28; border: 1px solid #343B4F;
    padding: 4px 10px; border-radius: 6px;
    font-family: 'JetBrains Mono', monospace; font-size: 9px; color: #60A5FA;
}

/* ── Section labels ── */
.section-label {
    font-size: 9px; font-family: 'JetBrains Mono', monospace;
    letter-spacing: 1.5px; text-transform: uppercase;
    color: #4B5563; margin-bottom: 4px; margin-top: 14px;
    display: flex; align-items: center; gap: 6px;
}
.section-label::before {
    content: ''; display: inline-block;
    width: 2px; height: 10px; background: #3B82F6; border-radius: 2px;
}

/* ── Fade-in animation for prediction output ── */
@keyframes fadeSlideUp {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}
.result-grid  { animation: fadeSlideUp 0.4s ease forwards; }
.status-ontime{ animation: fadeSlideUp 0.4s ease 0.15s both; }
.status-late  { animation: fadeSlideUp 0.4s ease 0.15s both; }

/* ── Distance / vehicle badge ── */
.info-badge {
    background: #1A1E28; border: 1px solid #2A2F3D; border-radius: 5px;
    padding: 4px 10px; font-family: 'JetBrains Mono', monospace;
    font-size: 10px; color: #94A3B8; display: inline-block; margin-top: 4px;
}
.info-badge b { color: #60A5FA; }

/* ── Result cards ── */
.result-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 8px; }
.metric-card { background: #1A1E28; border-radius: 7px; padding: 8px 12px; }
.metric-label {
    font-size: 9px; font-family: 'JetBrains Mono', monospace;
    letter-spacing: 1px; text-transform: uppercase; color: #4B5563; margin-bottom: 2px;
}
.metric-value      { font-size: 18px; font-weight: 700; letter-spacing: -0.5px; }
.metric-value.blue { color: #60A5FA; }
.metric-value.white{ color: #E2E8F0; }

.status-ontime {
    background: rgba(16,185,129,0.08); border: 1px solid rgba(16,185,129,0.25);
    border-radius: 7px; padding: 7px 12px; display: flex;
    align-items: center; justify-content: space-between;
    color: #10B981; font-size: 12px; font-weight: 600;
}
.status-late {
    background: rgba(239,68,68,0.08); border: 1px solid rgba(239,68,68,0.25);
    border-radius: 7px; padding: 7px 12px; display: flex;
    align-items: center; justify-content: space-between;
    color: #EF4444; font-size: 12px; font-weight: 600;
}

/* ── Selectbox overrides ── */
div[data-testid="stSelectbox"] label,
div[data-testid="stSlider"]    label {
    color: #94A3B8 !important; font-size: 10px !important; font-weight: 500 !important;
    margin-bottom: 2px !important;
}
div[data-testid="stSelectbox"] > div > div {
    background-color: #1A1E28 !important; border: 1px solid #343B4F !important;
    border-radius: 6px !important; color: #E2E8F0 !important;
    font-size: 13px !important;
}

/* ── Slider ── */
div[data-testid="stSlider"] { margin-bottom: 4px !important; }

/* ── Predict button ── */
div[data-testid="stButton"] button {
    width: 100% !important; white-space: nowrap !important;
    background-color: #1A1E28 !important; color: #60A5FA !important;
    border: 1px solid #343B4F !important; border-radius: 8px !important;
    padding: 10px 16px !important; font-family: 'Inter', sans-serif !important;
    font-size: 13px !important; font-weight: 600 !important;
    box-shadow: none !important; transition: all 0.2s ease !important;
    height: auto !important; line-height: 1.2 !important;
}
div[data-testid="stButton"] button:hover {
    background-color: #212633 !important; border-color: #60A5FA !important;
    color: #93C5FD !important;
}
div[data-testid="stButton"] button:focus { outline: none !important; box-shadow: none !important; }

/* ── Folium iframe ── */
iframe { display: block !important; }
</style>
""", unsafe_allow_html=True)

# ─── Load models ───────────────────────────────────────────────────────────────
@st.cache_resource
def load_models():
    with open('./models/tree_regressor.pkl', 'rb') as f:
        regressor = pickle.load(f)
    with open('./models/tree_classifier.pkl', 'rb') as f:
        classifier = pickle.load(f)
    return regressor, classifier

regressor, classifier = load_models()

# ─── Load cities ───────────────────────────────────────────────────────────────
@st.cache_data
def load_cities():
    with open("./data/morocco_cities.json") as f:
        return json.load(f)

cities = load_cities()

# ─── Distance helper ───────────────────────────────────────────────────────────
def calculate_distance(city1, city2):
    if city1 == city2:
        return 20
    lat1, lon1 = cities[city1]["lat"], cities[city1]["lon"]
    lat2, lon2 = cities[city2]["lat"], cities[city2]["lon"]
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2
         + math.cos(math.radians(lat1))
         * math.cos(math.radians(lat2))
         * math.sin(dlon / 2) ** 2)
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))

# ─── Top bar ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="topbar">
  <div class="topbar-left">
    <div class="topbar-logo">🚚</div>
    <div>
      <div class="topbar-title">Morocco Delivery Intelligence</div>
      <div class="topbar-sub">AI-powered ETA &amp; on-time prediction</div>
    </div>
  </div>
  <div class="topbar-badge">🟢 &nbsp; Model Online</div>
</div>
""", unsafe_allow_html=True)

# ─── Two columns ───────────────────────────────────────────────────────────────
left, right = st.columns([1, 1], gap="small")

# ══════════════════════════════════════════════════════════════════════════════
# LEFT — compact controls
# ══════════════════════════════════════════════════════════════════════════════
with left:

    # Route
    st.markdown('<div class="section-label" style="margin-top:16px">Route</div>', unsafe_allow_html=True)
    cw, ca, cd = st.columns([10, 1, 10])
    with cw:
        warehouse_city = st.selectbox(
            "Warehouse",
            ['Fes', 'Tangier', 'Casablanca', 'Marrakech', 'Rabat', 'Agadir'],
            index=2,
        )
    with ca:
        st.markdown("<div style='padding-top:22px;color:#3B82F6;font-size:16px;text-align:center'>→</div>",
                    unsafe_allow_html=True)
    with cd:
        delivery_city = st.selectbox(
            "Destination",
            ['Beni Mellal','Fes','El Jadida','Settat','Tangier','Larache','Taza',
             'Khemisset','Oujda','Marrakech','Meknes','Mohammedia','Nador',
             'Casablanca','Kenitra','Rabat','Agadir','Dakhla','Safi','Al Hoceima',
             'Khouribga','Tetouan','Ouarzazate','Essaouira','Inezgane'],
            index=9,
        )

    distance_km = calculate_distance(warehouse_city, delivery_city)

    # Auto vehicle
    if distance_km < 80:
        vehicle_type, vehicle_icon = "Motorcycle", "🏍"
    elif distance_km < 300:
        vehicle_type, vehicle_icon = "Van", "🚐"
    else:
        vehicle_type, vehicle_icon = "Truck", "🚚"

    st.markdown(
        f'<div class="info-badge">📍 <b>{distance_km} km</b> &nbsp;·&nbsp; {vehicle_icon} <b>{vehicle_type}</b></div>',
        unsafe_allow_html=True,
    )

    # Conditions
    st.markdown('<div class="section-label" style="margin-top:10px">Conditions</div>', unsafe_allow_html=True)
    cc1, cc2 = st.columns(2)
    with cc1:
        weather = st.selectbox("Weather", ['Clear', 'Rain', 'Fog', 'Wind'])
    with cc2:
        traffic_level = st.selectbox("Traffic", ['Low', 'Medium', 'High'], index=1)

    # Weight
    st.markdown('<div class="section-label" style="margin-top:10px">Package Weight</div>', unsafe_allow_html=True)
    # Slider in kilograms
    weight_kg = st.slider("Weight (kg)", 0, 100, 1, step=1)  # min=0kg, max=100kg, default=1kg

    # If you need the value in grams later
    weight_grams = weight_kg * 1000

    # Button
    st.markdown("<div style='margin-top:12px'></div>", unsafe_allow_html=True)
    predict = st.button("Run Prediction")

    # Results
    if predict:
        user_input = {
            "Warehouse_city":     warehouse_city,
            "Delivery_city":      delivery_city,
            "Same_city_delivery": 1 if warehouse_city == delivery_city else 0,
            "Distance_km":        distance_km,
            "Vehicle_type":       vehicle_type,
            "Traffic_level":      traffic_level,
            "Weather":            weather,
            "Weight_in_gms":      weight_grams,
        }
        df_input   = pd.DataFrame([user_input])
        cat_cols   = ['Warehouse_city','Delivery_city','Vehicle_type','Traffic_level','Weather']
        df_encoded = pd.get_dummies(df_input, columns=cat_cols)
        df_encoded = df_encoded.reindex(columns=regressor.feature_names_in_, fill_value=0)

        eta     = regressor.predict(df_encoded)[0]
        on_time = classifier.predict(df_encoded)[0]

        h, m = int(eta // 60), int(eta % 60)
        eta_display = f"{h}h {m}m" if h > 0 and m > 0 else (f"{h}h" if m == 0 else f"{m}m")

        st.session_state["result"] = {
            "eta_display": eta_display,
            "distance_km": distance_km,
            "on_time":     int(on_time),
        }

    # ON TIME / DELAYED status under the button in left column
    if "result" in st.session_state:
        r = st.session_state["result"]
        if r["on_time"] == 1:
            st.markdown('<div class="status-ontime" style="margin-top:12px">ON TIME <span>✅</span></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="status-late" style="margin-top:12px">DELAYED <span>⚠️</span></div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# RIGHT — map (fills remaining height)
# ══════════════════════════════════════════════════════════════════════════════
with right:
    st.markdown(
        f'<div class="section-label" style="margin-top:16px">Live Route Map'
        f'<span style="color:#60A5FA;font-size:9px;margin-left:6px">'
        f'{warehouse_city} → {delivery_city} · {distance_km} km</span></div>',
        unsafe_allow_html=True,
    )

    wlat, wlon = cities[warehouse_city]["lat"], cities[warehouse_city]["lon"]
    dlat, dlon = cities[delivery_city]["lat"],  cities[delivery_city]["lon"]

    m = folium.Map(
        location=[(wlat+dlat)/2, (wlon+dlon)/2],
        zoom_start=6,
        tiles="OpenStreetMap",
    )
    m.fit_bounds(
        [[min(wlat,dlat), min(wlon,dlon)], [max(wlat,dlat), max(wlon,dlon)]],
        padding=(40, 40),
    )

    # All other cities
    for name, coords in cities.items():
        if name in (warehouse_city, delivery_city):
            continue
        folium.CircleMarker(
            location=[coords["lat"], coords["lon"]],
            radius=5, color="#6B7280", fill=True,
            fill_color="#6B7280", fill_opacity=0.7, weight=1.5, tooltip=name,
        ).add_to(m)

    # Route line
    folium.PolyLine(
        locations=[[wlat, wlon], [dlat, dlon]],
        color="#2563EB", weight=4, opacity=0.9, dash_array="10 6",
    ).add_to(m)

    # Warehouse marker
    folium.CircleMarker(
        location=[wlat, wlon], radius=10, color="#ffffff",
        fill=True, fill_color="#2563EB", fill_opacity=1, weight=2,
        tooltip=f"📦 Warehouse: {warehouse_city}",
        popup=folium.Popup(f"<b>📦 Warehouse</b><br>{warehouse_city}", max_width=200),
    ).add_to(m)

    # Destination marker
    folium.CircleMarker(
        location=[dlat, dlon], radius=10, color="#ffffff",
        fill=True, fill_color="#F59E0B", fill_opacity=1, weight=2,
        tooltip=f"🎯 Destination: {delivery_city}",
        popup=folium.Popup(f"<b>🎯 Destination</b><br>{delivery_city}", max_width=200),
    ).add_to(m)

    legend_html = """
    <div style="position:fixed;bottom:16px;left:16px;z-index:1000;
        background:rgba(19,22,29,0.92);border:1px solid #2A2F3D;
        border-radius:7px;padding:8px 12px;font-family:monospace;
        font-size:10px;color:#94A3B8;line-height:1.8;">
        <div><span style="color:#2563EB">●</span> &nbsp;Warehouse</div>
        <div><span style="color:#F59E0B">●</span> &nbsp;Destination</div>
        <div><span style="color:#6B7280">●</span> &nbsp;City</div>
    </div>"""
    m.get_root().html.add_child(folium.Element(legend_html))

    st_folium(m, use_container_width=True, height=350, returned_objects=[])

    # ── ETA + Distance below the map ──
    if "result" in st.session_state:
        r = st.session_state["result"]
        st.markdown(f"""
        <div class="result-grid" style="margin-top:6px">
          <div class="metric-card">
            <div class="metric-label">ETA</div>
            <div class="metric-value blue">{r['eta_display']}</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Distance</div>
            <div class="metric-value white">{r['distance_km']} km</div>
          </div>
        </div>
        """, unsafe_allow_html=True)