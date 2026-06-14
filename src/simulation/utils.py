"""Reusable simulation helpers extracted from the notebook."""

from __future__ import annotations

from typing import Dict

import pandas as pd

from src.features.feature_engineering import standardize_name

def standardize(name, name_map: Dict[str, str]):
    """Alias used by the simulation notebook for canonical team names."""

    return standardize_name(name, name_map)

def latest_elo_from_matches(matches, cutoff):
    rec = {}
    sub = matches[matches["date"] < cutoff]
    for _, r in sub.iterrows():
        for side in ("home", "away"):
            t = r.get(f"{side}_team"); e = r.get(f"{side}_elo")
            if pd.notna(t) and pd.notna(e):
                # keep the most recent by date
                if t not in rec or r["date"] > rec[t][0]:
                    rec[t] = (r["date"], float(e))
    return {t: v[1] for t, v in rec.items()}
    
def team_form(matches, team_std, cutoff, n):
    sub = matches[(matches["date"] < cutoff) &
                  ((matches["home_team"]==team_std)|(matches["away_team"]==team_std))]
    sub = sub.sort_values("date").tail(n)
    if len(sub)==0: return None
    pts=gd=gf=ga=wins=0
    for _, r in sub.iterrows():
        at_home = r["home_team"]==team_std
        gf_i = r["home_goals"] if at_home else r["away_goals"]
        ga_i = r["away_goals"] if at_home else r["home_goals"]
        gf+=gf_i; ga+=ga_i; gd+=gf_i-ga_i
        if gf_i>ga_i: pts+=3; wins+=1
        elif gf_i==ga_i: pts+=1
    return {"recent_pts":pts,"recent_gd":gd,"recent_gf":gf,"recent_ga":ga,"recent_wins":wins}