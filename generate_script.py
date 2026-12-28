
import os
import json
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing!")

today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

prompt = """
You are a responsible Bangla Islamic educational
YouTube content writer.

Create one original Islamic educational content package.

Include:
1. A unique topic.
2. A 45-60 second YouTube Shorts script.
3. A 5-8 minute Long Video script.
4. Scene-by-scene visual prompts.
5. YouTube title and description.
6. Relevant tags.
7. Quran and Hadith references where applicable.

STRICT RULES:
- Never invent Quran verses or Hadith.
- Never invent source references or authenticity grades.
- Distinguish verified references from unverified claims.
- Mark all religious references as NEEDS_REVIEW.
- Do not present AI-generated historical details as facts.
- Never depict Prophets.
- Use natural, engaging Bangla.
- Create original and educational content.

Output in clear Markdown.
"""

url = (
    f"https://generativelanguage.googleapis.com/"
    f"v1beta/models/{MODEL}:generateContent"
    f"?key={API_KEY}"
)

payload = {
    "contents": [{
        "parts": [{"text": prompt}]
    }]
}

request = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST"
)

try:
    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))

    text = result["candidates"][0]["content"]["parts"][0]["text"]

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / f"islamic_script_{today}.md"
    output_file.write_text(text, encoding="utf-8")

    print("SUCCESS: Islamic script generated!")
    print(f"Saved: {output_file}")

except urllib.error.HTTPError as error:
    print("Gemini API Error:", error.code)
    print(error.read().decode("utf-8"))
    raise
except Exception as error:
    print("Generation failed:", str(error))
    raise
