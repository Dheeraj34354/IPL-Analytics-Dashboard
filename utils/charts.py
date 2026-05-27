import json
import plotly
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Define unified theme colors
THEME_COLORS = {
    'primary': '#00d6b4',     # Teal
    'secondary': '#ba54f5',   # Purple
    'info': '#1f8ef1',        # Blue
    'warning': '#ff8d72',     # Coral
    'danger': '#fd5d93',      # Pink
    'success': '#00f2c4',     # Mint Green
    'text': '#e3e3e3',
    'grid': '#3c3f58',
    'bg_paper': 'rgba(39, 41, 61, 0.65)', # Glassy card background
    'bg_plot': 'rgba(0,0,0,0)'
}

def _apply_theme(fig, title, show_legend=True, height=380):
    """
    Apply a premium dark dashboard theme to any Plotly figure.
    """
    fig.update_layout(
        title={
            'text': f"<b>{title}</b>",
            'y': 0.95,
            'x': 0.05,
            'xanchor': 'left',
            'yanchor': 'top',
            'font': {'size': 16, 'color': '#ffffff', 'family': 'Outfit, sans-serif'}
        },
        paper_bgcolor=THEME_COLORS['bg_paper'],
        plot_bgcolor=THEME_COLORS['bg_plot'],
        font=dict(
            family="Outfit, Inter, sans-serif",
            size=12,
            color=THEME_COLORS['text']
        ),
        margin=dict(l=40, r=30, t=60, b=40),
        height=height,
        hovermode="closest",
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.2,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(0,0,0,0)"
        )
    )
    
    # Apply axis themes
    fig.update_xaxes(
        showgrid=True,
        gridcolor=THEME_COLORS['grid'],
        zeroline=False,
        tickfont=dict(color=THEME_COLORS['text']),
        title_font=dict(color='#ffffff')
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=THEME_COLORS['grid'],
        zeroline=False,
        tickfont=dict(color=THEME_COLORS['text']),
        title_font=dict(color='#ffffff')
    )
    
    # Custom hover styling
    fig.update_traces(
        hoverlabel=dict(
            bgcolor="#27293d",
            font_size=13,
            font_family="Outfit, sans-serif",
            font_color="#ffffff"
        )
    )
    
    return fig

def serialize_chart(fig):
    """Serialize a plotly figure into JSON string."""
    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

# --- Index Charts ---

def create_matches_per_season_chart(matches_df):
    """Bar chart: Total matches played per season."""
    if matches_df.empty:
        return ""
    counts = matches_df['season'].value_counts().sort_index().reset_index()
    counts.columns = ['Season', 'Matches']
    
    fig = px.bar(
        counts, 
        x='Season', 
        y='Matches',
        color_discrete_sequence=[THEME_COLORS['primary']],
        labels={'Matches': 'Matches Played', 'Season': 'Season'}
    )
    fig.update_traces(marker_line_width=0, marker_line_color='rgba(0,0,0,0)')
    fig = _apply_theme(fig, "Matches Played per Season", show_legend=False)
    return serialize_chart(fig)

def create_most_successful_teams_chart(matches_df):
    """Bar chart: Overall wins by team."""
    if matches_df.empty:
        return ""
    wins = matches_df['winner'].value_counts().reset_index()
    wins.columns = ['Team', 'Wins']
    
    fig = px.bar(
        wins.head(10), 
        y='Team', 
        x='Wins',
        orientation='h',
        color='Wins',
        color_continuous_scale=[[0, THEME_COLORS['info']], [1, THEME_COLORS['primary']]],
        labels={'Team': '', 'Wins': 'Total Wins'}
    )
    fig.update_layout(coloraxis_showscale=False)
    fig = _apply_theme(fig, "Top 10 Most Successful Teams (Total Wins)", show_legend=False)
    # Invert y-axis to show the highest win team at the top
    fig.update_yaxes(autorange="reversed")
    return serialize_chart(fig)

# --- Team Page Charts ---

def create_team_winrate_chart(team_summary_df):
    """Horizontal Bar chart: Team win rates."""
    if team_summary_df.empty:
        return ""
    # Sort by WinRate
    df = team_summary_df.sort_values(by='WinRate', ascending=True)
    fig = px.bar(
        df,
        y='Team',
        x='WinRate',
        orientation='h',
        color='WinRate',
        color_continuous_scale=[[0, THEME_COLORS['secondary']], [1, THEME_COLORS['success']]],
        labels={'Team': '', 'WinRate': 'Win Percentage (%)'},
        text=df['WinRate'].apply(lambda x: f"{x}%")
    )
    fig.update_traces(textposition='inside')
    fig.update_layout(coloraxis_showscale=False)
    fig = _apply_theme(fig, "Team Win Rates Comparison (%)", show_legend=False)
    return serialize_chart(fig)

def create_season_wins_trend_chart(season_wins_df, selected_teams=None):
    """Line chart: Season-wise wins for teams with clear annotations and hover details.

    Produces a multiline chart (top teams by overall wins) with markers and annotations
    so a recruiter can quickly read trends per season. If `selected_teams` is provided,
    only those teams are plotted; otherwise top 5 teams by total wins are shown.
    """
    if season_wins_df.empty:
        return ""

    # Ensure 'season' is a column and reset index
    df_wide = season_wins_df.copy()
    df_wide = df_wide.reset_index().rename(columns={'index': 'season'})

    # Melt to long format for plotting
    df = df_wide.melt(id_vars='season', var_name='Team', value_name='Wins')

    # Choose which teams to show
    if selected_teams:
        plot_df = df[df['Team'].isin(selected_teams)].copy()
    else:
        overall_wins = df.groupby('Team')['Wins'].sum().sort_values(ascending=False).head(5).index.tolist()
        plot_df = df[df['Team'].isin(overall_wins)].copy()

    # Sort seasons to ensure lines connect in order
    try:
        plot_df['season'] = plot_df['season'].astype(int)
    except Exception:
        pass
    plot_df = plot_df.sort_values(by=['Team', 'season'])

    # Create line chart with markers for clarity
    fig = px.line(
        plot_df,
        x='season',
        y='Wins',
        color='Team',
        markers=True,
        color_discrete_sequence=[THEME_COLORS['primary'], THEME_COLORS['secondary'], THEME_COLORS['info'], THEME_COLORS['warning'], THEME_COLORS['danger']],
        labels={'season': 'Season', 'Wins': 'Matches Won'},
        line_shape='linear'
    )

    # Improve hover text to be explicit and unified
    fig.update_traces(hovertemplate='<b>%{fullData.name}</b><br>Season: %{x}<br>Wins: %{y}<extra></extra>')

    # Add small annotation at the last point of each team's line for quick reading
    teams = plot_df['Team'].unique()
    for team in teams:
        team_df = plot_df[plot_df['Team'] == team]
        if team_df.empty:
            continue
        last_row = team_df.iloc[-1]
        fig.add_annotation(
            x=last_row['season'],
            y=last_row['Wins'],
            text=f"{team}: {int(last_row['Wins'])}",
            showarrow=False,
            xanchor='left',
            yanchor='middle',
            font=dict(color='#ffffff', size=11),
            bgcolor='rgba(0,0,0,0.35)'
        )

    fig = _apply_theme(fig, "Season-wise Win Trends (Top Teams)", show_legend=True, height=440)
    fig.update_xaxes(dtick=1, tickangle=0)
    fig.update_layout(hovermode='x unified')
    return serialize_chart(fig)





# --- Batsman Page Charts ---

def create_top_batsmen_chart(batsmen_df):
    """Horizontal Bar chart: Top run scorers."""
    if batsmen_df.empty:
        return ""
    df = batsmen_df.head(10).sort_values(by='Runs', ascending=True)
    fig = px.bar(
        df,
        y='Batsman',
        x='Runs',
        orientation='h',
        color='Runs',
        color_continuous_scale=[[0, THEME_COLORS['info']], [1, THEME_COLORS['primary']]],
        labels={'Batsman': '', 'Runs': 'Total Runs Scored'},
        text='Runs'
    )
    fig.update_traces(textposition='inside')
    fig.update_layout(coloraxis_showscale=False)
    fig = _apply_theme(fig, "Top 10 Batsmen - Runs Scored", show_legend=False)
    return serialize_chart(fig)

def create_batsman_sr_vs_runs_chart(batsmen_df):
    """Scatter chart: Strike rate vs runs."""
    if batsmen_df.empty:
        return ""
    fig = px.scatter(
        batsmen_df.head(30),
        x='Runs',
        y='StrikeRate',
        color='Average',
        size='Sixes',
        hover_name='Batsman',
        color_continuous_scale='Viridis',
        labels={'Runs': 'Total Runs', 'StrikeRate': 'Strike Rate', 'Average': 'Batting Average'},
        size_max=30
    )
    fig = _apply_theme(fig, "Strike Rate vs Total Runs (Top 30 Batsmen)", show_legend=True)
    fig.update_layout(coloraxis_colorbar=dict(title="Average", thickness=15))
    return serialize_chart(fig)

# --- Bowler Page Charts ---

def create_top_bowlers_chart(bowlers_df):
    """Horizontal Bar chart: Top wickets."""
    if bowlers_df.empty:
        return ""
    df = bowlers_df.head(10).sort_values(by='Wickets', ascending=True)
    fig = px.bar(
        df,
        y='Bowler',
        x='Wickets',
        orientation='h',
        color='Wickets',
        color_continuous_scale=[[0, THEME_COLORS['warning']], [1, THEME_COLORS['danger']]],
        labels={'Bowler': '', 'Wickets': 'Total Wickets taken'},
        text='Wickets'
    )
    fig.update_traces(textposition='inside')
    fig.update_layout(coloraxis_showscale=False)
    fig = _apply_theme(fig, "Top 10 Bowlers - Wickets Taken", show_legend=False)
    return serialize_chart(fig)

def create_bowler_econ_vs_wickets_chart(bowlers_df):
    """Scatter chart: Economy rate vs wickets."""
    if bowlers_df.empty:
        return ""
    fig = px.scatter(
        bowlers_df.head(30),
        x='Wickets',
        y='Economy',
        color='Average',
        size='Innings',
        hover_name='Bowler',
        color_continuous_scale='Viridis_r',
        labels={'Wickets': 'Wickets Taken', 'Economy': 'Economy Rate', 'Average': 'Bowling Average'},
        size_max=20
    )
    fig = _apply_theme(fig, "Economy Rate vs Wickets (Top 30 Bowlers)", show_legend=True)
    # Invert Economy axis so that lower economy is plotted higher (better)
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(coloraxis_colorbar=dict(title="Average", thickness=15))
    return serialize_chart(fig)

# --- Toss Page Charts ---

def create_toss_decision_chart(toss_data):
    """Donut chart: Toss decision breakdown."""
    if not toss_data or 'toss_decisions' not in toss_data:
        return ""
    decisions = toss_data['toss_decisions']
    labels = list(decisions.keys())
    values = list(decisions.values())
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=.5,
        marker=dict(colors=[THEME_COLORS['info'], THEME_COLORS['warning']])
    )])
    fig = _apply_theme(fig, "Toss Decision Breakdown", show_legend=True)
    return serialize_chart(fig)

def create_toss_match_winner_chart(toss_data):
    """Donut chart: Toss Winner vs Match Winner."""
    if not toss_data:
        return ""
    won_both = toss_data['toss_winner_is_winner_count']
    lost_match = toss_data['total_matches'] - won_both
    
    fig = go.Figure(data=[go.Pie(
        labels=['Won Match', 'Lost Match'],
        values=[won_both, lost_match],
        hole=.5,
        marker=dict(colors=[THEME_COLORS['success'], THEME_COLORS['danger']])
    )])
    fig = _apply_theme(fig, "Toss Winner is Match Winner (%)", show_legend=True)
    return serialize_chart(fig)

def create_defending_vs_chasing_chart(toss_data):
    """Bar chart: Defending wins vs Chasing wins."""
    if not toss_data:
        return ""
    df = pd.DataFrame({
        'Outcome': ['Won Chasing (Bat 2nd)', 'Won Defending (Bat 1st)', 'No Result/Tie'],
        'Matches': [toss_data['chasing_wins'], toss_data['defending_wins'], toss_data['no_results']]
    })
    fig = px.bar(
        df,
        x='Outcome',
        y='Matches',
        color='Outcome',
        color_discrete_map={
            'Won Chasing (Bat 2nd)': THEME_COLORS['info'],
            'Won Defending (Bat 1st)': THEME_COLORS['primary'],
            'No Result/Tie': THEME_COLORS['warning']
        }
    )
    fig = _apply_theme(fig, "Bat 1st vs Bat 2nd Wins", show_legend=False)
    return serialize_chart(fig)

# --- Venue Page Charts ---

def create_venue_average_scores_chart(venue_df):
    """Grouped Bar chart: Avg 1st innings vs 2nd innings scores."""
    if venue_df.empty:
        return ""
    # Look at top 10 venues
    df = venue_df.head(10)
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df['Venue'],
        y=df['Avg1stInnings'],
        name='Avg 1st Innings Score',
        marker_color=THEME_COLORS['primary']
    ))
    fig.add_trace(go.Bar(
        x=df['Venue'],
        y=df['Avg2ndInnings'],
        name='Avg 2nd Innings Score',
        marker_color=THEME_COLORS['info']
    ))
    
    fig.update_layout(barmode='group')
    fig = _apply_theme(fig, "Average Innings Scores by Venue (Top 10 Stadiums)", show_legend=True)
    return serialize_chart(fig)

def create_venue_wins_comparison_chart(venue_df):
    """Stacked Bar chart: Defending wins vs Chasing wins by venue."""
    if venue_df.empty:
        return ""
    df = venue_df.head(10)
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df['Venue'],
        y=df['DefendingWins'],
        name='Won Defending',
        marker_color=THEME_COLORS['primary']
    ))
    fig.add_trace(go.Bar(
        x=df['Venue'],
        y=df['ChasingWins'],
        name='Won Chasing',
        marker_color=THEME_COLORS['info']
    ))
    
    fig.update_layout(barmode='stack')
    fig = _apply_theme(fig, "Winning Patterns by Venue (Top 10 Stadiums)", show_legend=True)
    return serialize_chart(fig)

# --- Head to Head Charts ---

def create_h2h_wins_chart(h2h_data):
    """Pie chart: H2H Win distribution."""
    if not h2h_data or h2h_data['played'] == 0:
        return ""
    
    labels = [h2h_data['team1'], h2h_data['team2']]
    values = [h2h_data['team1_wins'], h2h_data['team2_wins']]
    
    if h2h_data['no_result'] > 0:
        labels.append('No Result')
        values.append(h2h_data['no_result'])
        
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=.4,
        marker=dict(colors=[THEME_COLORS['primary'], THEME_COLORS['secondary'], THEME_COLORS['warning']])
    )])
    
    fig = _apply_theme(fig, f"Head to Head Wins: {h2h_data['team1']} vs {h2h_data['team2']}", show_legend=True)
    return serialize_chart(fig)
