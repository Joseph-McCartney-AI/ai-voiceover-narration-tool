import io
import os
import json
import textwrap
from pathlib import Path

import streamlit as st
import requests

# Optional: load local .env if you ever run this outside Streamlit Cloud
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

# ---------------------------
# Page config
# ---------------------------
st.set_page_config(
    page_title="AI Voiceover & Narration Tool",
    layout="centered"
)

# ---------------------------
# Secrets / env helpers
# ---------------------------
def get_secret(name: str, default: str = "") -> str:
    """Prefer Streamlit secrets; fall back to environment variables."""
    try:
        val = st.secrets.get(name, None)  # Works on Streamlit Cloud
        if val:
            return val
    except Exception:
        pass
    return os.getenv(name, default)

OPENAI_API_KEY = get_secret("OPENAI_API_KEY")
ELEVENLABS_API_KEY = get_secret("ELEVENLABS_API_KEY")

# ---------------------------
# Prompt loading
# ---------------------------
PROMPT_PATH = Path(__file__).parent / "prompts" / "narration_prompt.txt"
DEFAULT_EXPANSION_PROMPT = (
    "You are an expert scriptwriter. Expand the user's short idea into a clear, "
    "professional narration script (120–200 words) suitable for being read aloud."
)

def load_narration_prompt() -> str:
    try:
        return PROMPT_PATH.read_text(encoding="utf-8").strip()
    except Exception:
        return DEFAULT_EXPANSION_PROMPT

NARRATION_PROMPT = load_narration_prompt()

# ---------------------------
# OpenAI (chat) using openai==0.28.0
# ---------------------------
def expand_idea_with_openai(idea_text: str) -> str:
    """Expand a short idea into a 120–200 word narration script."""
    if not OPENAI_API_KEY:
        raise RuntimeError("Missing OPENAI_API_KEY. Add it in Streamlit Secrets.")
    import openai
    openai.api_key = OPENAI_API_KEY

    try:
        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini",  # fast & cost-efficient; change to gpt-4o if you prefer
            messages=[
                {"role": "system", "content": NARRATION_PROMPT},
                {"role": "user", "content": idea_text.strip()},
            ],
            temperature=0.7,
            max_tokens=450,
            n=1,
        )
        return resp["choices"][0]["message"]["content"].strip()
    except Exception as e:
        raise RuntimeError(f"OpenAI error: {e}")

# ---------------------------
# ElevenLabs TTS
# ---------------------------
ELEVEN_TTS_URL = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

# Small, high-quality default set for instant demo
DEFAULT_VOICES = {
    "Rachel – Neutral, clear (female)": "21m00Tcm4TlvDq8ikWAM",
    "Antoni – Neutral, warm (male)": "ErXwobaYiN019PkySvjV",
    "Bella – Expressive, engaging (female)": "AZnzlk1XvdvUeBnXmlld"
}

def synthesize_with_elevenlabs(
    text: str,
    voice_id: str,
    stability: float = 0.5,
    similarity_boost: float = 0.75,
    style: float = 0.35,
    use_speaker_boost: bool = True,
    model_id: str = "eleven_multilingual_v2",
    audio_format: str = "mp3_44100_128"
) -> bytes:
    """Return MP3 bytes from ElevenLabs TTS."""
    if not ELEVENLABS_API_KEY:
        raise RuntimeError("Missing ELEVENLABS_API_KEY. Add it in Streamlit Secrets.")

    url = ELEVEN_TTS_URL.format(voice_id=voice_id)
    headers = {
        "xi-api-key": ELEVENLABS_API_KEY,
        "accept": "audio/mpeg",
        "Content-Type": "application/json",
    }
    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": float(stability),
            "similarity_boost": float(similarity_boost),
            "style": float(style),
            "use_speaker_boost": bool(use_speaker_boost)
        },
        "output_format": audio_format
    }

    try:
        r = requests.post(url, headers=headers, data=json.dumps(payload), timeout=120)
        if r.status_code != 200:
            try:
                err = r.json()
            except Exception:
                err = r.text
            raise RuntimeError(f"ElevenLabs API error ({r.status_code}): {err}")
        return r.content
    except requests.RequestException as e:
        raise RuntimeError(f"Network error calling ElevenLabs: {e}")

# ---------------------------
# Utilities
# ---------------------------
def word_count(s: str) -> int:
    return len([w for w in s.strip().split() if w])

def suggest_background_music(tone: str) -> str:
    """Lightweight guidance users can search on royalty-free libraries."""
    t = (tone or "").lower()
    if "warm" in t or "friendly" in t:
        return "Acoustic folk / warm piano bed, ~90–110 BPM (search: 'gentle acoustic background')."
    if "bold" in t or "confident" in t:
        return "Cinematic percussion + strings, ~100–120 BPM (search: 'cinematic motivational background')."
    if "calm" in t or "informative" in t:
        return "Ambient pads + light marimba, ~70–90 BPM (search: 'ambient corporate background')."
    if "energetic" in t or "promo" in t:
        return "Upbeat electronic / pop, ~120–128 BPM (search: 'upbeat corporate pop')."
    return "Neutral corporate bed (light guitar + piano), ~100 BPM (search: 'corporate background')."

# ---------------------------
# UI
# ---------------------------
st.title("AI Voiceover & Narration Tool")
st.caption("Type a short idea or paste a full script. Get studio-style narration via GPT-4 + ElevenLabs.")

# Input
st.subheader("Input")
user_text = st.text_area(
    "Paste a short idea or a full narration script:",
    height=200,
    placeholder=(
        "Example (short idea):\n"
        "A 30-second intro explaining why small businesses should adopt AI assistants for customer support.\n\n"
        "— or —\n\n"
        "Example (full script):\n"
        "[Paste your complete narration here…]"
    )
)

# Auto-detect idea vs script; allow override
auto_is_idea = word_count(user_text) < 40 if user_text.strip() else True
mode = st.radio(
    "Content type",
    options=["Short idea (expand with GPT-4)", "Full script (use as-is)"],
    index=0 if auto_is_idea else 1,
    help="If your text is brief (< 40 words), it's treated as an idea and expanded. You can override."
)

# Tone hint for both expansion guidance and music suggestion
tone_hint = st.selectbox(
    "Desired tone",
    options=["Confident & professional", "Warm & friendly", "Calm & informative", "Energetic & promotional"],
    index=0
)

st.markdown("---")
st.subheader("Voice & Delivery")

# Voices (no custom option for simplicity)
voice_choice = st.selectbox(
    "Voice",
    options=list(DEFAULT_VOICES.keys()),
    index=0,
    help="Choose a narration voice."
)
voice_id = DEFAULT_VOICES[voice_choice]

# Delivery controls
stability = st.slider("Stability", 0.0, 1.0, 0.5, 0.05, help="Higher = more consistent delivery, lower = more variation.")
similarity_boost = st.slider("Similarity Boost", 0.0, 1.0, 0.75, 0.05, help="Higher = closer to source voice timbre.")
style = st.slider("Style (expressiveness)", 0.0, 1.0, 0.35, 0.05, help="Higher = more expressive/animated delivery.")
use_speaker_boost = st.checkbox("Use speaker boost", value=True)

st.markdown("---")
st.subheader("Generate")

make_audio = st.button("Create Voiceover")

# Output placeholders
script_placeholder = st.empty()
audio_placeholder = st.empty()
download_placeholder = st.empty()
music_placeholder = st.empty()

def get_final_script(input_text: str, mode_label: str, tone_hint: str) -> str:
    txt = (input_text or "").strip()
    if not txt:
        raise ValueError("Please paste an idea or a full script first.")
    if "Short idea" in mode_label:
        idea = f"{txt}\n\nTone hint: {tone_hint}"
        return expand_idea_with_openai(idea)
    return txt

if make_audio:
    try:
        # Key checks
        if "Short idea" in mode and not OPENAI_API_KEY:
            st.error("OPENAI_API_KEY is missing. Add it in Streamlit Secrets to enable idea expansion.")
            st.stop()
        if not ELEVENLABS_API_KEY:
            st.error("ELEVENLABS_API_KEY is missing. Add it in Streamlit Secrets to enable speech synthesis.")
            st.stop()

        # Prepare script
        with st.spinner("Preparing narration script..."):
            final_script = get_final_script(user_text, mode, tone_hint)

        # Show script to user
        script_placeholder.markdown("**Final narration script:**")
        script_placeholder.code(textwrap.fill(final_script, width=100), language="markdown")

        # TTS
        with st.spinner("Generating voiceover (ElevenLabs)..."):
            mp3_bytes = synthesize_with_elevenlabs(
                text=final_script,
                voice_id=voice_id,
                stability=stability,
                similarity_boost=similarity_boost,
                style=style,
                use_speaker_boost=use_speaker_boost,
                model_id="eleven_multilingual_v2",
                audio_format="mp3_44100_128"
            )

        # Audio + download
        audio_placeholder.audio(mp3_bytes, format="audio/mp3")
        download_placeholder.download_button(
            label="Download voiceover.mp3",
            data=mp3_bytes,
            file_name="voiceover.mp3",
            mime="audio/mpeg"
        )

        # Music suggestion
        music_suggestion = suggest_background_music(tone_hint)
        music_placeholder.markdown(f"**Background music suggestion:** {music_suggestion}")

    except ValueError as ve:
        st.error(str(ve))
    except RuntimeError as re:
        st.error(str(re))
    except Exception as e:
        st.error(f"Unexpected error: {e}")

