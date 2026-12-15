import json
import re
from datetime import datetime, timedelta, timezone

BST = timezone(timedelta(hours=6))

SOURCES = [
    "Squawka", "Opta AI", "MatchOutlook", "Tofiko", "Tips.gg",
    "OLBG", "Vitibet", "Forebet", "WinDrawWin", "BettingExpert"
]

ALL_CUP_COMPETITIONS = [
    "EFL Cup",
    "FA Cup",
    "Copa del Rey",
    "Coppa Italia",
    "DFB-Pokal",
    "Coupe de France",
    "KNVB Beker",
    "Taça de Portugal",
    "Scottish Cup",
    "Supercopa de España",
    "Supercoppa Italiana",
    "DFL-Supercup",
    "Trophée des Champions",
    "UEFA Super Cup",
    "Copa Libertadores",
    "Copa Sudamericana",
    "AFC Champions League",
    "FIFA Intercontinental Cup",
    "FIFA Club World Cup"
]

# ১০টা সাইট থেকে পাওয়া ম্যাচ, পিক ও স্কোর এখানে দেবেন (প্রতিদিন আপডেট করতে পারবেন)
RAW_SOURCE_ENTRIES = [
    {
        "source": "Squawka",
        "league": "FA Cup",
        "home": "Arsenal",
        "away": "Brighton",
        "kickoff_bst": "2026-12-15 20:00",
        "category": "single_o15",
        "pick": "Arsenal O1.5",
        "score": 82
    },
    {
        "source": "Opta AI",
        "league": "FA Cup",
        "home": "Arsenal",
        "away": "Brighton",
        "kickoff_bst": "2026-12-15 20:00",
        "category": "single_o15",
        "pick": "Arsenal O1.5",
        "score": 85
    },
    {
        "source": "Forebet",
        "league": "FA Cup",
        "home": "Arsenal",
        "away": "Brighton",
        "kickoff_bst": "2026-12-15 20:00",
        "category": "single_o15",
        "pick": "Arsenal O1.5",
        "score": 79
    },
    {
        "source": "Tips.gg",
        "league": "FA Cup",
        "home": "Arsenal",
        "away": "Brighton",
        "kickoff_bst": "2026-12-15 20:00",
        "category": "single_o15",
        "pick": "Arsenal O1.5",
        "score": 80
    },
    {
        "source": "MatchOutlook",
        "league": "Coppa Italia",
        "home": "Inter Milan",
        "away": "Lazio",
        "kickoff_bst": "2026-12-15 22:45",
        "category": "total_o15",
        "pick": "Match Total O1.5",
        "score": 84
    },
    {
        "source": "Tofiko",
        "league": "Coppa Italia",
        "home": "Inter Milan",
        "away": "Lazio",
        "kickoff_bst": "2026-12-15 22:45",
        "category": "total_o15",
        "pick": "Match Total O1.5",
        "score": 81
    },
    {
        "source": "Vitibet",
        "league": "Coppa Italia",
        "home": "Inter Milan",
        "away": "Lazio",
        "kickoff_bst": "2026-12-15 22:45",
        "category": "total_o15",
        "pick": "Match Total O1.5",
        "score": 78
    },
    {
        "source": "WinDrawWin",
        "league": "DFB-Pokal",
        "home": "Stuttgart",
        "away": "Wolfsburg",
        "kickoff_bst": "2026-12-16 01:45",
        "category": "single_o15",
        "pick": "Stuttgart O1.5",
        "score": 76
    },
    {
        "source": "OLBG",
        "league": "DFB-Pokal",
        "home": "Stuttgart",
        "away": "Wolfsburg",
        "kickoff_bst": "2026-12-16 01:45",
        "category": "single_o15",
        "pick": "Stuttgart O1.5",
        "score": 74
    },
    {
        "source": "BettingExpert",
        "league": "Copa del Rey",
        "home": "Atletico Madrid",
        "away": "Getafe",
        "kickoff_bst": "2026-12-16 02:00",
        "category": "total_o15",
        "pick": "Match Total O1.5",
        "score": 73
    }
]


def parse_score(raw_score):
    if raw_score is None:
        return 0.0
    if isinstance(raw_score, (int, float)):
        return float(raw_score)
    m = re.search(r"(\d+(?:\.\d+)?)", str(raw_score))
    return float(m.group(1)) if m else 0.0


def normalize_key(home: str, away: str, pick: str) -> str:
    h = re.sub(r"\s+", " ", (home or "").strip().lower())
    a = re.sub(r"\s+", " ", (away or "").strip().lower())
    p = re.sub(r"\s+", " ", (pick or "").strip().lower())
    return f"{h}_vs_{a}__{p}"


def build_payload():
    now_bst = datetime.now(BST)
    target_date = now_bst.strftime("%Y-%m-%d")
    start_bst = f"{target_date} 00:00"
    next_day = (now_bst + timedelta(days=1)).strftime("%Y-%m-%d")
    cutoff_bst = f"{next_day} 05:00"

    grouped = {}
    for entry in RAW_SOURCE_ENTRIES:
        kickoff = str(entry.get("kickoff_bst") or "").strip()
        if kickoff and (kickoff < start_bst or kickoff > cutoff_bst):
            continue

        home = (entry.get("home") or "Home Team").strip()
        away = (entry.get("away") or "Away Team").strip()
        pick = (entry.get("pick") or "Match Total O1.5").strip()
        source = (entry.get("source") or "Unknown").strip()
        league = (entry.get("league") or "Cup Competition").strip()
        category = (entry.get("category") or "single_o15").strip()
        score_val = parse_score(entry.get("score"))

        key = normalize_key(home, away, pick)
        if key not in grouped:
            grouped[key] = {
                "league": league,
                "home": home,
                "away": away,
                "kickoff_bst": kickoff or f"{target_date} 20:00",
                "category": category,
                "pick": pick,
                "by_source": {}
            }

        grouped[key]["by_source"][source] = {
            "pick": pick,
            "score": f"{score_val:.0f}%" if score_val > 0 else "Pick",
            "numeric_score": score_val,
            "agree": True
        }

    ranked_items = []
    total_sources = max(len(SOURCES), 1)

    for idx, item in enumerate(grouped.values(), start=1):
        matched_sources = item["by_source"]
        common_count = len(matched_sources)
        scores = [v["numeric_score"] for v in matched_sources.values() if v["numeric_score"] > 0]
        avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0
        max_score = round(max(scores), 1) if scores else 0.0

        # কমন সোর্সের সংখ্যা (প্রতিটি কমন সোর্স = 100 পয়েন্ট) + গড় ও সর্বোচ্চ স্কোরের সমন্বয়
        composite_rank = (common_count * 100.0) + (avg_score * 0.7) + (max_score * 0.3)

        source_preds = {}
        for s in SOURCES:
            if s in matched_sources:
                source_preds[s] = {
                    "pick": matched_sources[s]["pick"],
                    "score": matched_sources[s]["score"],
                    "agree": True
                }
            else:
                source_preds[s] = {
                    "pick": "—",
                    "score": "—",
                    "agree": False
                }

        consensus_pct = round((common_count / total_sources) * 100.0, 1)
        xg_val = round(avg_score / 35.0, 2) if avg_score > 0 else 2.10

        ranked_items.append({
            "composite_rank": composite_rank,
            "common_count": common_count,
            "avg_score": avg_score,
            "max_score": max_score,
            "match_obj": {
                "id": f"cs-{idx}",
                "league": item["league"],
                "home": item["home"],
                "away": item["away"],
                "kickoff_bst": item["kickoff_bst"],
                "category": item["category"],
                "target_team": item["home"] if item["category"] == "single_o15" else "Combined Total",
                "recommended_pick": item["pick"],
                "common_sources_count": common_count,
                "consensus_pct": consensus_pct,
                "avg_score": avg_score,
                "max_score": max_score,
                "xg_target": xg_val,
                "cup_history": {
                    "source": "10-Site Consensus",
                    "tracked_cups_count": len(ALL_CUP_COMPETITIONS),
                    "note": f"Matched in {common_count}/{len(SOURCES)} sources | Avg {avg_score}% | Max {max_score}%"
                },
                "predictions": source_preds
            }
        })

    ranked_items.sort(
        key=lambda x: (x["composite_rank"], x["common_count"], x["max_score"]),
        reverse=True
    )

    matches = [row["match_obj"] for row in ranked_items]

    return {
        "updated_at_bst": now_bst.strftime("%Y-%m-%d %H:%M BST"),
        "target_date": target_date,
        "next_day_cutoff_bst": cutoff_bst,
        "mode": "10_sources_common_highest_score",
        "cup_competitions": ALL_CUP_COMPETITIONS,
        "sources": SOURCES,
        "health_alerts": [],
        "matches": matches
    }


if __name__ == "__main__":
    payload = build_payload()
    with open("matches.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print("Updated matches.json (no API) at", payload["updated_at_bst"])
