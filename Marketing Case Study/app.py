import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import io
import time
from data import load_or_generate_marketing_data

st.set_page_config(
    page_title="Agentic Campaign Optimization Engine",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load or generate dataset
marketing_df = load_or_generate_marketing_data()
# Precompute underperforming segments for use across pages
underperforming_segments = sorted(marketing_df[(marketing_df['CPA'] > 50) | (marketing_df['CTR'] < 0.005)]['Audience Segment'].unique())

# Sidebar navigation
st.sidebar.title("Agentic Campaign Optimization")
page = st.sidebar.radio(
    "Select a page",
    [
        "Campaign Dashboard",
        "Anomaly Detection",
        "Agentic Creative Optimization",
        "Budget Reallocation Engine",
    ],
)

st.title("Agentic Campaign Optimization Engine")
st.markdown(
    "This workshop app demonstrates how an autonomous marketing agent can monitor campaigns, identify poor performers, recommend new ad copy, and reallocate budget for better ROI."
)

# Refined cozy palette (softer, modern)
PALETTE = {
    "bg": "#f4f7f6",
    "text": "#2b2b2b",
    "accent": "#5a8f7b",
    "accent_dark": "#406b57",
    "muted": "#6b6b6b",
    "warning": "#f7c5a8",
    "danger": "#e07a78",
    "positive": "#6baea7",
}

st.markdown(
    f"""<style>
    :root {{ --bg: {PALETTE['bg']}; --accent: {PALETTE['accent']}; --accent-dark: {PALETTE['accent_dark']}; --muted: {PALETTE['muted']}; --text: {PALETTE['text']}; }}
    .stApp {{ background: var(--bg); color: var(--text); font-family: Inter, system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial }}
    header[data-testid='stHeader'] {{ background: transparent }}
    .stButton>button {{ background-color: var(--accent); color: white; border-radius:8px; padding: 8px 12px }}
    .stMetric {{ background-color: white; box-shadow: 0 2px 6px rgba(0,0,0,0.06); border-radius:10px }}
    .card {{ background: white; padding: 12px; border-radius: 10px; box-shadow: 0 6px 18px rgba(25,25,25,0.06); }}
    .section-title {{ color: var(--accent-dark); font-weight:700; }}
    </style>""",
    unsafe_allow_html=True,
)

if page == "Campaign Dashboard":
    st.header("Campaign Dashboard")
    st.markdown(
        "The agent is monitoring campaign spend, conversions, and performance metrics across platforms. This page shows the live data the agent uses to decide when to optimize ad creative and reallocate budget."
    )

    left, right = st.columns([3, 1])
    with left:
        st.markdown("## Campaign Snapshot")
        st.markdown("<div class='card'>Interactive charts show which platforms are converting spend into conversions and which channels require agent attention.</div>", unsafe_allow_html=True)
    with right:
        st.metric("Total Spend", f"${marketing_df['Spend'].sum():,.0f}")
        st.metric("Total Conversions", f"{int(marketing_df['Conversions'].sum()):,}")
        st.metric("Average CPA", f"${marketing_df['CPA'].mean():.2f}")
        st.metric("Average ROAS", f"{marketing_df['ROAS'].mean():.2f}")

    st.markdown("### Spend vs Conversions")
    spend_conv = (
        marketing_df.groupby("Platform")[['Spend', 'Conversions']]
        .sum()
        .reset_index()
    )
    fig1 = px.scatter(
        spend_conv,
        x="Spend",
        y="Conversions",
        size="Spend",
        color="Platform",
        template="simple_white",
        color_discrete_sequence=[PALETTE['accent'], PALETTE['positive'], PALETTE['accent_dark']],
        title="Spend vs Conversions by Platform",
        hover_data={"Spend": ":$.2f", "Conversions": ":d"},
    )
    fig1.update_layout(paper_bgcolor=PALETTE['bg'], plot_bgcolor=PALETTE['bg'])
    st.plotly_chart(fig1, width='stretch')

    st.markdown("### CPA by Platform")
    cpa_platform = marketing_df.groupby("Platform")["CPA"].mean().reset_index()
    fig2 = px.bar(
        cpa_platform,
        x="Platform",
        y="CPA",
        color="Platform",
        template="simple_white",
        color_discrete_sequence=[PALETTE['danger'], PALETTE['accent'], PALETTE['positive']],
        title="Average CPA by Platform",
    )
    fig2.update_layout(showlegend=False, paper_bgcolor=PALETTE['bg'], plot_bgcolor=PALETTE['bg'])
    st.plotly_chart(fig2, width='stretch')

elif page == "Anomaly Detection":
    st.header("Anomaly Detection")
    st.markdown(
        "The agent identifies weak audience segments by flagging CPA and CTR outliers. This page makes underperformance easy to spot and act on."
    )

    segment_summary = (
        marketing_df
        .groupby('Audience Segment')
        .agg(
            Spend=('Spend', 'sum'),
            Impressions=('Impressions', 'sum'),
            Clicks=('Clicks', 'sum'),
            Conversions=('Conversions', 'sum'),
            CTR=('CTR', 'mean'),
            CPA=('CPA', 'mean'),
            ROAS=('ROAS', 'mean'),
        )
        .reset_index()
    )
    segment_summary['Underperforming'] = (segment_summary['CPA'] > 50) | (segment_summary['CTR'] < 0.005)
    underperformers = segment_summary[segment_summary['Underperforming']].sort_values(['CPA', 'CTR'], ascending=[False, True])

    st.markdown("### Underperforming Segments")
    col1, col2, col3 = st.columns(3)
    col1.metric("Segments Monitored", len(segment_summary))
    col2.metric("Underperforming", len(underperformers))
    col3.metric("Worst CPA", f"${underperformers['CPA'].max():.2f}" if not underperformers.empty else "N/A")

    if not underperformers.empty:
        styled = (
            underperformers
            .style
            .format({
                'Spend': '${:,.0f}',
                'CTR': '{:.2%}',
                'CPA': '${:.2f}',
                'ROAS': '{:.2f}',
            })
            .applymap(lambda v: 'background-color: #fde8e8' if isinstance(v, (int, float)) and v > 50 else '', subset=['CPA'])
            .applymap(lambda v: 'background-color: #fff4ce' if isinstance(v, (float, int)) and v < 0.005 else '', subset=['CTR'])
        )
        st.dataframe(styled, use_container_width=True)

        worst = underperformers.iloc[0]
        st.warning(
            f"**{worst['Audience Segment']}** is the worst offender with CPA ${worst['CPA']:.2f} and CTR {worst['CTR']:.2%}."
        )
    else:
        st.info("No underperforming segments found right now.")

elif page == "Agentic Creative Optimization":
    st.header("Agentic Creative Optimization")
    st.markdown(
        "This page simulates the marketing agent analyzing weak creative performance, diagnosing the cause, and drafting better ad copy."
    )

    if not underperforming_segments:
        st.warning("No underperforming segments found in the current data.")
    else:
        selected_segment = st.selectbox("Select an underperforming audience segment", underperforming_segments)
        if st.button("Run AI Agent"):
            with st.spinner("Thinking like an autonomous marketing agent..."):
                progress = st.progress(0)
                for value in [20, 50, 80, 100]:
                    time.sleep(0.15)
                    progress.progress(value)

                st.success("Agent completed the analysis. Ready for action.")
                st.subheader("Agent Analysis")
                st.write(
                    "The agent reviews creative performance and identifies weaknesses in relevance, messaging, or audience fit. It then proposes targeted ad copy variants that speak directly to the audience."
                )
                st.markdown("**Why this creative is failing:**")
                st.write(
                    f"The current messaging for **{selected_segment}** is too broad and doesn't reflect what this audience values most. The creative is failing because it lacks urgency, proof, and a connection to the segment's specific goals."
                )
                st.markdown("### Recommended ad copy variants")
                variants = [
                    {
                        'headline': f"Gain momentum with {selected_segment} now",
                        'text': f"Make the message relevant by highlighting their biggest challenge, offering a simple solution, and prompting action today.",
                    },
                    {
                        'headline': f"Personalized results for {selected_segment}",
                        'text': f"Use clear benefit language, confidence-building proof, and a direct CTA to make this ad impossible to ignore.",
                    },
                    {
                        'headline': f"Cut costs and convert {selected_segment}",
                        'text': f"Focus on the outcome they want, the speed of impact, and why this solution beats their current options.",
                    },
                ]
                for idx, variant in enumerate(variants, start=1):
                    st.markdown(f"**Variant {idx}**")
                    st.markdown(f"- **Headline:** {variant['headline']}")
                    st.markdown(f"- **Primary Text:** {variant['text']}")

else:
    st.header("Budget Reallocation Engine")
    st.markdown(
        "The agent recommends moving budget out of the weakest segments and into the highest-value audiences. This page simulates a budget shift for faster conversion growth."
    )

    plan_df = marketing_df.copy()
    plan_df['Performance Score'] = plan_df['ROAS'] / plan_df['CPA']
    top_segments = (
        plan_df
        .groupby('Audience Segment')
        .agg(Spend=('Spend', 'sum'), Conversions=('Conversions', 'sum'), PerformanceScore=('Performance Score', 'mean'))
        .reset_index()
    )
    current_snapshot = top_segments.sort_values('Spend', ascending=False).head(8)
    recommended = top_segments.sort_values('PerformanceScore', ascending=False).head(3)
    weak_segments = top_segments[top_segments['Audience Segment'].isin(underperforming_segments)].sort_values('PerformanceScore').head(3)

    st.subheader("Current Budget Snapshot")
    st.dataframe(current_snapshot)

    st.subheader("Agent Recommended Reallocation")
    st.write(
        "The agent would reduce spend on the weakest segments and move that budget into the top-performing audiences below."
    )
    st.dataframe(recommended)

    st.markdown("### Suggested budget moves")
    for idx, row in recommended.iterrows():
        st.markdown(f"- Increase allocation to **{row['Audience Segment']}** (Performance Score {row['PerformanceScore']:.2f})")
    for idx, row in weak_segments.iterrows():
        st.markdown(f"- Decrease spend on **{row['Audience Segment']}** (Performance Score {row['PerformanceScore']:.2f})")

    st.markdown("**Projected outcome:**")
    st.metric("Estimated Conversion Lift", "+12%")
    st.markdown(
        "Based on a 20% reallocation from low-ROI segments into the top performers, the agent projects a measurable lift in conversion volume and efficiency."
    )
