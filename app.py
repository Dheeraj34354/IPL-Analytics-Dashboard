import os
import sys
import pandas as pd
from flask import Flask, render_template, request, jsonify

# Ensure parent directory is in path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.data_loader import load_raw_data
from utils.cleaner import clean_and_prepare_data
from utils.analytics import IPLAnalytics
import utils.charts as charts

app = Flask(__name__)

# Global analytics instance
analytics = None

# Initialize data and analytics engine
def init_analytics():
    global analytics
    try:
        print("Starting IPL Dashboard Backend...")
        raw_m, raw_d = load_raw_data()
        
        if raw_m.empty or raw_d.empty:
            print("Warning: One or more datasets are empty. Starting with placeholder DataFrames.")
            analytics = IPLAnalytics(pd.DataFrame(), pd.DataFrame())
        else:
            clean_m, clean_d = clean_and_prepare_data(raw_m, raw_d)
            analytics = IPLAnalytics(clean_m, clean_d)
            print("IPL Analytics Engine loaded successfully!")
    except Exception as e:
        print(f"CRITICAL ERROR: Failed to load data or initialize analytics engine: {e}")
        analytics = IPLAnalytics(pd.DataFrame(), pd.DataFrame())

# Run initialization
init_analytics()

# Inject common template variables (like seasons list and teams list)
@app.context_processor
def inject_globals():
    if analytics:
        return {
            'global_seasons': analytics.get_seasons(),
            'global_teams': analytics.get_teams(),
            'global_venues': analytics.get_venues()
        }
    return {
        'global_seasons': [],
        'global_teams': [],
        'global_venues': []
    }

# --- Backend Routes ---

@app.route('/')
def index():
    """Home / Overview Dashboard page."""
    try:
        matches_df = analytics.matches_df
        
        # Calculate summary cards metrics
        total_matches = len(matches_df)
        total_seasons = len(analytics.get_seasons())
        total_teams = len(analytics.get_teams())
        total_venues = len(analytics.get_venues())
        
        # Generate Plotly charts
        matches_chart = charts.create_matches_per_season_chart(matches_df)
        wins_chart = charts.create_most_successful_teams_chart(matches_df)
        
        # Get team win summary table
        team_summary = analytics.get_team_wins_summary().head(5).to_dict(orient='records')
        
        return render_template(
            'index.html',
            active_page='index',
            total_matches=total_matches,
            total_seasons=total_seasons,
            total_teams=total_teams,
            total_venues=total_venues,
            matches_chart=matches_chart,
            wins_chart=wins_chart,
            team_summary=team_summary
        )
    except Exception as e:
        app.logger.error(f"Error rendering home dashboard: {e}")
        return render_template('index.html', error=True, msg=str(e))

@app.route('/teams')
def teams():
    """Team Wins analysis and comparisons page."""
    try:
        # Get season filter if any
        season = request.args.get('season')
        if season == "All" or season == "":
            season = None
            
        # Overall or season-wise win rate summary
        team_summary_df = analytics.get_team_wins_summary(season=season)
        team_summary = team_summary_df.to_dict(orient='records') if not team_summary_df.empty else []
        
        # Chart: Winrate comparison
        winrate_chart = charts.create_team_winrate_chart(team_summary_df)
        
        # Chart: Season wise wins trend (for top teams)
        season_wins_df = analytics.get_season_wise_wins()
        # Determine top teams for the small data table (top 5 overall winners)
        trend_table = []
        trend_chart = ""
        if not season_wins_df.empty:
            overall = season_wins_df.sum().sort_values(ascending=False)
            top_teams = overall.head(5).index.tolist()
            # Prepare a compact table: rows=season, cols=team wins
            try:
                table_df = season_wins_df[top_teams].reset_index().rename(columns={'index': 'Season'})
            except Exception:
                table_df = season_wins_df.reset_index().rename(columns={'index': 'Season'})
            trend_table = table_df.to_dict(orient='records')
            trend_chart = charts.create_season_wins_trend_chart(season_wins_df, selected_teams=top_teams)
        
        # Dynamic comparison feature (Bonus)
        team1 = request.args.get('team1')
        team2 = request.args.get('team2')
        h2h_data = None
        h2h_chart = None
        
        if team1 and team2 and team1 != team2:
            h2h_data = analytics.get_head_to_head(team1, team2)
            h2h_chart = charts.create_h2h_wins_chart(h2h_data)
            
        return render_template(
            'teams.html',
            active_page='teams',
            selected_season=season,
            team_summary=team_summary,
            winrate_chart=winrate_chart,
            trend_chart=trend_chart,
            trend_table=trend_table,
            team1=team1,
            team2=team2,
            h2h_data=h2h_data,
            h2h_chart=h2h_chart
        )
    except Exception as e:
        app.logger.error(f"Error rendering teams page: {e}")
        return render_template('teams.html', error=True, msg=str(e))

@app.route('/batsmen')
def batsmen():
    """Batsman Analytics page with season and team filters."""
    try:
        season = request.args.get('season')
        team = request.args.get('team')
        search_query = request.args.get('search', '').strip()
        
        if season == "All" or season == "":
            season = None
        if team == "All" or team == "":
            team = None
            
        # Get batsman statistics
        batsmen_df = analytics.get_batsman_stats(season=season, team=team, top_n=100)
        
        # Filter table dynamically if search query is provided
        if search_query and not batsmen_df.empty:
            batsmen_df = batsmen_df[batsmen_df['Batsman'].str.contains(search_query, case=False, na=False)]
            
        # Convert to dict for table display
        batsmen_list = batsmen_df.to_dict(orient='records') if not batsmen_df.empty else []
        
        # Generate charts
        top_batsmen_chart = charts.create_top_batsmen_chart(batsmen_df)
        sr_vs_runs_chart = charts.create_batsman_sr_vs_runs_chart(batsmen_df)
        
        return render_template(
            'batsmen.html',
            active_page='batsmen',
            selected_season=season,
            selected_team=team,
            search_query=search_query,
            batsmen=batsmen_list,
            top_batsmen_chart=top_batsmen_chart,
            sr_vs_runs_chart=sr_vs_runs_chart
        )
    except Exception as e:
        app.logger.error(f"Error rendering batsmen page: {e}")
        return render_template('batsmen.html', error=True, msg=str(e))

@app.route('/bowlers')
def bowlers():
    """Bowler Analytics page with season and team filters."""
    try:
        season = request.args.get('season')
        team = request.args.get('team')
        search_query = request.args.get('search', '').strip()
        
        if season == "All" or season == "":
            season = None
        if team == "All" or team == "":
            team = None
            
        # Get bowler statistics
        bowlers_df = analytics.get_bowler_stats(season=season, team=team, top_n=100)
        
        # Filter table dynamically if search query is provided
        if search_query and not bowlers_df.empty:
            bowlers_df = bowlers_df[bowlers_df['Bowler'].str.contains(search_query, case=False, na=False)]
            
        # Convert to dict for table display
        bowlers_list = bowlers_df.to_dict(orient='records') if not bowlers_df.empty else []
        
        # Generate charts
        top_bowlers_chart = charts.create_top_bowlers_chart(bowlers_df)
        econ_vs_wickets_chart = charts.create_bowler_econ_vs_wickets_chart(bowlers_df)
        
        return render_template(
            'bowlers.html',
            active_page='bowlers',
            selected_season=season,
            selected_team=team,
            search_query=search_query,
            bowlers=bowlers_list,
            top_bowlers_chart=top_bowlers_chart,
            econ_vs_wickets_chart=econ_vs_wickets_chart
        )
    except Exception as e:
        app.logger.error(f"Error rendering bowlers page: {e}")
        return render_template('bowlers.html', error=True, msg=str(e))

@app.route('/toss')
def toss():
    """Toss impact analysis page."""
    try:
        season = request.args.get('season')
        if season == "All" or season == "":
            season = None
            
        # Get toss stats dictionary
        toss_data = analytics.get_toss_analysis(season=season)
        
        # Generate charts
        decision_chart = charts.create_toss_decision_chart(toss_data)
        winner_chart = charts.create_toss_match_winner_chart(toss_data)
        defending_vs_chasing_chart = charts.create_defending_vs_chasing_chart(toss_data)
        
        return render_template(
            'toss.html',
            active_page='toss',
            selected_season=season,
            toss_data=toss_data,
            decision_chart=decision_chart,
            winner_chart=winner_chart,
            defending_vs_chasing_chart=defending_vs_chasing_chart
        )
    except Exception as e:
        app.logger.error(f"Error rendering toss page: {e}")
        return render_template('toss.html', error=True, msg=str(e))

@app.route('/venues')
def venues():
    """Venue analysis page."""
    try:
        season = request.args.get('season')
        if season == "All" or season == "":
            season = None
            
        # Get venue statistics DataFrame
        venue_df = analytics.get_venue_analysis(season=season)
        venue_list = venue_df.to_dict(orient='records') if not venue_df.empty else []
        
        # Generate charts
        avg_scores_chart = charts.create_venue_average_scores_chart(venue_df)
        wins_comparison_chart = charts.create_venue_wins_comparison_chart(venue_df)
        
        return render_template(
            'venues.html',
            active_page='venues',
            selected_season=season,
            venues=venue_list,
            avg_scores_chart=avg_scores_chart,
            wins_comparison_chart=wins_comparison_chart
        )
    except Exception as e:
        app.logger.error(f"Error rendering venues page: {e}")
        return render_template('venues.html', error=True, msg=str(e))

# --- API Endpoints (AJAX filtering) ---

@app.route('/api/search/batsmen')
def api_search_batsmen():
    """AJAX endpoint for batsman search filtering."""
    try:
        season = request.args.get('season')
        team = request.args.get('team')
        query = request.args.get('q', '').strip()
        
        if season == "All" or season == "":
            season = None
        if team == "All" or team == "":
            team = None
            
        df = analytics.get_batsman_stats(season=season, team=team, top_n=100)
        
        if query and not df.empty:
            df = df[df['Batsman'].str.contains(query, case=False, na=False)]
            
        data = df.to_dict(orient='records') if not df.empty else []
        return jsonify({'success': True, 'data': data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/search/bowlers')
def api_search_bowlers():
    """AJAX endpoint for bowler search filtering."""
    try:
        season = request.args.get('season')
        team = request.args.get('team')
        query = request.args.get('q', '').strip()
        
        if season == "All" or season == "":
            season = None
        if team == "All" or team == "":
            team = None
            
        df = analytics.get_bowler_stats(season=season, team=team, top_n=100)
        
        if query and not df.empty:
            df = df[df['Bowler'].str.contains(query, case=False, na=False)]
            
        data = df.to_dict(orient='records') if not df.empty else []
        return jsonify({'success': True, 'data': data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == "__main__":
    import os
    debug_mode = os.environ.get('FLASK_ENV') == 'development'
    app.run(debug=debug_mode, host="0.0.0.0", port=int(os.environ.get('PORT', 5000)))
