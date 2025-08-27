import pandas as pd
import panel as pn
import io
import sys
import os

from attr.validators import disabled

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
pn.extension('tabulator')
from utils import (
    custom_sidebar_links,
    slug_from_file,
    PAGE_DISPLAY_NAMES,
    save_location
)
pn.extension('katex')
pn.extension('tabulator')
from calendar import calendar
sidebar = custom_sidebar_links(current_slug_str=slug_from_file(__file__), open_in_new_tab=True)
from datetime import datetime
def safe_replace_year(date_obj, new_year):
    try:
        return date_obj.replace(year=new_year)
    except ValueError:
        # Handle Feb 29 by converting to Feb 28
        if date_obj.month == 2 and date_obj.day == 29:
            return datetime(new_year, month=2, day=28)
        else:
            return None # Skip other invalid dates
# ---- File Upload and Preview ----
file_input = pn.widgets.FileInput(accept='.csv')

preview_panel = pn.pane.DataFrame()

output_panel = pn.pane.Markdown()
full_df_panel = pn.pane.DataFrame()
updated_input_table = pn.Column()

tabulator_widget1 = pn.Column() # Will hold the editable Tabulator widget

input_raw = pn.Column()
avg_daily_df = pn.Column()
ratio_df_panel = pn.pane.DataFrame()
editable_table_ratio2 = pn.Column()
cap_row_panel = pn.Row()

df = None

# ----- Usage -----
def process_file(event):
    global df
    if file_input.value is not None:
        try:
            file_bytes = file_input.value
            df_raw = pd.read_csv(io.BytesIO(file_bytes), thousands=',')  # handle 30,214 style
            preview_panel.object = df_raw.head()
            full_df_panel.object = df_raw

            # Process the data
            if {"Date", "Volume"}.issubset(df_raw.columns):
                df = df_raw[["Date", "Volume"]].rename(
                    columns={'Date': 'ds', 'Volume': 'input_vol'}
                ).dropna()
                df['ds'] = pd.to_datetime(df['ds'], format='%d-%b-%y')
                output_panel.object = "✅ Date processed successfully."

                (
                    input_raw_obj,
                    updated_input_obj,
                    #original_input_table1,
                    tab_widget1,
                    #edited_combined_df,
                    avg_daily_df_obj
                ) = generate_volume_tables(df)

                # place into containers
                input_raw[:] = [input_raw_obj]
                updated_input_table[:] = [updated_input_obj]
                tabulator_widget1[:] = [tab_widget1]
                avg_daily_df[:] = [avg_daily_df_obj]

            else:
                output_panel.object = "❌ Required col not in data"
        except Exception as e:
            output_panel.object = f"❌ Error processing file: {e}"

# ------------------------------------------------------------------------
file_input.param.watch(process_file, 'value')





import  calendar
from calendar import monthrange

# ---- Fill missing or zero values ----
def generate_volume_tables(df1):
    input_vol_df = df1.copy()
    input_vol_df['Year'] = input_vol_df['ds'].dt.year
    input_vol_df['Month_Name'] = input_vol_df['ds'].dt.strftime('%b')

    original_input_table = input_vol_df.pivot_table(
        index='Year',
        columns='Month_Name',
        values='input_vol',   # lowercase i
        aggfunc='sum'
    ).fillna(0)

    # Ensure all months exist
    all_months = list(calendar.month_abbr[1:])
    for m in all_months:
        if m not in original_input_table.columns:
            original_input_table[m] = 0
    original_input_table = original_input_table[all_months]
    original_input_table1 = original_input_table.round(0).astype(int)

    # display original input
    input_raw_obj = pn.widgets.Tabulator(
        original_input_table1.reset_index(),
        show_index=False, disabled=True
    )

    if original_input_table.shape[0] < 3:
        rows_to_add = 3 - original_input_table.shape[0]
        first_row = original_input_table.iloc[0]
        new_rows = pd.DataFrame([first_row] * rows_to_add, columns=original_input_table.columns)
        new_rows.index = [original_input_table.index[0] - i - 1 for i in reversed(range(rows_to_add))]
        original_input_table1 = pd.concat([new_rows, original_input_table])

    else:
        original_input_table1 = original_input_table.copy()

    updated_input_table = original_input_table1.copy()

    # Tabulator widget (keep whole widget, no `.t`)

    months = updated_input_table.columns.tolist()

    # ---- Fill missing or zero values ----
    for i, year in enumerate(updated_input_table.index):
        for j, month in enumerate(months):
            if pd.isna(updated_input_table.at[year, month]) or updated_input_table.at[year, month] == 0:
                if j == 0:
                    # no previous month to compare with
                    continue

                prev_month = months[j - 1]
                prev_value = updated_input_table.at[year, prev_month]

                if i == 0:  # first row, no previous year
                    row = updated_input_table.loc[year]
                    non_zero = row[row > 0]
                    avg_fallback = non_zero.mean().round(0) if not non_zero.empty else 0
                    updated_input_table.at[year, month] = avg_fallback
                else:
                    prev_rows = updated_input_table.iloc[:i]  # all rows above current
                    avg_month = prev_rows[month].mean()
                    avg_prev_month = prev_rows[prev_month].mean()
                    if avg_prev_month > 0:
                        value = (avg_month / avg_prev_month) * prev_value
                        updated_input_table.at[year, month] = round(value, 0)
                    else:
                        # non-zero → keep or smooth with row avg
                        row = updated_input_table.loc[year]
                        non_zero = row[row > 0]
                        avg_fallback = non_zero.mean().round(0) if not non_zero.empty else 0
                        updated_input_table.at[year, month] = avg_fallback

    # Final fallback for any remaining zeros
    for i, year in enumerate(updated_input_table.index):
        row = updated_input_table.loc[year]
        for month in months:
            if updated_input_table.at[year, month] == 0:
                non_zero = row[row > 0]
                avg_fallback = non_zero.mean().round(0) if not non_zero.empty else 0
                updated_input_table.at[year, month] = avg_fallback

    # Add row-wise average
    updated_input_table["Avg"] = updated_input_table.mean(axis=1).round(0).astype(int)

    updated_input_table.reset_index(inplace=True)
    updated_input_table.rename(columns={'index': 'Year'}, inplace=True)

    updated_input_table = updated_input_table.astype(int)
    updated_input_obj = pn.widgets.Tabulator(
        updated_input_table,show_index = False,
        disabled=True,
    )

    # editable copy
    combined_df = updated_input_table.copy()
    #combined_df.reset_index(inplace=True)
    #combined_df.rename(columns={'index': 'Year'}, inplace=True)

    editors = {col: "number" for col in combined_df.columns if col not in ["Year", "Avg"]}
    tabulator_widget_t = pn.widgets.Tabulator(
        combined_df.copy(),
        name="Capped Seasonality Table",
        editors=editors,
        show_index=False
    )

    # Avg Daily Volume (initial build)
    melted_vol = combined_df.drop(columns=['Avg']).melt(
        id_vars='Year',
        var_name='Month',
        value_name='Volume'
    )
    melted_vol['calendar_days'] = melted_vol.apply(
        lambda row: monthrange(int(row['Year']), datetime.strptime(row['Month'], '%b').month)[1],
        axis=1
    )
    melted_vol['Avg_Daily_Volume'] = (melted_vol['Volume']/melted_vol['calendar_days']).round(0).astype(int)
    avg_daily_df = melted_vol.pivot(index='Year', columns='Month', values='Avg_Daily_Volume')

    # Ensure month order
    month_order = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    for m in month_order:
        if m not in avg_daily_df.columns:
            avg_daily_df[m] = None
    avg_daily_df = avg_daily_df[month_order].copy()
    avg_daily_df['Avg'] = avg_daily_df.mean(axis=1).round(0).astype("Int64")

    avg_daily_df.reset_index(inplace=True)
    avg_daily_df_obj = pn.widgets.Tabulator(
        avg_daily_df,
        show_index=False, disabled=True
    )



    return (input_raw_obj, updated_input_obj , tabulator_widget_t,avg_daily_df_obj) #combined_df, #original_input_table1, )
# ------------------------------------------------------------------------



def level1_seasonality(avg_daily_df1):
    avg_daily_df_for_seasonality = avg_daily_df1.copy()
    avg_daily_df_for_seasonality.set_index('Year', inplace = True)

    if "Avg" in avg_daily_df_for_seasonality.columns:
        avg_daily_df_for_seasonality.drop(columns =['Avg'], inplace = True)

    yearly_avg_daily = avg_daily_df_for_seasonality.mean(axis =1)
    ratio_df = avg_daily_df_for_seasonality.div(yearly_avg_daily, axis = 0), round(2)
    ratio_df.reset_index(inplace=True)

    tabulator_widget, lower_cap, upper_cap = level2_seasonality(ratio_df)


    cap_row_panel = [lower_cap, upper_cap]
    return ratio_df

def level2_seasonality(ratio2_df):




    global editable_table_ratio2


    df = ratio2_df.copy()

    if 'Year' in df.columns:
        pass
    elif 'index' in df.columns:
        df = df.rename(columns = {'index': 'Year'})
    elif df.index.name == 'Year' or not isinstance(df.index, pd.RangeIndex):

        try:
            df = df.reset_index(names='Year') # pandas ≥ 1.1
        except TypeError:
            df = df.rename_axis('Year').reset_index()
    else:
        # Fallback / safety: assume first column is Year if it's all ints-like
        maybe_year = df.columns[0]
        df = df.rename(columns={maybe_year: 'Year'})

    # Put Year first, Avg (if exists) last
    middle = [c for c in df.columns if c not in ['Year', 'Avg']]
    ordered = ['Year'] + middle + (['Avg'] if 'Avg' in df.columns else [])
    df = df.loc[:, ordered]

    # ---- Widgets OUTSIDE the table ----
    lower_cap = pn.widgets.FloatInput(name="Lower Cap", value=0.75, step=0.05)
    upper_cap = pn.widgets.FloatInput(name="Upper Cap", value=1.25, step=0.05)

    # ---- Tabulator (hide index; keep Year column visible) ----
    editors = { c: "number" for c in df.columns if c not in ['Year', 'Avg']}

    tabulator_widget = pn.widgets.Tabulator(
        df,
        name="Capped Seasonality Table",
        editors=editors,
        show_index=False, # hides row index 0/1/2...
        hidden_columns=['index'], # safety if any stray 'index' column exists
        frozen_columns=['Year'], # optional: keeps Year visible on horizontal scroll
        selectable=False
    )


    def recalculate_avg(event=None):
        updated_df = tabulator_widget.value.copy()
        month_cols = [c for c in updated_df.columns if c not in ['Year', 'Avg']]
        if month_cols:
            updated_df['Avg'] = updated_df[month_cols].mean(axis=1).round(2)
        tabulator_widget.value = updated_df

    def apply_caps(event=None):
        capped = tabulator_widget.value.copy()
        for col in capped.columns:
            if col not in ["Year", "Avg"]:
                capped[col] = capped[col].clip(lower=lower_cap.value, upper=upper_cap.value)
        tabulator_widget.value = capped
        recalculate_avg()

    tabulator_widget.on_edit(recalculate_avg)
    lower_cap.param.watch(apply_caps, 'value')
    upper_cap.param.watch(apply_caps, 'value')

    editable_table_ratio2[:] = [tabulator_widget]
    return pn.Column( tabulator_widget, pn.Row( lower_cap, upper_cap))
    ######################################################
    # ---- Upload Tab ----
upload_tab = pn.Column(
     pn.pane.Markdown("### 📁 Upload a CSV File"),
    file_input,
    pn.pane.Markdown("📊 Data Preview"),
    preview_panel,
    pn.pane.Markdown("#### 🟢 Processing Status"),
    output_panel
)
    # ---- Visualizing Data Tab ----
plot_actual_data_tab = pn.Column(
    pn.pane.Markdown("### 🔍 Visualizing Actual Data & Normalizing", margin=(0,0,5,0)),
    pn.pane.Markdown("Original Uploaded Data...", margin=(0,0,0,0)),
    input_raw,

    pn.pane.Markdown("Updated_input_table...", margin=(10,0,0,0)),
    updated_input_table,

    pn.pane.Markdown("Editable Data...", margin=(10,0,0,0)),
    tabulator_widget1,

    pn.pane.Markdown("#### Average Daily Volume Table", margin=(10,0,0,0)),
    avg_daily_df
)


# ---- Tables Tab ----

tables_tab = pn.Column(
    pn.pane.Markdown("### 🗒️ Editable Tables and Volume Calculations"),
    pn.pane.Markdown("Seasonality Ratio On Normalized Volume"),
    ratio_df_panel,
    pn.pane.Markdown("Normalized Seasonality Ratio"),
    cap_row_panel,
    editable_table_ratio2
)

# ---- Charts Tab ----
charts_tab = pn.Column(
     pn.pane.Markdown("### 📈 Interactive Charts"),
    pn.pane.Markdown("Add Plotly charts here...")
)

# ---- Download Tab ----
download_tab = pn.Column(
    pn.pane.Markdown("### 💾 Download Normalized Volume"),
    pn.pane.Markdown("Add download button here...")
)

# ---- Dashboard Tabs ----

dashboard = pn.Tabs(
     ('Upload', upload_tab),
    ('Visualizing Data', plot_actual_data_tab),
    ('Tables', tables_tab),
    ('Charts', charts_tab),
    ('Download', download_tab)
)

# ---- Main Template ----
main_content = pn.Column(
    pn.pane.Markdown("# 🧮 Smoothing & Anomaly Detection"),
    pn.pane.Markdown("Use the tools below to upload data and run anomaly detection."),
    dashboard
)

pn.template.FastListTemplate(
    title="Smoothing & Anomaly Detection",
    sidebar=[sidebar],
    main=[main_content]
).servable()