
import csv, json, os, time

def load_profile(path="data/profile/my_skills.csv"):
    profile = {}
    with open(path, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            profile[row["skill"]] = {
                "level": int(row["level"]),
                "evidence": row["evidence"]
            }
    return profile


def score_offer(profile, required_skills):
    # Normalize skill names to avoid capitalization mismatches
    normalized_profile = {
        skill.strip().casefold(): skill
        for skill in profile
    }

    matched = []
    gaps = []

    for skill in required_skills:
        normalized_skill = skill.strip().casefold()

        if normalized_skill in normalized_profile:
            matched.append(normalized_profile[normalized_skill])
        else:
            gaps.append(skill)

    total = len(required_skills)

    if total == 0:
        coverage = 0
        score = 0
    else:
        coverage = len(matched) / total

        if matched:
            average_level = sum(
                profile[normalized_profile[s.strip().casefold()]]["level"]
                for s in matched
            ) / len(matched)
        else:
            average_level = 0

        score = coverage * (average_level / 5) * 100

    return {
        "score": round(score, 2),
        "coverage": round(coverage, 3),
        "matched": matched,
        "gaps": gaps
    }


def build_output(results, profile):
    gap_counts = {}
    matched_counts = {}

    for r in results:
        for g in r["gaps"]:
            gap_counts[g] = gap_counts.get(g, 0) + 1

        for s in r["matched"]:
            matched_counts[s] = matched_counts.get(s, 0) + 1

    top_gaps = sorted(
        gap_counts.items(),
        key=lambda kv: kv[1],
        reverse=True
    )[:10]

    top_matched = sorted(
        matched_counts.items(),
        key=lambda kv: kv[1],
        reverse=True
    )[:10]

    n_with_comp = sum(
        1 for r in results if r.get("compensation_mentioned")
    )

    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "n_offers": len(results),
        "offers": results,
        "top_skill_gaps": [
            {"skill": s, "count": c} for s, c in top_gaps
        ],
        "top_matched_skills": [
            {
                "skill": s,
                "count": c,
                "level": profile[s]["level"]
            }
            for s, c in top_matched
        ],
        "n_offers_with_compensation": n_with_comp
    }


def main():
    profile = load_profile()

    with open("data/offers/structured_offers.json", encoding="utf-8") as f:
        data = json.load(f)

    results = []

    for offer in data["offers"]:
        m = score_offer(profile, offer["required_skills"])
        results.append({**offer, **m})

    results.sort(key=lambda r: r["score"], reverse=True)

    for r in results:
        print(
            f"  {r['score']:.3f}  {r['title']} @ {r['company']} "
            f"({r['source']}, coverage {r['coverage']:.0%}, gaps: {r['gaps']})"
        )

    os.makedirs("data/offers", exist_ok=True)

    with open("data/offers/matches_all_local.json", "w", encoding="utf-8") as f:
        json.dump(
            build_output(results, profile),
            f,
            indent=2,
            ensure_ascii=False
        )

    print(
        f"Wrote data/offers/matches_all_local.json "
        f"({len(results)} offers)"
    )

    public_results = [
        r for r in results if r.get("publishable", False)
    ]

    os.makedirs("docs/data", exist_ok=True)

    with open("docs/data/matches.json", "w", encoding="utf-8") as f:
        json.dump(
            build_output(public_results, profile),
            f,
            indent=2,
            ensure_ascii=False
        )

    print(
        f"Wrote docs/data/matches.json "
        f"({len(public_results)} of {len(results)} offers)"
    )


if __name__ == "__main__":
    main()

