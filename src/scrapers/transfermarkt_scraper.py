import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re
import os
from datetime import datetime
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
from config import TRANSFERMARKT_PATH as SAVE_PATH

os.makedirs(SAVE_PATH, exist_ok=True)

HEADERS = {
    "User-Agent":      "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Referer":         "https://www.transfermarkt.com/"
}

WC_TEAMS = {
    # Group A
    "Mexico":                  ("mexico",                   6303),
    "South Korea":             ("sudkorea",                 3589),
    "South Africa":            ("sudafrika",                3806),
    "Czechia":                 ("tschechien",               3445),
    # Group B
    "Canada":                  ("kanada",                   3510),
    "Switzerland":             ("schweiz",                  3384),
    "Qatar":                   ("katar",                   14162),
    "Bosnia and Herzegovina":  ("bosnien-herzegowina",      3446),
    # Group C
    "Brazil":                  ("brasilien",                3439),
    "Morocco":                 ("marokko",                  3575),
    "Haiti":                   ("haiti",                   14161),
    "Scotland":                ("schottland",               3380),
    # Group D
    "United States":           ("vereinigte-staaten",       3505),
    "Paraguay":                ("paraguay",                 3581),
    "Australia":               ("australien",               3433),
    "Turkey":                  ("turkei",                   3381),
    # Group E
    "Germany":                 ("deutschland",              3262),
    "Curacao":                 ("curacao",                 32364),
    "Ivory Coast":             ("elfenbeinkuste",           3591),
    "Ecuador":                 ("ecuador",                  5750),
    # Group F
    "Netherlands":             ("niederlande",              3379),
    "Japan":                   ("japan",                    3435),
    "Sweden":                  ("schweden",                 3557),
    "Tunisia":                 ("tunesien",                 3670),
    # Group G
    "Belgium":                 ("belgien",                  3382),
    "Egypt":                   ("agypten",                  3672),
    "Iran":                    ("iran",                     3582),
    "New Zealand":             ("neuseeland",               9171),
    # Group H
    "Spain":                   ("spanien",                  3375),
    "Cape Verde":              ("kap-verde",                4311),
    "Saudi Arabia":            ("saudi-arabien",            3807),
    "Uruguay":                 ("uruguay",                  3449),
    # Group I
    "France":                  ("frankreich",               3377),
    "Senegal":                 ("senegal",                  3499),
    "Norway":                  ("norwegen",                 3440),
    "Iraq":                    ("irak",                     3560),
    # Group J
    "Argentina":               ("argentinien",              3437),
    "Algeria":                 ("algerien",                 3614),
    "Austria":                 ("osterreich",               3383),
    "Jordan":                  ("jordanien",               15737),
    # Group K
    "Portugal":                ("portugal",                 3300),
    "DR Congo":                ("demokratische-republik-kongo", 3854),
    "Uzbekistan":              ("usbekistan",               3563),
    "Colombia":                ("kolumbien",                3816),
    # Group L
    "England":                 ("england",                  3299),
    "Croatia":                 ("kroatien",                 3556),
    "Ghana":                   ("ghana",                    3441),
    "Panama":                  ("panama",                   3577),
}

def parse_market_value(value_str):
    """
    Parses a market value string from Transfermarkt and converts it to a float in millions of euros.
    Examples:
        "€50m" -> 50.0
        "€1.2bn" -> 1200.0
        "€500k" -> 0.5
    """
    if not value_str or value_str == ["-", "", "?"]:
        return None
    
    value_str = value_str.strip().replace("€", "").replace(",", ".")
    
    try:
        if "bn" in value_str:
            return float(value_str.replace("bn", "")) * 1000
        elif "m" in value_str:
            return float(value_str.replace("m", ""))
        elif "k" in value_str:
            return float(value_str.replace("k", "")) * 0.001
        else:
            return float(value_str)
    except ValueError:
        return None

def parse_squad(soup, team_name):
    """
    Parses the Transfermarkt squad page for one team.

    Confirmed cell structure (from debug output):
        Cell 00: Jersey number
        Cell 01: Player inline-table (photo + name + position)
        Cell 02: Empty — extra cell that shifts all indices
        Cell 03: Player name text (class='hauptlink')
        Cell 04: Position text
        Cell 05: Date of birth and age "DD/MM/YYYY (age)"
        Cell 06: Club — image link, need find("a") not get_text()
        Cell 07: Height "1,94m"
        Cell 08: Preferred foot
        Cell 09: International caps
        Cell 10: International goals ("-" means 0)
        Cell 11: International debut date
        Cell 12: Market value (class='rechts hauptlink')
    """
    squad_table = soup.find("table", {"class": "items"})
    if not squad_table:
        print(f"Could not find squad table for {team_name}")
        return None
    
    players = []
    rows = squad_table.find_all("tr")
    
    for row in rows:
        if not row.find("table", {"class": "inline-table"}):
            continue  # Skip non-player rows
        
        cells = row.find_all("td")
        
        if len(cells) < 13:
            continue  # Skip rows that don't have enough cells
        
        try:
            # Jersey number(Cell 00)
            number = cells[0].get_text(strip=True)
            
            # Player name (Cell 03)
            name = cells[3].get_text(strip=True)
            
            # Player ID from the link in Cell 01
            player_link = row.find("table", {"class": "inline-table"}).find("a")
            player_url = player_link.get("href", "") if player_link else ""
            player_id = player_url.split("/")[-1] if "/" in player_url else None
            
            # Position (Cell 04)
            position = cells[4].get_text(strip=True)
            
            #Date of birth and age (Cell 05)
            dob_text = cells[5].get_text(strip=True)
            
            # Extract date of birth and age
            dob_match = re.search(r'(\d{2}/\d{2}/\d{4})', dob_text)
            dob = dob_match.group(1) if dob_match else None
            
            age_match = re.search(r'\((\d+)\)', dob_text)
            age = int(age_match.group(1)) if age_match else None
            
            # Club (Cell 06)
            # Transfermarkt club cells use an image link — the club name
            # is in the 'title' attribute, not visible link text
            club_link = cells[6].find("a")
            club = None
            if club_link:
                # Try visible text first
                club = club_link.get_text(strip=True)
                # Fall back to title attribute (where TM stores the club name)
                if not club:
                    club = club_link.get("title", None)
                # Last resort: try the img alt text inside the link
                if not club:
                    club_img = club_link.find("img")
                    if club_img:
                        club = club_img.get("alt", None)
            
            # Height (Cell 07)
            height_text = cells[7].get_text(strip=True)
            height_match = re.search(r'(\d)[,.](\d{2})', height_text)
            height_cm = None
            if height_match:
                height_cm = (int(height_match.group(1)) *100 + int(height_match.group(2)))
                
            # Preferred foot (Cell 08)
            foot = cells[8].get_text(strip=True)
            foot = foot if foot else None
            
            # International caps (Cell 09)
            caps_text = cells[9].get_text(strip=True)
            try:
                caps = int(caps_text)
            except ValueError:
                caps = None
            
            # International goals (Cell 10)
            goals_text = cells[10].get_text(strip=True)
            try:
                intl_goals = int(goals_text)
            except ValueError:
                intl_goals = 0 if goals_text == "-" else None
                
            # Debut date (Cell 11)
            debut = cells[11].get_text(strip=True)
            debut = debut if debut and debut != "-" else None
            
            # Market value (Cell 12)
            market_value_raw = cells[12].get_text(strip=True)
            market_value_m = parse_market_value(market_value_raw)
            
            players.append({
                "team":             team_name,
                "number":           number,
                "name":             name,
                "player_id":        player_id,
                "position":         position,
                "date_of_birth":    dob,
                "age":              age,
                "club":             club,
                "height_cm":        height_cm,
                "foot":             foot,
                "caps":             caps,
                "international_goals": intl_goals,
                "debut":            debut,
                "market_value_m":   market_value_m
            })
            
        except Exception as e:
            print(f"Error parsing player row for {team_name}: {e}")
            continue
        
    if not players:
        print(f"No players parsed for {team_name}")
        return None
    
    df = pd.DataFrame(players)
    
    print(f"{team_name}: {len(df)} players | "
          f"Total squad value: €{df['market_value_m'].sum():.1f}m | "
          f"Avg age: {df['age'].mean():.1f}")

    return df

def fetch_team_squad(team_name, slug, team_id):
    """
    Fetches the squad page for one team and parses it.

        Parameters:
            team_name (str): Team name for labelling output
            slug (str): URL slug for the team on Transfermarkt (e.g. "spanien")
            team_id (int): Team ID for constructing the URL
        
        Returns:
            DataFrame with one row per player, or None if fetch/parse fails
    """
    
    url = (f"https://www.transfermarkt.com/{slug}/kader/"
           f"verein/{team_id}/saison_id/2026/plus/1")
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Failed to fetch squad for {team_name}: {e}")
        return None
    
    soup = BeautifulSoup(response.text, "html.parser")
    
    title = soup.title.text if soup.title else ""
    if "squad" not in title.lower() and "kader" not in title.lower():
        print(f"Unexpected page structure for {team_name} squad")
    
    return parse_squad(soup, team_name)

def scrape_all_teams():
    """
    Main function to scrape squad data for all World Cup teams and save to CSV.
    """
    all_squads = []
    
    for i, (team_name, (slug, team_id)) in enumerate(WC_TEAMS.items()):
        print(f"\nScraping {i+1}/{len(WC_TEAMS)}: {team_name}")
        squad_df = fetch_team_squad(team_name, slug, team_id)
        if squad_df is not None:
            all_squads.append(squad_df)
        
        if i < len(WC_TEAMS) - 1:
            time.sleep(3)  # Be polite and avoid hammering the server
            
    if not all_squads:
        print("No squads scraped successfully.")
        return None

    combined = pd.concat(all_squads, ignore_index=True)
        
    timestamp = datetime.today().strftime("%Y-%m-%d")
    filepath = os.path.join(SAVE_PATH, f"squads_{timestamp}.csv")
    combined.to_csv(filepath, index=False)
        
    print(f"\n{'='*55}")
    print(f"Saved: {filepath}")
    print(f"Teams:   {combined['team'].nunique()}")
    print(f"Players: {len(combined)}")
    print("\nTop 10 highest value players:")
    top10 = combined.nlargest(10, "market_value_m")[
        ["name", "team", "position", "market_value_m"]
    ]
    print(top10.to_string())

    return combined

if __name__ == "__main__":
# --- Test on Spain first before running all 48 ---
    print("Testing parser on Spain...")
    print("=" * 55)

    response = requests.get(
        "https://www.transfermarkt.com/spanien/kader/verein/3375/saison_id/2026/plus/1",
        headers=HEADERS,
        timeout=15
    )
    soup = BeautifulSoup(response.text, "html.parser")
    test_df = parse_squad(soup, "Spain")

    if test_df is not None:
        print("\nSample output:")
        pd.set_option("display.max_columns", None)
        pd.set_option("display.width", 200)
        print(test_df[["name", "position", "age", "club",
                    "height_cm", "foot", "caps",
                    "market_value_m"]].to_string())

        confirm = input("\nDoes this look correct? Run all 48 teams? (y/n): ")
        if confirm.lower() == "y":
            scrape_all_teams()
            
            
