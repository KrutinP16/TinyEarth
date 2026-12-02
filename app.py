import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from shiny import App, ui, render
import plotly.express as px
import numpy as np
import os
from scipy import stats


df = pd.read_csv("data/SA_tiny_earth_2025.csv")
df.columns = df.columns.str.strip().str.replace('\xa0', ' ', regex=False)
print("DEBUG — columns after strip:", df.columns.tolist())

_zip_variants = {"zip code", "zipcode", "zip_code", "location_1", "postal code", "postalcode"}
_col_lower_map = {c.lower().strip(): c for c in df.columns}
for _variant in _zip_variants:
    if _variant in _col_lower_map and _col_lower_map[_variant] != "Zip Code":
        df = df.rename(columns={_col_lower_map[_variant]: "Zip Code"})
        print(f"DEBUG — renamed '{_col_lower_map[_variant]}' to 'Zip Code'")
        break

manual_region_map = {
    "Central City": ["78209","78213","78216","78218","78231","78236"],
    "North": ["78201","78202","78203","78204","78205","78206","78207","78208",
              "78212","78215","78217","78229","78230","78232","78233","78234",
              "78240","78247","78248","78249","78258","78259","78260","78023",
              "78261","78015","78006","79249","72849"],
    "West/Southwest": ["78227","78228","78237","78238","78242","78245","78250","78251",
                       "78252","78253","78254","78255","78256","78257","78039","78066"],
    "East": ["78219","78220","78221","78222","78223","78235","78239","78243",
             "78263","78154","78148","78266"],
    "Heritage South": ["78210","78211","78214","78224","78225","78226","78241","78244",
                       "78246","78264"],
    "Out of Region/Other": ["77840","77546","78574"],
}

df = df.reset_index(drop=True)
df = df.rename(columns={
    "Zip Code":"Zip Code","Month of Soil Collection":"Month of Soil Collection",
    "Temperature":"Temperature","Weather":"Weather",
    "Sampling Site with Vegetation":"Vegetation Present",
    "Description of vegetation":"Description of vegetation",
    "Plants observed":"Plants observed","Observations":"Observations",
    "CFUs/g":"CFUs/g","isolates.REVISED":"Isolates Total",
    "Pigmented Isolates":"Pigmented Isolates",
    "Colors of Pigmented Isolates":"Colors of Pigmented Isolates",
    "Antibiotic Producers":"Antibiotic Producers Count",
    "ESKAPEs Showed Inhibition":"ESKAPEs Showed Inhibition","Media":"Media",
    "Lactose Fermenter":"Lactose Fermenter","Gram Negative":"Gram Negative",
    "Gram Positive":"Gram Positive","Reduce Sulfur":"Reduce Sulfur",
    "Motile Organisms":"Motile Organisms",
    "Indole Positive Organisms":"Indole Positive Organisms",
    "Critrate Positive":"Citrate Positive","Gelatinase Positive":"Gelatinase Positive",
    "Hydrolyze Esculin in Bile":"Hydrolyze Esculin in Bile",
    "MR Positive":"MR Positive","VP positive":"VP Positive",
})

numeric_columns_to_clean = [
    "Temperature","CFUs/g","Isolates Total","Antibiotic Producers Count",
    "Lactose Fermenter","Gram Negative","Gram Positive","Reduce Sulfur",
    "Motile Organisms","Indole Positive Organisms","Citrate Positive",
    "Gelatinase Positive","Hydrolyze Esculin in Bile","MR Positive","VP Positive",
]
for col in numeric_columns_to_clean:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

if "Zip Code" not in df.columns:
    raise ValueError(f"'Zip Code' column not found. Actual columns: {df.columns.tolist()}")

df["Zip Code"] = df["Zip Code"].fillna("0").astype(str).str.strip().str.replace(r"\.0$","",regex=True)
df = df.loc[:, ~df.columns.duplicated()]
df["Antibiotic Producers %"] = np.where(
    df["Isolates Total"] > 0,
    (df["Antibiotic Producers Count"] / df["Isolates Total"]) * 100, 0).astype(float)

zip_to_region = {}
for region, zips in manual_region_map.items():
    for z in zips:
        zip_to_region[z] = region

df["Region"] = df["Zip Code"].astype(str).map(zip_to_region).fillna("Unknown")
region_zip_map = manual_region_map
region_choices = ["All"] + list(manual_region_map.keys())

if "ID" in df.columns:
    df = df.drop(columns=["ID"])

environmental_factors     = ["Zip Code","Temperature","Weather","Description of vegetation","Plants observed"]
sample_characteristics_cols = ["CFUs/g","Isolates Total","Antibiotic Producers Count","Pigmented Isolates","ESKAPEs Showed Inhibition","Media"]
biochemical_test_cols     = ["Lactose Fermenter","Gram Negative","Gram Positive","Reduce Sulfur","Motile Organisms","Indole Positive Organisms","Citrate Positive","Gelatinase Positive","Hydrolyze Esculin in Bile","MR Positive","VP Positive"]
isolate_characteristics   = sample_characteristics_cols + biochemical_test_cols

available_env_factors      = [c for c in environmental_factors      if c in df.columns]
available_sample_chars     = [c for c in sample_characteristics_cols if c in df.columns]
available_biochemical_cols = [c for c in biochemical_test_cols       if c in df.columns]
isolate_characteristics    = [c for c in isolate_characteristics     if c in df.columns]


def fmt_binary(value):
    try:
        v = float(value)
        if v == 1: return "Yes"
        elif v == 0: return "No/Not Tested"
    except (TypeError, ValueError):
        pass
    if str(value).strip() in ("1","1.0"): return "Yes"
    if str(value).strip() in ("0","0.0","","nan"): return "No/Not Tested"
    return str(value)


true_numerical_columns = [
    "Temperature","CFUs/g","Isolates Total","Antibiotic Producers Count","Antibiotic Producers %",
    "Lactose Fermenter","Gram Negative","Gram Positive","Reduce Sulfur","Motile Organisms",
    "Indole Positive Organisms","Citrate Positive","Gelatinase Positive",
    "Hydrolyze Esculin in Bile","MR Positive","VP Positive",
]
categorical_columns   = ["Zip Code"]
plot_variable_columns = [
    "Temperature","CFUs/g","Antibiotic Producers Count","Lactose Fermenter","Gram Negative",
    "Gram Positive","Reduce Sulfur","Motile Organisms","Indole Positive Organisms",
    "Citrate Positive","Gelatinase Positive","Hydrolyze Esculin in Bile","MR Positive","VP Positive",
]
all_columns = true_numerical_columns + categorical_columns
columns_of_interest = [
    "Lactose Fermenter","Gram Negative","Gram Positive","Reduce Sulfur","Motile Organisms",
    "Indole Positive Organisms","Citrate Positive","Gelatinase Positive",
    "Hydrolyze Esculin in Bile","MR Positive","VP Positive","Antibiotic Producers Count",
]

# ── Shared helpers ────────────────────────────────────────────────────────────

def _needs_log_scale(series):
    pos = series[series > 0]
    if len(pos) < 2: return False
    if pos.max() <= 1.5: return False
    return (pos.max() / pos.min()) > 1000

def _jitter_scale(series):
    spread = series.max() - series.min()
    if spread <= 0 or pd.isna(spread):
        spread = abs(series.mean()) if series.mean() else 1.0
    return max(spread * 0.02, 1e-6)

def _apply_jitter(series, is_log):
    series = series.copy()
    non_zero_min = series[series > 0].min() if (series > 0).any() else None
    if is_log and non_zero_min is not None:
        floor = non_zero_min * 0.5
        log_vals  = np.log10(series.clip(lower=floor))
        log_spread = log_vals.max() - log_vals.min()
        log_jitter = max(log_spread * 0.03, 0.05)
        return np.power(10, log_vals + np.random.normal(0, log_jitter, size=len(series)))
    else:
        jittered = series + np.random.normal(0, _jitter_scale(series), size=len(series))
        if series.min() >= 0:
            jittered = jittered.clip(lower=0)
        return jittered

def _draw_linear_regression(ax, x_raw, y_raw, x_log, y_log):
    """
    Draw a visually straight OLS regression line + 95% CI shading.

    When an axis is log-scaled, the fit is performed in log10 space so that
    the line appears perfectly straight on the log axis.  CI bands are
    back-transformed to data space before plotting.
    """
    # Transform to fit-space
    def to_fit(s, use_log):
        if use_log:
            pos_min = s[s > 0].min() if (s > 0).any() else 1e-6
            return np.log10(s.clip(lower=pos_min * 0.5))
        return s.copy()

    x_fit = to_fit(x_raw, x_log)
    y_fit = to_fit(y_raw, y_log)

    mask  = np.isfinite(x_fit) & np.isfinite(y_fit)
    x_fit = x_fit[mask]; y_fit = y_fit[mask]

    if len(x_fit) < 3 or x_fit.std() == 0 or y_fit.std() == 0:
        return

    slope, intercept, _, _, _ = stats.linregress(x_fit, y_fit)

    n      = len(x_fit)
    dof    = n - 2
    x_mean = x_fit.mean()
    sxx    = np.sum((x_fit - x_mean) ** 2)
    mse    = np.sum((y_fit - (slope * x_fit + intercept)) ** 2) / dof
    t_crit = stats.t.ppf(0.975, dof)

    x_line = np.linspace(x_fit.min(), x_fit.max(), 300)
    y_line = slope * x_line + intercept
    se     = np.sqrt(mse * (1.0 / n + (x_line - x_mean) ** 2 / sxx))
    ci     = t_crit * se

    # Back-transform to data space
    def from_fit(arr, use_log):
        return np.power(10, arr) if use_log else arr

    x_plot = from_fit(x_line,        x_log)
    y_plot = from_fit(y_line,        y_log)
    y_lo   = from_fit(y_line - ci,   y_log)
    y_hi   = from_fit(y_line + ci,   y_log)

    ax.fill_between(x_plot, y_lo, y_hi, alpha=0.2, color="#e74c3c", zorder=1)
    ax.plot(x_plot, y_plot, color="#e74c3c", linestyle="-", linewidth=2, zorder=2)


# ── UI ────────────────────────────────────────────────────────────────────────
app_ui = ui.page_fluid(
    ui.tags.head(
        ui.tags.meta(name="viewport", content="width=device-width, initial-scale=1"),
        ui.tags.style("""
            label { color: white !important; }
            label[for="profile_region_filter"],label[for="hist_var"],
            label[for="hist_region_filter"],label[for="static_x"],
            label[for="static_y"],label[for="static_region_filter"],
            label[for="interactive_x"],label[for="interactive_y"],
            label[for="interactive_region_filter"] { color: black !important; }
            .matplotlib-figure text { color: black !important; }
        """)
    ),
    ui.h2("Tiny Earth Explorer", style="text-align:center; margin-bottom:20px;"),
    ui.layout_sidebar(
        ui.sidebar(open="closed"),
        ui.row(
            ui.column(3,
                ui.h4("Isolate Profile"),
                ui.input_select("profile_region_filter","Filter by Regions of Bexar County:",region_choices,selected="All"),
                ui.img(src="regions.png", style="width:100%; margin-top:20px; border-radius:8px;"),
            ),
            ui.column(9, ui.output_plot("zip_profile", height="700px")),
        ),
        ui.row(
            ui.column(3,
                ui.h4("Histogram"),
                ui.input_select("hist_var","Select a variable for histogram:",plot_variable_columns,selected="Temperature"),
                ui.input_select("hist_region_filter","Filter by Regions of Bexar County:",region_choices,selected="All"),
            ),
            ui.column(9, ui.output_plot("histogram", height="400px")),
        ),
        ui.row(
            ui.column(3,
                ui.h4("Static Scatterplot"),
                ui.p(ui.tags.em('Note: Points have been "jittered" slightly to reduce overlap and improve visibility.'),
                     style="color:gray; font-size:12px; margin-top:4px;"),
                ui.input_select("static_x","Select X-axis for static scatterplot:",plot_variable_columns,selected="Temperature"),
                ui.input_select("static_y","Select Y-axis for static scatterplot:",plot_variable_columns,selected="CFUs/g"),
                ui.input_select("static_region_filter","Filter by Regions of Bexar County:",region_choices,selected="All"),
            ),
            ui.column(9, ui.output_plot("static_scatterplot", height="400px")),
        ),
        ui.row(
            ui.column(3,
                ui.h4("Interactive Scatterplot"),
                ui.h5("(Hover over points for more details)", style="color:gray;"),
                ui.p(ui.tags.em('Note: Points have been "jittered" slightly to reduce overlap and improve visibility.'),
                     style="color:gray; font-size:12px; margin-top:4px;"),
                ui.input_select("interactive_x","Select X-axis for interactive scatterplot:",plot_variable_columns,selected="CFUs/g"),
                ui.input_select("interactive_y","Select Y-axis for interactive scatterplot:",plot_variable_columns,selected="Antibiotic Producers Count"),
                ui.input_select("interactive_region_filter","Filter by Regions of Bexar County:",region_choices,selected="All"),
            ),
            ui.column(9, ui.output_ui("interactive_scatterplot", height="400px")),
        ),
        open="closed",
    ),
    ui.row(
        ui.column(12,
            ui.h4("Global Tiny Earth Soil Samples", style="text-align:center"),
            ui.tags.a("Access Soil Sample Localities", href="pathogen_map.html", target="_blank",
                style="display:block; margin:0 auto; padding:10px 20px; background-color:#007bff; color:white; text-decoration:none; border-radius:5px; text-align:center;"),
            ui.HTML('<iframe src="pathogen_map.html" style="width:100%; height:400px; border:none; margin-top:20px; border-radius:8px;"></iframe>'),
        ),
    ),
)


def filter_data(select_region):
    filtered = df.copy()
    if select_region == "All": return filtered
    if select_region in manual_region_map:
        filtered = filtered[filtered["Zip Code"].isin(region_zip_map[select_region])]
    else:
        filtered = filtered[filtered["Zip Code"] == select_region]
    return filtered.reset_index(drop=True)


def server(input, output, session):

    @output
    @render.plot
    def zip_profile():
        try:
            selected_region = input.profile_region_filter()
            filtered_data   = filter_data(selected_region)
            title_text = f"Filter: {selected_region}" if selected_region != "All" else "All Data"

            if len(filtered_data) == 0:
                plt.figure(figsize=(15,12))
                plt.text(0.5,0.55,f'There is currently no data available for the "{selected_region}" region of Bexar County,',ha="center",va="center",fontsize=14)
                plt.text(0.5,0.45,"but you can help change that by collecting and contributing data from this location.",ha="center",va="center",fontsize=14)
                plt.axis("off"); return plt.gcf()

            num_samples = len(filtered_data)
            try:
                isolate_values = {}
                for col in columns_of_interest:
                    if col == "Antibiotic Producers Count": continue
                    if col in filtered_data.columns:
                        isolate_values[col] = (filtered_data[col] == 1).sum()
                if "Antibiotic Producers Count" in filtered_data.columns:
                    isolate_values["Antibiotic Producers Count"] = (filtered_data["Antibiotic Producers Count"] > 0).sum()
                isolate_values = pd.Series(isolate_values)
            except Exception as e:
                print(f"Error in count operation: {e}")
                isolate_values = pd.Series(dtype=float)

            temp_value = filtered_data["Temperature"].mean() if "Temperature" in filtered_data.columns else 0.0
            cfu_value  = filtered_data["CFUs/g"].mean()      if "CFUs/g"      in filtered_data.columns else 0.0
            filtered_values = isolate_values[isolate_values > 0].sort_values(ascending=False)
            fig, ax = plt.subplots(figsize=(15,12), facecolor="white")

            if filtered_values.empty:
                plt.text(0.5,0.5,"No isolate characteristics were found for this filter.",ha="center",va="center",fontsize=14)
                plt.axis("off"); return fig

            bars = ax.bar(filtered_values.index, filtered_values.values,
                          color=plt.cm.viridis(np.linspace(0,0.8,len(filtered_values))), width=0.7)
            plt.xticks(rotation=60, ha="right", fontsize=10)
            plt.yticks(fontsize=12)
            plt.xlabel("Isolate Characteristics", fontsize=10, labelpad=20)
            plt.ylabel("Frequency Counts", fontsize=10, labelpad=10)
            plt.title(title_text, fontsize=16, pad=20, color="black")

            for rect in bars:
                h = rect.get_height()
                ax.text(rect.get_x()+rect.get_width()/2.0, h+max(filtered_values.values)*0.05,
                        f"{int(h)}", ha="center", va="top", fontsize=14, color="black")

            props = dict(boxstyle="round,pad=0.5", facecolor="white", alpha=0.8)
            ax.text(0.985, 0.95, f"Avg Temp: {temp_value:.1f}°\nAvg CFUs/g: {cfu_value:.1f}\nSamples: {num_samples}",
                    transform=ax.transAxes, fontsize=11, va="top", ha="right", bbox=props)
            plt.tight_layout()
            plt.subplots_adjust(bottom=0.40, left=0.08, right=0.95, top=0.90)
            return fig

        except Exception as e:
            plt.figure(figsize=(15,12))
            plt.text(0.5,0.5,f"Error in ZIP profile plot: {str(e)}",ha="center",va="center")
            plt.axis("off"); return plt.gcf()

    @render.plot
    def histogram():
        var = input.hist_var(); selected_region = input.hist_region_filter()
        filtered_data = filter_data(selected_region)
        title_text = f"Filter: {selected_region}" if selected_region != "All" else "All Data"
        fig, ax = plt.subplots(figsize=(10,6))
        try:
            if len(filtered_data) == 0:
                plt.text(0.5,0.55,f'There is currently no data available for the "{selected_region}" region of Bexar County,',ha="center",va="center",fontsize=12)
                plt.text(0.5,0.45,"but you can help change that by collecting and contributing data from this location.",ha="center",va="center",fontsize=12)
                plt.axis("off"); return plt.gcf()
            if var in categorical_columns:
                sns.countplot(y=filtered_data[var], color="skyblue", ax=ax)
                plt.title(title_text,pad=15,fontsize=12); plt.xlabel("Count",labelpad=15,fontsize=12); plt.ylabel(var,labelpad=10,fontsize=10)
            else:
                sns.histplot(filtered_data[var],bins=20,kde=False,color="skyblue",edgecolor="black",ax=ax)
                plt.title(title_text,pad=15,fontsize=12); plt.xlabel(var,labelpad=15,fontsize=12); plt.ylabel("Frequency",labelpad=10,fontsize=10)
                mean_val = filtered_data[var].mean(); median_val = filtered_data[var].median()
                plt.axvline(mean_val,  color="red",  linestyle="--", label=f"Mean: {mean_val:.2f}")
                plt.axvline(median_val,color="green",linestyle="-.", label=f"Median: {median_val:.2f}")
                plt.legend(fontsize=12)
            plt.tight_layout(pad=2.0); return fig
        except Exception as e:
            plt.figure(figsize=(8,6)); plt.text(0.5,0.5,f"Error in histogram: {str(e)}",ha="center",va="center")
            plt.axis("off"); return plt.gcf()

    @output
    @render.plot
    def static_scatterplot():
        try:
            x_var = input.static_x(); y_var = input.static_y()
            selected_region = input.static_region_filter()
            filtered_data   = filter_data(selected_region)
            title_text = f"Filter: {selected_region}" if selected_region != "All" else "All Data"

            fig, ax = plt.subplots(figsize=(10,6), facecolor="white")
            data_point_count = len(filtered_data)

            if data_point_count == 0:
                plt.text(0.5,0.5,f'No data available for "{selected_region}".',ha="center",va="center",fontsize=12)
                plt.axis("off"); return fig

            filtered_data = filtered_data.copy()
            filtered_data["Region"] = filtered_data["Zip Code"].astype(str).map(zip_to_region).fillna("Other")
            use_hue = len(filtered_data["Region"].unique()) > 1

            # Detect log axes before jitter
            x_log = _needs_log_scale(filtered_data[x_var])
            y_log = _needs_log_scale(filtered_data[y_var])

            # Save clean originals for regression
            x_raw = filtered_data[x_var].copy()
            y_raw = filtered_data[y_var].copy()

            # Apply jitter
            filtered_data[x_var] = _apply_jitter(filtered_data[x_var], x_log)
            filtered_data[y_var] = _apply_jitter(filtered_data[y_var], y_log)

            scatter = sns.scatterplot(
                data=filtered_data, x=x_var, y=y_var,
                hue="Region" if use_hue else None,
                palette="viridis" if use_hue else None,
                alpha=0.7, s=80, edgecolor="w", linewidth=0.5, ax=ax,
            )

            # Draw regression line + CI in (possibly log) fit-space so it stays straight
            if x_var in true_numerical_columns and y_var in true_numerical_columns and data_point_count > 2:
                try:
                    _draw_linear_regression(ax, x_raw, y_raw, x_log, y_log)
                    corr = x_raw.corr(y_raw, method="pearson")
                    if not np.isnan(corr):
                        ax.text(0.98,0.45,f"Correlation: {corr:.2f}",transform=ax.transAxes,fontsize=12,ha="right",
                                bbox=dict(facecolor="white",alpha=0.8,boxstyle="round,pad=0.5"))
                except Exception as e:
                    print(f"Regression failed: {str(e)}")

            plt.title(title_text, pad=15, fontsize=12)
            plt.xlabel(x_var); plt.ylabel(y_var)

            # Apply log scale AFTER drawing everything
            if x_log: ax.set_xscale("log")
            if y_log: ax.set_yscale("log")

            ax.grid(linestyle="--", alpha=0.3)
            if scatter.get_legend() is not None:
                scatter.get_legend().set_title("Region")
            plt.tight_layout(pad=2.0)
            return fig

        except Exception as e:
            plt.figure(figsize=(8,6), facecolor="white")
            plt.text(0.5,0.5,f"Error in static scatterplot: {str(e)}",ha="center",va="center")
            plt.axis("off"); return plt.gcf()

    @output
    @render.ui
    def interactive_scatterplot():
        try:
            x_var = input.interactive_x(); y_var = input.interactive_y()
            selected_region = input.interactive_region_filter()
            filtered_data   = filter_data(selected_region)
            title_text = f"Filter: {selected_region}" if selected_region != "All" else "All Data"

            try:
                if x_var in filtered_data.columns:
                    filtered_data[x_var] = pd.to_numeric(filtered_data[x_var], errors="coerce")
                if y_var in filtered_data.columns:
                    filtered_data[y_var] = pd.to_numeric(filtered_data[y_var], errors="coerce")
            except Exception: pass

            filtered_data = filtered_data.dropna(subset=[x_var, y_var])
            try:
                filtered_data = filtered_data[np.isfinite(filtered_data[x_var]) & np.isfinite(filtered_data[y_var])]
            except (TypeError, ValueError): pass

            if filtered_data.empty:
                return ui.div(
                    {"style":"height:500px; display:flex; align-items:center; justify-content:center; background-color:white; border-radius:8px; padding:20px; text-align:center;"},
                    ui.div(
                        ui.p(f'There is currently no data available for the "{selected_region}" region of Bexar County,'),
                        ui.p("but you can help change that by collecting and contributing data from this location."),
                        style="font-size:14px; color:#333;",
                    ),
                )

            x_log = _needs_log_scale(filtered_data[x_var])
            y_log = _needs_log_scale(filtered_data[y_var])
            plot_data = filtered_data.copy()
            plot_data[x_var] = _apply_jitter(plot_data[x_var], x_log)
            plot_data[y_var] = _apply_jitter(plot_data[y_var], y_log)

            # Columns that should display as whole numbers (no decimals)
            whole_number_cols = {
                "Temperature", "CFUs/g", "Isolates Total", "Antibiotic Producers Count"
            }

         # Columns that should display with a custom label in hover
            col_display_labels = {
                "Temperature": "Temperature (F)",
            }

            def fmt_value(col, val):
                """Format a value for hover display — whole number for selected cols."""
                if col in whole_number_cols:
                    try:
                        return str(int(round(float(val))))
                    except (TypeError, ValueError):
                        return str(val)
                return str(val)
            def fmt_binary_numeric(value):
                """Convert Yes/No/Not Tested to 1/0 for Isolate Trait Counts display."""
                try:
                    v = float(value)
                    return "1" if v == 1 else "0"
                except (TypeError, ValueError):
                    pass
                if str(value).strip() in ("1", "1.0", "Yes"):
                    return "1"
                return "0"


            hover_text_list = []
            for idx, row in filtered_data.iterrows():
                h  = "<b style='color:#3498db; font-size:13px'>Environmental Factors:</b><br>"
                for col in available_env_factors:
                    if col in row.index and pd.notna(row[col]):
                        h += f"<b>{col_display_labels.get(col, col)}:</b> {fmt_value(col, row[col])}<br>"
                h += "<br><b style='color:#27ae60; font-size:13px'>Sample Characteristics:</b><br>"
                for col in available_sample_chars:
                    if col in row.index and pd.notna(row[col]):
                        h += f"<b>{col_display_labels.get(col, col)}:</b> {fmt_value(col, row[col])}<br>"
                h += "<br><b style='color:#e74c3c; font-size:13px'>Isolate Trait Counts:</b><br>"
                for col in available_biochemical_cols:
                    if col in row.index and pd.notna(row[col]):
                        h += f"<b>{col_display_labels.get(col, col)}:</b> {fmt_binary_numeric(row[col])}<br>"
                hover_text_list.append(h)

            plot_data["_hover_text"] = hover_text_list

            fig = px.scatter(plot_data, x=x_var, y=y_var,
                             hover_data={"_hover_text":True, x_var:False, y_var:False},
                             title=title_text, size_max=15, opacity=0.75)
            fig.update_traces(
                hovertemplate="%{customdata[0]}<extra></extra>",
                hoverlabel=dict(bgcolor="white",bordercolor="black",font=dict(size=11),align="left",namelength=-1),
                marker=dict(color="skyblue", line=dict(width=1, color="DarkSlateGrey")),
                showlegend=False,
            )

            log_note = [v for v, flag in [(x_var, x_log),(y_var, y_log)] if flag]
            display_title = title_text + (f"  (log scale: {', '.join(log_note)} — due to extreme outliers)" if log_note else "")

            fig.update_layout(
                plot_bgcolor="white", paper_bgcolor="white", hovermode="closest",
                font=dict(family="Segoe UI, Arial, sans-serif", size=12),
                title=dict(text=display_title, font=dict(size=16, color="#2c3e50"), x=0.5),
                xaxis=dict(title=dict(font=dict(size=14,color="#2c3e50")),gridcolor="#f0f0f0",zerolinecolor="#e0e0e0",type="log" if x_log else "linear"),
                yaxis=dict(title=dict(font=dict(size=14,color="#2c3e50")),gridcolor="#f0f0f0",zerolinecolor="#e0e0e0",type="log" if y_log else "linear"),
                margin=dict(l=60, r=30, t=80, b=60),
            )
            return ui.HTML(fig.to_html(include_plotlyjs=True))

        except Exception as e:
            return ui.HTML(f"<div>Error: {str(e)}</div>")


app = App(app_ui, server, static_assets=os.path.join(os.path.dirname(__file__), "www"))
if __name__ == "__main__":
    app.run()