import sys
import requests
import pandas as pd
import time
import os
from datetime import datetime
from io import StringIO

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))

from config import ELO_PATH as SAVE_PATH

BASE_URL = "https://eloratings.net/"

REQUEST_DELAY = 1

os.makedirs(SAVE_PATH, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

COLUMN_NAMES = [
    "year",
    "month",
    "day",  # Cols 0-2: Date components
    "home_team",
    "away_team",  # Cols 3-4: Team codes (e.g. ES, FR)
    "home_score",
    "away_score",  # Cols 5-6: Match scoreline
    "tournament",  # Col  7:   Tournament type
    "venue",  # Col  8:   Venue country code
    "home_elo_change",  # Col  9:   Home team Elo change
    "home_elo_after",  # Col 10:   Home team Elo AFTER match
    "away_elo_after",  # Col 11:   Away team Elo AFTER match
    "home_rank_change",  # Col 12:   Home rank change (not needed)
    "away_rank_change",  # Col 13:   Away rank change (not needed)
    "home_rank_after",  # Col 14:   Home rank after match (not needed)
    "away_rank_after",  # Col 15:   Away rank after match (not needed)
]

# Listing all the World Cup teams
WORLD_CUP_TEAMS = [
    "Spain",
    "Argentina",
    "France",
    "England",
    "Brazil",
    "Portugal",
    "Colombia",
    "Netherlands",
    "Ecuador",
    "Croatia",
    "Germany",
    "Norway",
    "Japan",
    "Turkey",
    "Switzerland",
    "Uruguay",
    "Mexico",
    "Belgium",
    "Senegal",
    "Paraguay",
    "Austria",
    "Morocco",
    "Canada",
    "Australia",
    "Scotland",
    "Iran",
    "South_Korea",
    "Algeria",
    "Czechia",
    "United_States",
    "Panama",
    "Uzbekistan",
    "Sweden",
    "Egypt",
    "Jordan",
    "Ivory_Coast",
    "DR_Congo",
    "Tunisia",
    "Iraq",
    "Bosnia_and_Herzegovina",
    "New_Zealand",
    "Cape_Verde",
    "Saudi_Arabia",
    "Haiti",
    "South_Africa",
    "Ghana",
    "Curacao",
    "Qatar",
]

ALL_TEAMS = WORLD_CUP_TEAMS + ['Abkhazia', 'Afghanistan', 'Albania', 'Alderney', 'Ambazonia', 'American_Samoa', 
                               'Andalusia', 'Andorra', 'Angola', 'Anguilla', 'Antigua_and_Barbuda', 'Arameans_Suryoye', 
                               'Armenia', 'Artsakh', 'Aruba', 'Aymara', 'Azerbaijan', 'Bahamas', 'Bahrain', 'Bangladesh', 
                               'Barawa', 'Barbados', 'Basque_Country', 'Belarus', 'Belize', 'Benin', 'Bermuda', 'Bhutan', 
                               'Biafra', 'Bolivia', 'Bonaire', 'Botswana', 'British_Virgin_Islands', 'Brittany', 'Brunei', 
                               'Bulgaria', 'Burkina_Faso', 'Burundi', 'Cambodia', 'Cameroon', 'Canary_Islands', 'Cascadia', 
                               'Catalonia', 'Cayman_Islands', 'Central_African_Republic', 'Chad', 'Chagos_Islands', 'Chameria', 
                               'Chechnya', 'Chile', 'China_PR', 'Cilento', 'Comoros', 'Congo', 'Cook_Islands', 'Corsica', 'Costa_Rica',
                               'County_of_Nice', 'Crimea', 'Cuba', 'Cyprus', 'Czechoslovakia', 'Darfur', 'Denmark', 'Djibouti', 'Dominica', 
                               'Dominican_Republic', 'Donetsk_PR', 'Délvidék', 'East_Turkestan', 'El_Salvador', 'Elba_Island', 'Ellan_Vannin', 
                               'Equatorial_Guinea', 'Eritrea', 'Estonia', 'Eswatini', 'Ethiopia', 'Falkland_Islands', 'Faroe_Islands', 
                               'Felvidék', 'Fiji', 'Finland', 'Franconia', 'French_Guiana', 'Frøya', 'Gabon', 'Galicia', 'Gambia', 'Georgia',
                               'German_DR', 'Gibraltar', 'Gotland', 'Gozo', 'Greece', 'Greenland', 'Grenada', 'Guadeloupe', 'Guam', 'Guatemala',
                               'Guernsey', 'Guinea', 'Guinea-Bissau', 'Guyana', 'Găgăuzia', 'Hitra', 'Hmong', 'Honduras', 'Hong_Kong', 'Hungary',
                               'Iceland', 'India', 'Indonesia', 'Iraqi_Kurdistan', 'Isle_of_Man', 'Isle_of_Wight', 'Israel', 'Italy', 'Jamaica',
                               'Jersey', 'Kabylia', 'Kazakhstan', 'Kenya', 'Kernow', 'Kiribati', 'Kosovo', 'Kurdistan', 'Kuwait', 'Kyrgyzstan',
                               'Kárpátalja', 'Laos', 'Latvia', 'Lebanon', 'Lesotho', 'Liberia', 'Libya', 'Liechtenstein', 'Lithuania', 'Luhansk_PR',
                               'Luxembourg', 'Macau', 'Madagascar', 'Madrid', 'Malawi', 'Malaysia', 'Maldives', 'Mali', 'Malta', 'Mapuche',
                               'Marshall_Islands', 'Martinique', 'Matabeleland', 'Maule_Sur', 'Mauritania', 'Mauritius', 'Mayotte', 'Menorca',
                               'Micronesia', 'Moldova', 'Monaco', 'Mongolia', 'Montenegro', 'Montserrat', 'Mozambique', 'Myanmar', 'Namibia',
                               'Nepal', 'New_Caledonia', 'Nicaragua', 'Niger', 'Nigeria', 'North_Korea', 'North_Macedonia', 'Northern_Cyprus',
                               'Northern_Ireland', 'Northern_Mariana_Islands', 'Occitania', 'Oman', 'Orkney', 'Padania', 'Pakistan', 'Palau',
                               'Palestine', 'Panjab', 'Papua_New_Guinea', 'Parishes_of_Jersey', 'Peru', 'Philippines', 'Poland', 'Provence',
                               'Puerto_Rico', 'Quebec', 'Raetia', 'Republic_of_Ireland', 'Republic_of_St._Pauli', 'Rhodes', 'Romani_people',
                               'Romania', 'Russia', 'Rwanda', 'Ryūkyū', 'Réunion', 'Saare_County', 'Saint_Barthélemy', 'Saint_Helena',
                               'Saint_Kitts_and_Nevis', 'Saint_Lucia', 'Saint_Martin', 'Saint_Pierre_and_Miquelon', 'Saint_Vincent_and_the_Grenadines',
                               'Samoa', 'San_Marino', 'Sark', 'Saugeais', 'Sealand', 'Seborga', 'Serbia', 'Seychelles', 'Shetland', 'Sierra_Leone',
                               'Silesia', 'Singapore', 'Sint_Maarten', 'Slovakia', 'Slovenia', 'Solomon_Islands', 'Somalia', 'Somaliland', 'South_Ossetia',
                               'South_Sudan', 'Sri_Lanka', 'Sudan', 'Suriname', 'Surrey', 'Syria', 'Székely_Land', 'Sápmi', 'São_Tomé_and_Príncipe',
                               'Tahiti', 'Taiwan', 'Tajikistan', 'Tamil_Eelam', 'Tanzania', 'Thailand', 'Tibet', 'Ticino', 'Timor-Leste', 'Togo', 'Tonga',
                               'Trinidad_and_Tobago', 'Turkmenistan', 'Turks_and_Caicos_Islands', 'Tuvalu', 'Two_Sicilies', 'Uganda', 'Ukraine',
                               'United_Arab_Emirates', 'United_Koreans_in_Japan', 'United_States_Virgin_Islands', 'Vanuatu', 'Vatican_City', 'Venezuela',
                               'Vietnam', 'Wales', 'Wallis_Islands_and_Futuna', 'West_Papua', 'Western_Armenia', 'Western_Isles', 'Western_Sahara', 'Yemen',
                               'Ynys_Môn', 'Yorkshire', 'Yoruba_Nation', 'Yugoslavia', 'Zambia', 'Zanzibar', 'Zimbabwe', 'Åland_Islands']

def detect_team_code(df, team_name):
    """
    Detects the 2-letter team code used in the Elo dataset for a given team name.
    This is necessary because the Elo dataset uses country codes instead of full names.

    Parameters:
        df (DataFrame): The parsed TSV data.
        team_name (str): The full name of the team to detect (e.g. "Spain").

    Returns:
        str: The detected 2-letter team code (e.g. "ES") or None if not found.
    """

    # Combine home and away team columns into one series
    all_codes = pd.concat([df["home_team"], df["away_team"]])
    code_counts = all_codes.value_counts()

    # Team's own code appears once per match, while opponents codes appear way less
    team_code = code_counts.index[0]

    print(f"Detected code for {team_name}: {team_code}")
    return team_code


def fetch_team_elo(team_name):
    """
    Fetches and parses the complete Elo rating history for one team.

    For each match we extract:
    - The date of the match
    - The team's Elo rating AFTER the match

    We use the post-match Elo as the "current" rating up until
    the next match — so when we look up a team's Elo for any
    given date, we take the most recent post-match rating before
    that date.

    Parameters:
        team_name (str): Team name matching eloratings.net URL
                         e.g. "Spain", "United_States"

    Returns:
        DataFrame with columns [date, team, elo_rating]
        or None if fetch/parse fails
    """

    url = f"{BASE_URL}{team_name}.tsv"

    # --- Step 1: Fetch the TSV file ---
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Failed to fetch {team_name}: {e}")
        return None

    # --- Step 2: Parse the TSV into a DataFrame ---
    try:
        df = pd.read_csv(
            StringIO(response.text),
            sep="\t",  # Tab-separated
            header=None,  # No header row in file
            names=COLUMN_NAMES,  # Apply our column names
            # Some rows have fewer than 16 columns — fill with NaN
            on_bad_lines="skip",
        )
    except Exception as e:
        print(f"Failed to parse {team_name}: {e}")
        return None
    
    # -------------------------------------------------------
    # FIX: Convert year/month/day to numeric before filtering
    # Some teams have TSVs with different structures causing
    # these columns to be parsed as strings instead of ints.
    # errors="coerce" turns any unparseable value into NaN
    # so we can safely drop those rows.
    # -------------------------------------------------------
    df["year"]  = pd.to_numeric(df["year"],  errors="coerce")
    df["month"] = pd.to_numeric(df["month"], errors="coerce")
    df["day"]   = pd.to_numeric(df["day"],   errors="coerce")

    # Drop rows where conversion failed entirely
    before = len(df)
    df = df.dropna(subset=["year", "month", "day"])
    dropped = before - len(df)
    if dropped > 0:
        print(f"{team_name}: dropped {dropped} rows with non-numeric dates")

    # Convert to int now that NaN rows are gone
    df["year"]  = df["year"].astype(int)
    df["month"] = df["month"].astype(int)
    df["day"]   = df["day"].astype(int)

    # --- Step 3: Build the date column ---
    # Some historical records have month=0 or day=0 (e.g. 1956-00-00)
    # meaning only the year was recorded — these are invalid dates.
    # We handle this in two steps:

    # Step 3a: Remove rows with invalid month or day values
    # A valid date requires month between 1-12 and day between 1-31
    before = len(df)
    df = df[(df["month"] >= 1) & (df["month"] <= 12) &
            (df["day"]   >= 1) & (df["day"]   <= 31)]
    dropped = before - len(df)
    if dropped > 0:
        print(f"Dropped {dropped} rows with invalid dates for {team_name}")
    # Step 3b: Parse the remaining valid dates
    try:
        df["date"] = pd.to_datetime(df[["year", "month", "day"]].rename(columns={"year": "year", "month": "month", "day": "day"}),
                                    errors="coerce")  # Just in case, coerce any remaining invalid dates to NaT
    except Exception as e:
        print(f"Failed to parse dates for {team_name}: {e}")
        return None
    # Step 3c: Drop any rows where date parsing failed (NaT)
    nat_count = df["date"].isna().sum()
    if nat_count > 0:
        print(f"Dropped {nat_count} rows with unparseable dates for {team_name}")
        df = df.dropna(subset=["date"])
    if df.empty:
        print(f"No valid date records left for {team_name} after cleaning.")
        return None
    # --- Step 4: Detect this team's country code ---
    team_code = detect_team_code(df, team_name)

    # --- Step 5: Extract this team's Elo rating for each match ---
    # When the team is HOME → their Elo is in home_elo_after (col 10)
    # When the team is AWAY → their Elo is in away_elo_after (col 11)

    def get_team_elo(row):
        """Returns this team's post-match Elo for a single row"""
        if row["home_team"] == team_code:
            return row["home_elo_after"]
        elif row["away_team"] == team_code:
            return row["away_elo_after"]
        else:
            # Row doesn't involve this team — shouldn't happen
            return None

    df["elo_rating"] = df.apply(get_team_elo, axis=1)

    # --- Step 6: Keep only what we need ---
    result = df[["date", "elo_rating"]].copy()
    result["team"] = team_name.replace("_", " ")

    # Drop any rows where we couldn't get an Elo rating
    result = result.dropna(subset=["elo_rating"])

    # Convert Elo to integer
    result["elo_rating"] = result["elo_rating"].astype(int)

    # Sort oldest to newest
    result = result.sort_values("date").reset_index(drop=True)

    print(
        f"{team_name}: {len(result)} Elo records "
        f"({result['date'].min().year}–{result['date'].max().year})"
    )

    return result


def scrape_all_teams(teams, save_path):
    """
    Fetches Elo ratings for all teams and saves them in one combined CSV file.
    """
    all_team_data = []

    for i, team in enumerate(teams):
        print(f"Fetching {i + 1}/{len(teams)}: {team}")
        team_df = fetch_team_elo(team)
        if team_df is not None:
            all_team_data.append(team_df)
        if i < len(teams) - 1:  # Don't delay after the last request
            time.sleep(REQUEST_DELAY)
    if not all_team_data:
        print("No data fetched for any team.")
        return None
    combined_df = pd.concat(all_team_data, ignore_index=True)
    timestamp = datetime.today().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(save_path, f"elo_ratings_{timestamp}.csv")
    combined_df.to_csv(filepath, index=False)

    print(f"\n{'=' * 50}")
    print(f"Saved to: {filepath}")
    print(f"Total records: {len(combined_df)}")
    print(f"Teams scraped: {combined_df['team'].nunique}")
    print("\nSample:")
    print(combined_df.head(10).to_string())

    return combined_df


if __name__ == "__main__":
    print("Starting Elo ratings scrape...")
    print(f"Teams to fetch: {len(ALL_TEAMS)}")
    print("=" * 50)

    elo_df = scrape_all_teams(ALL_TEAMS, SAVE_PATH)
