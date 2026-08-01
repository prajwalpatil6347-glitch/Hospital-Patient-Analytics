import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import altair as alt

# Common Dark Theme Layout Template for Plotly
DARK_TEMPLATE = "plotly_dark"
COLOR_PALETTE = ["#38bdf8", "#6366f1", "#10b981", "#f43f5e", "#f59e0b", "#a855f7", "#ec4899", "#06b6d4"]

def apply_chart_style(fig, title="", height=400):
    fig.update_layout(
        template=DARK_TEMPLATE,
        title=dict(text=f"<b>{title}</b>", font=dict(size=16, color="#f8fafc")),
        margin=dict(l=40, r=40, t=50, b=40),
        height=height,
        paper_bgcolor="rgba(15, 23, 42, 0)",
        plot_bgcolor="rgba(30, 41, 59, 0.4)",
        font=dict(family="Inter, sans-serif", color="#94a3b8")
    )
    return fig

def create_line_chart(df, x_col, y_col, color_col=None, title="Revenue & Admission Trend", height=400):
    fig = px.line(df, x=x_col, y=y_col, color=color_col, color_discrete_sequence=COLOR_PALETTE, markers=True)
    fig.update_traces(line=dict(width=3))
    return apply_chart_style(fig, title, height)

def create_bar_chart(df, x_col, y_col, color_col=None, title="Department Revenue", height=400, orientation="v"):
    fig = px.bar(df, x=x_col, y=y_col, color=color_col or x_col, color_discrete_sequence=COLOR_PALETTE, orientation=orientation)
    return apply_chart_style(fig, title, height)

def create_pie_chart(df, names_col, values_col, title="Patient Distribution", hole=0.4, height=400):
    fig = px.pie(df, names=names_col, values=values_col, color_discrete_sequence=COLOR_PALETTE, hole=hole)
    return apply_chart_style(fig, title, height)

def create_heatmap(df, x_col, y_col, z_col, title="Appointment Density Heatmap", height=400):
    pivot_df = df.pivot(index=y_col, columns=x_col, values=z_col).fillna(0)
    fig = px.imshow(pivot_df, color_continuous_scale="Viridis", aspect="auto")
    return apply_chart_style(fig, title, height)

def create_scatter_plot(df, x_col, y_col, color_col=None, size_col=None, title="Age vs. Length of Stay", height=400):
    fig = px.scatter(df, x=x_col, y=y_col, color=color_col, size=size_col, color_discrete_sequence=COLOR_PALETTE, opacity=0.8)
    return apply_chart_style(fig, title, height)

def create_treemap(df, path_cols, values_col, title="Department Disease Hierarchy", height=450):
    fig = px.treemap(df, path=path_cols, values=values_col, color_discrete_sequence=COLOR_PALETTE)
    return apply_chart_style(fig, title, height)

def create_sunburst(df, path_cols, values_col, title="Disease Breakdown Sunburst", height=450):
    fig = px.sunburst(df, path=path_cols, values=values_col, color_discrete_sequence=COLOR_PALETTE)
    return apply_chart_style(fig, title, height)

def create_histogram(df, x_col, nbins=20, title="Patient Age Distribution", height=400):
    fig = px.histogram(df, x=x_col, nbins=nbins, color_discrete_sequence=["#38bdf8"])
    return apply_chart_style(fig, title, height)

def create_box_plot(df, x_col, y_col, title="Length of Stay Variance", height=400):
    fig = px.box(df, x=x_col, y=y_col, color=x_col, color_discrete_sequence=COLOR_PALETTE)
    return apply_chart_style(fig, title, height)

def create_area_chart(df, x_col, y_col, title="Cumulative Revenue Growth", height=400):
    fig = px.area(df, x=x_col, y=y_col, color_discrete_sequence=["#10b981"])
    return apply_chart_style(fig, title, height)

def create_gauge_chart(value, title="Bed Occupancy Rate (%)", height=300):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={'text': f"<b>{title}</b>", 'font': {'size': 14, 'color': '#f8fafc'}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#94a3b8"},
            'bar': {'color': "#38bdf8"},
            'bgcolor': "rgba(30, 41, 59, 0.4)",
            'bordercolor': "rgba(255, 255, 255, 0.1)",
            'steps': [
                {'range': [0, 50], 'color': 'rgba(16, 185, 129, 0.3)'},
                {'range': [50, 80], 'color': 'rgba(245, 158, 11, 0.3)'},
                {'range': [80, 100], 'color': 'rgba(244, 63, 94, 0.3)'}
            ]
        }
    ))
    return apply_chart_style(fig, "", height)

def create_funnel_chart(stages, values, title="Patient Care Funnel", height=400):
    fig = go.Figure(go.Funnel(
        y=stages,
        x=values,
        textinfo="value+percent initial",
        marker={"color": COLOR_PALETTE[:len(stages)]}
    ))
    return apply_chart_style(fig, title, height)

def create_radar_chart(categories, values, title="Doctor Performance Radar", height=400):
    fig = go.Figure(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        fillcolor='rgba(56, 189, 248, 0.3)',
        line=dict(color='#38bdf8', width=2)
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 5], color="#94a3b8"),
            bgcolor="rgba(30, 41, 59, 0.4)"
        )
    )
    return apply_chart_style(fig, title, height)
