import pandas as pd
import dash
from dash import html, dcc, Input, Output
import plotly.express as px
import statistics

# Load dataset
df = pd.read_csv("Crops_data.csv")

# Crop configuration
crops = {
    "RICE": ("RICE AREA (1000 ha)", "RICE PRODUCTION (1000 tons)", "RICE YIELD (Kg per ha)"),
    "WHEAT": ("WHEAT AREA (1000 ha)", "WHEAT PRODUCTION (1000 tons)", "WHEAT YIELD (Kg per ha)"),
    "MAIZE": ("MAIZE AREA (1000 ha)", "MAIZE PRODUCTION (1000 tons)", "MAIZE YIELD (Kg per ha)"),
    "CHICKPEA": ("CHICKPEA AREA (1000 ha)", "CHICKPEA PRODUCTION (1000 tons)", "CHICKPEA YIELD (Kg per ha)"),
    "COTTON": ("COTTON AREA (1000 ha)", "COTTON PRODUCTION (1000 tons)", "COTTON YIELD (Kg per ha)"),
    "SUGARCANE": ("SUGARCANE AREA (1000 ha)", "SUGARCANE PRODUCTION (1000 tons)", "SUGARCANE YIELD (Kg per ha)"),
    "SOYABEAN": ("SOYABEAN AREA (1000 ha)", "SOYABEAN PRODUCTION (1000 tons)", "SOYABEAN YIELD (Kg per ha)"),
}

plot_types = {
    "Bar Chart": "bar",
    "Line Chart": "line",
    "Scatter Plot": "scatter"
}

central_measures = {
    "Mean": "mean",
    "Median": "median",
    "Mode": "mode",
    "Variance": "var",
    "Standard Deviation": "std"
}

app = dash.Dash(__name__)
app.title = "Crop Analytics Dashboard"

# Link external CSS
app.css.append_css({"external_url": "/assets/styles.css"})

app.layout = html.Div([
    html.Div([
        html.H1("Indian Crops Production Dashboard", className="header"),

        html.Div([
            html.Label("Select State", className="label"),
            dcc.Dropdown(
                options=[{"label": s, "value": s} for s in sorted(df["State Name"].unique())],
                value="Maharashtra",
                id="state-dropdown",
                className="dropdown"
            ),
        ], className="dropdown-container"),

        html.Div([
            html.Label("Select Year", className="label"),
            dcc.Dropdown(
                options=[{"label": y, "value": y} for y in sorted(df["Year"].unique())],
                value=df["Year"].max(),
                id="year-dropdown",
                className="dropdown"
            ),
        ], className="dropdown-container"),

        html.Div([
            html.Label("Select Crop", className="label"),
            dcc.Dropdown(
                options=[{"label": crop, "value": crop} for crop in crops],
                value="RICE",
                id="crop-dropdown",
                className="dropdown"
            ),
        ], className="dropdown-container"),

        html.Div([
            html.Label("Select Plot Type", className="label"),
            dcc.Dropdown(
                options=[{"label": k, "value": v} for k, v in plot_types.items()],
                value="bar",
                id="plot-type-dropdown",
                className="dropdown"
            ),
        ], className="dropdown-container"),

        html.Div([
            html.Label("Select Central Tendency", className="label"),
            dcc.Dropdown(
                options=[{"label": k, "value": v} for k, v in central_measures.items()],
                value="mean",
                id="central-dropdown",
                className="dropdown"
            ),
        ], className="dropdown-container"),

    ], className="filters"),

    html.Div([
        html.Div([
            html.H3("Key Performance Indicators", className="kpi-header"),
            html.Div(id="kpi-area", className="kpi-box"),
            html.Div(id="kpi-production", className="kpi-box"),
            html.Div(id="kpi-yield", className="kpi-box"),
            html.Div(id="kpi-central", className="kpi-box"),
        ], className="kpis"),

        html.Div([
            dcc.Graph(id="area-graph", className="graph"),
            dcc.Graph(id="production-graph", className="graph"),
            dcc.Graph(id="yield-graph", className="graph"),
        ], className="graphs"),

        html.Div([
            html.Button("Download Data as CSV", id="download-btn", n_clicks=0),
            dcc.Download(id="download-data"),
        ], className="download-btn"),
    ], className="content"),
])


# Dynamic plotting
def generate_plot(data, x, y, title, plot_type):
    if plot_type == "bar":
        return px.bar(data, x=x, y=y, title=title, color=x)
    elif plot_type == "line":
        return px.line(data, x=x, y=y, title=title, markers=True)
    elif plot_type == "scatter":
        return px.scatter(data, x=x, y=y, title=title, size=y, color=x)
    return px.bar(data, x=x, y=y, title=title)


@app.callback(
    [Output("area-graph", "figure"),
     Output("production-graph", "figure"),
     Output("yield-graph", "figure"),
     Output("kpi-area", "children"),
     Output("kpi-production", "children"),
     Output("kpi-yield", "children"),
     Output("kpi-central", "children")],
    [Input("state-dropdown", "value"),
     Input("year-dropdown", "value"),
     Input("crop-dropdown", "value"),
     Input("plot-type-dropdown", "value"),
     Input("central-dropdown", "value")]
)
def update_graphs(state, year, crop, plot_type, central_measure):
    area_col, prod_col, yield_col = crops[crop]
    filtered = df[(df["State Name"] == state) & (df["Year"] == year)]

    fig_area = generate_plot(filtered, "Dist Name", area_col, f"{crop} Area in {state} - {year}", plot_type)
    fig_production = generate_plot(filtered, "Dist Name", prod_col, f"{crop} Production in {state} - {year}", plot_type)
    fig_yield = generate_plot(filtered, "Dist Name", yield_col, f"{crop} Yield in {state} - {year}", plot_type)

    total_area = filtered[area_col].sum()
    total_production = filtered[prod_col].sum()
    avg_yield = filtered[yield_col].mean()

    values = filtered[yield_col].dropna().tolist()

    if central_measure == "mean":
        central_value = statistics.mean(values)
        label = "Mean"
    elif central_measure == "median":
        central_value = statistics.median(values)
        label = "Median"
    elif central_measure == "mode":
        try:
            central_value = statistics.mode(values)
        except statistics.StatisticsError:
            central_value = "No unique mode"
        label = "Mode"
    elif central_measure == "var":
        central_value = statistics.variance(values)
        label = "Variance"
    elif central_measure == "std":
        central_value = statistics.stdev(values)
        label = "Standard Deviation"
    else:
        central_value = "-"
        label = "Unknown"

    central_text = f"{label} Yield: {central_value if isinstance(central_value, str) else f'{central_value:,.2f}'} kg/ha"

    return (
        fig_area, fig_production, fig_yield,
        f"Total Area: {total_area:,.0f} ha",
        f"Total Production: {total_production:,.0f} tons",
        f"Average Yield: {avg_yield:,.2f} kg/ha",
        central_text
    )


@app.callback(
    Output("download-data", "data"),
    Input("download-btn", "n_clicks"),
    [Input("state-dropdown", "value"),
     Input("year-dropdown", "value"),
     Input("crop-dropdown", "value")]
)
def download_data(n_clicks, state, year, crop):
    if n_clicks > 0:
        area_col, prod_col, yield_col = crops[crop]
        filtered = df[(df["State Name"] == state) & (df["Year"] == year)]
        return dcc.send_data_frame(filtered.to_csv, f"{state}_{crop}_{year}.csv")
    return None


if __name__ == "__main__":
    app.run(debug=False)
