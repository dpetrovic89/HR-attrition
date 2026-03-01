import plotly.graph_objects as go
import plotly.express as px

# ── Styling Constants ─────────────────────────────────────────────────────────

COLORS = {
    "primary": "#E8303A",   # Cyber Red
    "secondary": "#1A1A2E", # Dark Space
    "accent": "#F5A623",    # Gold
    "bg": "#0F0F1A",        # Total Dark
    "surface": "#1E1E30",   # Gunmetal
    "text": "#E8E8F0",      # Off White
    "grid": "#2A2A3E",      # Slate
    "low": "#22C55E",      # Emerald
    "mid": "#F59E0B",      # Amber
    "high": "#EF4444",     # Crimson
}

def plot_theme():
    return dict(
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["surface"],
        font=dict(color=COLORS["text"], family="'Share Tech Mono', monospace"),
        xaxis=dict(gridcolor=COLORS["grid"], linecolor=COLORS["grid"]),
        yaxis=dict(gridcolor=COLORS["grid"], linecolor=COLORS["grid"]),
        margin=dict(l=60, r=30, t=60, b=60),
    )

def color_by_rate(rates):
    def c(r):
        if r < 15: return COLORS["low"]
        elif r < 25: return COLORS["mid"]
        else: return COLORS["high"]
    return [c(r) for r in rates]

# ── Plot Builders ─────────────────────────────────────────────────────────────

def fig_department(df):
    df = df.sort_values("attrition_rate", ascending=True)
    fig = go.Figure(go.Bar(
        y=df["dept_name"], x=df["attrition_rate"],
        orientation="h",
        marker_color=color_by_rate(df["attrition_rate"]),
        text=[f"{r}%" for r in df["attrition_rate"]],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Attrition: %{x}%<br>Rank: %{customdata[0]}<extra></extra>",
        customdata=df[["risk_rank"]].values
    ))
    fig.update_layout(title="Attrition Rate by Department (Ranked)", xaxis_title="Attrition Rate (%)", **plot_theme())
    return fig

def fig_manager(df):
    top = df.head(10).sort_values("attrition_rate", ascending=True)
    fig = go.Figure(go.Bar(
        y=top["manager_id"] + " (" + top["dept_name"] + ")",
        x=top["attrition_rate"],
        orientation="h",
        marker_color=color_by_rate(top["attrition_rate"]),
        text=[f"{r}%" for r in top["attrition_rate"]],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Attrition: %{x}%<br>Team Size: %{customdata[0]}<extra></extra>",
        customdata=top[["team_size"]].values
    ))
    fig.update_layout(title="Top 10 High-Risk Managers", xaxis_title="Attrition Rate (%)", **plot_theme())
    return fig

def fig_tenure(df):
    fig = go.Figure(go.Bar(
        x=df["tenure_cohort"], y=df["attrition_rate"],
        marker_color=color_by_rate(df["attrition_rate"]),
        text=[f"{r}%" for r in df["attrition_rate"]],
        textposition="outside",
    ))
    fig.update_layout(title="Attrition Rate by Tenure Cohort", yaxis_title="Attrition Rate (%)", **plot_theme())
    return fig

def fig_satisfaction(df):
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["satisfaction_score"], y=df["attrition_rate"],
        marker_color=color_by_rate(df["attrition_rate"]),
        name="Attrition Rate",
        text=[f"{r}%" for r in df["attrition_rate"]],
        textposition="outside",
    ))
    fig.add_trace(go.Scatter(
        x=df["satisfaction_score"], y=df["total"],
        mode="lines+markers", name="Population",
        yaxis="y2", line=dict(color=COLORS["accent"], width=2)
    ))
    fig.update_layout(
        title="Attrition vs Satisfaction Score",
        yaxis=dict(title="Attrition Rate (%)"),
        yaxis2=dict(title="Employee Count", overlaying="y", side="right"),
        **plot_theme()
    )
    return fig

def fig_salary_growth(df):
    fig = go.Figure(go.Bar(
        x=df["growth_bucket"], y=df["attrition_rate"],
        marker_color=color_by_rate(df["attrition_rate"]),
        text=[f"{r}%" for r in df["attrition_rate"]],
        textposition="outside",
    ))
    fig.update_layout(title="Attrition Rate by Historical Salary Growth", yaxis_title="Attrition Rate (%)", **plot_theme())
    return fig

def fig_performance_trend(df):
    fig = go.Figure(go.Bar(
        x=df["trend"], y=df["attrition_rate"],
        marker_color=color_by_rate(df["attrition_rate"]),
        text=[f"{r}%" for r in df["attrition_rate"]],
        textposition="outside",
    ))
    fig.update_layout(title="Attrition Rate by Performance Trend", yaxis_title="Attrition Rate (%)", **plot_theme())
    return fig

def fig_kpis(df_all):
    total = len(df_all)
    total_left = df_all["attrition"].sum()
    overall_rate = round(100 * total_left / total, 1)

    fig = go.Figure()
    kpis = [
        ("Overall Attrition", f"{overall_rate}%", COLORS["primary"] if overall_rate > 20 else COLORS["accent"]),
        ("Total Exits", f"{total_left}", COLORS["text"]),
        ("Headcount", f"{total}", COLORS["text"]),
    ]

    for i, (label, value, color) in enumerate(kpis):
        fig.add_annotation(
            x=(i / (len(kpis) - 1)), y=0.5,
            text=f"<b style='font-size:32px;color:{color}'>{value}</b><br><span style='font-size:14px;color:{COLORS['text']}88'>{label}</span>",
            showarrow=False, xref="paper", yref="paper",
            align="center"
        )

    fig.update_layout(
        height=150, showlegend=False,
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        **plot_theme()
    )
    return fig
