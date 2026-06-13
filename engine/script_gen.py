import subprocess
import json
import re
import os
import requests

CONFIG_FILE = "config/ollama_config.json"

def get_ollama_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {"model": "phi3", "timeout": 120}

def generate_script(topic):
    # Try Ollama first
    try:
        return generate_script_ollama(topic)
    except Exception as e:
        print(f"Ollama failed: {e}. Falling back to Groq...")
        return generate_script_groq(topic)

def generate_script_ollama(topic):
    config = get_ollama_config()
    model = config.get("model", "phi3")
    timeout = config.get("timeout", 120)

    prompt = f"""You are a YouTube scriptwriter. Write a 60-second script.
Topic: {topic}
Format: JSON with keys: title, hook, point_1, point_2, point_3, cta
Rules: Hook in first 5 seconds. Simple words. Engaging tone. No profanity."""

    result = subprocess.run(
        ["ollama", "run", model, prompt],
        capture_output=True, text=True, timeout=timeout
    )

    if result.returncode != 0:
        raise RuntimeError(f"Ollama error: {result.stderr}")

    raw = result.stdout
    # Extract JSON block
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        return json.loads(match.group())
    else:
        raise ValueError(f"Failed to parse script JSON from Ollama output: {raw}")

def generate_script_groq(topic):
    GROQ_KEY = os.getenv("GROQ_API_KEY")
    if not GROQ_KEY:
        raise ValueError("GROQ_API_KEY environment variable not set and Ollama failed.")

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {GROQ_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "llama3-8b-8192",
            "messages": [
                {"role": "system", "content": "You write 60-second YouTube scripts. Output valid JSON with keys: title, hook, point_1, point_2, point_3, cta"},
                {"role": "user", "content": f"Topic: {topic}"}
            ],
            "response_format": {"type": "json_object"}
        },
        timeout=30
    )
    response.raise_for_status()
    return json.loads(response.json()["choices"][0]["message"]["content"])
