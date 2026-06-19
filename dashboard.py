"""
dashboard.py — E-commerce Funnel Drop-off Analyzer
====================================================
Analyzes where users drop off across a 5-stage purchase funnel.
Segments by device, channel, category, and time period.

Run with:  streamlit run dashboard.py

Author: Ananya Sinha
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(
    page_title="Funnel Drop-off Analyzer",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Constants ─────────────────────────────────────────────────────────────────
STAGES = ["Homepage", "Product View", "Add to Cart", "Checkout", "Purchase"]

STAGE_COLORS = {
    "Homepage":     "#5B4FCF",
    "Product View": "#378ADD",
    "Add to Cart":  "#1D9E75",
    "Checkout":     "#EF9F27",
    "Purchase":     "#E05252",
}

CAT_COLORS = {
    "Electronics":    "#5B4FCF",
    "Fashion":        "#D4537E",
    "Home & Kitchen": "#1D9E75",
    "Books":          "#EF9F27",
    "Beauty":         "#378ADD",
    "Sports":         "#E05252",
}

DEVICE_COLORS = {
    "Mobile":  "#5B4FCF",
    "Desktop": "#1D9E75",
    "Tablet":  "#EF9F27",
}

CHANNEL_COLORS = {
    "Organic Search":  "#5B4FCF",
    "Paid Ad":         "#E05252",
    "Social Media":    "#D4537E",
    "Email Campaign":  "#1D9E75",
    "Direct":          "#888780",
}

FONT = dict(color="black", family="Arial")


# ── Data ──────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    path = os.path.join(os.path.dirname(__file__), "data", "sessions.csv")
    df   = pd.read_csv(path, parse_dates=["date"])
    df["month_year"] = df["date"].dt.to_period("M").astype(str)
    # Assign numeric stage index for ordering
    stage_order = {s: i for i, s in enumerate(STAGES)}
    df["stage_idx"] = df["funnel_stage"].map(stage_order)
    return df

df_full = load_data()


# ── Helpers ───────────────────────────────────────────────────────────────────
def funnel_counts(df):
    """Count sessions that REACHED each stage (cumulative)."""
    counts = {}
    for stage in STAGES:
        idx = STAGES.index(stage)
        counts[stage] = (df["stage_idx"] >= idx).sum()
    return counts


def drop_off_df(counts):
    rows = []
    stages = list(counts.keys())
    for i, stage in enumerate(stages):
        prev  = counts[stages[i-1]] if i > 0 else counts[stage]
        curr  = counts[stage]
        conv  = curr / counts[stages[0]] * 100          # vs top of funnel
        step  = curr / prev * 100 if prev > 0 else 100  # vs previous stage
        drop  = 100 - step
        rows.append({
            "stage":          stage,
            "sessions":       curr,
            "conv_overall":   round(conv, 1),
            "conv_step":      round(step, 1),
            "drop_off_pct":   round(drop, 1),
        })
    return pd.DataFrame(rows)


# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.title("🛍️ Filters")

years             = sorted(df_full["year"].unique())
selected_years    = st.sidebar.multiselect("Year", years, default=years)
selected_cats     = st.sidebar.multiselect("Category", sorted(df_full["category"].unique()), default=sorted(df_full["category"].unique()))
selected_devices  = st.sidebar.multiselect("Device", sorted(df_full["device"].unique()), default=sorted(df_full["device"].unique()))
selected_channels = st.sidebar.multiselect("Channel", sorted(df_full["channel"].unique()), default=sorted(df_full["channel"].unique()))

st.sidebar.markdown("---")
st.sidebar.markdown("**Built by Ananya Sinha**  \nData Analytics Portfolio Project")

df = df_full[
    df_full["year"].isin(selected_years) &
    df_full["category"].isin(selected_cats) &
    df_full["device"].isin(selected_devices) &
    df_full["channel"].isin(selected_channels)
].copy()

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🛍️ E-commerce Funnel Drop-off Analyzer")
st.markdown(
    "Analyzing **5,000 user sessions** across a 5-stage purchase funnel (2023–2024). "
    "Identifies where users drop off and which segments convert best."
)
st.markdown("---")

# ── KPIs ──────────────────────────────────────────────────────────────────────
counts   = funnel_counts(df)
total    = counts["Homepage"]
purchase = counts["Purchase"]
overall_conv = purchase / total * 100 if total else 0
cart_abandon = (1 - counts["Purchase"] / counts["Add to Cart"]) * 100 if counts["Add to Cart"] else 0
avg_revenue  = df[df["is_purchase"]]["revenue"].mean() if df["is_purchase"].any() else 0
total_rev    = df["revenue"].sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sessions",       f"{total:,}")
k2.metric("Overall Conv. Rate",   f"{overall_conv:.1f}%")
k3.metric("Cart Abandonment",     f"{cart_abandon:.1f}%")
k4.metric("Avg Order Value",      f"₹{avg_revenue:,.0f}")
k5.metric("Total Revenue",        f"₹{total_rev:,.0f}")
st.markdown("---")

# ── Row 1: Funnel + Drop-off table ───────────────────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("📉 Purchase funnel")
    ddf = drop_off_df(counts)

    fig = go.Figure(go.Funnel(
        y         = ddf["stage"],
        x         = ddf["sessions"],
        textinfo  = "value+percent initial",
        marker    = dict(color=list(STAGE_COLORS.values())),
        connector = dict(line=dict(color="#ccc", width=1)),
        textfont  = dict(color="black", size=13),
    ))
    fig.update_layout(
        font          = FONT,
        paper_bgcolor = "white",
        plot_bgcolor  = "white",
        margin        = dict(t=10, b=10),
        height        = 380,
        yaxis         = dict(tickfont=dict(color="black")),
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("📊 Stage-by-stage drop-off")
    display = ddf[["stage", "sessions", "conv_step", "drop_off_pct"]].copy()
    display.columns = ["Stage", "Sessions", "Step Conv %", "Drop-off %"]
    display = display.set_index("Stage")

    # Color drop-off column red gradient
    st.dataframe(
        display.style
        .background_gradient(subset=["Drop-off %"], cmap="Reds")
        .background_gradient(subset=["Step Conv %"], cmap="Greens")
        .format({"Step Conv %": "{:.1f}%", "Drop-off %": "{:.1f}%", "Sessions": "{:,}"}),
        use_container_width=True,
        height=320,
    )

# ── Row 2: Device + Channel conversion ───────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("📱 Conversion rate by device")
    dev_rows = []
    for dev in df["device"].unique():
        sub = df[df["device"] == dev]
        c   = funnel_counts(sub)
        for stage in STAGES:
            dev_rows.append({
                "device": dev,
                "stage":  stage,
                "conv":   c[stage] / c["Homepage"] * 100 if c["Homepage"] else 0,
            })
    dev_df = pd.DataFrame(dev_rows)
    fig = px.line(dev_df, x="stage", y="conv", color="device",
                  color_discrete_map=DEVICE_COLORS,
                  markers=True,
                  labels={"stage": "", "conv": "% of sessions", "device": "Device"},
                  category_orders={"stage": STAGES})
    fig.update_layout(
        font=FONT, plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=10, b=10), height=320,
        legend=dict(font=dict(color="black", size=10)),
        xaxis=dict(tickfont=dict(color="black")),
        yaxis=dict(tickfont=dict(color="black")),
    )
    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.subheader("📣 Conversion rate by channel")
    ch_rows = []
    for ch in df["channel"].unique():
        sub = df[df["channel"] == ch]
        c   = funnel_counts(sub)
        for stage in STAGES:
            ch_rows.append({
                "channel": ch,
                "stage":   stage,
                "conv":    c[stage] / c["Homepage"] * 100 if c["Homepage"] else 0,
            })
    ch_df = pd.DataFrame(ch_rows)
    fig = px.line(ch_df, x="stage", y="conv", color="channel",
                  color_discrete_map=CHANNEL_COLORS,
                  markers=True,
                  labels={"stage": "", "conv": "% of sessions", "channel": "Channel"},
                  category_orders={"stage": STAGES})
    fig.update_layout(
        font=FONT, plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=10, b=10), height=320,
        legend=dict(font=dict(color="black", size=10)),
        xaxis=dict(tickfont=dict(color="black")),
        yaxis=dict(tickfont=dict(color="black")),
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Row 3: Category funnel heatmap ───────────────────────────────────────────
st.subheader("🗂️ Conversion rate by category at each funnel stage")
cat_rows = []
for cat in df["category"].unique():
    sub = df[df["category"] == cat]
    c   = funnel_counts(sub)
    for stage in STAGES:
        cat_rows.append({
            "category": cat,
            "stage":    stage,
            "conv":     round(c[stage] / c["Homepage"] * 100, 1) if c["Homepage"] else 0,
        })
cat_df  = pd.DataFrame(cat_rows)
pivot   = cat_df.pivot(index="category", columns="stage", values="conv")[STAGES]
fig = px.imshow(
    pivot,
    color_continuous_scale="Greens",
    labels=dict(x="Funnel Stage", y="Category", color="Conv %"),
    text_auto=True,
    aspect="auto",
)
fig.update_traces(textfont=dict(color="black", size=11))
fig.update_layout(
    font=FONT, paper_bgcolor="white",
    margin=dict(t=10, b=10), height=320,
    xaxis=dict(tickfont=dict(color="black")),
    yaxis=dict(tickfont=dict(color="black")),
    coloraxis_colorbar=dict(tickfont=dict(color="black"), title=dict(font=dict(color="black")),
))
st.plotly_chart(fig, use_container_width=True)

# ── Row 4: Monthly trend + Day of week ───────────────────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader("📅 Monthly purchase conversion trend")
    monthly_rows = []
    for my in sorted(df["month_year"].unique()):
        sub  = df[df["month_year"] == my]
        c    = funnel_counts(sub)
        conv = c["Purchase"] / c["Homepage"] * 100 if c["Homepage"] else 0
        monthly_rows.append({"month_year": my, "conv": round(conv, 2)})
    monthly_df = pd.DataFrame(monthly_rows)
    fig = px.line(monthly_df, x="month_year", y="conv", markers=True,
                  labels={"month_year": "", "conv": "Purchase conv %"})
    fig.update_traces(line_color="#5B4FCF", marker_color="#5B4FCF")
    fig.update_layout(
        font=FONT, plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=10, b=10), height=300,
        xaxis=dict(tickangle=45, tickfont=dict(color="black", size=9)),
        yaxis=dict(tickfont=dict(color="black")),
    )
    st.plotly_chart(fig, use_container_width=True)

with col6:
    st.subheader("📆 Sessions and conversions by day of week")
    dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    dow_rows  = []
    for day in dow_order:
        sub  = df[df["day_of_week"] == day]
        c    = funnel_counts(sub)
        conv = c["Purchase"] / c["Homepage"] * 100 if c["Homepage"] else 0
        dow_rows.append({"day": day, "sessions": c["Homepage"], "conv": round(conv, 2)})
    dow_df = pd.DataFrame(dow_rows)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=dow_df["day"], y=dow_df["sessions"],
        name="Sessions", marker_color="#5B4FCF",
        yaxis="y", opacity=0.8,
    ))
    fig.add_trace(go.Scatter(
        x=dow_df["day"], y=dow_df["conv"],
        name="Conv %", mode="lines+markers",
        marker_color="#E05252", line_color="#E05252",
        yaxis="y2",
    ))
    fig.update_layout(
        font=FONT, plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=10, b=10), height=300,
        legend=dict(font=dict(color="black", size=10)),
        xaxis=dict(tickfont=dict(color="black")),
        yaxis=dict(title="Sessions", tickfont=dict(color="black")),
        yaxis2=dict(
    title=dict(
        text="Conv %",
        font=dict(color="black")
    ),
    overlaying="y",
    side="right",
    tickfont=dict(color="black")
)
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Row 5: Drop-off bar + Revenue by category ────────────────────────────────
col7, col8 = st.columns(2)

with col7:
    st.subheader("⚠️ Drop-off % at each stage transition")
    ddf2 = drop_off_df(counts).iloc[1:]   # skip Homepage row
    fig  = px.bar(ddf2, x="stage", y="drop_off_pct",
                  color="drop_off_pct", color_continuous_scale="Reds",
                  labels={"stage": "", "drop_off_pct": "Drop-off %"},
                  text=ddf2["drop_off_pct"].astype(str) + "%",
                  category_orders={"stage": STAGES[1:]})
    fig.update_traces(textposition="outside",
                      textfont=dict(color="black", size=10))
    fig.update_layout(
        font=FONT, plot_bgcolor="white", paper_bgcolor="white",
        coloraxis_showscale=False,
        margin=dict(t=10, b=10), height=320,
        xaxis=dict(tickfont=dict(color="black")),
        yaxis=dict(tickfont=dict(color="black")),
    )
    st.plotly_chart(fig, use_container_width=True)

with col8:
    st.subheader("💰 Revenue by category")
    rev_df = (df.groupby("category")["revenue"]
              .sum().reset_index()
              .sort_values("revenue", ascending=True))
    fig = px.bar(rev_df, x="revenue", y="category", orientation="h",
                 color="category", color_discrete_map=CAT_COLORS,
                 labels={"revenue": "Total Revenue (₹)", "category": ""},
                 text=rev_df["revenue"].apply(lambda x: f"₹{x:,.0f}"))
    fig.update_traces(textposition="outside",
                      textfont=dict(color="black", size=9))
    fig.update_layout(
        font=FONT, plot_bgcolor="white", paper_bgcolor="white",
        showlegend=False,
        margin=dict(t=10, b=10, r=80), height=320,
        xaxis=dict(tickfont=dict(color="black")),
        yaxis=dict(tickfont=dict(color="black")),
    )
    st.plotly_chart(fig, use_container_width=True)

# ── PM Recommendations ────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("💡 PM Recommendations")

biggest_drop_stage = drop_off_df(counts).iloc[1:].sort_values("drop_off_pct", ascending=False).iloc[0]
best_channel       = (df.groupby("channel")
                       .apply(lambda x: funnel_counts(x)["Purchase"] / funnel_counts(x)["Homepage"] * 100)
                       .idxmax())
worst_device       = (df.groupby("device")
                       .apply(lambda x: funnel_counts(x)["Purchase"] / funnel_counts(x)["Homepage"] * 100)
                       .idxmin())
best_cat           = (df.groupby("category")["revenue"].sum().idxmax())

r1, r2, r3 = st.columns(3)
with r1:
    st.error(
        f"**🚨 Biggest drop-off: {biggest_drop_stage['stage']}**  \n"
        f"{biggest_drop_stage['drop_off_pct']}% of users leave at this stage. "
        f"Priority fix: reduce friction here through UX improvements, trust signals, or simplifying the step."
    )
with r2:
    st.warning(
        f"**📱 {worst_device} converts worst**  \n"
        f"Mobile sessions have significantly lower purchase rates. "
        f"Recommend a mobile UX audit — faster load times, simplified checkout, and sticky CTAs."
    )
with r3:
    st.success(
        f"**✅ {best_channel} is the best-converting channel**  \n"
        f"Invest more budget here. Also note: {best_cat} drives the highest revenue — "
        f"consider category-specific landing pages to boost AOV."
    )

st.markdown("---")
st.caption(
    "Data: Simulated based on realistic e-commerce funnel benchmarks (2023–2024). "
    "Built by Ananya Sinha as a data analytics portfolio project."
)