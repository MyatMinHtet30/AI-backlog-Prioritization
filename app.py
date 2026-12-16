from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(page_title="Backlog Management | Backlog AI", layout="wide")

ROOT = Path(__file__).parent
SAMPLE = ROOT / "data/sample_backlog.csv"
ANALYSIS = "pages/2_AI_Analysis.py"
COLUMNS = ["id", "title", "description", "type"]
state = st.session_state


def read_backlog(source):
    # Keep identifiers such as 001 intact and retain all extra CSV columns.
    df = pd.read_csv(source, dtype={name: str for name in COLUMNS},
                     keep_default_na=False, encoding="utf-8-sig", engine="python")
    missing = [name for name in COLUMNS if name not in df]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    if df.empty:
        raise ValueError("The CSV needs at least one backlog item.")
    if not isinstance(df.index, pd.RangeIndex):
        raise ValueError("Some rows have more fields than the header.")
    if df[COLUMNS].isna().any().any():
        raise ValueError("Some rows have too few fields. Check the CSV separators.")
    df["type"] = df["type"].str.strip()
    return df


def load_backlog():
    # Only replace the current backlog after a successful import.
    upload = state.get("upload")
    source = upload if upload is not None else SAMPLE
    try:
        state.backlog = read_backlog(source)
    except pd.errors.EmptyDataError:
        state.import_error = "The CSV is empty. Include a header and at least one item."
    except (pd.errors.ParserError, UnicodeError):
        state.import_error = "Cannot read this CSV. Check the commas, quotes and UTF-8 encoding."
    except (ValueError, OSError) as error:
        state.import_error = str(error)
    else:
        state.filename = source.name
        state.import_error = None
        state.search = ""
        state.item_type = None


def save_edits(row_ids):
    # Editor positions refer to the filtered view. Map them back to the full table.
    for position, changes in state.editor["edited_rows"].items():
        for column, value in changes.items():
            if column == "id":
                continue
            value = value or ""
            state.backlog.at[row_ids[position], column] = value.strip() if column == "type" else value


if "backlog" not in state:
    state.backlog = pd.DataFrame(columns=COLUMNS)
    load_backlog()

# Existing sessions may still contain numeric IDs from an earlier import.
state.backlog["id"] = state.backlog["id"].astype("string")

st.html("""
<style>
.stApp, [data-testid="stHeader"] {background: #f5f7fb; color: #172640}
.stMainBlockContainer {max-width: 1440px; padding-top: 3.5rem}
.stMain {color-scheme: light; color: #172640}
.stMain :is(h1, h3, label, [data-testid="stWidgetLabel"],
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"], .stProgress p) {
    color: #172640;
}
.stMain [data-testid="stCaptionContainer"], .stMain .stFileUploader small {
    color: #475569;
}
.st-key-import_card, .st-key-items_card, [data-testid="stMetric"] {
    background: white; border-color: #e1e7f0; border-radius: 14px;
}
.stMain [data-testid="stFileUploaderDropzone"], .stMain [data-testid="stTextInputRootElement"],
.stMain .stSelectbox div:has(> input) {
    background: #f1f5fa; color: #172640; border-color: #b6c4d6;
}
.stMain :is(.stTextInput, .stSelectbox, .stFileUploader) :is(input, div, svg) {
    color: #172640; caret-color: #172640;
}
.stMain .stFileUploader .stFileChip:not([aria-invalid="true"]) {
    background: white; box-shadow: inset 0 0 0 1px #b6c4d6;
}
.stMain .stFileChip [data-testid="stFileChipDeleteBtn"] button {
    background: white; color: #172640;
}
.stMain .stFileChip [data-testid="stFileChipDeleteBtn"] button:hover {
    background: #deebff;
}
.stMain :is(.stTextInput, .stSelectbox) input::placeholder {color: #526379; opacity: 1}
[data-testid="stSelectboxVirtualDropdown"], [role="listbox"], [role="option"] {
    background: white; color: #172640;
}
[role="option"]:is(:hover, [data-focused], [aria-selected="true"]) {background: #deebff}
.stMain button, [data-testid="stHeader"] button {
    background: white; color: #172640; border-color: #b6c4d6;
}
.stMain button:hover {background: #e7efff; color: #174ca6}
.stMain button[data-testid="stBaseButton-primary"] {
    background: #2059cc; border-color: #2059cc; color: white;
}
.stMain button[data-testid="stBaseButton-primary"]:hover {background: #17469f}
.stMain button :is(p, span) {color: inherit}
.stProgress [data-testid="stProgressBarTrack"] {background: #d7e1ef}
.stProgress [data-testid="stProgressBarTrack"] > div {background: #2563eb}
.stMain [data-testid="stAlertContainer"] {background: #eef3fa; color: #172640}
[data-testid="stSidebar"] {background: #101d35; color: #e2eafa}
[data-testid="stSidebar"] :is(h2, a, button, [data-testid="stMarkdownContainer"]) {
    color: #f1f5ff;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color: #acbbd4}
[data-testid="stSidebarNav"] {display: none}
.st-key-current {background: #234884; border-radius: 9px; padding: .8rem}
</style>
""")

# The editor draws its own colors on a canvas, outside normal text styling.
if st.context.theme.type == "dark":
    st.html("""
    <style>
    .stDataFrameGlideDataEditor canvas {filter: invert(1) hue-rotate(180deg)}
    </style>
    """)

analysis_ready = (ROOT / ANALYSIS).is_file()
with st.sidebar:
    st.markdown("## :material/layers: Backlog AI")
    st.divider()
    st.caption("WORKFLOW")
    with st.container(key="current"):
        st.markdown(":material/list_alt: **Backlog Management**")
    if analysis_ready:
        st.page_link(ANALYSIS, label="AI Backlog Analysis", icon=":material/auto_awesome:")
    st.caption("COMING SOON")
    if not analysis_ready:
        st.markdown(":material/auto_awesome: AI Backlog Analysis")
    st.markdown(":material/tune: Criteria Review and Configuration")
    st.markdown(":material/leaderboard: Hybrid Prioritization Results")
    st.markdown(":material/download: Review and Export")

heading, step = st.columns([4, 1], vertical_alignment="center")
heading.title("Backlog Management")
step.progress(1 / 5, text="Step 1 of 5")
st.caption("Import a CSV and review your backlog items before AI analysis.")

df = state.backlog
types = df["type"].str.lower()
metrics = [
    ("list_alt", "Total backlog items", len(df)),
    ("deployed_code", "Features", (types == "feature").sum()),
    ("bug_report", "Bugs", (types == "bug").sum()),
    ("trending_up", "Improvements", (types == "improvement").sum()),
]
for card, (icon, label, count) in zip(st.columns(4), metrics):
    card.metric(f":blue[:material/{icon}:] {label}", int(count), border=True)

with st.container(border=True, key="import_card"):
    st.subheader("Import backlog")
    st.file_uploader("Upload a CSV with id, title, description and type columns.",
                     type="csv", key="upload", on_change=load_backlog)
    if state.get("import_error"):
        st.error(state.import_error)
    if "filename" in state:
        st.caption(f"Active backlog · {state.filename}")
        if state.upload is not None and not state.import_error:
            st.success("CSV loaded successfully. Removing the upload restores the sample backlog.")

with st.container(border=True, key="items_card"):
    st.subheader("Backlog items")
    search, filter_box = st.columns([3, 1])
    query = search.text_input("Search", placeholder="Search ID, title or description",
                              icon=":material/search:", key="search").strip()
    selected = filter_box.selectbox("Item type", sorted(df["type"].unique()),
                                    index=None, placeholder="All types", key="item_type")
    visible = df
    if selected is not None:
        visible = visible[visible["type"] == selected]
    if query:
        matches = visible[["id", "title", "description"]].apply(
            lambda col: col.str.contains(query, case=False, regex=False, na=False)
        )
        visible = visible[matches.any(axis=1)]

    st.caption(f"Showing {len(visible)} of {len(df)} items · Double-click to edit. IDs are read-only.")
    if visible.empty:
        st.info("No items to display. Check your CSV or adjust the search and filter.")
    else:
        st.data_editor(
            visible[COLUMNS], hide_index=True, key="editor",
            on_change=save_edits, args=(visible.index.tolist(),),
            column_config={
                "id": st.column_config.TextColumn("ID", width="small", disabled=True),
                "title": st.column_config.TextColumn("Title", width="medium"),
                "description": st.column_config.TextColumn("Description", width="large"),
                "type": st.column_config.TextColumn("Type", width="medium"),
            },
        )

with st.container(horizontal=True, horizontal_alignment="right"):
    proceed = st.button("Continue to AI Analysis", type="primary",
                        icon=":material/arrow_forward:", icon_position="right")
if proceed:
    if analysis_ready:
        st.switch_page(ANALYSIS)
    else:
        st.info("AI Backlog Analysis is coming soon. Your backlog is saved in this session.")
