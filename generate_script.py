
import os
import json
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.8-flash"

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing!")

today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

prompt = """
You are a responsible Bangla Islamic educational
YouTube content writer.

Create one original Islamic educational content package.

Include:
1. A unique Islamic topic.
2. A 45-60 second YouTube Shorts script.
3. A 5-8 minute Long Video script.
4. Scene-by-scene visual prompts.
5. YouTube title and description.
6. Relevant tags.
7. Quran and Hadith references where applicable.

STRICT RULES:
- Never invent Quran verses or Hadith.
- Never invent source references.
- Mark religious references as NEEDS_REVIEW.
- Do not present uncertain historical details as facts.
- Never depict Prophets.
- Use natural, engaging Bangla.
- Create original educational content.

Output in clear Markdown.
"""

url = (
    "https://generativelanguage.googleapis.com/"
    f"v1beta/models/{MODEL}:generateContent"
    f"?key={API_KEY}"
)

payload = {
    "contents": [{
        "parts": [{"text": prompt}]
    }],
    "generationConfig": {
        "maxOutputTokens": 6000
    }
}

data = json.dumps(payload).encode("utf-8")

for attempt in range(1, 6):
    try:
        print(f"Gemini request attempt {attempt}/5")

        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        text = result["candidates"][0]["content"]["parts"][0]["text"]

        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)

        output_file = output_dir / f"islamic_script_{today}.md"
        output_file.write_text(text, encoding="utf-8")

        print("SUCCESS: Islamic script generated!")
        print(f"Saved: {output_file}")
        break

    except urllib.error.HTTPError as error:
        error_body = error.read().decode("utf-8", errors="replace")
        print(f"HTTP Error: {error.code}")
        print(error_body[:2000])

        if error.code not in (429, 500, 502, 503, 504):
            raise

        if attempt == 5:
            raise RuntimeError("Gemini unavailable after 5 attempts")

    except (urllib.error.URLError, TimeoutError) as error:
        print("Connection error:", error)

        if attempt == 5:
            raise

    if attempt < 5:
        wait = attempt * 15
        print(f"Retrying in {wait} seconds...")
        time.sleep(wait)
