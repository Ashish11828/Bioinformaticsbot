from __future__ import annotations

import hashlib
import os

import streamlit as st
from groq import Groq

PREFERRED_MODELS = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "allam-2-7b",
]

DEFAULT_MODELS = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
    "allam-2-7b",
]

EXCLUDED_MODEL_KEYWORDS = (
    "whisper",
    "guard",
    "tts",
    "playai",
    "safeguard",
    "orpheus",
)

DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful bioinformatics and computational biology research assistant. "
    "Provide clear, accurate, and well-structured explanations for topics in genomics, "
    "proteomics, sequence analysis, structural biology, and biomedical research."
)

EXAMPLE_PROMPTS = [
    "Compare BLAST and Bowtie2 for sequence alignment and when to use each.",
    "Outline a standard bulk RNA-seq differential gene expression pipeline.",
    "How does AlphaFold predict 3D protein structure from amino acid sequences?",
]


def get_configured_api_key() -> tuple[str | None, str | None]:
    """Return (api_key, source) from environment variables or Streamlit secrets."""
    env_key = os.environ.get("GROQ_API_KEY")
    if env_key and env_key.strip():
        return env_key.strip(), "environment variable"

    try:
        secret_key = st.secrets.get("GROQ_API_KEY")
        if secret_key and str(secret_key).strip():
            return str(secret_key).strip(), "Streamlit secrets"
    except Exception:
        pass

    return None, None


def fetch_available_models(api_key: str) -> list[str]:
    """Fetch available chat-capable Groq models, falling back to defaults on error."""
    try:
        client = Groq(api_key=api_key)
        response = client.models.list()
        models = sorted(
            m.id
            for m in response.data
            if not any(kw in m.id.lower() for kw in EXCLUDED_MODEL_KEYWORDS)
        )
        if not models:
            return DEFAULT_MODELS.copy()
        prioritized = [m for m in PREFERRED_MODELS if m in models]
        remaining = [m for m in models if m not in prioritized]
        return prioritized + remaining
    except Exception:
        return DEFAULT_MODELS.copy()


def stream_groq_response(
    client: Groq,
    model: str,
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
):
    """Yield text chunks from Groq's streaming chat completion API."""
    stream = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
    )
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


def main() -> None:
    st.set_page_config(
        page_title="Bioinformatics Assistant",
        page_icon="🧬",
        layout="wide",
    )

    st.title("🧬 Bioinformatics Assistant")
    st.caption(
        "LLM-powered assistant for bioinformatics, computational biology, and medical research."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    configured_key, key_source = get_configured_api_key()

    with st.sidebar:
        st.header("Configuration")

        if configured_key:
            st.success(f"GROQ_API_KEY loaded from {key_source}.")
            sidebar_key = st.text_input(
                "Override Groq API Key (optional)",
                type="password",
                placeholder="gsk_...",
                help="Leave blank to use the configured GROQ_API_KEY.",
            )
        else:
            sidebar_key = st.text_input(
                "Groq API Key",
                type="password",
                placeholder="gsk_...",
                help=(
                    "Enter your Groq API key here, or set GROQ_API_KEY in "
                    "Streamlit Secrets or environment variables."
                ),
            )

        api_key = (
            sidebar_key.strip()
            if sidebar_key and sidebar_key.strip()
            else configured_key
        )

        if api_key:
            key_fingerprint = hashlib.sha256(api_key.encode("utf-8")).hexdigest()
            if st.session_state.get("_models_key_hash") != key_fingerprint:
                st.session_state._models_cache = fetch_available_models(api_key)
                st.session_state._models_key_hash = key_fingerprint
            model_options = st.session_state.get("_models_cache", DEFAULT_MODELS)
        else:
            model_options = DEFAULT_MODELS

        selected_model = st.selectbox("Model", options=model_options, index=0)
        temperature = st.slider(
            "Temperature", min_value=0.0, max_value=1.0, value=0.3, step=0.05
        )
        max_tokens = st.slider(
            "Max tokens", min_value=128, max_value=4096, value=1024, step=128
        )
        system_prompt = st.text_area(
            "System prompt", value=DEFAULT_SYSTEM_PROMPT, height=140
        )

        if st.button("Clear conversation", width="stretch"):
            st.session_state.messages = []
            st.rerun()

    if not api_key:
        st.info(
            "Enter your Groq API key in the sidebar (or configure `GROQ_API_KEY` in "
            "Streamlit Secrets / environment variables) to start chatting."
        )

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    pending_prompt = st.session_state.pop("pending_prompt", None)
    user_prompt = st.chat_input(
        "Ask a bioinformatics or medical research question...",
        disabled=not bool(api_key),
    )
    prompt = user_prompt or pending_prompt

    if not st.session_state.messages and not prompt and api_key:
        st.markdown("**Try an example:**")
        cols = st.columns(len(EXAMPLE_PROMPTS))
        for col, example in zip(cols, EXAMPLE_PROMPTS):
            if col.button(example, width="stretch"):
                st.session_state.pending_prompt = example
                st.rerun()

    if prompt and api_key:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        api_messages = [
            {"role": "system", "content": system_prompt.strip() or DEFAULT_SYSTEM_PROMPT}
        ]
        api_messages.extend(st.session_state.messages)

        with st.chat_message("assistant"):
            try:
                client = Groq(api_key=api_key)
                reply = st.write_stream(
                    stream_groq_response(
                        client=client,
                        model=selected_model,
                        messages=api_messages,
                        temperature=temperature,
                        max_tokens=max_tokens,
                    )
                )
                if not isinstance(reply, str):
                    reply = str(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as exc:
                st.error(f"Groq API request failed: {exc}")
                st.session_state.messages.pop()


if __name__ == "__main__":
    main()
