
import streamlit as st
import requests
import pandas as pd
import json

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Estate | King County",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

API_URL = "http://127.0.0.1:8000/explain"
HEALTH_URL = "http://127.0.0.1:8000/health"

HERO_IMAGE = (
    "https://www.soundpm.com/images/blog/"
    "Water%20views%20of%20mercer%20island%20eastside.png"
)

# --------------------------------------------------
# DESIGN
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #F8F8F5;
    color: #202820;
}

.block-container {
    max-width: 1440px;
    padding: 1rem 3rem 2rem 3rem;
}

header, footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

/* NAVIGATION */
.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 0 22px 0;
}

.brand {
    font-family: 'Playfair Display', serif;
    font-size: 28px;
    font-weight: 700;
    color: #183B32;
}

.brand span {
    color: #B28A54;
}

.nav-links {
    color: #53615A;
    font-size: 13px;
    letter-spacing: 1px;
}

/* HERO */
.hero {
    min-height: 390px;
    border-radius: 18px;
    background:
        linear-gradient(90deg,
        rgba(13, 35, 29, .88),
        rgba(13, 35, 29, .35)),
        url("HERO_IMAGE_PLACEHOLDER");
    background-size: cover;
    background-position: center 48%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 55px;
    color: white;
    margin-bottom: 28px;
}

.hero-tag {
    color: #E8C99A;
    text-transform: uppercase;
    letter-spacing: 3px;
    font-size: 11px;
    font-weight: 700;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: clamp(35px, 5vw, 58px);
    line-height: 1.12;
    max-width: 650px;
    color: white;
    margin: 18px 0;
}

.hero p {
    color: #E5E9E4;
    font-size: 15px;
    max-width: 520px;
    line-height: 1.8;
}

/* SECTION HEADINGS */
.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 27px;
    color: #183B32;
    margin-bottom: 4px;
}

.section-subtitle {
    color: #78827B;
    font-size: 13px;
    margin-bottom: 18px;
}

/* PRICE CARD */
.price-card {
    background: #183B32;
    color: white;
    border-radius: 16px;
    padding: 27px;
    margin: 12px 0;
}

.price-label {
    color: #C5D1C9;
    font-size: 12px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.price-value {
    font-family: 'Playfair Display', serif;
    font-size: 42px;
    font-weight: 600;
    margin: 8px 0;
}

.price-note {
    color: #D1DCD4;
    font-size: 12px;
}

/* INSIGHT CARDS */
.insight {
    background: white;
    border: 1px solid #E8EAE5;
    border-radius: 12px;
    padding: 17px;
    margin-bottom: 10px;
}

.insight-name {
    font-weight: 600;
    color: #263D32;
    font-size: 14px;
}

.insight-value {
    font-size: 13px;
    margin-top: 6px;
}

/* FORM */
.stForm {
    background: white;
    padding: 22px;
    border: 1px solid #E9EAE5;
    border-radius: 15px;
}

.stButton button,
.stFormSubmitButton button {
    background: #B28A54;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 600;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #967143;
    color: white;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E8EAE5;
    padding: 15px;
    border-radius: 12px;
}

div[data-testid="stMetricLabel"] {
    color: #78827B;
}

hr {
    border-color: #E7E8E2;
    margin: 25px 0;
}

.footer {
    text-align: center;
    color: #89918B;
    font-size: 12px;
    padding: 25px 0 5px 0;
}

@media (max-width: 768px) {
    .block-container {
        padding: 1rem;
    }
    .hero {
        padding: 28px;
        min-height: 320px;
    }
}
</style>
""".replace("HERO_IMAGE_PLACEHOLDER", HERO_IMAGE),
unsafe_allow_html=True)


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

st.markdown("""
<div class="navbar">
    <div class="brand">estate<span>.</span></div>
    <div class="nav-links">
        KING COUNTY &nbsp; | &nbsp; PROPERTY INTELLIGENCE
    </div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HERO
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <div class="hero-tag">Discover the value of your home</div>
    <h1>Your home deserves<br>to be valued right.</h1>
    <p>
        Explore property values across King County, Washington.
        Get an intelligent home valuation powered by machine learning.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# API STATUS
# --------------------------------------------------

try:
    health_response = requests.get(HEALTH_URL, timeout=3)
    health = health_response.json() if health_response.ok else {}
    api_online = (
        health.get("status") == "healthy"
        and health.get("model_loaded", False)
    )
except requests.exceptions.RequestException:
    api_online = False


# --------------------------------------------------
# PROPERTY SEARCH FORM
# --------------------------------------------------

st.markdown(
    '<div class="section-title">Find your property value</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">'
    'Tell us a little about the property to receive your estimate.'
    '</div>',
    unsafe_allow_html=True
)

with st.form("property_search"):

    col1, col2, col3 = st.columns(3)

    with col1:
        bedrooms = st.number_input("Bedrooms", 0, 20, 3)
        bathrooms = st.number_input(
            "Bathrooms", 0.0, 20.0, 2.0, step=0.25
        )

    with col2:
        sqft_living = st.number_input(
            "Living area (sqft)", 100, 20000, 1800
        )
        sqft_lot = st.number_input(
            "Lot size (sqft)", 100, 1000000, 5000
        )

    with col3:
        zipcode = st.text_input("ZIP code", "98103")
        yr_built = st.number_input(
            "Year built", 1800, 2015, 1990
        )

    with st.expander("More property details"):

        c1, c2, c3 = st.columns(3)

        with c1:
            floors = st.number_input(
                "Floors", 1.0, 4.0, 1.0, step=0.5
            )
            sqft_above = st.number_input(
                "Above-ground area", 0, 20000, 1400
            )
            sqft_basement = st.number_input(
                "Basement area", 0, 10000, 400
            )
            sqft_living15 = st.number_input(
                "Nearby living area", 100, 20000, 1700
            )

        with c2:
            sqft_lot15 = st.number_input(
                "Nearby lot area", 100, 1000000, 5000
            )
            waterfront = st.selectbox(
                "Waterfront property", [0, 1],
                format_func=lambda x: "Yes" if x else "No"
            )
            view = st.selectbox("View quality", [0, 1, 2, 3, 4])
            condition = st.selectbox(
                "Property condition", [1, 2, 3, 4, 5], index=2
            )

        with c3:
            grade = st.slider("Construction grade", 1, 13, 7)
            yr_renovated = st.number_input(
                "Year renovated (0 = never)", 0, 2015, 0
            )
            lat = st.number_input(
                "Latitude", 47.0, 48.0, 47.67, format="%.5f"
            )
            long = st.number_input(
                "Longitude", -123.0, -121.0, -122.34,
                format="%.5f"
            )

    submitted = st.form_submit_button(
        "Discover my property value  →",
        use_container_width=True
    )


# --------------------------------------------------
# BUILD MODEL INPUT
# --------------------------------------------------

if submitted:

    data = {
        "bedrooms": int(bedrooms),
        "bathrooms": float(bathrooms),
        "sqft_living": int(sqft_living),
        "sqft_lot": int(sqft_lot),
        "floors": float(floors),
        "waterfront": int(waterfront),
        "view": int(view),
        "condition": int(condition),
        "grade": int(grade),
        "sqft_above": int(sqft_above),
        "sqft_basement": int(sqft_basement),
        "yr_built": int(yr_built),
        "yr_renovated": int(yr_renovated),
        "zipcode": zipcode.strip(),
        "lat": float(lat),
        "long": float(long),
        "sqft_living15": int(sqft_living15),
        "sqft_lot15": int(sqft_lot15),
        "was_renovated": int(yr_renovated > 0)
    }

    errors = []

    if not zipcode.strip().isdigit() or len(zipcode.strip()) != 5:
        errors.append("Enter a valid five-digit ZIP code.")

    if sqft_above + sqft_basement > sqft_living + 100:
        errors.append(
            "Above-ground and basement areas exceed total living area."
        )

    if yr_renovated and yr_renovated < yr_built:
        errors.append("Renovation year cannot precede construction year.")

    if not api_online:
        errors.append("The valuation service is currently unavailable.")

    if errors:
        for error in errors:
            st.error(error)

    else:
        try:
            with st.spinner("Finding your property's estimated value..."):

                response = requests.post(
                    API_URL,
                    json=data,
                    timeout=60
                )

            if response.ok:
                result = response.json()

                st.session_state["result"] = result
                st.session_state["property"] = data

            else:
                st.error(f"Unable to calculate valuation: {response.text}")

        except requests.exceptions.RequestException as error:
            st.error(f"Connection error: {error}")


# --------------------------------------------------
# PROPERTY VALUATION
# --------------------------------------------------

if "result" in st.session_state:

    result = st.session_state["result"]
    property_data = st.session_state["property"]

    prediction = result["predicted_price_usd"]
    baseline = result["baseline_usd"]

    positive = result["top_positive_contributors"]
    negative = result["top_negative_contributors"]

    st.divider()

    st.markdown(
        '<div class="section-title">Your property valuation</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'An estimated value based on the property details provided.'
        '</div>',
        unsafe_allow_html=True
    )

    # VALUATION CARD

    st.markdown(f"""
    <div class="price-card">
        <div class="price-label">Estimated property value</div>
        <div class="price-value">${prediction:,.0f}</div>
        <div class="price-note">
            King County, Washington · Machine learning estimate
        </div>
    </div>
    """, unsafe_allow_html=True)

    # PROPERTY SUMMARY

    st.markdown("#### Property overview")

    a, b, c, d = st.columns(4)

    a.metric("Bedrooms", bedrooms)
    b.metric("Bathrooms", bathrooms)
    c.metric("Living area", f"{sqft_living:,} sqft")
    d.metric("Year built", yr_built)

    # PROPERTY INSIGHTS

    st.divider()

    st.markdown(
        '<div class="section-title">What influences your value?</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'The features contributing most to this particular estimate.'
        '</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    def feature_name(name):
        labels = {
            "sqft_living": "Living area",
            "sqft_lot": "Lot size",
            "sqft_above": "Above-ground area",
            "sqft_basement": "Basement",
            "sqft_living15": "Nearby living area",
            "sqft_lot15": "Nearby lot size",
            "yr_built": "Year built",
            "yr_renovated": "Renovation year",
            "was_renovated": "Renovation status",
            "waterfront": "Waterfront",
            "zipcode": "Location",
            "lat": "Latitude",
            "long": "Longitude",
            "grade": "Construction grade",
            "view": "View quality",
            "condition": "Condition",
            "bathrooms": "Bathrooms",
            "bedrooms": "Bedrooms",
            "floors": "Floors"
        }
        return labels.get(name, name.replace("_", " ").title())

    with left:
        st.markdown("##### ✦ Supporting value")

        for item in positive:
            name = feature_name(item["feature"])
            amount = item["contribution_usd"]

            st.markdown(f"""
            <div class="insight">
                <div class="insight-name">↗ {name}</div>
                <div class="insight-value" style="color:#27845B">
                    +${amount:,.0f} contribution
                </div>
            </div>
            """, unsafe_allow_html=True)

    with right:
        st.markdown("##### ◇ Reducing value")

        for item in negative:
            name = feature_name(item["feature"])
            amount = item["contribution_usd"]

            st.markdown(f"""
            <div class="insight">
                <div class="insight-name">↘ {name}</div>
                <div class="insight-value" style="color:#B45A51">
                    -${abs(amount):,.0f} contribution
                </div>
            </div>
            """, unsafe_allow_html=True)

    # TECHNICAL DETAILS HIDDEN

    with st.expander("View valuation methodology and full report"):

        st.write(
            "The estimate is generated by a trained Random Forest "
            "model. SHAP values explain how the input features "
            "influenced this individual prediction."
        )

        st.metric("Model baseline", f"${baseline:,.0f}")

        all_contributors = positive + negative

        if all_contributors:
            chart_df = pd.DataFrame(all_contributors)
            chart_df["feature"] = chart_df["feature"].apply(feature_name)
            chart_df = chart_df.sort_values("contribution_usd")

            st.bar_chart(
                chart_df.set_index("feature")["contribution_usd"],
                horizontal=True
            )

        report = {
            "predicted_price_usd": prediction,
            "baseline_usd": baseline,
            "property": property_data,
            "positive_contributors": positive,
            "negative_contributors": negative
        }

        st.download_button(
            "Download valuation report",
            data=json.dumps(report, indent=4),
            file_name="property_valuation.json",
            mime="application/json"
        )

    st.caption(
        "This is a machine-learning estimate, not a formal appraisal "
        "or a live property listing."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer">
    ESTATE. &nbsp; | &nbsp; KING COUNTY PROPERTY INTELLIGENCE
    <br><br>
    Powered by machine learning · FastAPI · SHAP
</div>
""", unsafe_allow_html=True)
