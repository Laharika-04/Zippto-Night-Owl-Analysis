
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Zippto | Night Owl Dashboard",
    page_icon="🌙",
    layout="wide"
)

ROOT = Path(__file__).resolve().parent

BG = "#071E2E"
PANEL = "#103349"
WHITE = "#F0F7FC"
MUTED = "#B7CFDE"
GRID = "#29495C"

CYAN = "#22D3EE"
PURPLE = "#A855F7"
GREEN = "#34D399"
RED = "#FF5252"
GOLD = "#FBBF24"

BAND_COLORS = {
    "Day": CYAN,
    "Night": PURPLE
}

GROUP_COLORS = {
    "control": CYAN,
    "free_delivery": PURPLE
}

DIMS = [
    "city",
    "hour_band",
    "week",
    "experiment_group",
    "hour",
    "month"
]

ASSIGNED = {
    "control": 20902,
    "free_delivery": 21098
}

# =====================================
# 2. CSS STYLING
# =====================================

st.markdown(f"""
<style>

.stApp {{
    background-color: {BG};
    color: {WHITE};
}}

[data-testid="stHeader"] {{
    background-color: {BG};
}}

[data-testid="stSidebar"] {{
    background-color: #0D2A3D;
}}

.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp p,
.stApp label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {{
    color: {WHITE} !important;
}}

[data-testid="stMetric"] {{
    background-color: {PANEL};
    border: 1px solid #32566C;
    border-left: 4px solid {PURPLE};
    border-radius: 15px;
    padding: 18px;
    min-height: 110px;
}}

[data-testid="stMetricValue"] {{
    color: {WHITE} !important;
    font-size: clamp(1.15rem, 2vw, 2rem);
    font-weight: bold;
}}

[data-testid="stMetricLabel"] p {{
    color: {WHITE} !important;
}}

[data-testid="stCaptionContainer"] p {{
    color: {MUTED} !important;
}}

.block-container {{
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1600px;
}}

</style>
""", unsafe_allow_html=True)

# =====================================
# 3. LOAD DATA
# =====================================

@st.cache_data
def load_data():
    return pd.read_csv(
        ROOT / "dashboard_metrics.csv",
        dtype={column: str for column in DIMS}
    )

try:
    data = load_data()
except Exception:
    st.error(
        "Run prepare_dashboard_data_v2.py first."
    )
    st.stop()

if not set(DIMS).issubset(data.columns):
    st.error("Please regenerate dashboard_metrics.csv.")
    st.stop()

def read_csv(filename):
    path = ROOT / filename

    if not path.exists():
        st.warning(f"Missing file: {filename}")
        return pd.DataFrame()

    return pd.read_csv(path)

# =====================================
# 4. SIDEBAR AND FILTERS
# =====================================

st.sidebar.title("🌙 ZIPPTO NIGHT OWL")

page = st.sidebar.radio(
    "Dashboard Pages",
    [
        "Executive Overview",
        "Unit Economics & Profitability",
        "A/B Experiment Analysis",
        "Business Recommendations"
    ]
)

st.sidebar.divider()
st.sidebar.header("Dashboard Filters")

def select_filter(label, column):
    values = sorted(
        set(data[column]) - {"All"}
    )

    return st.sidebar.selectbox(
        label,
        ["All"] + values
    )

filters = {
    "city": select_filter("Select City", "city"),

    "hour_band": select_filter(
        "Select Hour Band", "hour_band"
    ),

    "week": select_filter(
        "Select Post-Launch Week", "week"
    ),

    "experiment_group": select_filter(
        "Select Experiment Group",
        "experiment_group"
    ),

    "hour": "All",
    "month": "All"
}

st.sidebar.caption(
    "Post-launch: 28 September – 22 November 2026"
)

st.sidebar.caption(
    "Full-period reference panels are independent "
    "of the sidebar filters."
)

# =====================================
# 5. HELPER FUNCTIONS
# =====================================

def get_rows(selection, split=None):

    mask = pd.Series(True, index=data.index)

    for column, value in selection.items():

        if column == split and value == "All":
            mask &= data[column] != "All"
        else:
            mask &= data[column] == value

    result = data[mask].copy()

    result["aov"] = (
        result["sum_gmv"] / result["orders"]
    )

    result["margin_per_order"] = (
        result["sum_contribution_margin"]
        / result["orders"]
    )

    result["repeat_pct"] = (
        result["repeat_customers"]
        / result["customers"] * 100
    )

    result["on_time_pct"] = (
        result["sum_on_time"]
        / result["orders"] * 100
    )

    result["refund_pct"] = (
        result["sum_refund_amount"]
        / result["sum_gmv"].replace(0, float("nan"))
        * 100
    )

    if split:
        result = result.sort_values(split)

    return result

def get_total(selection):

    result = get_rows(selection)

    if result.empty:
        return None

    return result.iloc[0]

def money(value):

    if pd.isna(value):
        return "N/A"

    sign = "-" if value < 0 else ""

    return f"{sign}₹{abs(value):,.2f}"

def number(value):
    return f"{int(value):,}"

def percent(value):
    return (
        "N/A"
        if pd.isna(value)
        else f"{value:.2f}%"
    )

def metrics(items, columns=3):

    for i in range(0, len(items), columns):

        cols = st.columns(columns)

        for col, item in zip(
            cols, items[i:i + columns]
        ):

            label, value = item
            col.metric(label, value)

def show_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG,
        plot_bgcolor=PANEL,

        font=dict(
            color=WHITE,
            size=13
        ),

        title_font=dict(
            color=WHITE,
            size=18
        ),

        legend=dict(
            font=dict(color=WHITE),
            orientation="h",
            y=-0.22
        ),

        margin=dict(
            l=30, r=20, t=60, b=60
        ),

        height=340,

        hoverlabel=dict(
            bgcolor=PANEL,
            font_color=WHITE
        )
    )

    fig.update_xaxes(
        gridcolor=GRID,
        tickfont=dict(color=WHITE),
        title_font=dict(color=MUTED)
    )

    fig.update_yaxes(
        gridcolor=GRID,
        tickfont=dict(color=WHITE),
        title_font=dict(color=MUTED),
        zerolinecolor=MUTED
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )

def bar_chart(
    df, x, y, title,
    signed=False,
    color=None,
    horizontal=False
):

    if df.empty:
        st.info("No reportable data.")
        return

    fig = px.bar(
        df,

        x=y if horizontal else x,
        y=x if horizontal else y,

        orientation="h" if horizontal else "v",

        title=title,
        color=color,

        color_discrete_sequence=[
            CYAN, PURPLE, GOLD
        ],

        color_discrete_map={
            **BAND_COLORS,
            **GROUP_COLORS
        }
    )

    if signed and color is None:

        fig.update_traces(
            marker_color=[
                RED if value < 0 else GREEN
                for value in df[y]
            ]
        )

    show_chart(fig)

def line_chart(df, x, y, title):

    if df.empty:
        st.info("No reportable data.")
        return

    fig = px.line(
        df,
        x=x,
        y=y,
        markers=True,
        title=title,
        color_discrete_sequence=[
            CYAN, PURPLE, GOLD
        ]
    )

    show_chart(fig)

def donut_chart(
    df, names, values, title,
    color_map=None
):

    if df.empty or df[values].sum() <= 0:
        st.info("No reportable data.")
        return

    fig = px.pie(
        df,
        names=names,
        values=values,
        hole=0.6,
        title=title,
        color=names,

        color_discrete_map=color_map or {},

        color_discrete_sequence=[
            CYAN, PURPLE, GOLD
        ]
    )

    fig.update_traces(
        textinfo="percent+label",
        textfont_color=WHITE
    )

    show_chart(fig)

def drill_down():

    st.subheader("Interactive Drill-Down")

    group = st.selectbox(
        "Group results by",
        DIMS
    )

    table = get_rows(filters, group)

    columns = [
        group,
        "orders",
        "sum_gmv",
        "aov",
        "margin_per_order",
        "repeat_pct",
        "on_time_pct"
    ]

    st.dataframe(
        table[columns].round(2),
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Groups with fewer than ten customers "
        "are excluded."
    )

# =====================================
# 6. DASHBOARD HEADER
# =====================================

st.title("🌙 ZIPPTO | NIGHT OWL")

st.caption(
    "Late-Night Delivery Profitability, "
    "Customer Behaviour & Business Analytics"
)

st.divider()

selected = get_total(filters)

night_filters = {
    **filters,
    "hour_band": "Night"
}

all_band_filters = {
    **filters,
    "hour_band": "All"
}

night = get_total(night_filters)
total = get_total(all_band_filters)

# =====================================
# PAGE 1: EXECUTIVE OVERVIEW
# =====================================

if page == "Executive Overview":

    st.header("Executive Overview")

    if selected is None:

        st.warning(
            "No reportable data for selected filters."
        )

    else:

        metrics([
            (
                "Total Orders",
                number(selected.orders)
            ),
            (
                "Gross GMV",
                money(selected.sum_gmv)
            ),
            (
                "Net GMV",
                money(selected.sum_net_gmv)
            ),
            (
                "Average Order Value",
                money(selected.aov)
            ),
            (
                "Margin per Order",
                money(selected.margin_per_order)
            ),
            (
                "On-Time Delivery",
                percent(selected.on_time_pct)
            ),
            (
                "Repeat Customer Rate",
                percent(selected.repeat_pct)
            ),
            (
                "Total Contribution",
                money(
                    selected.sum_contribution_margin
                )
            ),
            (
                "Refund Rate",
                percent(selected.refund_pct)
            )
        ])

        st.subheader("Night Operations")

        st.caption(
            "Night-specific KPIs respect city, week "
            "and experiment group filters, independent "
            "of the hour band filter."
        )

        if night is not None and total is not None:

            metrics([
                (
                    "Night Orders",
                    number(night.orders)
                ),
                (
                    "Night Order Share",
                    percent(
                        night.orders / total.orders * 100
                    )
                ),
                (
                    "Night AOV",
                    money(night.aov)
                ),
                (
                    "Night Margin per Order",
                    money(night.margin_per_order)
                ),
                (
                    "Night Contribution",
                    money(night.sum_contribution_margin)
                ),
                (
                    "Night Repeat Rate",
                    percent(night.repeat_pct)
                )
            ])

        st.divider()

        # Chart 1 and 2

        c1, c2 = st.columns(2)

        with c1:

            donut_chart(
                get_rows(
                    all_band_filters, "hour_band"
                ),
                "hour_band",
                "orders",
                "Day vs Night Order Distribution",
                BAND_COLORS
            )

        with c2:

            bar_chart(
                get_rows(
                    all_band_filters, "hour_band"
                ),
                "hour_band",
                "sum_contribution_margin",
                "Day vs Night Contribution Margin",
                signed=True
            )

        # Chart 3 and 4

        c1, c2 = st.columns(2)

        with c1:

            bar_chart(
                get_rows(night_filters, "city"),
                "city",
                "sum_contribution_margin",
                "City-wise Night Contribution",
                signed=True,
                horizontal=True
            )

        with c2:

            bar_chart(
                get_rows(night_filters, "city"),
                "city",
                "orders",
                "City-wise Night Orders"
            )

        # Chart 5 and 6

        c1, c2 = st.columns(2)

        with c1:

            line_chart(
                get_rows(filters, "hour"),
                "hour",
                "orders",
                "Hourly Order Trends"
            )

        with c2:

            line_chart(
                get_rows(filters, "week"),
                "week",
                "orders",
                "Weekly Order Trends"
            )

        # Chart 7 and 8

        c1, c2 = st.columns(2)

        with c1:

            line_chart(
                get_rows(night_filters, "month"),
                "month",
                "orders",
                "Monthly Night Orders"
            )

        with c2:

            bar_chart(
                get_rows(
                    all_band_filters, "hour_band"
                ),
                "hour_band",
                "on_time_pct",
                "Day vs Night On-Time Delivery",
                color="hour_band"
            )

        drill_down()

# =====================================
# PAGE 2: UNIT ECONOMICS
# =====================================

elif page == "Unit Economics & Profitability":

    st.header("Unit Economics & Profitability")

    if selected is None:

        st.warning(
            "No reportable data for selected filters."
        )

    else:

        total_cost = (
            selected.sum_rider_cost_per_order
            + selected.sum_packaging_cost
            + selected.sum_allocated_store_cost
        )

        metrics([
            (
                "Net Revenue",
                money(selected.sum_net_revenue)
            ),
            (
                "Total Operating Cost",
                money(total_cost)
            ),
            (
                "Total Contribution",
                money(selected.sum_contribution_margin)
            ),
            (
                "Rider Cost",
                money(selected.sum_rider_cost_per_order)
            ),
            (
                "Packaging Cost",
                money(selected.sum_packaging_cost)
            ),
            (
                "Night Store Cost",
                money(selected.sum_allocated_store_cost)
            )
        ])

        if night is not None:

            st.subheader("Night Economics")

            night_cost = (
                night.sum_rider_cost_per_order
                + night.sum_packaging_cost
                + night.sum_allocated_store_cost
            )

            metrics([
                (
                    "Night GMV",
                    money(night.sum_gmv)
                ),
                (
                    "Night Net Revenue",
                    money(night.sum_net_revenue)
                ),
                (
                    "Night Operating Cost",
                    money(night_cost)
                ),
                (
                    "Night Contribution",
                    money(night.sum_contribution_margin)
                ),
                (
                    "Night Margin per Order",
                    money(night.margin_per_order)
                ),
                (
                    "Night Refund Rate",
                    percent(night.refund_pct)
                )
            ])

        costs = pd.DataFrame({
            "Cost": [
                "Rider Cost",
                "Packaging Cost",
                "Night Store Cost"
            ],
            "Amount": [
                selected.sum_rider_cost_per_order,
                selected.sum_packaging_cost,
                selected.sum_allocated_store_cost
            ]
        })

        band = get_rows(
            all_band_filters, "hour_band"
        )

        band["Total Cost"] = (
            band["sum_rider_cost_per_order"]
            + band["sum_packaging_cost"]
            + band["sum_allocated_store_cost"]
        )

        band["Net Revenue"] = band[
            "sum_net_revenue"
        ]

        band["Contribution"] = band[
            "sum_contribution_margin"
        ]

        c1, c2 = st.columns(2)

        with c1:

            donut_chart(
                costs,
                "Cost",
                "Amount",
                "Operating Cost Breakdown"
            )

        with c2:

            fig = px.bar(
                band,
                x="hour_band",

                y=[
                    "Net Revenue",
                    "Total Cost",
                    "Contribution"
                ],

                barmode="group",
                title="Day vs Night Unit Economics",

                color_discrete_sequence=[
                    CYAN, GOLD, PURPLE
                ]
            )

            show_chart(fig)

        c1, c2 = st.columns(2)

        with c1:

            bar_chart(
                get_rows(night_filters, "city"),
                "city",
                "margin_per_order",
                "City-wise Night Margin per Order",
                signed=True
            )

        with c2:

            bar_chart(
                get_rows(filters, "hour"),
                "hour",
                "sum_contribution_margin",
                "Hourly Contribution Margin",
                signed=True
            )

        band["Refund-Adjusted Contribution"] = (
            band["Contribution"]
            - 0.22 * band["sum_refund_amount"]
        )

        fig = px.bar(
            band,
            x="hour_band",

            y=[
                "Contribution",
                "Refund-Adjusted Contribution"
            ],

            barmode="group",
            title="Refund Impact Sensitivity",

            color_discrete_sequence=[
                CYAN, GOLD
            ]
        )

        show_chart(fig)

        st.caption(
            "Sensitivity deducts 22% of refunded GMV. "
            "This is not the primary contribution "
            "margin calculation."
        )

        be = read_csv("break_even_analysis.csv")

        if not be.empty:

            st.subheader("Full-Period Break-Even Analysis")

            c1, c2 = st.columns(2)

            with c1:

                fig = px.bar(
                    be,
                    x="city",

                    y=[
                        "current_orders",
                        "break_even_orders"
                    ],

                    barmode="group",

                    title="Current vs Break-Even Orders",

                    color_discrete_sequence=[
                        CYAN, PURPLE
                    ]
                )

                show_chart(fig)

            with c2:

                bar_chart(
                    be,
                    "city",
                    "additional_orders_needed",
                    "Additional Orders Required",
                    horizontal=True
                )

        drill_down()

# =====================================
# PAGE 3: A/B EXPERIMENT
# =====================================

elif page == "A/B Experiment Analysis":

    st.header("A/B Experiment Analysis")

    st.caption(
        "Full post-launch experiment reference. "
        "These panels include all assigned users, "
        "independent of sidebar filters."
    )

    score = read_csv(
        "experiment_kpi_scorecard.csv"
    )

    weekly = read_csv(
        "experiment_weekly_profitability.csv"
    )

    experiment_filters = {
        "city": "All",
        "hour_band": "Night",
        "week": "All",
        "experiment_group": "All",
        "hour": "All",
        "month": "All"
    }

    groups = get_rows(
        experiment_filters,
        "experiment_group"
    ).set_index("experiment_group")

    if set(ASSIGNED).issubset(groups.index):

        control = groups.loc["control"]
        free = groups.loc["free_delivery"]

        control_frequency = (
            control.orders / ASSIGNED["control"]
        )

        free_frequency = (
            free.orders / ASSIGNED["free_delivery"]
        )

        frequency_lift = (
            free_frequency / control_frequency - 1
        ) * 100

        metrics([
            (
                "Total Assigned Users",
                number(sum(ASSIGNED.values()))
            ),
            (
                "Control Orders per User",
                f"{control_frequency:.4f}"
            ),
            (
                "Free Delivery Orders per User",
                f"{free_frequency:.4f}"
            ),
            (
                "Frequency Lift",
                percent(frequency_lift)
            ),
            (
                "Control Conversion Rate",
                percent(
                    control.customers
                    / ASSIGNED["control"] * 100
                )
            ),
            (
                "Free Delivery Conversion Rate",
                percent(
                    free.customers
                    / ASSIGNED["free_delivery"] * 100
                )
            )
        ])

    allocation = pd.DataFrame({
        "Group": list(ASSIGNED),
        "Assigned Users": list(ASSIGNED.values())
    })

    if not weekly.empty:

        metrics([
            (
                "Incremental Variable Contribution",
                money(
                    weekly[
                        "incremental_variable_contribution"
                    ].sum()
                )
            ),
            (
                "Loss-Making Weeks",
                str(
                    (
                        weekly[
                            "incremental_variable_contribution"
                        ] < 0
                    ).sum()
                ) + f" / {len(weekly)}"
            )
        ], columns=2)

        weekly["Control"] = (
            weekly["control_total_orders"]
            / ASSIGNED["control"]
        )

        weekly["Free Delivery"] = (
            weekly["free_delivery_total_orders"]
            / ASSIGNED["free_delivery"]
        )

        weekly["Frequency Lift %"] = (
            weekly["Free Delivery"]
            / weekly["Control"] - 1
        ) * 100

        c1, c2 = st.columns(2)

        with c1:

            donut_chart(
                allocation,
                "Group",
                "Assigned Users",
                "Experiment Group Distribution",
                GROUP_COLORS
            )

        with c2:

            line_chart(
                weekly,
                "experiment_week",
                [
                    "Control",
                    "Free Delivery"
                ],
                "Weekly Orders per Assigned User"
            )

        activation = []

        for group, users in ASSIGNED.items():

            values = get_rows(
                {
                    **experiment_filters,
                    "experiment_group": group
                },
                "week"
            )

            for row in values.itertuples():

                activation.append({
                    "Week": row.week,
                    "Group": group,
                    "Activation %":
                        row.customers / users * 100
                })

        c1, c2 = st.columns(2)

        with c1:

            if activation:

                fig = px.line(
                    pd.DataFrame(activation),
                    x="Week",
                    y="Activation %",
                    color="Group",
                    markers=True,

                    title="Weekly Customer Activation",

                    color_discrete_map=GROUP_COLORS
                )

                show_chart(fig)

        with c2:

            line_chart(
                weekly,
                "experiment_week",
                "Frequency Lift %",
                "Weekly Frequency Lift"
            )

        c1, c2 = st.columns(2)

        with c1:

            line_chart(
                weekly,
                "experiment_week",

                [
                    "control_margin_per_assigned_user",
                    "free_delivery_margin_per_assigned_user"
                ],

                "Contribution per Assigned User"
            )

        with c2:

            bar_chart(
                weekly,
                "experiment_week",
                "incremental_variable_contribution",
                "Weekly Incremental Variable Contribution",
                signed=True
            )

    else:

        donut_chart(
            allocation,
            "Group",
            "Assigned Users",
            "Experiment Group Distribution",
            GROUP_COLORS
        )

    st.subheader("Statistical Significance")

    # Results from the saved experiment notebook

    stats = pd.DataFrame([
        [
            "Conversion",
            "+0.3531 pp",
            "-0.4307 to +1.1369 pp",
            "0.377279",
            "Not Significant"
        ],
        [
            "Orders per Assigned User",
            "+0.096577",
            "+0.066960 to +0.126193",
            "1.660975049e-10",
            "Significant"
        ],
        [
            "Contribution per Assigned User",
            "-₹19.1711",
            "-₹20.5000 to -₹17.8421",
            "4.880992627e-174",
            "Significant"
        ],
        [
            "Average Order Value",
            "Descriptive only",
            "Not available",
            "Not tested",
            "Not tested"
        ]
    ], columns=[
        "Outcome",
        "Effect",
        "95% Confidence Interval",
        "P-value",
        "Significance"
    ])

    st.dataframe(
        stats,
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Source: 04_experiment_readout.ipynb. "
        "Covariate balance was not independently verified."
    )

    if not score.empty:

        st.subheader("Experiment KPI Scorecard")

        st.dataframe(
            score,
            hide_index=True,
            use_container_width=True
        )

    if selected is not None:

        st.subheader("Filtered Group Comparison")

        bar_chart(
            get_rows(filters, "experiment_group"),
            "experiment_group",
            "margin_per_order",
            "Contribution per Order by Assigned Group",
            signed=True
        )

# =====================================
# PAGE 4: BUSINESS RECOMMENDATIONS
# =====================================

elif page == "Business Recommendations":

    st.header("Strategic Business Recommendations")

    st.caption(
        "Full-period scenario assuming constant "
        "variable contribution and store costs. "
        "This is not a demand forecast."
    )

    be = read_csv("break_even_analysis.csv")

    recommendations = read_csv(
        "experiment_business_recommendations.csv"
    )

    if not be.empty:

        metrics([
            (
                "Required Break-Even Orders",
                number(be["break_even_orders"].sum())
            ),
            (
                "Additional Orders Needed",
                number(
                    be["additional_orders_needed"].sum()
                )
            ),
            (
                "Cities Below Break-Even",
                number(
                    (
                        be["current_orders"]
                        < be["break_even_orders"]
                    ).sum()
                )
            ),
            (
                "Closest City to Break-Even",
                be.sort_values(
                    "required_growth_pct"
                )["city"].iloc[0]
            )
        ], columns=2)

        c1, c2 = st.columns(2)

        with c1:

            fig = px.bar(
                be,
                x="city",

                y=[
                    "current_orders",
                    "break_even_orders"
                ],

                barmode="group",

                title="Current vs Required Orders",

                color_discrete_sequence=[
                    CYAN, PURPLE
                ]
            )

            show_chart(fig)

        with c2:

            bar_chart(
                be,
                "city",
                "required_growth_pct",
                "Required Growth Percentage",
                horizontal=True
            )

        c1, c2 = st.columns(2)

        with c1:

            bar_chart(
                be,
                "city",
                "additional_orders_needed",
                "Additional Night Orders Required",
                horizontal=True
            )

        with c2:

            bar_chart(
                be,
                "city",
                "variable_margin_per_order",
                "Variable Contribution per Order"
            )

        st.subheader("City Break-Even Analysis")

        st.dataframe(
            be.round(2),
            hide_index=True,
            use_container_width=True
        )

    if not recommendations.empty:

        st.subheader("Business Recommendations")

        def priority_color(value):

            colors = {
                "Critical": RED,
                "High": GOLD,
                "Medium": CYAN
            }

            return (
                f"color: {colors.get(value, WHITE)};"
                "font-weight: bold;"
            )

        try:

            styled = recommendations.style.map(
                priority_color,
                subset=["Priority"]
            )

            st.dataframe(
                styled,
                hide_index=True,
                use_container_width=True
            )

        except (ImportError, AttributeError, KeyError):

            st.dataframe(
                recommendations,
                hide_index=True,
                use_container_width=True
            )

    st.divider()

    st.subheader("Final Business Decision")

    st.error(
        "Do not expand unrestricted free delivery."
    )

    st.success(
        "Continue a controlled paid or targeted "
        "night-delivery pilot."
    )

# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "Source: Zippto Night Owl analysis notebooks "
    "and exported aggregate data."
)

st.caption(
    "Night delivery: 00:00–04:00 IST. "
    "Post-launch: 28 September–22 November 2026. "
    "Verified idle store-night cost was zero. "
    "Small customer groups are omitted."
)

st.caption(
    "Developed by Siripuram Laharika | "
    "India AI Open | Data Analyst Round 2"
)
