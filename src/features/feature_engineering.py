"""Reusable feature engineering helpers extracted from the notebooks."""

from __future__ import annotations

from typing import Dict

import numpy as np
import pandas as pd


def standardize_name(name, name_map: Dict[str, str]):
    """
    Applies name mapping to a single team name string. Returns the standardized name or the original name if no mapping exists.
    """
    if pd.isna(name):
        return name
    return name_map.get(name, name)


def get_elo_before(
    team,
    date,
    elo_by_team,
):
    """
    Returns a team's most recent Elo rating strictly
    BEFORE the given date.

    Uses pre-built team index for performance.

    Parameters:
        team (str): Standardized team name
        date: Match date (datetime)

    Returns:
        float: Elo rating, or NaN if not found
    """
    if team not in elo_by_team:
        return np.nan  # Team not found in Elo data
    team_elo = elo_by_team[team]
    prior = team_elo[team_elo["date"] < date]
    if prior.empty:
        return np.nan  # No ratings before this date

    return prior.iloc[-1]["elo_rating"]
    
def get_recent_form(team, date, matches_sorted: pd.DataFrame, n: int = 10):
    """
    Computes form metrics from a team's last N matches
    before a given date.

    Parameters:
        team (str): Team name
        date: Match date
        n (int): Number of recent matches to consider

    Returns:
        dict with keys:
            recent_points    - total points from last N matches
            recent_gd        - total goal difference
            recent_gf        - total goals scored
            recent_ga        - total goals conceded
            recent_wins      - number of wins
            recent_draws     - number of draws
            recent_losses    - number of losses
            form_matches     - actual matches used (may be < n)
    """
    
    team_matches = matches_sorted[
        ((matches_sorted["home_team"] == team) | (matches_sorted["away_team"] == team)) &
        (matches_sorted["date"] < date)
    ].tail(n)
    
    if team_matches.empty:
        return {
            "recent_points": np.nan,
            "recent_gd": np.nan,
            "recent_gf": np.nan,
            "recent_ga": np.nan,
            "recent_wins": np.nan,
            "recent_draws": np.nan,
            "recent_losses": np.nan,
            "form_matches": 0
        }
    
    points = wins = draws = losses = gf = ga = 0
    
    for _, match in team_matches.iterrows():
        if match["home_team"] == team:
            scored = match["home_score"]
            conceded = match["away_score"]
        else:
            scored = match["away_score"]
            conceded = match["home_score"]
            
        gf += scored
        ga += conceded
        
        if scored > conceded:
            points += 3
            wins += 1
        elif scored == conceded:
            points += 1
            draws += 1
        else:
            losses += 1
    
    return {
        "recent_points": points,
        "recent_gd": gf - ga,
        "recent_gf": gf,
        "recent_ga": ga,
        "recent_wins": wins,
        "recent_draws": draws,
        "recent_losses": losses,
        "form_matches": len(team_matches)
    }


def get_h2h(home_team, away_team, date, matches_sorted: pd.DataFrame, n=10):
    """
    Computes head-to-head record between two specific teams
    in their last N meetings before a given date.

    Parameters:
        home_team (str): The home team in the upcoming match
        away_team (str): The away team
        date: Match date
        n (int): Number of recent H2H meetings to consider

    Returns:
        dict with:
            h2h_home_wins   - wins for home team in H2H
            h2h_draws       - draws in H2H
            h2h_away_wins   - wins for away team in H2H
            h2h_home_gd     - home team goal difference in H2H
            h2h_matches     - total H2H matches found
    """
    
    h2h_matches = matches_sorted[
        (((matches_sorted["home_team"] == home_team) & (matches_sorted["away_team"] == away_team)) |
         ((matches_sorted["home_team"] == away_team) & (matches_sorted["away_team"] == home_team))) &
        (matches_sorted["date"] < date)
    ].tail(n)
    
    if h2h_matches.empty:
        return {
            "h2h_home_wins": np.nan,
            "h2h_draws": np.nan,
            "h2h_away_wins": np.nan,
            "h2h_home_gd": np.nan,
            "h2h_matches": 0
        }
    
    home_wins = draws = away_wins = home_gf = home_ga = 0
    
    for _, match in h2h_matches.iterrows():

        # Normalize so "home_team" is always our perspective team
        if match["home_team"] == home_team:
            hg = match["home_score"]
            ag = match["away_score"]
        else:
            # Match was played with teams reversed
            hg = match["away_score"]
            ag = match["home_score"]

        home_gf += hg
        home_ga += ag

        if hg > ag:
            home_wins += 1
        elif hg == ag:
            draws     += 1
        else:
            away_wins += 1

    return {
        "h2h_home_wins": home_wins,
        "h2h_draws":     draws,
        "h2h_away_wins": away_wins,
        "h2h_home_gd":   home_gf - home_ga,
        "h2h_matches":   len(h2h_matches)
    }

def get_confederation(team, confed_map: Dict[str, str]):
    """Return the confederation for a team if it is known."""

    return confed_map.get(team, "Unknown")


def get_stage_category(tournament, stage_map: Dict[str, str]):
    """Maps tournament name to a simplified stage category"""
    if pd.isna(tournament):
        return "friendly"
    t = tournament.lower()
    if "world cup" in t and "qual" not in t:
        return "world_cup"
    elif "qual" in t:
        return "qualifier"
    elif any(x in t for x in ["euro", "copa", "africa", "asian", "gold cup"]):
        return "continental"
    elif "nations" in t:
        return "nations_league"
    elif "friendly" in t or "international" in t:
        return "friendly"
    else:
        return "other"


def days_since_last_match(team, date, matches_sorted: pd.DataFrame):
    prior = matches_sorted[
        ((matches_sorted["home_team"] == team) |
            (matches_sorted["away_team"] == team)) &
        (matches_sorted["date"] < date)
    ]
    if prior.empty:
        return np.nan
    last = prior.iloc[-1]["date"]
    return (date - last).days