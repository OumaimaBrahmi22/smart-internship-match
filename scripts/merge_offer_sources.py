
import json
from pathlib import Path


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

RAW_FILE = Path("data/offers/raw_offers.json")
OUTPUT_FILE = Path("data/offers/merged_offers.json")


# --------------------------------------------------
# NORMALIZE JOOBLE OFFERS
# --------------------------------------------------

def normalize_jooble_offer(offer):

    return {
        "id": offer.get("id", offer.get("link", "")),
        "source": "Jooble",
        "title": offer.get("title", ""),
        "company": offer.get("company", ""),
        "location": offer.get("location", ""),
        "snippet": offer.get("snippet", ""),
        "salary": offer.get("salary", ""),
        "link": offer.get("link", ""),
        "updated": offer.get("updated", ""),
        "type": offer.get("type", "")
    }


# --------------------------------------------------
# REMOVE DUPLICATES
# --------------------------------------------------

def remove_duplicates(offers):

    unique_offers = {}

    for offer in offers:
        identifier = offer.get("id") or offer.get("link")

        if identifier and identifier not in unique_offers:
            unique_offers[identifier] = offer

    return list(unique_offers.values())


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    with RAW_FILE.open("r", encoding="utf-8") as file:
        raw_data = json.load(file)

    offers = raw_data.get("offers", [])

    merged_offers = [
        normalize_jooble_offer(offer)
        for offer in offers
    ]

    merged_offers = remove_duplicates(merged_offers)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    output_data = {
        "source": "Jooble",
        "location": raw_data.get("location", "France"),
        "total_offers": len(merged_offers),
        "offers": merged_offers
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output_data, file, ensure_ascii=False, indent=4)

    print(f"Merged offers: {len(merged_offers)}")
    print(f"Output saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
