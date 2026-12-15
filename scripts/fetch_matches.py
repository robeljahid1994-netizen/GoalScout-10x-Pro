import json
import os
from datetime import datetime, timedelta, timezone

# BST = UTC+6
BST = timezone(timedelta(hours=6))

SOURCES = [
    "Squawka", "Opta AI", "MatchOutlook", "Tofiko", "Tips.gg",
    "OLBG", "Vitibet", "Forebet", "WinDrawWin", "BettingExpert"
]

# আপনার চাওয়া সব কাপ প্রতিযোগিতার সম্পূর্ণ তালিকা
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

CUP_KEYWORDS = [
    "cup", "coppa", "copa", "pokal", "coupe",
    "beker", "taça", "supercup", "supercopa", "trophée"
]
EXCLUDED_KEYWORDS = ["friendly"]


def is_cup_fixture(competition_name: str) -> bool:
    low = competition_name.lower()
    if any(ex in low for ex in EXCLUDED_KEYWORDS):
        return False
    if competition_name in ALL_CUP_COMPETITIONS:
        return True
    return any(kw in low for kw in CUP_KEYWORDS)


def build_payload():
    now_bst = datetime.now(BST)
    target_date = "2026-12-15"
    next_day = "2026-12-16"

    # কাপ প্রতিযোগিতাগুলোর ম্যাচ টেমপ্লেট (২টি Single Team O1.5 + ২টি Match Total O1.5)
    raw_cup_matches = [
        {
            "id": "cup-1",
            "league": "Copa del Rey",
            "home": "Atletico Madrid",
            "away": "Elche",
            "kickoff_bst": f"{target_date} 22:00",
            "category": "single_o15",
            "target_team": "Atletico Madrid",
            "xg_target": 2.15,
            "cup_history": {
                "cup_only": True,
                "tracked_cups_count": len(ALL_CUP_COMPETITIONS),
                "home_last5_gf": [2, 3, 1, 2, 2],
                "away_last5_ga": [2, 1, 2, 2, 1],
                "note": "Copa del Rey & cup competition pool active (all 19 cup competitions registered)."
            },
            "predictions": {
                "Squawka": {"pick": "Atletico Madrid O1.5", "score": "2-0", "agree": True},
                "Opta AI": {"pick": "Atletico Madrid O1.5", "score": "2-1", "agree": True},
                "MatchOutlook": {"pick": "Atletico Madrid O1.5", "score": "2-0", "agree": True},
                "Tofiko": {"pick": "Atletico Madrid O1.5", "score": "2-1", "agree": True},
                "Tips.gg": {"pick": "Atletico Madrid O1.5", "score": "3-0", "agree": True},
                "OLBG": {"pick": "Atletico Madrid O1.5", "score": "2-1", "agree": True},
                "Vitibet": {"pick": "Atletico Madrid O1.5", "score": "2-0", "agree": True},
                "Forebet": {"pick": "Atletico Madrid O1.5", "score": "2-1", "agree": True},
                "WinDrawWin": {"pick": "Match O1.5", "score": "1-1", "agree": False},
                "BettingExpert": {"pick": "Atletico Madrid O1.5", "score": "2-0", "agree": True}
            }
        },
        {
            "id": "cup-2",
            "league": "Coppa Italia",
            "home": "Napoli",
            "away": "Udinese",
            "kickoff_bst": f"{next_day} 01:45",
            "category": "single_o15",
            "target_team": "Napoli",
            "xg_target": 2.04,
            "cup_history": {
                "cup_only": True,
                "tracked_cups_count": len(ALL_CUP_COMPETITIONS),
                "home_last5_gf": [2, 2, 3, 1, 2],
                "away_last5_ga": [2, 2, 1, 3, 2],
                "note": "Coppa Italia & cup competition pool active (early morning BST window)."
            },
            "predictions": {
                "Squawka": {"pick": "Napoli O1.5", "score": "2-1", "agree": True},
                "Opta AI": {"pick": "Napoli O1.5", "score": "2-0", "agree": True},
                "MatchOutlook": {"pick": "Napoli O1.5", "score": "2-1", "agree": True},
                "Tofiko": {"pick": "Napoli O1.5", "score": "2-1", "agree": True},
                "Tips.gg": {"pick": "Napoli O1.5", "score": "2-0", "agree": True},
                "OLBG": {"pick": "Match O1.5", "score": "1-0", "agree": False},
                "Vitibet": {"pick": "Napoli O1.5", "score": "2-0", "agree": True},
                "Forebet": {"pick": "Napoli O1.5", "score": "2-1", "agree": True},
                "WinDrawWin": {"pick": "Napoli O1.5", "score": "2-1", "agree": True},
                "BettingExpert": {"pick": "Napoli O1.5", "score": "3-1", "agree": True}
            }
        },
        {
            "id": "cup-3",
            "league": "EFL Cup",
            "home": "Newcastle United",
            "away": "Bournemouth",
            "kickoff_bst": f"{next_day} 01:45",
            "category": "total_o15",
            "target_team": "Combined Total",
            "xg_total": 3.05,
            "cup_history": {
                "cup_only": True,
                "tracked_cups_count": len(ALL_CUP_COMPETITIONS),
                "home_last5_gf": [2, 1, 3, 2, 1],
                "away_last5_gf": [2, 2, 1, 2, 2],
                "note": "EFL Cup & cup competition pool active (01:45 BST window)."
            },
            "predictions": {
                "Squawka": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "Opta AI": {"pick": "Total O1.5", "score": "2-2", "agree": True},
                "MatchOutlook": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "Tofiko": {"pick": "Total O1.5", "score": "1-1", "agree": True},
                "Tips.gg": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "OLBG": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "Vitibet": {"pick": "Total O1.5", "score": "2-0", "agree": True},
                "Forebet": {"pick": "Total O1.5", "score": "1-1", "agree": True},
                "WinDrawWin": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "BettingExpert": {"pick": "Total O1.5", "score": "3-1", "agree": True}
            }
        },
        {
            "id": "cup-4",
            "league": "DFB-Pokal",
            "home": "Bayer Leverkusen",
            "away": "Werder Bremen",
            "kickoff_bst": f"{next_day} 01:45",
            "category": "total_o15",
            "target_team": "Combined Total",
            "xg_total": 3.18,
            "cup_history": {
                "cup_only": True,
                "tracked_cups_count": len(ALL_CUP_COMPETITIONS),
                "home_last5_gf": [3, 2, 2, 1, 3],
                "away_last5_gf": [1, 2, 2, 1, 2],
                "note": "DFB-Pokal & cup competition pool active."
            },
            "predictions": {
                "Squawka": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "Opta AI": {"pick": "Total O1.5", "score": "3-1", "agree": True},
                "MatchOutlook": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "Tofiko": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "Tips.gg": {"pick": "Total O1.5", "score": "2-2", "agree": True},
                "OLBG": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "Vitibet": {"pick": "Total O1.5", "score": "1-1", "agree": True},
                "Forebet": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "WinDrawWin": {"pick": "Total O1.5", "score": "2-1", "agree": True},
                "BettingExpert": {"pick": "Total O1.5", "score": "3-1", "agree": True}
            }
        }
    ]

    filtered_matches = [m for m in raw_cup_matches if is_cup_fixture(m["league"])]

    health_alerts = [
        {
            "source": "Cup Pool Filter",
            "severity": "info",
            "message": f"All {len(ALL_CUP_COMPETITIONS)} cup competitions enabled in cup-only mode."
        },
        {
            "source": "Opta AI & Tofiko",
            "severity": "warn",
            "message": "Direct site scraping may require API key or Paste/JSON override for exact live kickoff/xG details."
        }
    ]

    return {
        "updated_at_bst": now_bst.strftime("%Y-%m-%d %H:%M BST"),
        "target_date": target_date,
        "next_day_cutoff_bst": f"{next_day} 05:00",
        "mode": "all_cups_enabled",
        "cup_competitions": ALL_CUP_COMPETITIONS,
        "sources": SOURCES,
        "health_alerts": health_alerts,
        "matches": filtered_matches
    }


if __name__ == "__main__":
    payload = build_payload()
    with open("matches.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print("Updated matches.json with all cup competitions at", payload["updated_at_bst"])
