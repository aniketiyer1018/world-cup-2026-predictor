"""
market_value_adjustment.py
--------------------------
Prediction-time-only Elo nudge based on 2026 squad market values.

WHY THIS IS PREDICTION-TIME ONLY (read before using):
  The market values are a single June-2026 snapshot of the 48 World Cup squads.
  They are NOT valid as a training feature, because:
    - ~80% of 1990-2022 training matches involve teams with no value at all
    - transfer-fee inflation makes a 2026 value wrong for a 2010 match
    - "has a value" leaks the future fact of qualifying for 2026
  Comparing the 48 teams to EACH OTHER at one moment is the only valid use,
  which is exactly what the simulation needs. So we apply the nudge here,
  never in the trained model.

WHAT IT DOES:
  Standardizes the 48 squads' market values to z-scores, converts each z to a
  bounded Elo adjustment, and returns an adjusted-Elo lookup the sim can use in
  place of raw Elo. Strength is one tunable constant.
"""

import numpy as np
import pandas as pd


def build_mv_elo_adjustment(
    squads_df: pd.DataFrame,
    base_elo: dict,
    strength: float = 20.0,
    value_col: str = "market_value",
    team_col: str = "team",
    use_mean: bool = True,
    clip_z: float = 2.5,
    verbose: bool = True,
):
    """
    Build an adjusted-Elo lookup for the 48 WC-2026 teams.

    Parameters
    ----------
    squads_df : DataFrame
        Transfermarkt squad rows, one row per player, with a team column and a
        market-value column.
    base_elo : dict[str, float]
        Each WC-2026 team's current (pre-tournament) Elo rating. Build this from
        your existing get_elo_before(team, WC2026_START).
    strength : float
        Elo points per 1 standard deviation of squad value. This is THE knob.
        20  -> richest squad ~ +50 Elo  (~7% prob swing)   [gentle]
        40  -> richest squad ~ +100 Elo (~14% prob swing)  [moderate]
        Start gentle; raise only after inspecting sim output.
    value_col, team_col : str
        Column names in squads_df. Adjust if yours differ.
    use_mean : bool
        True  -> mean player value per squad (robust to squad-size/scrape gaps).
        False -> total squad value.
    clip_z : float
        Clip z-scores to +/- this before scaling, so one outlier squad can't
        produce an absurd nudge.
    verbose : bool
        Print the per-team adjustment table for inspection.

    Returns
    -------
    adjusted_elo : dict[str, float]
        team -> base_elo + mv_nudge. Teams with no market value are passed
        through UNCHANGED (nudge = 0), never penalized.
    adjustment : dict[str, float]
        team -> the Elo delta applied (for inspection / plotting).
    """
    agg = "mean" if use_mean else "sum"
    sv = (
        squads_df
        .dropna(subset=[value_col])
        .groupby(team_col)[value_col]
        .agg(agg)
    )

    # Standardize across the 48 teams only — this is the valid comparison set.
    mu, sigma = sv.mean(), sv.std(ddof=0)
    if sigma == 0 or np.isnan(sigma):
        if verbose:
            print("WARNING: zero/NaN variance in squad values; no adjustment applied.")
        return dict(base_elo), {t: 0.0 for t in base_elo}

    z = ((sv - mu) / sigma).clip(-clip_z, clip_z)
    nudge = z * strength  # Series: team -> Elo delta

    adjusted_elo, adjustment = {}, {}
    for team, elo in base_elo.items():
        delta = float(nudge.get(team, 0.0))  # unknown teams -> 0, unchanged
        adjustment[team] = delta
        adjusted_elo[team] = elo + delta

    if verbose:
        missing = [t for t in base_elo if t not in nudge.index]
        rows = sorted(adjustment.items(), key=lambda kv: kv[1], reverse=True)
        print(f"Market-value Elo adjustment (strength={strength}, "
              f"value={'mean' if use_mean else 'total'}):")
        print(f"  {'team':<22}{'base_elo':>9}{'mv_delta':>10}{'adj_elo':>9}")
        for team, delta in rows:
            print(f"  {team:<22}{base_elo[team]:>9.0f}{delta:>+10.1f}"
                  f"{adjusted_elo[team]:>9.0f}")
        if missing:
            print(f"  No market value (unchanged): {missing}")

    return adjusted_elo, adjustment


def elo_to_match_features(home_elo, away_elo):
    """
    Recompute the Elo-derived features your model expects, from adjusted Elo.
    Mirrors the formulas in 02_feature_engineering so the model sees consistent
    inputs. Returns the three Elo features; the rest of the match vector is
    built as usual.
    """
    elo_diff = home_elo - away_elo
    elo_prob_home = 1.0 / (1.0 + 10 ** (-elo_diff / 400))
    return {
        "home_elo": home_elo,
        "away_elo": away_elo,
        "elo_diff": elo_diff,
        "elo_prob_home": elo_prob_home,
    }
