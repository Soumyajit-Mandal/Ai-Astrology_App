import datetime
import os
import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="Birth Chart Reading", page_icon="✨")
st.title("Personalized Birth Chart Reading")

api_key = os.getenv("NVIDIA_API_KEY", "").strip()
if not api_key:
    try:
        api_key = str(st.secrets.get("NVIDIA_API_KEY", "")).strip()
    except Exception:
        api_key = ""

if not api_key:
    st.warning(
        "Add `NVIDIA_API_KEY` to `.streamlit/secrets.toml` or set it as an environment variable."
    )
    st.stop()

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=api_key,
)

with st.form("birth_chart_form"):
    user_name = st.text_input("Name / Identifier").strip()
    col1, col2 = st.columns(2)
    with col1:
        date_of_birth = st.date_input(
            "Date of Birth",
            value=None,
            min_value=datetime.date(1800, 1, 1),
            max_value=datetime.date(2027, 12, 31),
        )
        birth_location = st.text_input("Place of Birth (City, State, Country)").strip()
        timezone_offset = st.text_input("Timezone / DST Offset", value="IST +05:30").strip()
    with col2:
        time_of_birth = st.time_input("Time of Birth (24-hr)")
        coordinates = st.text_input(
            "Coordinates (latitude, longitude, or 'unknown')",
            value="unknown",
        ).strip()
        astrology_system = st.selectbox(
            "Preferred System",
            ["Vedic/Lahiri", "Western/Tropical"],
        )

    focus_areas = st.text_input(
        "Core Focus Areas (e.g., Career, Relationships, Wealth)"
    ).strip()
    submitted = st.form_submit_button("Generate Reading")

if submitted:
    if not date_of_birth or not birth_location:
        st.error("Please select a Date of Birth (1800–2027) and enter a Place of Birth.")
    else:
        prompt = (
            "You are an expert, articulate astrologer proficient in both Vedic (Jyotish) "
            "and Western astrological frameworks. Provide a personalized birth chart reading "
            "under 150 words based on:\n"
            f"- Name: {user_name or 'Not provided'}\n"
            f"- Date of Birth: {date_of_birth.isoformat()}\n"
            f"- Time of Birth: {time_of_birth.strftime('%H:%M')}\n"
            f"- Place of Birth: {birth_location}\n"
            f"- Coordinates: {coordinates}\n"
            f"- Timezone / DST Offset: {timezone_offset}\n"
            f"- System: {astrology_system}\n"
            f"- Focus Areas: {focus_areas or 'General'}"
        )

        with st.spinner("Generating your reading..."):
            response = client.chat.completions.create(
                model="nvidia/nemotron-3-ultra-550b-a55b",
                messages=[{"role": "user", "content": prompt}],
            )

        st.markdown(response.choices[0].message.content)


        