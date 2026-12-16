# 🧬 Bioinformatics Assistant (`Bioinformaticsbot`)

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Groq](https://img.shields.io/badge/Powered%20by-Groq-F55036)](https://groq.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An interactive Streamlit chatbot powered by the [Groq](https://groq.com/) API for bioinformatics, computational biology, genomics, proteomics, and biomedical research questions.

---

## Features

- **Streaming Chat Interface** — Multi-turn conversation with live token streaming via Groq's chat completions API.
- **Dynamic Model Discovery** — Automatically queries available chat-capable Groq models (prioritizing `openai/gpt-oss-120b`, `qwen/qwen3.8-27b`, `openai/gpt-oss-20b`, and `allam-2-7b`) while excluding non-chat audio/guard models.
- **Flexible API Key Handling** — Reads `GROQ_API_KEY` securely from Streamlit Secrets (`st.secrets`), environment variables (`os.environ`), or an interactive password field in the sidebar.
- **Customizable Generation Controls** — Adjust model selection, temperature, max output tokens, and the system prompt directly from the sidebar, or start with built-in bioinformatics example prompts.
- **CLI Script Included** — Includes `bio.py` for quick command-line testing against the Groq API.

---

## Project Structure

```text
Bioinformaticsbot/
├── app.py                     # Main Streamlit web application (entry point for deployment)
├── bio.py                     # Standalone CLI script for quick Groq API checks
├── render.yaml                # Render Blueprint configuration (build/start/health check)
├── requirements.txt           # Python dependencies (streamlit, groq)
├── .streamlit/
│   └── config.toml            # Headless server configuration for cloud hosting
├── .gitignore                 # Ignores virtualenvs, caches, and .streamlit/secrets.toml
└── LICENSE                    # MIT License
```

---

## Quickstart (Local)

### 1. Clone the repository

```bash
git clone https://github.com/Ashish11828/Bioinformaticsbot.git
cd Bioinformaticsbot
```

### 2. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure your Groq API key

Get an API key from the [Groq Console](https://console.groq.com/keys), then supply it using **any one** of these methods:

- **Option A — Environment variable (recommended for local dev & Render):**
  ```bash
  export GROQ_API_KEY="your_groq_api_key"
  ```
  On Windows PowerShell:
  ```powershell
  $env:GROQ_API_KEY="your_groq_api_key"
  ```

- **Option B — Streamlit local secrets file:**
  Create `.streamlit/secrets.toml` (already gitignored):
  ```toml
  GROQ_API_KEY = "your_groq_api_key"
  ```

- **Option C — Sidebar input:**
  Launch the app without setting any environment variable and enter your API key in the sidebar password input.

### 4. Run the app

```bash
streamlit run app.py
```

Or run the standalone CLI script:

```bash
python bio.py
```

---

## Deploy on Render

### Option A — Blueprint (`render.yaml`, recommended)

1. Go to [dashboard.render.com](https://dashboard.render.com) → **New +** → **Blueprint**.
2. Connect `Ashish11828/Bioinformaticsbot` (`main` branch).
3. Render automatically loads `render.yaml` and prompts you for `GROQ_API_KEY`.
4. Enter your Groq API key and click **Apply**.

### Option B — Existing / Manual Web Service

If you are redeploying an existing Render Web Service, verify these settings in your service's **Settings** and **Environment** tabs:

- **Runtime:** `Python 3`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:**
  ```bash
  streamlit run app.py --server.port=${PORT:-10000} --server.address=0.0.0.0 --server.headless=true
  ```
- **Health Check Path:** `/_stcore/health`
- **Environment Variable:** `GROQ_API_KEY` = your Groq API key

Then click **Manual Deploy → Deploy latest commit**.

---

## Deploy on Streamlit Community Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io) and select **Create app** → **Deploy a public app from GitHub**.
2. Configure the deployment settings:
   - **Repository:** `Ashish11828/Bioinformaticsbot`
   - **Branch:** `main`
   - **Main file path:** `app.py`
3. Open **Advanced settings** → **Secrets** and add:
   ```toml
   GROQ_API_KEY = "your_groq_api_key"
   ```
4. Click **Deploy**.

---

## Configuration & Key Precedence

`app.py` resolves your Groq API key in the following order:

1. **Sidebar password input** (if provided, overrides server-side config for that session)
2. **Environment variable** (`os.environ["GROQ_API_KEY"]` — used on Render and local shells)
3. **Streamlit Secrets** (`st.secrets["GROQ_API_KEY"]` — used on Streamlit Community Cloud)

> **Security note:** Never hardcode API keys in source files or commit `.streamlit/secrets.toml` to version control.

---

## Disclaimer

This application is intended for bioinformatics education and research assistance only. It is not a medical device and should not be used for clinical diagnosis or treatment decisions.

---

## License

Licensed under the [MIT License](LICENSE).
