# AI Voiceover & Narration Tool

Turn ideas or scripts into studio-quality narration using GPT-4 for script expansion and ElevenLabs for text-to-speech. Built with Streamlit.

- Input: Paste a short idea (auto-expanded to a 120–200 word script) or paste a full script as-is.
- Controls: Pick from 3 high-quality voices and adjust stability/similarity/style for delivery.
- Output: Embedded audio player + download as MP3.
- Bonus: Suggested royalty-free background music (searchable on YouTube Audio Library, Pixabay, etc.).

## Tech Stack

- Python, Streamlit
- OpenAI API (GPT-4 family)
- ElevenLabs TTS API
- requests, python-dotenv

---

## Project Structure

    ai-voiceover-narration-tool/
    ├── app.py
    ├── requirements.txt
    ├── prompts/
    │   └── narration_prompt.txt
    ├── .env.example
    └── README.md

---

## Setup (Local)

If you prefer to deploy only on Streamlit Cloud, you can skip local setup and jump to “Deploy to Streamlit Cloud”.

### 1) Python environment

Windows (PowerShell)

    py -3 -m venv .venv
    .\.venv\Scripts\Activate

macOS/Linux

    python3 -m venv .venv
    source .venv/bin/activate

### 2) Install dependencies

    pip install --upgrade pip
    pip install -r requirements.txt

### 3) API keys (local options)

Option A: Use a local .env (not committed)

    OPENAI_API_KEY=sk-...
    ELEVENLABS_API_KEY=...

Option B: Set OS environment variables instead of a .env.

### 4) Run locally

    streamlit run app.py

Open the URL shown (usually http://localhost:8501).

---

## Deploy to Streamlit Cloud

1. Push this folder to a new GitHub repository.
2. In Streamlit Cloud: “New app” → connect your repo → select app.py.
3. Settings → Secrets and add:

    OPENAI_API_KEY = your-openai-key
    ELEVENLABS_API_KEY = your-elevenlabs-key

4. Deploy. The app will read keys from Secrets automatically.

---

## Usage

1) Short idea (expanded)
- Keep “Content type” on “Short idea (expand with GPT-4)”.
- Paste something like: A 30-second intro persuading small businesses to adopt AI assistants for support.
- Choose a voice and delivery settings.
- Click “Create Voiceover”.
- Listen and download MP3.

2) Full script (as-is)
- Switch “Content type” to “Full script (use as-is)”.
- Paste your narration script.
- Choose voice and delivery settings → “Create Voiceover”.

### Included Voices

- Rachel – Neutral, clear (female)
- Antoni – Neutral, warm (male)
- Bella – Expressive, engaging (female)

These cover neutral corporate narration and a more expressive option without overwhelming the user.

---

## Example Prompts

Short idea (expanded)

    A 25–35 second opener that explains how AI assistants reduce response times and raise customer satisfaction for small businesses.

Full script (as-is)

    Today, customers expect answers in minutes, not days. In this short explainer, we’ll show you how AI assistants help small teams deliver fast, consistent support…

---

## Notes

- ElevenLabs’ standard REST API does not expose a direct “speed” parameter. Pace can be influenced via style, stability, and how the script is written (shorter sentences, punctuation).
- If idea expansion is selected, the app requires OPENAI_API_KEY. If using full script mode only, OpenAI is not required.

---

## Troubleshooting

- Missing OPENAI_API_KEY: Add it to Streamlit Secrets (or local .env) if you want idea expansion.
- Missing ELEVENLABS_API_KEY: Add it to Streamlit Secrets — required for TTS.
- ElevenLabs error 401/403: Check the API key and account limits.
- Timeouts: Try again or shorten the script.

---

## Future Improvements

- Custom voice option to paste any ElevenLabs Voice ID.
- Optional background music mix: auto-select a royalty-free track and mix under narration.
- Batch mode: generate multiple cuts in one click.
- Project save/load: keep scripts and audio in a session archive for download as a ZIP.
- Direct export to WAV and additional MP3 bitrates.

---

## License

MIT
