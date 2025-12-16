import streamlit as st
from google import genai
from dotenv import load_dotenv
import os
from PIL import Image

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("❌ Gemini API key not found.")
    st.stop()

client = genai.Client(api_key=api_key)

ewaste_rules = {
    "battery": {
        "hazard": "High",
        "recommendation": "Recycle only",
        "impact_level": 9,
        "impact": "Toxic chemicals can pollute soil and groundwater"
    },
    "mobile": {
        "hazard": "Medium",
        "recommendation": "Repair or Reuse first",
        "impact_level": 6,
        "impact": "Contains valuable metals and e-waste components"
    },
    "laptop": {
        "hazard": "Medium",
        "recommendation": "Repair or Reuse",
        "impact_level": 6,
        "impact": "Large electronic waste if discarded improperly"
    },
    "charger": {
        "hazard": "Low",
        "recommendation": "Recycle",
        "impact_level": 3,
        "impact": "Plastic and metal waste"
    },
    "earphones": {
        "hazard": "Low",
        "recommendation": "Recycle",
        "impact_level": 2,
        "impact": "Plastic waste accumulation"
    },
    "printer": {
        "hazard": "Medium",
        "recommendation": "Recycle at authorized center",
        "impact_level": 5,
        "impact": "Electronic circuits and plastic components"
    }
}

st.set_page_config(page_title="E-Waste AI Assistant", layout="centered")
st.title("♻️ AI-Based E-Waste Recycling Suggestion App")
st.caption("Text + Image Based | Smart & Sustainable")

st.markdown("---")

if "history" not in st.session_state:
    st.session_state.history = []

ewaste_item = st.text_input("Enter e-waste item (optional if image uploaded):")
location = st.text_input("Enter your city/state (optional):")
uploaded_image = st.file_uploader(
    "Upload image of e-waste item (optional)", type=["jpg", "png", "jpeg"]
)

if st.button("Get Smart Recommendation"):
    if not ewaste_item and not uploaded_image:
        st.warning("⚠️ Enter item name or upload an image.")
    else:
        detected_item = ewaste_item
  
        if uploaded_image:
            image = Image.open(uploaded_image)
            st.image(image, caption="Uploaded E-Waste Image", use_column_width=True)

            vision_prompt = """
Identify the electronic waste item shown in the image.
Respond with only the item name.
"""
            with st.spinner("🔍 Identifying item from image..."):
                vision_response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[vision_prompt, image]
                )

            detected_item = vision_response.text.strip()
            st.success(f"📷 Detected Item: **{detected_item}**")
        
        st.session_state.history.insert(0, detected_item)
        st.session_state.history = st.session_state.history[:5]
      
        matched_rule = None
        for key in ewaste_rules:
            if key in detected_item.lower():
                matched_rule = ewaste_rules[key]
                break

        confidence = "High" if matched_rule else "Medium"

        st.subheader("🔍 Smart Analysis")
        st.write(f"**Confidence Level:** `{confidence}`")

        if matched_rule:
            st.info(f"""
**Hazard Level:** {matched_rule['hazard']}  
**Recommendation:** {matched_rule['recommendation']}  
**Environmental Impact:** {matched_rule['impact']}
""")
            st.markdown("**🌍 Environmental Risk Meter**")
            st.progress(matched_rule["impact_level"] / 10)

        else:
            st.warning("No predefined rule found. Using AI-only analysis.")

        if location:
            st.success(
                f"📍 In **{location}**, dispose e-waste at authorized municipal collection or recycling centers."
            )
        
        prompt = f"""
You are an e-waste management expert.

Respond ONLY in the format below:

Item Name:
Category:
Hazard Level:

1. Reuse / Repair / Recycle Recommendation:
2. Hazardous Components:
3. Safe Disposal Method:
4. Environmental Impact:
5. Eco-friendly Tips:

Item: {detected_item}
"""
        with st.spinner("♻️ Generating AI recommendation..."):
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

        st.subheader("🤖 AI Recommendation")
        st.write(response.text)

if st.session_state.history:
    st.markdown("---")
    st.subheader("🕘 Recent Searches")
    for item in st.session_state.history:
        st.write(f"• {item}")

st.markdown("---")
st.success("🌱 This project promotes responsible and sustainable e-waste management using AI.")
