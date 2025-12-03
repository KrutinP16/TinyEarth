import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from shiny import App, ui, render
import plotly.express as px
import numpy as np
import os


# Load the dataset
df = pd.read_csv("data/tiny_earth.csv")
df.columns = df.columns.str.strip()

# Define which ZIP codes belong to each region
manual_region_map = {
    "Downtown": [
        "78201",
        "78202",
        "78203",
        "78204",
        "78205",
        "78206",
        "78207",
        "78208",
        "78212",
        "78215",
    ],
    "Central": ["78209", "78213", "78216", "78218", "78231", "78236"],
    "North": [
        "78217",
        "78229",
        "78230",
        "78232",
        "78233",
        "78234",
        "78240",
        "78247",
        "78248",
        "78249",
        "78258",
        "78259",
        "78260",
    ],
    "West": [
        "78227",
        "78228",
        "78237",
        "78238",
        "78242",
        "78245",
        "78250",
        "78251",
        "78252",
        "78253",
        "78254",
        "78255",
        "78256",
        "78257",
    ],
    "East": [
        "78219",
        "78220",
        "78221",
        "78222",
        "78223",
        "78235",
        "78239",
        "78243",
        "78263",
    ],
    "South": [
        "78210",
        "78211",
        "78214",
        "78224",
        "78225",
        "78226",
        "78241",
        "78244",
        "78246",
        "78264",
    ],
}

# Create campus mapping
campus_zip_map = {"UTSA Main Campus": "78249"}

# Create reverse mapping: ZIP -> Region
zip_to_region = {}
for region, zips in manual_region_map.items():
    for zip_code in zips:
        zip_to_region[zip_code] = region

# Create the region_zip_map from the manual mapping
region_zip_map = manual_region_map

# Create dropdown choices
region_choices = (
    ["All"]
    + list(manual_region_map.keys())
    + ["UTSA Main Campus"]
    
)


# Drop the 'ID' column if it exists
if "ID" in df.columns:
    df = df.drop(columns=["ID"])

# Define environmental factor columns and isolate characteristic columns
environmental_factors = [
    "Zip Code",
    "Temperature",
    "Weather",
    "Description of vegetation",
    "Plants observed",
]

# Columns to exclude from hover data
exclude_columns = [
    "Name",
    "Month of Soil Collection",
    "Observations",
    "Sampling Site with Vegetation",
    "Media Features",
    "Other Biochemical Tests",
    "Other Observations",
    "How fun is Tiny Earth?",
]

# Check if the required environmental columns exist in the dataframe
available_env_factors = [col for col in environmental_factors if col in df.columns]

# All other columns that are not environmental factors or excluded will be isolate characteristics
isolate_characteristics = [
    col
    for col in df.columns
    if col not in available_env_factors and col not in exclude_columns
]

# Create custom hover data template with styling
hover_template = "<span style='font-weight:bold; color:#3498db; font-size:14px'>Environmental Factors:</span><br>"
for col in available_env_factors:
    hover_template += f"<span style='font-weight:bold'>{col}:</span> %{{customdata[{available_env_factors.index(col)}]}}<br>"

hover_template += "<br><span style='font-weight:bold; color:#e74c3c; font-size:14px'>Isolate Characteristics:</span><br>"
for col in isolate_characteristics:
    hover_template += f"<span style='font-weight:bold'>{col}:</span> %{{customdata[{len(available_env_factors) + isolate_characteristics.index(col)}]}}<br>"

# Separate numerical and categorical columns for better selection options
true_numerical_columns = [
    "Temperature",
    "CFUs/g",
    "Antibiotic Producers",
    "Lactose Fermenter",
    "Gram Negative",
    "Gram Positive",
    "Reduce Sulfur",
    "Motile Organisms",
    "Indole Positive Organisms",
    "Critrate Positive",
    "Gelatinase Positive",
    "Hydrolyze Esculin in Bile",
    "MR Positive",
    "VP positive",
]

categorical_columns = ["Zip Code"]

# For variable selection in plots, exclude Zip Code
plot_variable_columns = true_numerical_columns  # Only numerical columns for plotting

all_columns = true_numerical_columns + categorical_columns

# Define columns of interest for the pie chart and stacked bar plot
columns_of_interest = [
    "Lactose Fermenter",
    "Gram Negative",
    "Gram Positive",
    "Reduce Sulfur",
    "Motile Organisms",
    "Indole Positive Organisms",
    "Critrate Positive",
    "Gelatinase Positive",
    "Hydrolyze Esculin in Bile",
    "MR Positive",
    "VP positive",
]

# Define the UI
app_ui = ui.page_fluid(
    ui.tags.head(
         ui.tags.meta(name="viewport", content="width=device-width, initial-scale=1"),
        ui.tags.style("""
            /* Make all form labels white */
            label {
                color: white !important;
            }
            /* Make filter labels black */
            label[for="profile_region_filter"],
            label[for="hist_var"],
            label[for="hist_region_filter"],
            label[for="static_x"],
            label[for="static_y"],
            label[for="static_region_filter"],
            label[for="interactive_x"],
            label[for="interactive_y"],
            label[for="interactive_region_filter"] {
                color: black !important;
            }
            /* Ensure plot axis labels are visible */
            .matplotlib-figure text {
                color: black !important;
            }
        """)
    ),
    ui.h2("Tiny Earth Explorer", style="text-align: center; margin-bottom: 20px;"),
    ui.layout_sidebar(
        ui.sidebar(
            open="closed",  # Sidebar starts closed
        ),
        # Main Content Area
        ui.row(
            # Isolate Profile Section
            ui.column(
                3,
                ui.h4("Isolate Profile"),
                ui.input_select(
                    id="profile_region_filter",
                    label="Filter by Regions of Bexar County:",
                    choices=region_choices,
                    selected="All",
                ),
            ),
            ui.column(9, ui.output_plot("zip_profile", height="700px")),
        ),
        ui.row(
            # Histogram Section
            ui.column(
                3,
                ui.h4("Histogram"),
                ui.input_select(
                    id="hist_var",
                    label="Select a variable for histogram:",
                    choices=plot_variable_columns,
                    selected=true_numerical_columns[0],
                ),
                ui.input_select(
                    id="hist_region_filter",
                    label="Filter by Regions of Bexar County:",
                    choices=region_choices,
                    selected="All",
                ),
            ),
            ui.column(9, ui.output_plot("histogram", height="400px")),
        ),
        ui.row(
            # Static Scatterplot Section
            ui.column(
                3,
                ui.h4("Static Scatterplot"),
                ui.input_select(
                    id="static_x",
                    label="Select X-axis for static scatterplot:",
                    choices=plot_variable_columns,
                    selected=true_numerical_columns[0],
                ),
                ui.input_select(
                    id="static_y",
                    label="Select Y-axis for static scatterplot:",
                    choices=plot_variable_columns,
                    selected=true_numerical_columns[1],
                ),
                ui.input_select(
                    id="static_region_filter",
                    label="Filter by Regions of Bexar County:",
                    choices=region_choices,
                    selected="All",
                ),
            ),
            ui.column(9, ui.output_plot("static_scatterplot", height="400px")),
        ),
        ui.row(
            # Interactive Scatterplot Section
            ui.column(
                3,
                ui.h4("Interactive Scatterplot"),
                ui.h5("(Hover over points for more details)", style="color: gray;"),
                ui.input_select(
                    id="interactive_x",
                    label="Select X-axis for interactive scatterplot:",
                    choices=plot_variable_columns,
                    selected=true_numerical_columns[2],
                ),
                ui.input_select(
                    id="interactive_y",
                    label="Select Y-axis for interactive scatterplot:",
                    choices=plot_variable_columns,
                    selected=true_numerical_columns[3],
                ),
                ui.input_select(
                    id="interactive_region_filter",
                    label="Filter by Regions of Bexar County:",
                    choices=region_choices,
                    selected="All",
                ),

            ),
            ui.column(9, ui.output_ui("interactive_scatterplot", height="400px")),
        ),
        open="closed",
    ),
    # Pathogen Map Link
    ui.row(
        ui.column(
            12,
            ui.h4("Tiny Earth Soil Samples", style="text-align: center"),
            ui.tags.a(
                "Access Soil Sample Localities",
                href="pathogen_map.html",
                target="_blank",
                style="display: block; margin: 0 auto; padding: 10px 20px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px; text-align: center;",
            ),
            ui.HTML("""
                <iframe src="pathogen_map.html" 
                        style="width:100%; height:400px; border:none; margin-top:20px; border-radius:8px;">
                </iframe>
            """),
        ),
    ),
)


def filter_data(select_region):
    """Filter data based on region, campus, and zip code in hierarchical order"""
    filtered = df.copy()

    if select_region == "All":
        return filtered

    if select_region in manual_region_map:
        region_zips = region_zip_map[select_region]
        filtered = filtered[filtered["Zip Code"].astype(str).isin(region_zips)]

    elif select_region in campus_zip_map:
        campus_zip = campus_zip_map[select_region]
        filtered = filtered[filtered["Zip Code"].astype(str) == campus_zip]

    else:
        filtered = filtered[filtered["Zip Code"].astype(str) == select_region]

    return filtered


# Define the server logic
def server(input, output, session):
    @output
    @render.plot
    def zip_profile():
        try:
            selected_region = input.profile_region_filter()
            filtered_data = filter_data(selected_region)
            title_text = (
                f"Filter: {selected_region}" if selected_region != "All" else "All Data"
            )

            # Handle case where no data is available
            if len(filtered_data) == 0:
                plt.figure(figsize=(15, 12))
                plt.text(
                    0.5,
                    0.5,
                    f"No data available for {title_text}",
                    horizontalalignment="center",
                    verticalalignment="center",
                    fontsize=18,
                )
                plt.axis("off")
                return plt.gcf()

            # Get number of samples
            num_samples = len(filtered_data)

            # Get counts of numerical columns for the selected filter
            isolate_values = filtered_data[columns_of_interest].sum()
            temp_value = filtered_data["Temperature"].mean()
            cfu_value = filtered_data["CFUs/g"].mean()

            # Filter out isolates with count of 0
            filtered_values = isolate_values[isolate_values > 0].sort_values(
                ascending=False
            )

            # Increased figure size to match other plots
            fig, ax = plt.subplots(figsize=(15, 12), facecolor='white')
            
            # Plot the data
            bars = ax.bar(
                filtered_values.index,
                filtered_values.values,
                color=plt.cm.viridis(np.linspace(0, 0.8, len(filtered_values))),
                width=0.7,
            )

            # Better x-axis label formatting - match other plots
            plt.xticks(rotation=60, ha="right", fontsize=10)
            plt.yticks(fontsize=12)
            
         
            # Make axis labels visible with smaller font sizes
            plt.xlabel("Isolate Characteristics", fontsize=10, labelpad=20)  # Reduced from 12 to 10
            plt.ylabel("Frequency Counts", fontsize=10, labelpad=10)  # Reduced from 12 to 10

            # Title with font size matching other plots - ensure it's visible
            plt.title(title_text, fontsize=16, pad=20, color='black')

            # Add value labels on top of bars - removed bold
            for rect in bars:
                height = rect.get_height()
                ax.text(
                    rect.get_x() + rect.get_width() / 2.0,
                    height + max(filtered_values.values) * 0.05,
                    f"{int(height)}",
                    ha="center",
                    va="top",
                    fontsize=14,
                    color="black",
                    
                )

            # Add Temperature, CFUs/g, and Number of samples
            props = dict(boxstyle="round,pad=0.5", facecolor="white", alpha=0.8)
            text_str = f"Avg Temp: {temp_value:.1f}°\nAvg CFUs/g: {cfu_value:.1f}\nSamples: {num_samples}"
            ax.text(
                0.985,
                0.95,
                text_str,
                transform=ax.transAxes,
                fontsize=11,
                verticalalignment="top",
                horizontalalignment="right",
                bbox=props,
            )

            # Adjust layout with proper margins
            plt.tight_layout()
            plt.subplots_adjust(bottom=0.40, left=0.08, right=0.95, top=0.90)
            
            return fig

        except Exception as e:
            plt.figure(figsize=(15, 12))
            plt.text(
                0.5,
                0.5,
                f"Error in ZIP profile plot: {str(e)}",
                horizontalalignment="center",
                verticalalignment="center",
            )
            plt.axis("off")
            return plt.gcf()

    @render.plot
    def histogram():
        var = input.hist_var()
        selected_region = input.hist_region_filter()
        filtered_data = filter_data(selected_region)
        title_text = (
            f"Filter: {selected_region}" if selected_region != "All" else "All Data"
        )

        fig, ax = plt.subplots(figsize=(10, 6))
        try:
            if len(filtered_data) == 0:
                plt.text(
                    0.5,
                    0.5,
                    "No data available for selected filters",
                    horizontalalignment="center",
                    verticalalignment="center",
                    fontsize=14,
                )
                plt.axis("off")
                return plt.gcf()

            if var in categorical_columns:
                sns.countplot(y=filtered_data[var], color="skyblue", ax=ax)
                plt.title(title_text, pad=15, fontsize=12)
                plt.xlabel("Count", labelpad=15, fontsize=12)
                plt.ylabel(var, labelpad=10, fontsize=10)
            else:
                sns.histplot(
                    filtered_data[var],
                    bins=20,
                    kde=False,
                    color="skyblue",
                    edgecolor="black",
                    ax=ax,
                )
                plt.title(title_text, pad=15, fontsize=12)
                plt.xlabel(var, labelpad=15, fontsize=12)
                plt.ylabel("Frequency", labelpad=10, fontsize=10)

                # Add mean and median lines
                mean_val = filtered_data[var].mean()
                median_val = filtered_data[var].median()
                plt.axvline(
                    mean_val, color="red", linestyle="--", label=f"Mean: {mean_val:.2f}"
                )
                plt.axvline(
                    median_val,
                    color="green",
                    linestyle="-.",
                    label=f"Median: {median_val:.2f}",
                )
                plt.legend(fontsize=12)
            plt.tight_layout(pad=2.0)
            return fig
        except Exception as e:
            plt.figure(figsize=(8, 6))
            plt.text(
                0.5,
                0.5,
                f"Error in histogram: {str(e)}",
                horizontalalignment="center",
                verticalalignment="center",
            )
            plt.axis("off")
            return plt.gcf()


    @output
    @render.plot
    def static_scatterplot():
        try:
            x_var = input.static_x()
            y_var = input.static_y()
            selected_region = input.static_region_filter()
            filtered_data = filter_data(selected_region)
            title_text = (
                f"Filter: {selected_region}" if selected_region != "All" else "All Data"
            )

            fig, ax = plt.subplots(figsize=(10, 6), facecolor="white")

            data_point_count = len(filtered_data)

            # Create a region column based on ZIP codes
            filtered_data = filtered_data.copy()
            filtered_data['Region'] = filtered_data['Zip Code'].astype(str).map(zip_to_region)
            
            # Handle UTSA Main Campus specifically
            filtered_data.loc[filtered_data['Zip Code'].astype(str) == '78249', 'Region'] = 'UTSA Main Campus'
            
            # Fill any unmapped ZIP codes with 'Other'
            filtered_data['Region'] = filtered_data['Region'].fillna('Other')

            use_hue = len(filtered_data['Region'].unique()) > 1

            # Create scatterplot with region-based coloring
            scatter = sns.scatterplot(
                data=filtered_data,
                x=x_var,
                y=y_var,
                hue="Region" if use_hue else None,
                palette="viridis" if use_hue else None,
                alpha=0.7,
                s=80,
                edgecolor="w",
                linewidth=0.5,
                ax=ax,
            )

            # Add regression line if applicable
            if (
                x_var in true_numerical_columns
                and y_var in true_numerical_columns
                and data_point_count > 2
            ):
                try:
                    if (
                        filtered_data[x_var].std() > 0
                        and filtered_data[y_var].std() > 0
                    ):
                        sns.regplot(
                            data=filtered_data,
                            x=x_var,
                            y=y_var,
                            scatter=False,
                            color="#e74c3c",
                            line_kws={"linestyle": "--", "linewidth": 2},
                            ax=ax,
                        )

                    # Calculate correlation
                    corr = filtered_data[x_var].corr(
                        filtered_data[y_var], method="pearson"
                    )
                    if not np.isnan(corr):
                        ax.text(
                            0.98,
                            0.45,
                            f"Correlation: {corr:.2f}",
                            transform=ax.transAxes,
                            fontsize=12,
                            ha="right",
                            bbox=dict(
                                facecolor="white", alpha=0.8, boxstyle="round,pad=0.5"
                            ),
                        )
                except Exception as e:
                    print(f"Regression failed: {str(e)}")

            plt.title(title_text, pad=15, fontsize=12)
            plt.xlabel(x_var)
            plt.ylabel(y_var)

            ax.grid(linestyle="--", alpha=0.3)

            if scatter.get_legend() is not None:
                scatter.get_legend().set_title("Region")

            plt.tight_layout(pad=2.0)
            return fig
        except Exception as e:
            plt.figure(figsize=(8, 6), facecolor="white")
            plt.text(
                0.5,
                0.5,
                f"Error in static scatterplot: {str(e)}",
                horizontalalignment="center",
                verticalalignment="center",
            )
            plt.axis("off")
            return plt.gcf()


    @output
    @render.ui
    def interactive_scatterplot():
        try:
            x_var = input.interactive_x()
            y_var = input.interactive_y()
            selected_region = input.interactive_region_filter()
            filtered_data = filter_data(selected_region)
            title_text = (
                f"Filter: {selected_region}" if selected_region != "All" else "All Data"
            )

            # Clean data
            filtered_data = filtered_data.dropna(subset=[x_var, y_var])
            filtered_data = filtered_data[
                np.isfinite(filtered_data[x_var]) & np.isfinite(filtered_data[y_var])
            ]

            if filtered_data.empty:
                return ui.div(
                    {
                        "style": "height:500px; display:flex; align-items:center; justify-content:center; background-color:white; border-radius:8px;"
                    },
                    "No data available for the selected filters.",
                )

            # Create a copy for custom data preparation
            hover_data = filtered_data.copy()

            # Round the x and y variables for better readability in hover
            if x_var in hover_data.columns:
                hover_data[x_var] = hover_data[x_var].round(0).astype(int)
            if y_var in hover_data.columns:
                hover_data[y_var] = hover_data[y_var].round(0).astype(int)

            # Add jitter
            jitter_amount = 0.05
            filtered_data[x_var] = filtered_data[x_var] + np.random.normal(
                0, jitter_amount, size=len(filtered_data)
            )
            filtered_data[y_var] = filtered_data[y_var] + np.random.normal(
                0, jitter_amount, size=len(filtered_data)
            )

            # Prepare custom data
            custom_data = hover_data[
                available_env_factors + isolate_characteristics
            ].values

            # Create scatterplot
            fig = px.scatter(
                filtered_data,
                x=x_var,
                y=y_var,
                title=title_text,
                size_max=15,
                opacity=0.75,
            )

            # Apply hover template
            fig.update_traces(
                customdata=custom_data,
                hovertemplate=hover_template,
                marker=dict(
                    color="skyblue",
                    line=dict(width=1, color="DarkSlateGrey"),
                ),
                showlegend=False,
            )

            # Enhance layout
            fig.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                font=dict(family="Segoe UI, Arial, sans-serif", size=12),
                title=dict(
                    font=dict(size=18, color="#2c3e50"),
                    x=0.5,
                ),
                xaxis=dict(
                    title=dict(font=dict(size=14, color="#2c3e50")),
                    gridcolor="#f0f0f0",
                    zerolinecolor="#e0e0e0",
                ),
                yaxis=dict(
                    title=dict(font=dict(size=14, color="#2c3e50")),
                    gridcolor="#f0f0f0",
                    zerolinecolor="#e0e0e0",
                ),
                margin=dict(l=60, r=30, t=80, b=60),
            )

            return ui.HTML(fig.to_html(include_plotlyjs=True))

        except Exception as e:
            return ui.HTML(f"<div>Error: {str(e)}</div>")


# Fix: Use absolute path for static assets
app = App(app_ui, server, static_assets=os.path.join(os.path.dirname(__file__), "www"))
if __name__ == "__main__":
    app.run()
