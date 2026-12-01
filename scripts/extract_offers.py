
import json
import os
import time
import requests

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "qwen3:8b"

INPUT_FILE = "data/offers/merged_offers.json"
OUTPUT_FILE = "data/offers/structured_offers.json"


# --------------------------------------------------
# EXTRACTION PROMPT
# --------------------------------------------------

def extract_offer(offer):

    prompt = f"""
You are an expert recruitment analyst.

Analyze this internship offer and extract the requested information.

Title: {offer.get("title", "")}
Company: {offer.get("company", "")}
Location: {offer.get("location", "")}
Description: {offer.get("snippet", "")}

Return ONLY valid JSON with this exact structure:

{{
    "required_skills": [],
    "responsibilities": [],
    "experience_required": "",
    "compensation_mentioned": ""
}}

Rules:
- Extract only information explicitly mentioned or clearly required.
- Do not invent skills, responsibilities or requirements.
- Use English.
- Use empty lists or empty strings when information is unavailable.
- Do not extract the title, company or location.
"""

    return prompt


# --------------------------------------------------
# CALL OLLAMA
# --------------------------------------------------

def call_ollama(prompt, retries=3, backoff=5):

    for attempt in range(retries):

        try:
            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "prompt": prompt,
                    "format": "json",
                    "stream": False
                },
                proxies={"http": None, "https": None},
                timeout=(10, 120)
            )

            response.raise_for_status()

            result = response.json()
            return json.loads(result.get("response", "{}"))

        except (requests.RequestException, json.JSONDecodeError) as error:

            print(f"Ollama attempt {attempt + 1}/{retries} failed: {error}")

            if attempt < retries - 1:
                time.sleep(backoff)

    return {
        "required_skills": [],
        "responsibilities": [],
        "experience_required": "",
        "compensation_mentioned": ""
    }


# --------------------------------------------------
# PROCESS OFFERS
# --------------------------------------------------

def main():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        raw_data = json.load(file)

    offers = raw_data.get("offers", [])

    print(f"Loaded {len(offers)} Jooble offers.")

    structured_offers = []

    for index, offer in enumerate(offers, start=1):

        print(f"Processing offer {index}/{len(offers)}")

        prompt = extract_offer(offer)
        extracted = call_ollama(prompt)

        structured_offer = {
            "id": offer.get("id", offer.get("link", "")),
            "source": "Jooble",
            "title": offer.get("title", ""),
            "company": offer.get("company", ""),
            "location": offer.get("location", ""),
            "is_apprenticeship": False,
            "accessible_disability": False,
            "publishable": False,
            "required_skills": extracted.get("required_skills", []),
            "responsibilities": extracted.get("responsibilities", []),
            "experience_required": extracted.get("experience_required", ""),
            "compensation_mentioned": extracted.get("compensation_mentioned", "")
        }

        structured_offers.append(structured_offer)

    output_data = {
        "source": "Jooble",
        "model": MODEL,
        "total_offers": len(structured_offers),
        "offers": structured_offers
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(output_data, file, ensure_ascii=False, indent=4)

    print(f"\nExtraction completed: {len(structured_offers)} offers.")
    print(f"Output saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
