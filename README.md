# 🎙️ Jarvis Extension: Offline Pre-Call Audio Brief

An offline-first, compliance-audited pre-call audio briefing prototype built for **Synthio Labs' Jarvis** (Field Intelligence copilot for life sciences and pharma sales teams).

Field reps spend hours driving between clinics ("windshield time"). This tool converts unstructured CRM notes, recent HCP publications, and FDA-approved drug labels into a hands-free, 60-second spoken audio brief—audited for MLR compliance and cached locally for zero-signal hospital environments.

## Architecture & Pipeline

1. **Messy Context Ingestion:** Pulls raw rep notes, HCP publication history, and the approved FDA label (supports live editing in the UI to test real-time synthesis).
2. **Agent 1 — Strategy Synthesizer (Groq):** Cross-references the doctor's research and past objections to generate a tight, spoken-word opening hook.
3. **Agent 2 — MLR Compliance Auditor (Groq):** Audits Agent 1's script against the approved FDA label before audio generation. Flags and auto-corrects off-label claims.
4. **Voice Engine & Offline Caching (`edge-tts` + MD5 Hash):** Synthesizes natural neural speech into a local MP3 inside `/cache`. Repeat requests for unchanged notes load in milliseconds with zero API calls.

## Tech Stack

* **Backend & UI:** Python, Streamlit
* **LLM Inference:** Groq API (`openai/gpt-oss-120b`)
* **Text-to-Speech:** `edge-tts` (Microsoft Neural TTS)
* **Caching:** Content-hashed local disk cache (`hashlib` + JSON/MP3)

## Quick Start

1. **Clone the repository**
   ```bash
   git clone [https://github.com/abhishekpatil882/synthio-precall-brief.git](https://github.com/abhishekpatil882/synthio-precall-brief.git)
   cd synthio-precall-brief