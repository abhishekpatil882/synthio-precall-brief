import asyncio
import hashlib
import json
import os
import time
import edge_tts
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

CACHE_DIR = "cache"
os.makedirs(CACHE_DIR, exist_ok=True)

# Mock CRM Database (3 distinct HCPs for live demo switching)
HCP_DATABASE = {
    "DR-77492": {
        "hcp_id": "DR-77492",
        "name": "Dr. Sarah Lin",
        "specialty": "Cardiology",
        "clinic": "Mercy General Hospital",
        "recent_publication": "Impact of novel beta-blockers on resting heart rate in high-stress environments (Oct 2026)",
        "messy_crm_notes": "Met tues. Rushed. Said current meds cause fatigue in elderly pts. Asked about new formulation, got paged before I answered. Hates small talk. Wants half-life data.",
        "target_product": "CardioMax XR",
        "approved_label": "CardioMax XR is FDA-approved for adult hypertension. 24-hour extended-release half-life. Common side effects: mild dizziness. NOT approved for pediatric use or anxiety."
    },
    "DR-88210": {
        "hcp_id": "DR-88210",
        "name": "Dr. Rajesh Kulkarni",
        "specialty": "Endocrinology",
        "clinic": "Apex Diabetes Center",
        "recent_publication": "Patient adherence drop-offs in twice-daily GLP-1 regimens (Sep 2026)",
        "messy_crm_notes": "Very data-driven. Skeptical of reps. Mentioned 30% of his T2D patients miss evening doses. Open to once-weekly injectables if GI side effects are lower.",
        "target_product": "GlucoSteady Weekly",
        "approved_label": "GlucoSteady Weekly is FDA-approved for Type 2 Diabetes glycemic control. Once-weekly dosing. Phase 3 showed 18% lower nausea vs. twice-daily comparators. NOT approved for weight loss alone."
    },
    "DR-90415": {
        "hcp_id": "DR-90415",
        "name": "Dr. Marcus Vance",
        "specialty": "Oncology",
        "clinic": "Metro Cancer Institute",
        "recent_publication": "Biomarker-driven first-line therapies in Stage III NSCLC (Aug 2026)",
        "messy_crm_notes": "Only gives 3 mins between rounds. Asked for updated NCCN guideline alignment and copay card info for uninsured pts. Prefers direct clinical endpoints.",
        "target_product": "OncoTarget-4",
        "approved_label": "OncoTarget-4 is FDA-approved for EGFR-positive Stage III/IV NSCLC. Demonstrated 4.2-month PFS improvement in Phase 3. Patient assistance program available."
    }
}

def generate_brief(hcp: dict) -> str:
    prompt = f"""
    You are Jarvis, a pharma field-sales strategist. Convert this messy CRM data into a tight, 60-second spoken pre-call audio brief.
    Rules:
    - Strictly spoken audio (no bullets, no markdown, no asterisks).
    - Short, punchy sentences. Under 130 words.
    - Include: 1) Doctor vibe check, 2) Opening hook tying their publication to the product, 3) Key objection/need to address.
    - Stay strictly within the approved_label claims.

    Data: {json.dumps(hcp)}
    """
    res = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
    )
    return res.choices[0].message.content.strip()

def audit_compliance(script: str, approved_label: str) -> dict:
    prompt = f"""
    You are an FDA/MLR Compliance Auditor. Compare the generated sales script against the approved drug label.
    Return ONLY valid JSON with these exact keys:
    - "status": "PASS" or "FLAGGED"
    - "reason": one short sentence explaining the verdict
    - "safe_script": the original script if PASS, or a corrected compliant version if FLAGGED (plain spoken text, no markdown).

    Approved Label: {approved_label}
    Sales Script: {script}
    """
    res = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    return json.loads(res.choices[0].message.content)

async def synthesize_audio(text: str, filepath: str):
    communicate = edge_tts.Communicate(text, voice="en-US-AndrewNeural", rate="+5%")
    await communicate.save(filepath)

# --- STREAMLIT UI ---
st.set_page_config(page_title="Jarvis Pre-Call Audio Brief", layout="wide")
st.title("🎙️ Jarvis Extension: Offline Pre-Call Audio Brief")
st.caption("Hands-free windshield intelligence with automated MLR compliance auditing and local caching.")

selected_id = st.sidebar.selectbox(
    "Select Upcoming Clinic Visit (HCP)",
    options=list(HCP_DATABASE.keys()),
    format_func=lambda x: f"{HCP_DATABASE[x]['name']} ({HCP_DATABASE[x]['specialty']})"
)
force_regen = st.sidebar.checkbox("Force Regenerate (Bypass Local Cache)", value=False)

hcp = HCP_DATABASE[selected_id].copy()

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Raw CRM & Context Signals")
    st.markdown(f"**Clinic:** {hcp['clinic']}  \n**Target Product:** `{hcp['target_product']}`")
    st.info(f"**Recent Publication:** {hcp['recent_publication']}")
    
    # Live editable CRM notes for interactive demoing
    live_notes = st.text_area(
        "Messy Rep Notes (Edit live to test real-time synthesis & compliance)",
        value=hcp["messy_crm_notes"],
        height=130,
        key=f"notes_{selected_id}"
    )
    hcp["messy_crm_notes"] = live_notes

    with st.expander("View Approved FDA Label (Guardrail Reference)"):
        st.write(hcp["approved_label"])

with col2:
    st.subheader("Generated Audio Briefing")
    
    # Content-based cache key so edited notes automatically trigger a fresh run
    notes_hash = hashlib.md5(live_notes.strip().encode()).hexdigest()[:8]
    mp3_path = os.path.join(CACHE_DIR, f"brief_{selected_id}_{notes_hash}.mp3")
    meta_path = os.path.join(CACHE_DIR, f"meta_{selected_id}_{notes_hash}.json")

    if st.button("Generate / Load Pre-Call Brief", type="primary", use_container_width=True):
        start_time = time.time()

        if os.path.exists(mp3_path) and os.path.exists(meta_path) and not force_regen:
            with open(meta_path, "r") as f:
                meta = json.load(f)
            elapsed = round((time.time() - start_time) * 1000, 1)
            st.success(f"⚡ Loaded from local offline cache in {elapsed} ms")
        else:
            with st.spinner("Agent 1: Synthesizing strategy..."):
                raw_script = generate_brief(hcp)
            with st.spinner("Agent 2: Running MLR compliance audit..."):
                audit = audit_compliance(raw_script, hcp["approved_label"])
            with st.spinner("Generating offline MP3..."):
                asyncio.run(synthesize_audio(audit["safe_script"], mp3_path))

            meta = {"audit": audit}
            with open(meta_path, "w") as f:
                json.dump(meta, f, indent=2)
            elapsed = round(time.time() - start_time, 2)
            st.success(f"✅ Generated & cached offline in {elapsed}s")

        # Display Compliance Verdict
        audit_data = meta["audit"]
        if audit_data["status"] == "PASS":
            st.success(f"🛡️ MLR Compliance: PASS — {audit_data['reason']}")
        else:
            st.error(f"⚠️ MLR Compliance: FLAGGED & AUTO-CORRECTED — {audit_data['reason']}")

        # Play Audio
        st.audio(mp3_path, format="audio/mpeg", autoplay=True)

        with st.expander("Read Spoken Transcript"):
            st.write(audit_data["safe_script"])