import pandas as pd
import numpy as np

class IPLAnalytics:
    def __init__(self, matches_df, deliveries_df):
        self.matches_df = matches_df
        self.deliveries_df = deliveries_df

        if not matches_df.empty and not deliveries_df.empty:
            if 'season' not in matches_df.columns:
                matches_df['season'] = pd.NA
            self.merged_df = pd.merge(
                deliveries_df,
                matches_df[['id', 'season', 'venue']],
                left_on='match_id',
                right_on='id',
                how='inner'
            )
        else:
            self.merged_df = pd.DataFrame()

    @staticmethod
    def _normalize_season(season):
        if season is None:
            return None
        if isinstance(season, str):
            season = season.strip()
            if season == '' or season.lower() == 'all':
                return None
        try:
            return int(season)
        except (TypeError, ValueError):
            return None

    def get_seasons(self):
        """Get sorted list of all seasons."""
        if self.matches_df.empty or 'season' not in self.matches_df.columns:
            return []
        seasons = pd.to_numeric(self.matches_df['season'], errors='coerce').dropna().astype(int)
        return sorted(seasons.unique().tolist(), reverse=True)

    def get_teams(self):
        """Get sorted list of all unique teams."""
        if self.matches_df.empty:
            return []
        teams = set(self.matches_df['team1'].dropna().unique()) | set(self.matches_df['team2'].dropna().unique())
        return sorted(list(teams))

    def get_venues(self):
        """Get sorted list of all unique venues."""
        if self.matches_df.empty:
            return []
        return sorted(self.matches_df['venue'].dropna().unique().tolist())

    def get_team_wins_summary(self, season=None):
        """
        Calculate win-loss stats for all teams, optionally filtered by season.
        """
        df_matches = self.matches_df
        season_value = self._normalize_season(season)
        if season_value is not None and 'season' in df_matches.columns:
            df_matches = df_matches[df_matches['season'] == season_value]

        if df_matches.empty:
            return pd.DataFrame()

        t1_counts = df_matches['team1'].value_counts()
        t2_counts = df_matches['team2'].value_counts()
        matches_played = t1_counts.add(t2_counts, fill_value=0).astype(int)

        matches_won = df_matches['winner'].value_counts().astype(int)

        summary = pd.DataFrame({
            'Played': matches_played,
            'Won': matches_won
        }).fillna(0).astype(int)

        summary['Lost'] = summary['Played'] - summary['Won']
        summary['WinRate'] = summary.apply(
            lambda row: round(row['Won'] / row['Played'] * 100, 2) if row['Played'] > 0 else 0.0,
            axis=1
        )
        summary = summary.sort_values(by='Won', ascending=False)
        summary = summary.reset_index().rename(columns={'index': 'Team'})

        return summary

    def get_season_wise_wins(self):
        """
        Calculate wins per season for each team.
        """
        if self.matches_df.empty or 'season' not in self.matches_df.columns:
            return pd.DataFrame()

        season_wins = self.matches_df.groupby(['season', 'winner']).size().unstack(fill_value=0)
        return season_wins

    def get_batsman_stats(self, season=None, team=None, top_n=50):
        """
        Calculate batsman statistics with optional season and team filters.
        """
        df = self.merged_df
        if df.empty:
            return pd.DataFrame()

        season_value = self._normalize_season(season)
        if season_value is not None and 'season' in df.columns:
            df = df[df['season'] == season_value]

        if team is not None and 'batting_team' in df.columns:
            df = df[df['batting_team'] == team]

        if df.empty:
            return pd.DataFrame()

        for col in ['wide_runs', 'batsman_runs', 'ball', 'match_id']:
            if col not in df.columns:
                df[col] = 0

        if 'player_dismissed' not in df.columns:
            df['player_dismissed'] = np.nan

        runs = df.groupby('batsman')['batsman_runs'].sum()
        balls_faced = df[df['wide_runs'] == 0].groupby('batsman')['ball'].count()
        dismissed_mask = df['player_dismissed'].notna() & (df['player_dismissed'] == df['batsman'])
        dismissals = df[dismissed_mask].groupby('player_dismissed').size()
        fours = df[df['batsman_runs'] == 4].groupby('batsman').size()
        sixes = df[df['batsman_runs'] == 6].groupby('batsman').size()
        innings = df.groupby('batsman')['match_id'].nunique()

        stats = pd.DataFrame({
            'Innings': innings,
            'Runs': runs,
            'Balls': balls_faced,
            'Fours': fours,
            'Sixes': sixes,
            'Dismissals': dismissals
        }).fillna(0)

        stats['Innings'] = stats['Innings'].astype(int)
        stats['Runs'] = stats['Runs'].astype(int)
        stats['Balls'] = stats['Balls'].astype(int)
        stats['Fours'] = stats['Fours'].astype(int)
        stats['Sixes'] = stats['Sixes'].astype(int)
        stats['Dismissals'] = stats['Dismissals'].astype(int)

        stats['StrikeRate'] = np.where(stats['Balls'] > 0, (stats['Runs'] / stats['Balls'] * 100).round(2), 0.0)
        stats['Average'] = np.where(stats['Dismissals'] > 0, (stats['Runs'] / stats['Dismissals']).round(2), stats['Runs'].astype(float))

        stats.index.name = 'Batsman'
        stats = stats.sort_values(by='Runs', ascending=False).head(top_n).reset_index()

        return stats

    def get_bowler_stats(self, season=None, team=None, top_n=50):
        """
        Calculate bowler statistics with optional season and team filters.
        """
        df = self.merged_df
        if df.empty:
            return pd.DataFrame()

        season_value = self._normalize_season(season)
        if season_value is not None and 'season' in df.columns:
            df = df[df['season'] == season_value]

        if team is not None and 'bowling_team' in df.columns:
            df = df[df['bowling_team'] == team]

        if df.empty:
            return pd.DataFrame()

        for col in ['dismissal_kind', 'batsman_runs', 'wide_runs', 'noball_runs', 'ball', 'match_id']:
            if col not in df.columns:
                df[col] = 0 if col != 'dismissal_kind' else np.nan

        valid_dismissal_kinds = [
            'bowled', 'caught', 'caught and bowled', 'lbw', 'stumped', 'hit wicket'
        ]
        bowler_wickets_mask = df['dismissal_kind'].isin(valid_dismissal_kinds)
        wickets = df[bowler_wickets_mask].groupby('bowler').size()

        df = df.copy()
        df['runs_conceded'] = df['batsman_runs'] + df['wide_runs'] + df['noball_runs']
        runs = df.groupby('bowler')['runs_conceded'].sum()

        legal_balls = df[(df['wide_runs'] == 0) & (df['noball_runs'] == 0)].groupby('bowler')['ball'].count()
        innings = df.groupby('bowler')['match_id'].nunique()

        stats = pd.DataFrame({
            'Innings': innings,
            'Wickets': wickets,
            'RunsConceded': runs,
            'Balls': legal_balls
        }).fillna(0)

        stats['Innings'] = stats['Innings'].astype(int)
        stats['Wickets'] = stats['Wickets'].astype(int)
        stats['RunsConceded'] = stats['RunsConceded'].astype(int)
        stats['Balls'] = stats['Balls'].astype(int)

        stats['Overs'] = (stats['Balls'] // 6) + (stats['Balls'] % 6 / 10)
        stats['OversFraction'] = stats['Balls'] / 6

        stats['Economy'] = np.where(stats['OversFraction'] > 0, (stats['RunsConceded'] / stats['OversFraction']).round(2), 0.0)
        stats['Average'] = np.where(stats['Wickets'] > 0, (stats['RunsConceded'] / stats['Wickets']).round(2), 0.0)
        stats['StrikeRate'] = np.where(stats['Wickets'] > 0, (stats['Balls'] / stats['Wickets']).round(2), 0.0)

        match_bowler_stats = df.groupby(['bowler', 'match_id']).agg(
            wickets=('dismissal_kind', lambda x: x.isin(valid_dismissal_kinds).sum()),
            runs=('runs_conceded', 'sum')
        ).reset_index()
        match_bowler_stats = match_bowler_stats.sort_values(by=['wickets', 'runs'], ascending=[False, True])
        best_figures = match_bowler_stats.drop_duplicates(subset=['bowler'], keep='first').copy()
        best_figures['BestFigures'] = best_figures['wickets'].astype(int).astype(str) + '/' + best_figures['runs'].astype(int).astype(str)
        best_figures_map = best_figures.set_index('bowler')['BestFigures']

        stats['BestBowling'] = stats.index.map(best_figures_map).fillna('0/0')
        stats = stats.drop(columns=['OversFraction'])
        stats.index.name = 'Bowler'
        stats = stats.sort_values(by='Wickets', ascending=False).head(top_n).reset_index()

        return stats

    def get_toss_analysis(self, season=None):
        """
        Analyze toss patterns and their impact.
        - Toss decision count (bat vs field)
        - Toss winner vs Match winner count
        - Defending vs Chasing wins
        """
        df_matches = self.matches_df
        season_value = self._normalize_season(season)
        if season_value is not None and 'season' in df_matches.columns:
            df_matches = df_matches[df_matches['season'] == season_value]

        if df_matches.empty:
            return {}

        total_matches = len(df_matches)
        toss_decisions = df_matches['toss_decision'].value_counts().to_dict()
        toss_match_winner_count = df_matches[df_matches['toss_winner'] == df_matches['winner']].shape[0]
        toss_win_match_win_pct = round((toss_match_winner_count / total_matches * 100), 2) if total_matches > 0 else 0

        defending_wins = df_matches[df_matches['win_by_runs'] > 0].shape[0]
        chasing_wins = df_matches[df_matches['win_by_wickets'] > 0].shape[0]
        no_results = total_matches - defending_wins - chasing_wins

        return {
            'total_matches': total_matches,
            'toss_decisions': toss_decisions,
            'toss_winner_is_winner_count': toss_match_winner_count,
            'toss_winner_is_winner_pct': toss_win_match_win_pct,
            'defending_wins': defending_wins,
            'chasing_wins': chasing_wins,
            'no_results': no_results
        }

    def get_venue_analysis(self, season=None):
        """
        Analyze performance at different stadiums.
        - Matches played per venue
        - Average 1st innings score and 2nd innings score per venue (from deliveries)
        - Wins defending vs chasing per venue
        """
        df_matches = self.matches_df
        df_deliveries = self.merged_df

        season_value = self._normalize_season(season)
        if season_value is not None and 'season' in df_matches.columns:
            df_matches = df_matches[df_matches['season'] == season_value]
            if 'season' in df_deliveries.columns:
                df_deliveries = df_deliveries[df_deliveries['season'] == season_value]

        if df_matches.empty or df_deliveries.empty:
            return pd.DataFrame()

        venue_matches = df_matches['venue'].value_counts()
        defending = df_matches[df_matches['win_by_runs'] > 0].groupby('venue').size()
        chasing = df_matches[df_matches['win_by_wickets'] > 0].groupby('venue').size()

        match_innings_runs = df_deliveries.groupby(['venue', 'match_id', 'inning'])['total_runs'].sum().reset_index()

        avg_1st_innings = match_innings_runs[match_innings_runs['inning'] == 1].groupby('venue')['total_runs'].mean().round(1)
        avg_2nd_innings = match_innings_runs[match_innings_runs['inning'] == 2].groupby('venue')['total_runs'].mean().round(1)

        venue_stats = pd.DataFrame({
            'Matches': venue_matches,
            'DefendingWins': defending,
            'ChasingWins': chasing,
            'Avg1stInnings': avg_1st_innings,
            'Avg2ndInnings': avg_2nd_innings
        }).fillna(0)

        for col in ['Matches', 'DefendingWins', 'ChasingWins']:
            venue_stats[col] = venue_stats[col].astype(int)

        venue_stats.index.name = 'Venue'
        venue_stats = venue_stats.sort_values(by='Matches', ascending=False).reset_index()

        return venue_stats

    def get_head_to_head(self, team1, team2):
        """
        Get head-to-head match stats between team1 and team2.
        """
        df = self.matches_df
        if df.empty:
            return {}
            
        # Filter matches where these two played against each other
        h2h_matches = df[
            ((df['team1'] == team1) & (df['team2'] == team2)) |
            ((df['team1'] == team2) & (df['team2'] == team1))
        ]
        
        total_played = len(h2h_matches)
        if total_played == 0:
            return {
                'played': 0,
                'team1_wins': 0,
                'team2_wins': 0,
                'no_result': 0,
                'team1': team1,
                'team2': team2
            }
            
        team1_wins = h2h_matches[h2h_matches['winner'] == team1].shape[0]
        team2_wins = h2h_matches[h2h_matches['winner'] == team2].shape[0]
        no_result = total_played - team1_wins - team2_wins
        
        # Venue-wise breakdown
        venue_wins = h2h_matches.groupby(['venue', 'winner']).size().unstack(fill_value=0).to_dict(orient='index')
        
        # Last 5 matches outcomes
        last_5 = []
        for _, match in h2h_matches.tail(5).iterrows():
            winner = match['winner'] if pd.notna(match['winner']) else 'No Result'
            margin = ""
            if match['win_by_runs'] > 0:
                margin = f"by {match['win_by_runs']} runs"
            elif match['win_by_wickets'] > 0:
                margin = f"by {match['win_by_wickets']} wickets"
            last_5.append({
                'date': match['date'].strftime('%Y-%m-%d'),
                'venue': match['venue'],
                'winner': winner,
                'margin': margin
            })
            
        return {
            'played': total_played,
            'team1_wins': team1_wins,
            'team2_wins': team2_wins,
            'no_result': no_result,
            'team1': team1,
            'team2': team2,
            'venue_wins': venue_wins,
            'last_5': last_5
        }

if __name__ == "__main__":
    # Quick self test
    from data_loader import load_raw_data
    from cleaner import clean_and_prepare_data
    
    m, d = load_raw_data()
    m_c, d_c = clean_and_prepare_data(m, d)
    
    analytics = IPLAnalytics(m_c, d_c)
    print("Seasons:", analytics.get_seasons()[:5])
    print("Teams summary (first 3):")
    print(analytics.get_team_wins_summary().head(3))
    print("Top batsmen (first 3):")
    print(analytics.get_batsman_stats().head(3))
    print("Top bowlers (first 3):")
    print(analytics.get_bowler_stats().head(3))
