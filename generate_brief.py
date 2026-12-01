import asyncio
import json
import os
from dotenv import load_dotenv
from groq import Groq
import edge_tts

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_brief_script(hcp_data: dict) -> str:
    system_prompt = """
    You are Jarvis, an elite pharmaceutical field-sales strategist.
    Convert messy CRM notes and doctor profiles into a tight, 60-second spoken pre-call audio briefing.
    
    Rules:
    - Write strictly for spoken audio (no bullet points, no markdown, no asterisks, no headers).
    - Use short, punchy sentences and natural pauses (commas and periods) so it sounds human when read aloud.
    - Structure: 1) Quick vibe check on the doctor, 2) The exact opening hook tying their recent publication to the target product, 3) One objection/pain point to address immediately.
    - Keep it under 140 words.
    """

    user_prompt = f"Generate the pre-call audio briefing for this HCP:\n{json.dumps(hcp_data, indent=2)}"

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.4,
    )
    return response.choices[0].message.content.strip()

async def text_to_speech(text: str, output_file: str):
    # en-US-AndrewNeural is a crisp, natural-sounding strategist voice
    communicate = edge_tts.Communicate(text, voice="en-US-AndrewNeural", rate="+5%")
    await communicate.save(output_file)

async def main():
    with open("hcp_data.json", "r") as f:
        hcp_data = json.load(f)

    print("🧠 Synthesizing pre-call strategy...")
    script = generate_brief_script(hcp_data)
    print("\n--- GENERATED SCRIPT ---\n")
    print(script)
    print("\n------------------------\n")

    output_mp3 = f"brief_{hcp_data['hcp_id']}.mp3"
    print(f"🎙️ Generating offline audio brief: {output_mp3}...")
    await text_to_speech(script, output_mp3)
    print(f"✅ Done! Play {output_mp3} to hear your briefing.")

if __name__ == "__main__":
    asyncio.run(main())