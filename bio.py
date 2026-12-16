# importing the Groq for the api call
import os
from groq import Groq
import streamlit as st

st.title("Bionformatics info")
st.write("This LLM will use for the medical reseach and medicine ")

# creating a function for the api
def main():
  api_key = os.environ.get("GROQ_API_KEY")
  if not api_key:
    raise RuntimeError("GROQ_API_KEY environment variable is not set.")

  client = Groq(api_key=api_key)

  # Dynamically list and select an available model
  try:
    models = client.models.list()
    available_models = [
      m.id for m in models.data
      if not any(kw in m.id.lower() for kw in ("whisper", "guard", "orpheus", "tts"))
    ]
    print(f"Available models: {available_models}")
  except Exception as e:
    print(f"Failed to list models: {e}")
    available_models = ["openai/gpt-oss-120b"]

  prompt = "Bioinformatics is the form of Computational Biology"

  for model_name in available_models:
    try:
      print(f"Trying model: {model_name}...")
      response = client.chat.completions.create(
        model=model_name,
        messages=[
          {
            "role": "system",
            "content": "You are a helpful assistant"
          },
          {
            "role": "user",
            "content": prompt
          }
        ],
        temperature=0.3,
        max_tokens=300
      )
      print(f"Successfully retrieved response from: {model_name}\n")
      print(response.choices[0].message.content)
      break
    except Exception as e:
      print(f"Model {model_name} failed: {e}\n")

if __name__ == "__main__":
    main()
