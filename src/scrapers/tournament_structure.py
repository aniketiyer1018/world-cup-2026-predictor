# src/scrapers/tournament_structure.py

import pandas as pd
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
from config import API_FOOTBALL_PATH as SAVE_PATH

os.makedirs(SAVE_PATH, exist_ok=True)

# -------------------------------------------------------
# COMPLETE 2026 WORLD CUP GROUP STAGE SCHEDULE
# All 72 matches with confirmed dates, venues, and times
# Times in ET (Eastern Time)
# Sources: ESPN, NBC Sports, worldcupwiki.com
# Schedule confirmed as of June 1, 2026
# -------------------------------------------------------

GROUP_STAGE_MATCHES = [

    # ── GROUP A ──────────────────────────────────────────
    {"match_id": 1,  "group": "A", "date": "2026-06-11", "kickoff_et": "15:00", "home": "Mexico",       "away": "South Africa", "venue": "Estadio Azteca",       "city": "Mexico City",    "country": "Mexico"},
    {"match_id": 2,  "group": "A", "date": "2026-06-11", "kickoff_et": "22:00", "home": "South Korea",  "away": "Czechia",       "venue": "Estadio Akron",         "city": "Guadalajara",    "country": "Mexico"},
    {"match_id": 3,  "group": "A", "date": "2026-06-18", "kickoff_et": "12:00", "home": "Czechia",      "away": "South Africa",  "venue": "Mercedes-Benz Stadium", "city": "Atlanta",        "country": "USA"},
    {"match_id": 4,  "group": "A", "date": "2026-06-18", "kickoff_et": "21:00", "home": "Mexico",       "away": "South Korea",   "venue": "Estadio Akron",         "city": "Guadalajara",    "country": "Mexico"},
    {"match_id": 5,  "group": "A", "date": "2026-06-24", "kickoff_et": "21:00", "home": "Czechia",      "away": "Mexico",        "venue": "Estadio Azteca",        "city": "Mexico City",    "country": "Mexico"},
    {"match_id": 6,  "group": "A", "date": "2026-06-24", "kickoff_et": "21:00", "home": "South Africa", "away": "South Korea",   "venue": "Estadio BBVA",          "city": "Monterrey",      "country": "Mexico"},

    # ── GROUP B ──────────────────────────────────────────
    {"match_id": 7,  "group": "B", "date": "2026-06-12", "kickoff_et": "15:00", "home": "Canada",               "away": "Bosnia and Herzegovina", "venue": "BMO Field",              "city": "Toronto",        "country": "Canada"},
    {"match_id": 8,  "group": "B", "date": "2026-06-13", "kickoff_et": "15:00", "home": "Qatar",                "away": "Switzerland",            "venue": "Levi's Stadium",         "city": "San Francisco",  "country": "USA"},
    {"match_id": 9,  "group": "B", "date": "2026-06-18", "kickoff_et": "15:00", "home": "Switzerland",          "away": "Bosnia and Herzegovina", "venue": "SoFi Stadium",           "city": "Los Angeles",    "country": "USA"},
    {"match_id": 10, "group": "B", "date": "2026-06-18", "kickoff_et": "18:00", "home": "Canada",               "away": "Qatar",                  "venue": "BC Place",               "city": "Vancouver",      "country": "Canada"},
    {"match_id": 11, "group": "B", "date": "2026-06-24", "kickoff_et": "15:00", "home": "Switzerland",          "away": "Canada",                 "venue": "BC Place",               "city": "Vancouver",      "country": "Canada"},
    {"match_id": 12, "group": "B", "date": "2026-06-24", "kickoff_et": "15:00", "home": "Bosnia and Herzegovina","away": "Qatar",                  "venue": "Lumen Field",            "city": "Seattle",        "country": "USA"},

    # ── GROUP C ──────────────────────────────────────────
    {"match_id": 13, "group": "C", "date": "2026-06-13", "kickoff_et": "18:00", "home": "Brazil",   "away": "Morocco",   "venue": "MetLife Stadium",          "city": "New York/New Jersey", "country": "USA"},
    {"match_id": 14, "group": "C", "date": "2026-06-13", "kickoff_et": "21:00", "home": "Haiti",    "away": "Scotland",  "venue": "Gillette Stadium",         "city": "Boston",              "country": "USA"},
    {"match_id": 15, "group": "C", "date": "2026-06-19", "kickoff_et": "18:00", "home": "Scotland", "away": "Morocco",   "venue": "Gillette Stadium",         "city": "Boston",              "country": "USA"},
    {"match_id": 16, "group": "C", "date": "2026-06-19", "kickoff_et": "21:00", "home": "Brazil",   "away": "Haiti",     "venue": "Lincoln Financial Field",  "city": "Philadelphia",        "country": "USA"},
    {"match_id": 17, "group": "C", "date": "2026-06-24", "kickoff_et": "18:00", "home": "Scotland", "away": "Brazil",    "venue": "Hard Rock Stadium",        "city": "Miami",               "country": "USA"},
    {"match_id": 18, "group": "C", "date": "2026-06-24", "kickoff_et": "18:00", "home": "Morocco",  "away": "Haiti",     "venue": "Mercedes-Benz Stadium",    "city": "Atlanta",             "country": "USA"},

    # ── GROUP D ──────────────────────────────────────────
    {"match_id": 19, "group": "D", "date": "2026-06-12", "kickoff_et": "21:00", "home": "United States", "away": "Paraguay",   "venue": "SoFi Stadium",    "city": "Los Angeles",   "country": "USA"},
    {"match_id": 20, "group": "D", "date": "2026-06-13", "kickoff_et": "00:00", "home": "Australia",     "away": "Turkey",     "venue": "BC Place",         "city": "Vancouver",     "country": "Canada"},
    {"match_id": 21, "group": "D", "date": "2026-06-19", "kickoff_et": "15:00", "home": "United States", "away": "Australia",  "venue": "Lumen Field",      "city": "Seattle",       "country": "USA"},
    {"match_id": 22, "group": "D", "date": "2026-06-19", "kickoff_et": "00:00", "home": "Turkey",        "away": "Paraguay",   "venue": "Levi's Stadium",   "city": "San Francisco", "country": "USA"},
    {"match_id": 23, "group": "D", "date": "2026-06-25", "kickoff_et": "22:00", "home": "Turkey",        "away": "United States","venue": "SoFi Stadium",   "city": "Los Angeles",   "country": "USA"},
    {"match_id": 24, "group": "D", "date": "2026-06-25", "kickoff_et": "22:00", "home": "Paraguay",      "away": "Australia",  "venue": "Levi's Stadium",   "city": "San Francisco", "country": "USA"},

    # ── GROUP E ──────────────────────────────────────────
    {"match_id": 25, "group": "E", "date": "2026-06-14", "kickoff_et": "13:00", "home": "Germany",     "away": "Curacao",      "venue": "NRG Stadium",             "city": "Houston",             "country": "USA"},
    {"match_id": 26, "group": "E", "date": "2026-06-14", "kickoff_et": "19:00", "home": "Ivory Coast", "away": "Ecuador",      "venue": "Lincoln Financial Field",  "city": "Philadelphia",        "country": "USA"},
    {"match_id": 27, "group": "E", "date": "2026-06-20", "kickoff_et": "16:00", "home": "Germany",     "away": "Ivory Coast",  "venue": "BMO Field",               "city": "Toronto",             "country": "Canada"},
    {"match_id": 28, "group": "E", "date": "2026-06-20", "kickoff_et": "20:00", "home": "Ecuador",     "away": "Curacao",      "venue": "Arrowhead Stadium",        "city": "Kansas City",         "country": "USA"},
    {"match_id": 29, "group": "E", "date": "2026-06-25", "kickoff_et": "16:00", "home": "Ecuador",     "away": "Germany",      "venue": "MetLife Stadium",          "city": "New York/New Jersey", "country": "USA"},
    {"match_id": 30, "group": "E", "date": "2026-06-25", "kickoff_et": "16:00", "home": "Curacao",     "away": "Ivory Coast",  "venue": "Lincoln Financial Field",  "city": "Philadelphia",        "country": "USA"},

    # ── GROUP F ──────────────────────────────────────────
    {"match_id": 31, "group": "F", "date": "2026-06-14", "kickoff_et": "16:00", "home": "Netherlands", "away": "Japan",   "venue": "AT&T Stadium",  "city": "Dallas",      "country": "USA"},
    {"match_id": 32, "group": "F", "date": "2026-06-14", "kickoff_et": "22:00", "home": "Sweden",      "away": "Tunisia", "venue": "Estadio BBVA",  "city": "Monterrey",   "country": "Mexico"},
    {"match_id": 33, "group": "F", "date": "2026-06-20", "kickoff_et": "13:00", "home": "Netherlands", "away": "Sweden",  "venue": "NRG Stadium",   "city": "Houston",     "country": "USA"},
    {"match_id": 34, "group": "F", "date": "2026-06-20", "kickoff_et": "00:00", "home": "Tunisia",     "away": "Japan",   "venue": "Estadio BBVA",  "city": "Monterrey",   "country": "Mexico"},
    {"match_id": 35, "group": "F", "date": "2026-06-25", "kickoff_et": "19:00", "home": "Japan",       "away": "Sweden",  "venue": "AT&T Stadium",  "city": "Dallas",      "country": "USA"},
    {"match_id": 36, "group": "F", "date": "2026-06-25", "kickoff_et": "19:00", "home": "Tunisia",     "away": "Netherlands","venue": "Arrowhead Stadium","city": "Kansas City","country": "USA"},

    # ── GROUP G ──────────────────────────────────────────
    {"match_id": 37, "group": "G", "date": "2026-06-15", "kickoff_et": "18:00", "home": "Belgium",     "away": "Egypt",       "venue": "Lumen Field",   "city": "Seattle",   "country": "USA"},
    {"match_id": 38, "group": "G", "date": "2026-06-15", "kickoff_et": "00:00", "home": "Iran",        "away": "New Zealand", "venue": "SoFi Stadium",  "city": "Los Angeles","country": "USA"},
    {"match_id": 39, "group": "G", "date": "2026-06-21", "kickoff_et": "15:00", "home": "Belgium",     "away": "Iran",        "venue": "SoFi Stadium",  "city": "Los Angeles","country": "USA"},
    {"match_id": 40, "group": "G", "date": "2026-06-21", "kickoff_et": "21:00", "home": "New Zealand", "away": "Egypt",       "venue": "BC Place",      "city": "Vancouver", "country": "Canada"},
    {"match_id": 41, "group": "G", "date": "2026-06-26", "kickoff_et": "23:00", "home": "Egypt",       "away": "Iran",        "venue": "Lumen Field",   "city": "Seattle",   "country": "USA"},
    {"match_id": 42, "group": "G", "date": "2026-06-26", "kickoff_et": "23:00", "home": "New Zealand", "away": "Belgium",     "venue": "BC Place",      "city": "Vancouver", "country": "Canada"},

    # ── GROUP H ──────────────────────────────────────────
    {"match_id": 43, "group": "H", "date": "2026-06-15", "kickoff_et": "13:00", "home": "Spain",      "away": "Cape Verde",  "venue": "Mercedes-Benz Stadium", "city": "Atlanta",     "country": "USA"},
    {"match_id": 44, "group": "H", "date": "2026-06-15", "kickoff_et": "18:00", "home": "Saudi Arabia","away": "Uruguay",    "venue": "Hard Rock Stadium",     "city": "Miami",       "country": "USA"},
    {"match_id": 45, "group": "H", "date": "2026-06-21", "kickoff_et": "12:00", "home": "Spain",      "away": "Saudi Arabia","venue": "Mercedes-Benz Stadium", "city": "Atlanta",     "country": "USA"},
    {"match_id": 46, "group": "H", "date": "2026-06-21", "kickoff_et": "18:00", "home": "Uruguay",    "away": "Cape Verde",  "venue": "Hard Rock Stadium",     "city": "Miami",       "country": "USA"},
    {"match_id": 47, "group": "H", "date": "2026-06-26", "kickoff_et": "20:00", "home": "Cape Verde", "away": "Saudi Arabia","venue": "NRG Stadium",           "city": "Houston",     "country": "USA"},
    {"match_id": 48, "group": "H", "date": "2026-06-26", "kickoff_et": "20:00", "home": "Uruguay",    "away": "Spain",       "venue": "Estadio Akron",         "city": "Guadalajara", "country": "Mexico"},

    # ── GROUP I ──────────────────────────────────────────
    {"match_id": 49, "group": "I", "date": "2026-06-16", "kickoff_et": "15:00", "home": "France",  "away": "Senegal", "venue": "MetLife Stadium",         "city": "New York/New Jersey", "country": "USA"},
    {"match_id": 50, "group": "I", "date": "2026-06-16", "kickoff_et": "18:00", "home": "Iraq",    "away": "Norway",  "venue": "Gillette Stadium",        "city": "Boston",              "country": "USA"},
    {"match_id": 51, "group": "I", "date": "2026-06-22", "kickoff_et": "17:00", "home": "France",  "away": "Iraq",    "venue": "Lincoln Financial Field", "city": "Philadelphia",        "country": "USA"},
    {"match_id": 52, "group": "I", "date": "2026-06-22", "kickoff_et": "20:00", "home": "Norway",  "away": "Senegal", "venue": "MetLife Stadium",         "city": "New York/New Jersey", "country": "USA"},
    {"match_id": 53, "group": "I", "date": "2026-06-26", "kickoff_et": "15:00", "home": "Norway",  "away": "France",  "venue": "Gillette Stadium",        "city": "Boston",              "country": "USA"},
    {"match_id": 54, "group": "I", "date": "2026-06-26", "kickoff_et": "15:00", "home": "Senegal", "away": "Iraq",    "venue": "BMO Field",               "city": "Toronto",             "country": "Canada"},

    # ── GROUP J ──────────────────────────────────────────
    {"match_id": 55, "group": "J", "date": "2026-06-16", "kickoff_et": "21:00", "home": "Argentina", "away": "Algeria", "venue": "Arrowhead Stadium",  "city": "Kansas City",   "country": "USA"},
    {"match_id": 56, "group": "J", "date": "2026-06-17", "kickoff_et": "00:00", "home": "Austria",   "away": "Jordan",  "venue": "Levi's Stadium",     "city": "San Francisco", "country": "USA"},
    {"match_id": 57, "group": "J", "date": "2026-06-22", "kickoff_et": "13:00", "home": "Argentina", "away": "Austria", "venue": "AT&T Stadium",       "city": "Dallas",        "country": "USA"},
    {"match_id": 58, "group": "J", "date": "2026-06-22", "kickoff_et": "23:00", "home": "Jordan",    "away": "Algeria", "venue": "Levi's Stadium",     "city": "San Francisco", "country": "USA"},
    {"match_id": 59, "group": "J", "date": "2026-06-27", "kickoff_et": "22:00", "home": "Jordan",    "away": "Argentina","venue": "AT&T Stadium",      "city": "Dallas",        "country": "USA"},
    {"match_id": 60, "group": "J", "date": "2026-06-27", "kickoff_et": "22:00", "home": "Algeria",   "away": "Austria", "venue": "Arrowhead Stadium",  "city": "Kansas City",   "country": "USA"},

    # ── GROUP K ──────────────────────────────────────────
    {"match_id": 61, "group": "K", "date": "2026-06-17", "kickoff_et": "13:00", "home": "Portugal", "away": "DR Congo",   "venue": "NRG Stadium",          "city": "Houston",     "country": "USA"},
    {"match_id": 62, "group": "K", "date": "2026-06-17", "kickoff_et": "22:00", "home": "Uzbekistan","away": "Colombia",  "venue": "Estadio Azteca",       "city": "Mexico City", "country": "Mexico"},
    {"match_id": 63, "group": "K", "date": "2026-06-23", "kickoff_et": "13:00", "home": "Portugal", "away": "Uzbekistan", "venue": "NRG Stadium",          "city": "Houston",     "country": "USA"},
    {"match_id": 64, "group": "K", "date": "2026-06-23", "kickoff_et": "22:00", "home": "Colombia", "away": "DR Congo",   "venue": "Estadio Akron",        "city": "Guadalajara", "country": "Mexico"},
    {"match_id": 65, "group": "K", "date": "2026-06-27", "kickoff_et": "19:30", "home": "Colombia", "away": "Portugal",   "venue": "Hard Rock Stadium",    "city": "Miami",       "country": "USA"},
    {"match_id": 66, "group": "K", "date": "2026-06-27", "kickoff_et": "19:30", "home": "DR Congo", "away": "Uzbekistan", "venue": "Mercedes-Benz Stadium","city": "Atlanta",     "country": "USA"},

    # ── GROUP L ──────────────────────────────────────────
    {"match_id": 67, "group": "L", "date": "2026-06-17", "kickoff_et": "16:00", "home": "England", "away": "Croatia", "venue": "AT&T Stadium",            "city": "Dallas",              "country": "USA"},
    {"match_id": 68, "group": "L", "date": "2026-06-17", "kickoff_et": "19:00", "home": "Ghana",   "away": "Panama",  "venue": "BMO Field",               "city": "Toronto",             "country": "Canada"},
    {"match_id": 69, "group": "L", "date": "2026-06-23", "kickoff_et": "16:00", "home": "England", "away": "Ghana",   "venue": "Gillette Stadium",        "city": "Boston",              "country": "USA"},
    {"match_id": 70, "group": "L", "date": "2026-06-23", "kickoff_et": "19:00", "home": "Croatia", "away": "Panama",  "venue": "BMO Field",               "city": "Toronto",             "country": "Canada"},
    {"match_id": 71, "group": "L", "date": "2026-06-27", "kickoff_et": "17:00", "home": "Panama",  "away": "England", "venue": "MetLife Stadium",         "city": "New York/New Jersey", "country": "USA"},
    {"match_id": 72, "group": "L", "date": "2026-06-27", "kickoff_et": "17:00", "home": "Croatia", "away": "Ghana",   "venue": "Lincoln Financial Field", "city": "Philadelphia",        "country": "USA"},
]


def build_fixtures_df():
    df = pd.DataFrame(GROUP_STAGE_MATCHES)
    df["date"] = pd.to_datetime(df["date"])
    df["stage"] = "Group Stage"
    # Results unknown — filled in by model/simulation
    df["home_goals"] = None
    df["away_goals"] = None
    df["result"]     = None
    df = df.sort_values(["date", "kickoff_et"]).reset_index(drop=True)
    return df
    
    
    # The confirmed R32 bracket pairings
KNOCKOUT_BRACKET = [

    # ── ROUND OF 32 (June 28 – July 3) ──────────────────
    # Each entry defines one R32 match:
    # which group outcomes feed into each slot
    {"match_id": 73,  "stage": "Round of 32", "date": "2026-06-28", "home_qualifier": "2nd Group A", "away_qualifier": "2nd Group B",          "venue": "SoFi Stadium",            "city": "Los Angeles"},
    {"match_id": 74,  "stage": "Round of 32", "date": "2026-06-29", "home_qualifier": "1st Group E", "away_qualifier": "3rd Group A/B/C/D/F",  "venue": "Gillette Stadium",        "city": "Boston"},
    {"match_id": 75,  "stage": "Round of 32", "date": "2026-06-29", "home_qualifier": "1st Group F", "away_qualifier": "2nd Group C",          "venue": "Estadio BBVA",            "city": "Monterrey"},
    {"match_id": 76,  "stage": "Round of 32", "date": "2026-06-29", "home_qualifier": "1st Group C", "away_qualifier": "2nd Group F",          "venue": "NRG Stadium",             "city": "Houston"},
    {"match_id": 77,  "stage": "Round of 32", "date": "2026-06-30", "home_qualifier": "1st Group I", "away_qualifier": "3rd Group C/D/F/G/H",  "venue": "MetLife Stadium",         "city": "New York/New Jersey"},
    {"match_id": 78,  "stage": "Round of 32", "date": "2026-06-30", "home_qualifier": "2nd Group E", "away_qualifier": "2nd Group I",          "venue": "AT&T Stadium",            "city": "Dallas"},
    {"match_id": 79,  "stage": "Round of 32", "date": "2026-06-30", "home_qualifier": "1st Group A", "away_qualifier": "3rd Group C/E/F/H/I",  "venue": "Estadio Azteca",          "city": "Mexico City"},
    {"match_id": 80,  "stage": "Round of 32", "date": "2026-07-01", "home_qualifier": "1st Group L", "away_qualifier": "3rd Group E/H/I/J/K",  "venue": "Mercedes-Benz Stadium",   "city": "Atlanta"},
    {"match_id": 81,  "stage": "Round of 32", "date": "2026-07-01", "home_qualifier": "1st Group G", "away_qualifier": "3rd Group A/E/H/I/J",  "venue": "Lumen Field",             "city": "Seattle"},
    {"match_id": 82,  "stage": "Round of 32", "date": "2026-07-01", "home_qualifier": "2nd Group L", "away_qualifier": "2nd Group K",          "venue": "BMO Field",               "city": "Toronto"},
    {"match_id": 83,  "stage": "Round of 32", "date": "2026-07-02", "home_qualifier": "1st Group K", "away_qualifier": "3rd Group D/E/I/J/L",  "venue": "Arrowhead Stadium",       "city": "Kansas City"},
    {"match_id": 84,  "stage": "Round of 32", "date": "2026-07-02", "home_qualifier": "1st Group H", "away_qualifier": "2nd Group J",          "venue": "SoFi Stadium",            "city": "Los Angeles"},
    {"match_id": 85,  "stage": "Round of 32", "date": "2026-07-02", "home_qualifier": "1st Group B", "away_qualifier": "3rd Group E/F/G/I/J",  "venue": "BC Place",                "city": "Vancouver"},
    {"match_id": 86,  "stage": "Round of 32", "date": "2026-07-03", "home_qualifier": "1st Group J", "away_qualifier": "2nd Group H",          "venue": "Hard Rock Stadium",       "city": "Miami"},
    {"match_id": 87,  "stage": "Round of 32", "date": "2026-07-03", "home_qualifier": "1st Group D", "away_qualifier": "3rd Group B/E/F/I/J",  "venue": "Levi's Stadium",          "city": "San Francisco"},
    {"match_id": 88,  "stage": "Round of 32", "date": "2026-07-03", "home_qualifier": "2nd Group D", "away_qualifier": "2nd Group G",          "venue": "AT&T Stadium",            "city": "Dallas"},

    # ── ROUND OF 16 (July 4 – July 7) ───────────────────
    # Winners of R32 matches feed into R16
    # Match IDs refer to the R32 matches above
    {"match_id": 89,  "stage": "Round of 16", "date": "2026-07-04", "home_qualifier": "Winner M74",  "away_qualifier": "Winner M77",  "venue": "Lincoln Financial Field", "city": "Philadelphia"},
    {"match_id": 90,  "stage": "Round of 16", "date": "2026-07-04", "home_qualifier": "Winner M73",  "away_qualifier": "Winner M75",  "venue": "NRG Stadium",             "city": "Houston"},
    {"match_id": 91,  "stage": "Round of 16", "date": "2026-07-05", "home_qualifier": "Winner M76",  "away_qualifier": "Winner M78",  "venue": "MetLife Stadium",         "city": "New York/New Jersey"},
    {"match_id": 92,  "stage": "Round of 16", "date": "2026-07-05", "home_qualifier": "Winner M79",  "away_qualifier": "Winner M80",  "venue": "Estadio Azteca",          "city": "Mexico City"},
    {"match_id": 93,  "stage": "Round of 16", "date": "2026-07-06", "home_qualifier": "Winner M82",  "away_qualifier": "Winner M83",  "venue": "AT&T Stadium",            "city": "Dallas"},
    {"match_id": 94,  "stage": "Round of 16", "date": "2026-07-06", "home_qualifier": "Winner M84",  "away_qualifier": "Winner M86",  "venue": "Hard Rock Stadium",       "city": "Miami"},
    {"match_id": 95,  "stage": "Round of 16", "date": "2026-07-07", "home_qualifier": "Winner M81",  "away_qualifier": "Winner M85",  "venue": "Lumen Field",             "city": "Seattle"},
    {"match_id": 96,  "stage": "Round of 16", "date": "2026-07-07", "home_qualifier": "Winner M87",  "away_qualifier": "Winner M88",  "venue": "SoFi Stadium",            "city": "Los Angeles"},

    # ── QUARTERFINALS (July 9 – July 11) ────────────────
    {"match_id": 97,  "stage": "Quarterfinal", "date": "2026-07-09", "home_qualifier": "Winner M89",  "away_qualifier": "Winner M90",  "venue": "MetLife Stadium",         "city": "New York/New Jersey"},
    {"match_id": 98,  "stage": "Quarterfinal", "date": "2026-07-09", "home_qualifier": "Winner M91",  "away_qualifier": "Winner M92",  "venue": "AT&T Stadium",            "city": "Dallas"},
    {"match_id": 99,  "stage": "Quarterfinal", "date": "2026-07-10", "home_qualifier": "Winner M93",  "away_qualifier": "Winner M94",  "venue": "NRG Stadium",             "city": "Houston"},
    {"match_id": 100, "stage": "Quarterfinal", "date": "2026-07-11", "home_qualifier": "Winner M95",  "away_qualifier": "Winner M96",  "venue": "SoFi Stadium",            "city": "Los Angeles"},

    # ── SEMIFINALS (July 14 – July 15) ──────────────────
    {"match_id": 101, "stage": "Semifinal",    "date": "2026-07-14", "home_qualifier": "Winner M97",  "away_qualifier": "Winner M98",  "venue": "MetLife Stadium",         "city": "New York/New Jersey"},
    {"match_id": 102, "stage": "Semifinal",    "date": "2026-07-15", "home_qualifier": "Winner M99",  "away_qualifier": "Winner M100", "venue": "AT&T Stadium",            "city": "Dallas"},

    # ── THIRD PLACE & FINAL ──────────────────────────────
    {"match_id": 103, "stage": "Third Place",  "date": "2026-07-18", "home_qualifier": "Loser M101",  "away_qualifier": "Loser M102",  "venue": "Hard Rock Stadium",       "city": "Miami"},
    {"match_id": 104, "stage": "Final",        "date": "2026-07-19", "home_qualifier": "Winner M101", "away_qualifier": "Winner M102", "venue": "MetLife Stadium",         "city": "New York/New Jersey"},
]


if __name__ == "__main__":

    # File 1: Group stage — real schedule with dates and venues
    fixtures_df = build_fixtures_df()
    fixtures_df.to_csv(
        os.path.join(SAVE_PATH, "wc2026_group_stage.csv"), index=False
    )
    print(f"Group stage: {len(fixtures_df)} matches saved")

    # File 2: Knockout bracket — confirmed R32 pairings through to Final
    knockout_df = pd.DataFrame(KNOCKOUT_BRACKET)
    knockout_df["date"] = pd.to_datetime(knockout_df["date"])
    # home/away team unknown until groups finish — simulation fills these in
    knockout_df["home_team"] = None
    knockout_df["away_team"] = None
    knockout_df["winner"]    = None
    knockout_df.to_csv(
        os.path.join(SAVE_PATH, "wc2026_knockout.csv"), index=False
    )
    print(f"Knockout bracket: {len(knockout_df)} matches saved")
    print("\nFiles saved to data/raw/api_football/")