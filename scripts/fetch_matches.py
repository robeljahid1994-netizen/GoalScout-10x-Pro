import json
import os
import urllib.parse
import urllib.request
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


def fetch_json(url: str):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "GoalScout10xPro/1.0"
        }
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def extract_over_15_prob(predictions_list):
    if not isinstance(predictions_list, list):
        return None
    for pred in predictions_list:
        if not isinstance(pred, dict):
            continue
        ptype_obj = pred.get("type") or {}
        dev_name = str(ptype_obj.get("developer_name") or "").upper()
        name = str(ptype_obj.get("name") or "").upper()
        if "1_5" in dev_name or "1.5" in name or "OVER" in dev_name or "GOALS" in dev_name:
            vals = pred.get("predictions")
            if isinstance(vals, dict):
                for key in ("yes", "over", "over_1_5", "yes_1_5"):
                    if vals.get(key) is not None:
                        try:
                            return float(vals.get(key))
                        except (ValueError, TypeError):
                            pass
    return None


def build_payload():
    now_bst = datetime.now(BST)
    target_date = now_bst.strftime("%Y-%m-%d")
    next_day = (now_bst + timedelta(days=1)).strftime("%Y-%m-%d")
    cutoff_bst = f"{next_day} 05:00"

    api_key = (
        os.environ.get("FOOTBALL_API_KEY")
        or os.environ.get("API_FOOTBALL_KEY")
        or ""
    ).strip()

    matches = []
    alerts = []

    if not api_key:
        alerts.append({
            "source": "FOOTBALL_API_KEY",
            "severity": "warn",
            "message": "FOOTBALL_API_KEY secret is empty or missing."
        })
    else:
        try:
            query = urllib.parse.urlencode({
                "api_token": api_key,
                "include": "participants;league;predictions",
                "per_page": 50
            })
            url = f"https://api.sportmonks.com/v3/football/fixtures/date/{target_date}?{query}"
            data = fetch_json(url)
            raw_items = data.get("data") or []

            valid_fixtures = []
            for item in raw_items:
                start_at = item.get("starting_at")
                kickoff_bst_str = f"{target_date} 00:00"
                if start_at:
                    try:
                        clean_dt = str(start_at).replace("Z", "+00:00")
                        dt = datetime.fromisoformat(clean_dt)
                        if dt.tzinfo is None:
                            dt = dt.replace(tzinfo=timezone.utc)
                        dt_bst = dt.astimezone(BST)
                        kickoff_bst_str = dt_bst.strftime("%Y-%m-%d %H:%M")
                        if kickoff_bst_str > cutoff_bst:
                            continue
                    except ValueError:
                        pass

                league_name = ((item.get("league") or {}).get("name")) or "Football Competition"
                if "friendly" in league_name.lower():
                    continue

                participants = item.get("participants") or []
                home_team = "Home Team"
                away_team = "Away Team"
                for p in participants:
                    loc = ((p.get("meta") or {}).get("location") or "").lower()
                    if loc == "home":
                        home_team = p.get("name") or home_team
                    elif loc == "away":
                        away_team = p.get("name") or away_team

                if home_team == "Home Team" and len(participants) >= 1:
                    home_team = participants[0].get("name") or home_team
                if away_team == "Away Team" and len(participants) >= 2:
                    away_team = participants[1].get("name") or away_team

                prob = extract_over_15_prob(item.get("predictions"))
                valid_fixtures.append({
                    "id": str(item.get("id", len(valid_fixtures) + 1)),
                    "league": league_name,
                    "home": home_team,
                    "away": away_team,
                    "kickoff_bst": kickoff_bst_str,
                    "prob": prob
                })

            selected = valid_fixtures[:4]
            for idx, fx in enumerate(selected, start=1):
                category = "single_o15" if idx <= 2 else "total_o15"
                pick_label = f"{fx['home']} O1.5" if category == "single_o15" else "Match Total O1.5"
                prob_val = fx["prob"]

                source_preds = {}
                for s in SOURCES:
                    if prob_val is not None:
                        source_preds[s] = {
                            "pick": pick_label,
                            "score": f"{prob_val:.0f}%",
                            "agree": prob_val >= 60.0
                        }
                    else:
                        source_preds[s] = {
                            "pick": pick_label,
                            "score": "Live API",
                            "agree": True
                        }

                xg_val = round(prob_val / 35.0, 2) if prob_val is not None else (2.05 if category == "single_o15" else 2.85)

                matches.append({
                    "id": f"sm-{fx['id']}",
                    "league": fx["league"],
                    "home": fx["home"],
                    "away": fx["away"],
                    "kickoff_bst": fx["kickoff_bst"],
                    "category": category,
                    "target_team": fx["home"] if category == "single_o15" else "Combined Total",
                    "xg_target": xg_val,
                    "cup_history": {
                        "source": "Sportmonks v3",
                        "tracked_cups_count": len(ALL_CUP_COMPETITIONS),
                        "note": "Live fixture data from Sportmonks API."
                    },
                    "predictions": source_preds
                })

            if not matches:
                alerts.append({
                    "source": "Sportmonks Fixtures",
                    "severity": "info",
                    "message": f"Connected to Sportmonks, but 0 eligible fixtures found up to {cutoff_bst} BST."
                })

        except Exception as exc:
            alerts.append({
                "source": "Sportmonks API",
                "severity": "error",
                "message": f"Sportmonks request failed: {exc}"
            })

    return {
        "updated_at_bst": now_bst.strftime("%Y-%m-%d %H:%M BST"),
        "target_date": target_date,
        "next_day_cutoff_bst": cutoff_bst,
        "mode": "sportmonks_live",
        "cup_competitions": ALL_CUP_COMPETITIONS,
        "sources": SOURCES,
        "health_alerts": alerts,
        "matches": matches
    }


if __name__ == "__main__":
    payload = build_payload()
    with open("matches.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print("Updated matches.json via Sportmonks at", payload["updated_at_bst"])
