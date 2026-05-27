import pandas as pd
import numpy as np

# Mapping for team names to standardize franchise renames and spelling errors
TEAM_NAME_MAPPING = {
    'Rising Pune Supergiants': 'Rising Pune Supergiant',
    'Delhi Daredevils': 'Delhi Capitals',
    # We keep Deccan Chargers and Sunrisers Hyderabad separate as they are different franchises,
    # and Pune Warriors and Rising Pune Supergiant separate.
}

# Mapping for venue names to standardize spelling and format differences
VENUE_MAPPING = {
    'M. Chinnaswamy Stadium': 'M Chinnaswamy Stadium',
    'Feroz Shah Kotla Ground': 'Feroz Shah Kotla',
    'Feroz Shah Kotla': 'Feroz Shah Kotla',
    'IS Bindra Stadium': 'Punjab Cricket Association IS Bindra Stadium, Mohali',
    'Punjab Cricket Association Stadium, Mohali': 'Punjab Cricket Association IS Bindra Stadium, Mohali',
    'Punjab Cricket Association IS Bindra Stadium': 'Punjab Cricket Association IS Bindra Stadium, Mohali',
    'M. A. Chidambaram Stadium': 'MA Chidambaram Stadium, Chepauk',
    'MA Chidambaram Stadium, Chepauk': 'MA Chidambaram Stadium, Chepauk',
    'Rajiv Gandhi International Stadium, Uppal': 'Rajiv Gandhi International Stadium, Uppal',
    'Rajiv Gandhi Intl. Cricket Stadium': 'Rajiv Gandhi International Stadium, Uppal',
    'Subrata Roy Sahara Stadium': 'Maharashtra Cricket Association Stadium',
    'MCA Stadium': 'Maharashtra Cricket Association Stadium',
    'Sardar Patel Stadium, Motera': 'Narendra Modi Stadium', # Motera is Narendra Modi stadium now
}

# Venue to City mapping for missing cities
VENUE_CITY_MAPPING = {
    'M Chinnaswamy Stadium': 'Bengaluru',
    'MA Chidambaram Stadium, Chepauk': 'Chennai',
    'Feroz Shah Kotla': 'Delhi',
    'Eden Gardens': 'Kolkata',
    'Wankhede Stadium': 'Mumbai',
    'Rajiv Gandhi International Stadium, Uppal': 'Hyderabad',
    'Punjab Cricket Association IS Bindra Stadium, Mohali': 'Mohali',
    'Sawai Mansingh Stadium': 'Jaipur',
    'Maharashtra Cricket Association Stadium': 'Pune',
    'Narendra Modi Stadium': 'Ahmedabad',
    'Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium': 'Visakhapatnam',
    'SuperSport Park': 'Centurion',
    'Kingsmead': 'Durban',
    'St George\'s Park': 'Port Elizabeth',
    'Buffalo Park': 'East London',
    'Newlands': 'Cape Town',
    'New Wanderers Stadium': 'Johannesburg',
    'De Beers Diamond Oval': 'Kimberley',
    'OUTsurance Oval': 'Bloemfontein',
    'Dubai International Cricket Stadium': 'Dubai',
    'Sharjah Cricket Stadium': 'Sharjah',
    'Sheikh Zayed Stadium': 'Abu Dhabi',
}

def clean_matches(matches_df):
    """
    Clean matches dataframe.
    - Standardize team names
    - Clean and standardize venue names
    - Fill missing cities based on venue
    - Convert and validate data types
    """
    if matches_df.empty:
        return matches_df

    total_rows = len(matches_df)
    df = matches_df.copy()

    try:
        # 1. Standardize team names in team1, team2, toss_winner, winner
        for col in ['team1', 'team2', 'toss_winner', 'winner']:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip().replace(TEAM_NAME_MAPPING)
                df[col] = df[col].replace('nan', np.nan)

        # 2. Standardize venue names
        if 'venue' in df.columns:
            df['venue'] = df['venue'].astype(str).str.strip().replace(VENUE_MAPPING)

        # 3. Fill missing cities
        if 'city' in df.columns and 'venue' in df.columns:
            df['city'] = df['city'].astype(str).str.strip().replace('nan', np.nan)
            missing_city_mask = df['city'].isna()
            df.loc[missing_city_mask, 'city'] = df.loc[missing_city_mask, 'venue'].map(VENUE_CITY_MAPPING)
            df['city'] = df['city'].fillna('Unknown')

        # 4. Handle missing/invalid dates and sort by date
        if 'date' in df.columns:
            try:
                df['date'] = pd.to_datetime(df['date'], format='mixed', errors='coerce')
            except (ValueError, TypeError):
                df['date'] = pd.to_datetime(df['date'], errors='coerce')
            df = df.sort_values(by='date').reset_index(drop=True)

        # 5. Handle runs and wickets columns
        for col in ['win_by_runs', 'win_by_wickets']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

        # 6. Season standardisation
        if 'season' in df.columns:
            df['season'] = pd.to_numeric(df['season'], errors='coerce')
            if 'date' in df.columns:
                df['season'] = df['season'].fillna(df['date'].dt.year)
            df['season'] = df['season'].astype('Int64')

        # 7. Safe validation
        required_cols = ['id', 'team1', 'team2']
        df = df.dropna(subset=required_cols)
        if 'id' in df.columns:
            df['id'] = pd.to_numeric(df['id'], errors='coerce')
            df = df.dropna(subset=['id'])
            df['id'] = df['id'].astype(int)

        cleaned_rows = len(df)
        dropped = total_rows - cleaned_rows
        if dropped > 0:
            print(f"Dropped {dropped} invalid or incomplete match rows during cleaning.")

    except Exception as e:
        print(f"Error occurred during match cleaning: {e}")
        return pd.DataFrame()

    return df


def clean_deliveries(deliveries_df):
    """
    Clean deliveries dataframe.
    - Standardize team names in batting_team and bowling_team
    - Fill null values in runs columns with 0
    - Convert data types to integers for runs
    """
    if deliveries_df.empty:
        return deliveries_df

    total_rows = len(deliveries_df)
    df = deliveries_df.copy()

    try:
        for col in ['batting_team', 'bowling_team']:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip().replace(TEAM_NAME_MAPPING)
                df[col] = df[col].replace('nan', np.nan)

        default_int_cols = {
            'wide_runs': 0,
            'bye_runs': 0,
            'legbye_runs': 0,
            'noball_runs': 0,
            'penalty_runs': 0,
            'batsman_runs': 0,
            'extra_runs': 0,
            'total_runs': 0,
            'ball': 0,
            'match_id': np.nan
        }
        for col, default in default_int_cols.items():
            if col not in df.columns:
                df[col] = default
            if df[col].dtype == object or col != 'match_id':
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(default)
            if col != 'match_id':
                df[col] = df[col].astype(int)

        player_cols = ['batsman', 'non_striker', 'bowler', 'player_dismissed']
        for col in player_cols:
            if col not in df.columns:
                df[col] = np.nan
            else:
                df[col] = df[col].astype(str).str.strip().replace('nan', np.nan)

        if 'dismissal_kind' not in df.columns:
            df['dismissal_kind'] = np.nan
        else:
            df['dismissal_kind'] = df['dismissal_kind'].astype(str).str.strip().replace('nan', np.nan)

        if 'match_id' in df.columns:
            df['match_id'] = pd.to_numeric(df['match_id'], errors='coerce')
            df = df.dropna(subset=['match_id'])
            df['match_id'] = df['match_id'].astype(int)

        cleaned_rows = len(df)
        dropped = total_rows - cleaned_rows
        if dropped > 0:
            print(f"Dropped {dropped} invalid or incomplete delivery rows during cleaning.")

    except Exception as e:
        print(f"Error occurred during delivery cleaning: {e}")
        return pd.DataFrame()

    return df

def clean_and_prepare_data(matches_df, deliveries_df):
    """
    Convenience function to clean both matches and deliveries dataframes.
    """
    print("Cleaning matches dataset...")
    cleaned_matches = clean_matches(matches_df)
    
    print("Cleaning deliveries dataset...")
    cleaned_deliveries = clean_deliveries(deliveries_df)
    
    return cleaned_matches, cleaned_deliveries

if __name__ == "__main__":
    # Test cleaning when run directly
    from data_loader import load_raw_data
    raw_matches, raw_deliveries = load_raw_data()
    clean_m, clean_d = clean_and_prepare_data(raw_matches, raw_deliveries)
    print(f"Cleaned matches: {len(clean_m)}, Cleaned deliveries: {len(clean_d)}")
