import os
import urllib.request
import pandas as pd

# URLs for matches.csv and deliveries.csv from a reliable public repository
MATCHES_URL = os.environ.get(
    "MATCHES_URL",
    "https://raw.githubusercontent.com/valmetisrinivas/CYO_IPL-Cricket_Predictions/master/data/matches.csv"
)
DELIVERIES_URL = os.environ.get(
    "DELIVERIES_URL",
    "https://raw.githubusercontent.com/valmetisrinivas/CYO_IPL-Cricket_Predictions/master/data/deliveries.csv"
)

# Local paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
MATCHES_PATH = os.path.join(DATA_DIR, "matches.csv")
DELIVERIES_PATH = os.path.join(DATA_DIR, "deliveries.csv")

REQUIRED_MATCHES_COLUMNS = [
    'id', 'season', 'team1', 'team2', 'winner', 'toss_winner',
    'toss_decision', 'win_by_runs', 'win_by_wickets', 'venue', 'date'
]
REQUIRED_DELIVERIES_COLUMNS = [
    'match_id', 'inning', 'batting_team', 'bowling_team', 'batsman',
    'bowler', 'player_dismissed', 'dismissal_kind', 'wide_runs',
    'noball_runs', 'batsman_runs', 'total_runs', 'ball'
]


def ensure_data_directory():
    """Ensure that the data directory exists."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f"Created directory: {DATA_DIR}")


def download_file(url, destination_path):
    """Download a file with progress reporting."""
    print(f"Downloading from {url} to {destination_path}...")
    try:
        req = urllib.request.Request(
            url,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req) as response, open(destination_path, 'wb') as out_file:
            content_length = response.getheader('Content-Length')
            total_size = int(content_length) if content_length else None
            downloaded = 0
            block_size = 1024 * 8

            while True:
                buffer = response.read(block_size)
                if not buffer:
                    break
                downloaded += len(buffer)
                out_file.write(buffer)
                if total_size:
                    percent = int(downloaded * 100 / total_size)
                    # print(f"\rProgress: {percent}% ({downloaded}/{total_size} bytes)", end="")
            print(f"\nDownload completed successfully: {destination_path}")
        return True
    except Exception as e:
        print(f"\nError downloading file: {e}")
        if os.path.exists(destination_path):
            try:
                os.remove(destination_path)
            except OSError:
                pass
        return False


def check_and_download_datasets():
    """Download datasets if they are missing."""
    ensure_data_directory()

    success = True
    if not os.path.exists(MATCHES_PATH):
        print("matches.csv not found.")
        success = success and download_file(MATCHES_URL, MATCHES_PATH)
    else:
        print("matches.csv already exists.")

    if not os.path.exists(DELIVERIES_PATH):
        print("deliveries.csv not found.")
        success = success and download_file(DELIVERIES_URL, DELIVERIES_PATH)
    else:
        print("deliveries.csv already exists.")

    return success


def validate_csv_columns(df, required_columns, name):
    """Validate required columns exist in the loaded CSV."""
    if df.empty:
        return True
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        print(f"Warning: {name} is missing required columns: {missing}")
        return False
    return True


def load_raw_data():
    """
    Load matches and deliveries datasets into memory.
    Downloads them first if they do not exist.
    """
    check_and_download_datasets()

    matches_df = pd.DataFrame()
    deliveries_df = pd.DataFrame()

    try:
        if os.path.exists(MATCHES_PATH):
            matches_df = pd.read_csv(MATCHES_PATH)
            print(f"Loaded {len(matches_df)} matches from CSV.")
            validate_csv_columns(matches_df, REQUIRED_MATCHES_COLUMNS, "matches.csv")
        else:
            print("Warning: matches.csv does not exist. Creating empty DataFrame.")
    except Exception as e:
        print(f"Error reading matches.csv: {e}")
        matches_df = pd.DataFrame()

    try:
        if os.path.exists(DELIVERIES_PATH):
            deliveries_df = pd.read_csv(DELIVERIES_PATH)
            print(f"Loaded {len(deliveries_df)} deliveries from CSV.")
            validate_csv_columns(deliveries_df, REQUIRED_DELIVERIES_COLUMNS, "deliveries.csv")
        else:
            print("Warning: deliveries.csv does not exist. Creating empty DataFrame.")
    except Exception as e:
        print(f"Error reading deliveries.csv: {e}")
        deliveries_df = pd.DataFrame()

    return matches_df, deliveries_df


if __name__ == "__main__":
    load_raw_data()
