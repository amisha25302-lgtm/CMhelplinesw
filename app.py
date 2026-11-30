"""CM Helpline Executive Grievance Analytics Dashboard for Senior Leadership (Bilingual English / Hindi)."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from charts import (
    AREA_COLORS,
    CHHATTISGARH_DISTRICTS_GEO,
    chart_chhattisgarh_state_map,
    chart_district_ranking,
    chart_intake_trend,
    chart_level_escalation,
    chart_monthly_feedback_trend,
    chart_officer_bottleneck,
    chart_pending_aging_by_level,
    chart_sla_breach_heatmap,
    chart_status_breakdown,
    chart_top_schemes,
    truncate_label,
)
from data_loader import (
    DEFAULT_DATA_PATH,
    LEVEL_ORDER,
    STATUS_ORDER,
    load_complaint_data,
)
from i18n import (
    t,
    translate_area,
    translate_sla,
    translate_status,
)

st.set_page_config(
    page_title="CM Helpline | Executive Command Dashboard",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap');
    html, body, [class*="css"], .stApp {
        font-family: 'Inter', 'Noto Sans Devanagari', Segoe UI, sans-serif;
        background-color: #F8FAFC;
    }
    .exec-banner {
        background: linear-gradient(120deg, #0F172A 0%, #1E3A8A 100%);
        padding: 1.35rem 1.75rem;
        border-radius: 14px;
        color: #FFFFFF;
        margin-bottom: 1.15rem;
        box-shadow: 0 4px 18px rgba(15, 23, 42, 0.14);
    }
    .exec-banner h1 {
        margin: 0;
        font-size: 1.65rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #FFFFFF;
    }
    .exec-banner p {
        margin: 0.35rem 0 0 0;
        font-size: 0.92rem;
        color: #CBD5E1;
    }
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #1E3A8A;
        border-radius: 12px;
        padding: 0.95rem 1.1rem;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.05);
        height: 100%;
    }
    .kpi-card.green { border-top-color: #15803D; }
    .kpi-card.slate { border-top-color: #334155; }
    .kpi-card.amber { border-top-color: #B45309; }
    .kpi-card.red { border-top-color: #991B1B; }
    .kpi-card.navy { border-top-color: #1E3A8A; }
    .quality-bar-box {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-left: 5px solid #1E3A8A;
        border-radius: 10px;
        padding: 0.95rem 1.25rem;
        margin-bottom: 1.15rem;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
    }
    .quality-bar-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.65rem;
        flex-wrap: wrap;
        gap: 8px;
    }
    .quality-bar-title {
        font-size: 0.88rem;
        font-weight: 700;
        color: #0F172A;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .quality-bar-sub {
        font-size: 0.84rem;
        color: #1E293B;
        font-weight: 600;
    }
    .quality-track {
        display: flex;
        height: 24px;
        width: 100%;
        border-radius: 6px;
        overflow: hidden;
        margin-bottom: 0.65rem;
        background: #E2E8F0;
    }
    .quality-seg {
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.72rem;
        font-weight: 700;
        color: #FFFFFF;
        text-shadow: 0 1px 2px rgba(0,0,0,0.35);
        overflow: hidden;
        white-space: nowrap;
    }
    .quality-legend {
        display: flex;
        flex-wrap: wrap;
        gap: 1.25rem;
        font-size: 0.80rem;
        color: #475569;
    }
    .legend-item {
        display: flex;
        align-items: center;
        gap: 6px;
    }
    .legend-dot {
        width: 10px;
        height: 10px;
        border-radius: 3px;
        display: inline-block;
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748B;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.15;
    }
    .kpi-sub {
        font-size: 0.80rem;
        color: #475569;
        margin-top: 0.35rem;
    }
    .brief-box {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-left: 5px solid #1E3A8A;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
    }
    .brief-box h4 {
        margin: 0 0 0.5rem 0;
        color: #0F172A;
        font-size: 1rem;
    }
    .brief-box ul {
        margin: 0;
        padding-left: 1.2rem;
        color: #334155;
        font-size: 0.91rem;
        line-height: 1.55;
    }
    div[data-testid="stTabs"] button {
        font-weight: 600;
        font-size: 0.92rem;
    }
    /* Completely disable and hide all dataframe CSV download toolbars, buttons and menus */
    [data-testid="stElementToolbar"],
    [data-testid="stDataFrameToolbar"],
    [data-testid="stDataFrame"] [data-testid="stElementToolbar"],
    [data-testid="stDataFrameResizable"] [data-testid="stElementToolbar"],
    button[title*="Download"],
    button[aria-label*="Download"],
    button[title*="CSV"],
    button[aria-label*="CSV"],
    [data-testid="stDownloadButton"] {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
        width: 0 !important;
        height: 0 !important;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading complaint dataset...")
def get_data(uploaded_bytes: bytes | None, file_name: str) -> tuple[pd.DataFrame, pd.Timestamp]:
    if uploaded_bytes is not None:
        from io import BytesIO

        return load_complaint_data(BytesIO(uploaded_bytes))
    return load_complaint_data(DEFAULT_DATA_PATH)


def render_kpi_card(label: str, value: str, subtitle: str, accent: str = "") -> None:
    st.markdown(
        f"""
        <div class="kpi-card {accent}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_district_summary(df: pd.DataFrame, lang: str = "en") -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()

    grp = df.groupby("District", as_index=False).agg(
        Total=("Token Number", "count"),
        Closed_Positive=("Is Positive Closed", "sum"),
        Special_Closed=("Is Special Closed", "sum"),
        Feedback_Pending=("Is Feedback Pending", "sum"),
        Pending=("Is Pending", "sum"),
        SLA_Breached=("Is SLA Breached", "sum"),
        L3_L4_Count=("Officer Level", lambda s: s.isin(["L3", "L4"]).sum()),
    )

    pend_age = (
        df[df["Is Pending"]]
        .groupby("District")["Total Age (Days)"]
        .mean()
        .rename("Avg Pending Age (d)")
    )
    grp = grp.merge(pend_age, on="District", how="left")
    grp["Avg Pending Age (d)"] = grp["Avg Pending Age (d)"].fillna(0.0).round(1)

    grp["Disposal %"] = ((grp["Closed_Positive"] + grp["Special_Closed"]) / grp["Total"] * 100).round(1)
    grp["Positive Rate %"] = (grp["Closed_Positive"] / grp["Total"] * 100).round(1)
    grp["Special Closed %"] = (grp["Special_Closed"] / grp["Total"] * 100).round(1)
    grp["Feedback Pending %"] = (grp["Feedback_Pending"] / grp["Total"] * 100).round(1)
    grp["Pending %"] = (grp["Pending"] / grp["Total"] * 100).round(1)
    grp["SLA Breach % (of Pending)"] = (
        (grp["SLA_Breached"] / grp["Pending"].replace(0, pd.NA)) * 100
    ).fillna(0.0).round(1)

    if lang == "hi":
        rename_dict = {
            "District": "जिला (District)",
            "Total": "कुल शिकायतें (Total)",
            "Closed_Positive": "संतुष्ट निराकृत",
            "Special_Closed": "विशेष निराकृत",
            "Feedback_Pending": "पुष्टि लंबित",
            "Pending": "लंबित शिकायतें",
            "SLA_Breached": "समय-सीमा पार",
            "L3_L4_Count": "उच्च स्तर पर (L3/L4)",
            "Positive Rate %": "संतुष्ट दर %",
            "Special Closed %": "विशेष निराकरण %",
            "Feedback Pending %": "पुष्टि लंबित %",
            "Disposal %": "निराकरण दर %",
            "Pending %": "लंबित %",
            "SLA Breach % (of Pending)": "समय-सीमा पार %",
            "Avg Pending Age (d)": "औसत लंबित दिन",
        }
    else:
        rename_dict = {
            "Closed_Positive": "Closed Positive",
            "Special_Closed": "Special Closed",
            "Feedback_Pending": "Feedback Pending",
            "SLA_Breached": "SLA Breached",
            "L3_L4_Count": "Escalated (L3/L4)",
            "Positive Rate %": "Positive Rate %",
            "Special Closed %": "Special Closed %",
            "Feedback Pending %": "Feedback Pending %",
        }
    grp = grp.rename(columns=rename_dict)
    sort_col = "कुल शिकायतें (Total)" if lang == "hi" else "Total"
    return grp.sort_values(sort_col, ascending=False).reset_index(drop=True)


def build_executive_brief(df: pd.DataFrame, dist_df: pd.DataFrame, lang: str = "en") -> list[str]:
    total = len(df)
    if total == 0:
        return [t("no_matching_records", lang)]

    pos_closed = int(df["Is Positive Closed"].sum())
    spec_closed = int(df["Is Special Closed"].sum())
    fb_pending = int(df["Is Feedback Pending"].sum())
    pending_df = df[df["Is Pending"]]
    pending_cnt = len(pending_df)
    breached_cnt = int(pending_df["Is SLA Breached"].sum())

    disposal_pct = (pos_closed + spec_closed) / total * 100
    pos_pct = pos_closed / total * 100
    pend_pct = pending_cnt / total * 100
    sat_pct = (pos_closed / (pos_closed + spec_closed) * 100) if (pos_closed + spec_closed) else 0.0

    if lang == "hi":
        bullets = [
            f"<b>नागरिक संतुष्टि एवं निराकरण गुणवत्ता (Secretary's Audit):</b> कुल <b>{total:,}</b> शिकायतों में से <b>{pos_closed:,} ({pos_pct:.1f}%)</b> मामलों में नागरिकों ने <b>संतुष्ट फीडबैक</b> दिया। "
            f"निस्तारित मामलों में संतुष्टि अनुपात <b>{sat_pct:.1f}%</b> है, जबकि <b>{spec_closed:,} ({spec_closed/total*100:.1f}%)</b> मामले <b>विशेष निराकृत (Special Closed / असंतोष)</b> के तहत बंद किए गए। "
            f"इसके अतिरिक्त <b>{fb_pending:,} ({fb_pending/total*100:.1f}%)</b> मामलों में अधिकारी कार्यवाही पूर्ण हो चुकी है व नागरिक पुष्टि कॉल प्रतीक्षित है।",
        ]
        if pending_cnt > 0:
            breach_pct = breached_cnt / pending_cnt * 100
            avg_age = pending_df["Total Age (Days)"].mean()
            l4_pend = int((pending_df["Officer Level"] == "L4").sum())
            bullets.append(
                f"<b>लंबित बैकलाग एवं समय-सीमा जोखिम:</b> <b>{pending_cnt:,} ({pend_pct:.1f}%)</b> मामलों में त्वरित कार्यवाही आवश्यक है, जिनमें से "
                f"<b>{breached_cnt:,} ({breach_pct:.1f}%)</b> निर्धारित समय-सीमा (TAT) पार कर चुके हैं। "
                f"लंबित मामलों की औसत अवधि <b>{avg_age:.1f} दिन</b> है (जिसमें <b>{l4_pend:,}</b> राज्य/L4 स्तर पर लंबित हैं)।"
            )
        else:
            bullets.append("<b>लंबित बैकलाग एवं समय-सीमा जोखिम:</b> वर्तमान चयन में कोई सक्रिय लंबित शिकायत नहीं है।")

        if not dist_df.empty:
            vol_col = "कुल शिकायतें (Total)" if "कुल शिकायतें (Total)" in dist_df.columns else "Total"
            pend_col = "लंबित शिकायतें" if "लंबित शिकायतें" in dist_df.columns else "Pending"
            dist_col = "जिला (District)" if "जिला (District)" in dist_df.columns else "District"
            breach_col = "समय-सीमा पार" if "समय-सीमा पार" in dist_df.columns else "SLA Breached"

            top_vol = dist_df.sort_values(vol_col, ascending=False).iloc[0]
            top_pend = dist_df.sort_values(pend_col, ascending=False).iloc[0]
            bullets.append(
                f"<b>जिलावार संकेंद्रण:</b> सर्वाधिक शिकायतें <b>{top_vol[dist_col]}</b> ({int(top_vol[vol_col]):,} मामले) में दर्ज हुईं, "
                f"जबकि सर्वाधिक सक्रिय लंबित बैकलाग <b>{top_pend[dist_col]}</b> में है ({int(top_pend[pend_col]):,} लंबित, "
                f"{int(top_pend[breach_col]):,} समय-सीमा पार)।"
            )

        top_scheme = df["Scheme Base"].value_counts().index[0]
        top_scheme_cnt = int(df["Scheme Base"].value_counts().iloc[0])
        rural_pct = (df["Area Type"] == "Rural").mean() * 100
        cc_pct = (df["Channel"] == "Call Center (CC)").mean() * 100
        bullets.append(
            f"<b>प्रमुख जन-शिकायत योजनाएं:</b> सर्वाधिक शिकायतें <b>{top_scheme}</b> ({top_scheme_cnt:,} मामले, कुल का {top_scheme_cnt / total * 100:.1f}%) से संबंधित हैं। "
            f"कुल आवक में <b>{rural_pct:.1f}% ग्रामीण</b> तथा <b>{cc_pct:.1f}% कॉल सेंटर (CC)</b> के माध्यम से दर्ज हुईं।"
        )
        return bullets

    # English bullets
    bullets = [
        f"<b>Resolution Quality & Citizen Feedback (Secretary's Audit):</b> Out of <b>{total:,}</b> total grievances, <b>{pos_closed:,} ({pos_pct:.1f}%)</b> achieved verified <b>Positive Citizen Feedback</b>. "
        f"Among disposed cases, the satisfaction ratio is <b>{sat_pct:.1f}%</b>, while <b>{spec_closed:,} ({spec_closed / total * 100:.1f}%)</b> were closed under <b>Special Closed (Negative Feedback / Administrative Disposal)</b>. "
        f"Another <b>{fb_pending:,} ({fb_pending / total * 100:.1f}%)</b> cases are marked resolved and currently await citizen feedback calls.",
    ]
    if pending_cnt > 0:
        breach_pct = breached_cnt / pending_cnt * 100
        avg_age = pending_df["Total Age (Days)"].mean()
        l4_pend = int((pending_df["Officer Level"] == "L4").sum())
        bullets.append(
            f"<b>Backlog & SLA Risk:</b> <b>{pending_cnt:,} ({pend_pct:.1f}%)</b> complaints require action, of which "
            f"<b>{breached_cnt:,} ({breach_pct:.1f}%)</b> have breached their current level's TAT limit. "
            f"Average pending age is <b>{avg_age:.1f} days</b> (with <b>{l4_pend:,}</b> pending at L4 State level)."
        )
    else:
        bullets.append("<b>Backlog & SLA Risk:</b> Zero active pending complaints in the selected slice.")

    if not dist_df.empty:
        top_vol = dist_df.sort_values("Total", ascending=False).iloc[0]
        top_pend = dist_df.sort_values("Pending", ascending=False).iloc[0]
        bullets.append(
            f"<b>District Concentration:</b> Highest intake is in <b>{top_vol['District']}</b> ({int(top_vol['Total']):,} cases), "
            f"while largest active backlog sits in <b>{top_pend['District']}</b> ({int(top_pend['Pending']):,} pending, "
            f"{int(top_pend['SLA Breached']):,} SLA-breached)."
        )

    top_scheme = df["Scheme Base"].value_counts().index[0]
    top_scheme_cnt = int(df["Scheme Base"].value_counts().iloc[0])
    rural_pct = (df["Area Type"] == "Rural").mean() * 100
    cc_pct = (df["Channel"] == "Call Center (CC)").mean() * 100
    bullets.append(
        f"<b>Grievance Drivers:</b> Top scheme is <b>{top_scheme}</b> ({top_scheme_cnt:,} complaints, {top_scheme_cnt / total * 100:.1f}%). "
        f"Intake is <b>{rural_pct:.1f}% Rural</b> and <b>{cc_pct:.1f}% via Call Center (CC)</b>."
    )
    return bullets


def main() -> None:
    # Sidebar: Language switcher & data source
    with st.sidebar:
        st.markdown("### 🌐 भाषा / Language")
        lang_choice = st.radio(
            "Select Language / भाषा चुनें",
            ["English", "हिंदी"],
            horizontal=True,
            label_visibility="collapsed",
        )
        lang = "hi" if lang_choice == "हिंदी" else "en"

        st.markdown(f"### {t('data_source_header', lang)}")
        # Live System Status badge (hiding any raw Excel/CSV file details)
        st.markdown(
            f"""
            <div style="background: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 8px; padding: 0.6rem 0.8rem; margin: 0.2rem 0 0.8rem 0;">
                <div style="font-size: 0.74rem; font-weight: 700; color: #059669; text-transform: uppercase; letter-spacing: 0.05em; display: flex; align-items: center; gap: 6px;">
                    <span style="display:inline-block; width:8px; height:8px; border-radius:50%; background:#10B981;"></span>
                    {"लाइव डेटाबेस सक्रिय" if lang == "hi" else "Live Database Active"}
                </div>
                <div style="font-size: 0.82rem; color: #334155; margin-top: 3px; font-weight: 600;">
                    {"सीएम हेल्पलाइन डैशबोर्ड रिपोजिटरी" if lang == "hi" else "CM Helpline Data Repository"}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander("⚙️ " + ("व्यवस्थापक डेटा अपडेट" if lang == "hi" else "Admin: Ingest Report"), expanded=False):
            uploaded = st.file_uploader(
                t("upload_label", lang),
                type=["xlsx", "parquet"],
                help=t("upload_help", lang),
                label_visibility="collapsed",
            )
        uploaded_bytes = uploaded.getvalue() if uploaded is not None else None
        file_label = uploaded.name if uploaded is not None else "cm_helpline_live"

    df, report_date = get_data(uploaded_bytes, file_label)

    with st.sidebar:
        rec_label = "कुल शिकायतें" if lang == "hi" else "Total Records"
        date_label = "रिपोर्ट तिथि" if lang == "hi" else "Report Date"
        st.caption(f"📁 {rec_label}: **{len(df):,}** | 🗓️ {date_label}: **{report_date.strftime('%d-%b-%Y')}**")
        st.divider()
        st.markdown(f"### {t('filters_header', lang)}")

        min_d = df["Complaint Date Parsed"].min().date()
        max_d = df["Complaint Date Parsed"].max().date()
        date_range = st.date_input(
            t("date_range", lang),
            value=(min_d, max_d),
            min_value=min_d,
            max_value=max_d,
        )

        all_districts = sorted(df["District"].unique().tolist())
        sel_districts = st.multiselect(
            t("district", lang),
            all_districts,
            default=[],
            placeholder=t("all_districts", lang),
        )

        sel_levels = st.multiselect(
            t("officer_level", lang),
            LEVEL_ORDER,
            default=[],
            placeholder=t("all_levels", lang),
        )

        sel_statuses = st.multiselect(
            t("complaint_status", lang),
            STATUS_ORDER,
            default=[],
            placeholder=t("all_statuses", lang),
        )

        area_opts = ["Rural", "Urban", "State / Institutional"]
        sel_areas = st.multiselect(
            t("area_type", lang),
            area_opts,
            format_func=lambda a: translate_area(a, lang),
            default=[],
            placeholder=t("all_areas", lang),
        )

        channel_opts = sorted(df["Channel"].unique().tolist())
        sel_channels = st.multiselect(
            t("intake_channel", lang),
            channel_opts,
            default=[],
            placeholder=t("all_channels", lang),
        )

        all_schemes = sorted(df["Scheme Base"].unique().tolist())
        sel_schemes = st.multiselect(
            t("scheme_filter", lang),
            all_schemes,
            default=[],
            placeholder=t("all_schemes", lang),
        )

    # Apply filters
    fdf = df.copy()
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_dt, end_dt = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
        fdf = fdf[(fdf["Complaint Date Parsed"] >= start_dt) & (fdf["Complaint Date Parsed"] <= end_dt)]
    if sel_districts:
        fdf = fdf[fdf["District"].isin(sel_districts)]
    if sel_levels:
        fdf = fdf[fdf["Officer Level"].isin(sel_levels)]
    if sel_statuses:
        fdf = fdf[fdf["Status"].isin(sel_statuses)]
    if sel_areas:
        fdf = fdf[fdf["Area Type"].isin(sel_areas)]
    if sel_channels:
        fdf = fdf[fdf["Channel"].isin(sel_channels)]
    if sel_schemes:
        fdf = fdf[fdf["Scheme Base"].isin(sel_schemes)]

    # Top executive banner
    title_text = t("app_title", lang)
    snap_label = t("app_subtitle_prefix", lang)
    scope_label = t("active_scope", lang)
    dist_label = t("districts_covered", lang)
    sch_label = t("schemes_covered", lang)
    cmpl_label = t("complaints", lang)
    of_label = t("of", lang)

    st.markdown(
        f"""
        <div class="exec-banner">
            <h1>{title_text}</h1>
            <p>
                {snap_label} <b>{report_date.strftime('%d %b %Y')}</b> &nbsp;|&nbsp;
                {scope_label} <b>{len(fdf):,}</b> {of_label} <b>{len(df):,}</b> {cmpl_label} &nbsp;|&nbsp;
                {dist_label} <b>{fdf['District'].nunique()}</b> &nbsp;|&nbsp;
                {sch_label} <b>{fdf['Scheme Base'].nunique()}</b>
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if fdf.empty:
        st.warning(t("no_matching_records", lang))
        return

    # KPI Row calculations
    total = len(fdf)
    pos_closed = int(fdf["Is Positive Closed"].sum())
    spec_closed = int(fdf["Is Special Closed"].sum())
    disposed = pos_closed + spec_closed
    fb_pending = int(fdf["Is Feedback Pending"].sum())
    pending_df = fdf[fdf["Is Pending"]]
    pending_cnt = len(pending_df)
    breached_cnt = int(pending_df["Is SLA Breached"].sum())

    disposal_rate = disposed / total * 100
    pos_rate = pos_closed / total * 100
    pend_rate = pending_cnt / total * 100
    breach_pct_pend = (breached_cnt / pending_cnt * 100) if pending_cnt else 0.0
    avg_pend_age = pending_df["Total Age (Days)"].mean() if pending_cnt else 0.0
    med_pend_age = pending_df["Total Age (Days)"].median() if pending_cnt else 0.0

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        cc_cnt = int((fdf["Channel"] == "Call Center (CC)").sum())
        wp_cnt = int((fdf["Channel"] == "Web Portal (WP)").sum())
        render_kpi_card(
            t("kpi_total", lang),
            f"{total:,}",
            t("kpi_total_sub", lang, cc=cc_cnt, wp=wp_cnt),
            accent="navy",
        )
    with k2:
        render_kpi_card(
            t("kpi_positive_closure", lang),
            f"{pos_closed:,} ({pos_rate:.1f}%)",
            t("kpi_positive_sub", lang, pct=pos_rate),
            accent="green",
        )
    with k3:
        spec_pct = (spec_closed / total * 100)
        render_kpi_card(
            t("kpi_special_closed", lang),
            f"{spec_closed:,} ({spec_pct:.1f}%)",
            t("kpi_special_sub", lang, pct=spec_pct),
            accent="slate",
        )
    with k4:
        fb_pct = (fb_pending / total * 100)
        render_kpi_card(
            t("kpi_resolved_pending", lang),
            f"{fb_pending:,} ({fb_pct:.1f}%)",
            t("kpi_resolved_sub", lang, pct=fb_pct),
            accent="amber",
        )
    with k5:
        render_kpi_card(
            t("kpi_pending_backlog", lang),
            f"{pending_cnt:,} ({pend_rate:.1f}%)",
            t("kpi_breach_sub", lang, pct=breach_pct_pend),
            accent="red",
        )

    # Secretary's Resolution Quality & Citizen Feedback Audit Strip
    sat_disposed_pct = (pos_closed / disposed * 100) if disposed else 0.0
    spec_disposed_pct = (spec_closed / disposed * 100) if disposed else 0.0
    pos_w = pos_closed / total * 100
    spec_w = spec_closed / total * 100
    fb_w = fb_pending / total * 100
    pend_w = pending_cnt / total * 100

    pos_txt = "संतुष्ट नागरिक" if lang == "hi" else "Positive Feedback"
    spec_txt = "विशेष निराकृत (असंतोष)" if lang == "hi" else "Special Closed"
    fb_txt = "पुष्टि प्रतीक्षित" if lang == "hi" else "Feedback Due"
    pend_txt = "सक्रिय लंबित" if lang == "hi" else "Pending Backlog"

    audit_title = t("quality_audit_title", lang)
    audit_ratio = t("quality_audit_ratio", lang, sat_pct=sat_disposed_pct, spec_pct=spec_disposed_pct)

    st.markdown(
        f"""
        <div class="quality-bar-box">
            <div class="quality-bar-header">
                <span class="quality-bar-title">🏛️ {audit_title}</span>
                <span class="quality-bar-sub">🎯 <b>{audit_ratio}</b></span>
            </div>
            <div class="quality-track">
                <div class="quality-seg" style="width: {pos_w:.2f}%; background: #15803D;" title="{pos_txt}: {pos_closed:,} ({pos_w:.1f}%)">
                    {pos_w:.1f}%
                </div>
                <div class="quality-seg" style="width: {spec_w:.2f}%; background: #334155;" title="{spec_txt}: {spec_closed:,} ({spec_w:.1f}%)">
                    {spec_w:.1f}%
                </div>
                <div class="quality-seg" style="width: {fb_w:.2f}%; background: #B45309;" title="{fb_txt}: {fb_pending:,} ({fb_w:.1f}%)">
                    {fb_w:.1f}%
                </div>
                <div class="quality-seg" style="width: {pend_w:.2f}%; background: #991B1B;" title="{pend_txt}: {pending_cnt:,} ({pend_w:.1f}%)">
                    {pend_w:.1f}%
                </div>
            </div>
            <div class="quality-legend">
                <div class="legend-item"><span class="legend-dot" style="background:#15803D;"></span> <b>{pos_txt}:</b> {pos_closed:,} ({pos_w:.1f}%)</div>
                <div class="legend-item"><span class="legend-dot" style="background:#334155;"></span> <b>{spec_txt}:</b> {spec_closed:,} ({spec_w:.1f}%)</div>
                <div class="legend-item"><span class="legend-dot" style="background:#B45309;"></span> <b>{fb_txt}:</b> {fb_pending:,} ({fb_w:.1f}%)</div>
                <div class="legend-item"><span class="legend-dot" style="background:#991B1B;"></span> <b>{pend_txt}:</b> {pending_cnt:,} ({pend_w:.1f}%)</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    dist_summary = build_district_summary(fdf, lang=lang)

    # 5 Main Executive Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            t("tab_overview", lang),
            t("tab_district", lang),
            t("tab_officer", lang),
            t("tab_sla", lang),
            t("tab_schemes", lang),
        ]
    )

    # ------------------------------------------------------------------
    # TAB 1: EXECUTIVE OVERVIEW
    # ------------------------------------------------------------------
    with tab1:
        bullets = build_executive_brief(fdf, dist_summary, lang=lang)
        bullet_html = "".join(f"<li>{b}</li>" for b in bullets)
        st.markdown(
            f"""
            <div class="brief-box">
                <h4>{t('brief_title', lang)}</h4>
                <ul>{bullet_html}</ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(chart_status_breakdown(fdf, lang=lang), width="stretch")
        with c2:
            st.plotly_chart(chart_level_escalation(fdf, lang=lang), width="stretch")

        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

        # Full-width Executive Feedback & Special Closed Trend Analysis (User Requested Layout)
        t_col1, t_col2, t_col3 = st.columns([1.5, 1.2, 1.3])
        with t_col1:
            chart_type_opts = [
                ("🎯 Special Closed & Feedback Rates" if lang == "en" else "🎯 विशेष निराकरण व फीडबैक दर"),
                ("📊 Detailed Status Inflow" if lang == "en" else "📊 विस्तृत स्थिति आवक"),
            ]
            sel_chart_type = st.radio(
                ("Chart Mode" if lang == "en" else "विश्लेषण प्रारूप"),
                [c for c in chart_type_opts],
                horizontal=True,
                key="lead_trend_mode",
            )
        is_feedback_chart = "Special Closed" in sel_chart_type or "विशेष" in sel_chart_type

        with t_col2:
            freq_opts = [
                ("Monthly (मासिक)" if lang == "hi" else "Monthly"),
                ("Weekly (साप्ताहिक)" if lang == "hi" else "Weekly"),
            ]
            sel_freq_str = st.radio(
                t("trend_granularity", lang),
                freq_opts,
                horizontal=True,
                key="trend_gran",
            )
            is_monthly = "Monthly" in sel_freq_str or "मासिक" in sel_freq_str

        with t_col3:
            if is_feedback_chart:
                bar_style_opts = [
                    ("Nested Overlay" if lang == "en" else "अधिरोपित बार"),
                    ("Side-by-Side" if lang == "en" else "समानांतर बार"),
                ]
                sel_bar_style = st.radio(
                    ("Bar Style" if lang == "en" else "बार प्रारूप"),
                    bar_style_opts,
                    horizontal=True,
                    key="lead_bar_style",
                )
                bar_mode_val = "overlay" if ("Nested" in sel_bar_style or "अधिरोपित" in sel_bar_style) else "group"
            else:
                style_opts = [t("combo_bar_line", lang), t("pure_line", lang)]
                sel_style_str = st.radio(
                    t("chart_view_mode", lang),
                    style_opts,
                    horizontal=True,
                    key="trend_style",
                )
                is_combo = sel_style_str == t("combo_bar_line", lang)

        if is_feedback_chart:
            st.plotly_chart(
                chart_monthly_feedback_trend(
                    fdf,
                    freq="M" if is_monthly else "W",
                    bar_mode=bar_mode_val,
                    lang=lang,
                ),
                width="stretch",
            )
        else:
            st.plotly_chart(
                chart_intake_trend(
                    fdf,
                    freq="M" if is_monthly else "W",
                    lang=lang,
                    chart_style="combo" if is_combo else "line",
                ),
                width="stretch",
            )

        st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

        # Shifted below: Top Grievance Schemes
        sc_col1, _ = st.columns([1.5, 2.5])
        with sc_col1:
            scheme_opts = [t("total_volume", lang), t("pending_backlog", lang)]
            scheme_mode = st.radio(
                t("rank_schemes_by", lang),
                scheme_opts,
                horizontal=True,
                key="scheme_rank_mode",
            )
        mode_arg = "Pending Backlog" if scheme_mode == t("pending_backlog", lang) else "Total Volume"
        st.plotly_chart(chart_top_schemes(fdf, metric_mode=mode_arg, top_n=10, lang=lang), width="stretch")

    # ------------------------------------------------------------------
    # TAB 2: DISTRICT PERFORMANCE (STATE DIAGRAM & STATUS SPOTLIGHT)
    # ------------------------------------------------------------------
    with tab2:
        raw_dist_summary = build_district_summary(fdf, lang="en")
        all_dists = sorted(fdf["District"].unique().tolist())
        if "spotlight_district" not in st.session_state or st.session_state["spotlight_district"] not in all_dists:
            st.session_state["spotlight_district"] = all_dists[0] if all_dists else "RAIPUR"

        d1, d2 = st.columns([1.3, 1])
        with d1:
            map_metric_opts = [
                "Positive Rate %",
                "Special Closed %",
                "Pending",
                "SLA Breached",
                "Total",
                "Disposal %",
            ]
            map_metric_labels = {
                "Positive Rate %": "संतुष्ट दर % (Positive Feedback %)" if lang == "hi" else "Positive Feedback %",
                "Special Closed %": "विशेष निराकरण दर % (Special Closed %)" if lang == "hi" else "Special Closed % (Audit)",
                "Pending": "लंबित शिकायतें (Pending)" if lang == "hi" else "Pending Backlog",
                "SLA Breached": "समय-सीमा पार (SLA Breached)" if lang == "hi" else "SLA Breached",
                "Total": "कुल शिकायतें (Total)" if lang == "hi" else "Total Complaints",
                "Disposal %": "कुल निराकरण दर % (Disposal %)" if lang == "hi" else "Overall Disposal %",
            }
            sel_map_metric = st.selectbox(
                t("map_color_metric", lang),
                map_metric_opts,
                format_func=lambda m: map_metric_labels.get(m, m),
                index=0,
            )
            map_fig = chart_chhattisgarh_state_map(
                raw_dist_summary,
                metric=sel_map_metric,
                lang=lang,
                selected_district=st.session_state["spotlight_district"],
            )
            map_event = st.plotly_chart(
                map_fig,
                width="stretch",
                on_select="rerun",
                selection_mode="points",
                key="cg_state_map_view",
            )
            if map_event and hasattr(map_event, "selection") and map_event.selection and map_event.selection.points:
                clicked_pt = map_event.selection.points[0]
                clicked_dist = None
                if "customdata" in clicked_pt and clicked_pt["customdata"]:
                    cd = clicked_pt["customdata"]
                    clicked_dist = cd[0] if isinstance(cd, (list, tuple)) else cd
                elif "location" in clicked_pt and clicked_pt["location"]:
                    clicked_dist = clicked_pt["location"]
                elif "text" in clicked_pt and clicked_pt["text"]:
                    clicked_dist = clicked_pt["text"]
                elif "point_index" in clicked_pt:
                    p_idx = clicked_pt["point_index"]
                    if p_idx < len(raw_dist_summary):
                        clicked_dist = raw_dist_summary.iloc[p_idx]["District"]

                if clicked_dist:
                    clicked_dist = str(clicked_dist).strip().upper()
                    if clicked_dist in all_dists and clicked_dist != st.session_state.get("spotlight_district"):
                        st.session_state["spotlight_district"] = clicked_dist
                        st.session_state["spotlight_dist_select"] = clicked_dist
                        st.rerun()

        with d2:
            st.markdown(f"#### {t('district_spotlight', lang)}")
            if "spotlight_dist_select" not in st.session_state or st.session_state["spotlight_dist_select"] != st.session_state["spotlight_district"]:
                st.session_state["spotlight_dist_select"] = st.session_state["spotlight_district"]

            def _on_dist_dropdown_change():
                st.session_state["spotlight_district"] = st.session_state["spotlight_dist_select"]

            spotlight_dist = st.selectbox(
                t("select_district_spotlight", lang),
                all_dists,
                key="spotlight_dist_select",
                on_change=_on_dist_dropdown_change,
            )

            dist_row = raw_dist_summary[raw_dist_summary["District"] == st.session_state["spotlight_district"]]
            if not dist_row.empty:
                d_val = dist_row.iloc[0]
                active_d = st.session_state["spotlight_district"]
                div_name = CHHATTISGARH_DISTRICTS_GEO.get(active_d, ("", "", "", ""))[3 if lang == "hi" else 2]
                st.markdown(
                    f"""
                    <div style="background:#FFFFFF; border:1px solid #CBD5E1; border-left:5px solid #1E3A8A; border-radius:10px; padding:0.95rem; margin-top:0.3rem; margin-bottom:0.75rem; box-shadow:0 1px 3px rgba(15,23,42,0.05);">
                        <h4 style="margin:0; color:#0F172A; font-size:1.05rem;">🏛️ {active_d} <span style="font-size:0.85rem; color:#475569;">({div_name})</span></h4>
                        <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:0.45rem; margin-top:0.65rem;">
                            <div style="background:#F8FAFC; border:1px solid #CBD5E1; padding:0.5rem 0.55rem; border-radius:8px;">
                                <div style="font-size:0.70rem; color:#64748B; text-transform:uppercase; font-weight:600;">{"कुल दर्ज" if lang=="hi" else "Total Inflow"}</div>
                                <div style="font-size:1.15rem; font-weight:700; color:#0F172A;">{int(d_val['Total']):,}</div>
                            </div>
                            <div style="background:#F0FDF4; border:1px solid #BBF7D0; padding:0.5rem 0.55rem; border-radius:8px;">
                                <div style="font-size:0.70rem; color:#15803D; text-transform:uppercase; font-weight:600;">{"संतुष्ट नागरिक" if lang=="hi" else "Positive %"}</div>
                                <div style="font-size:1.15rem; font-weight:700; color:#15803D;">{d_val['Positive Rate %']:.1f}%</div>
                            </div>
                            <div style="background:#F1F5F9; border:1px solid #CBD5E1; padding:0.5rem 0.55rem; border-radius:8px;">
                                <div style="font-size:0.70rem; color:#334155; text-transform:uppercase; font-weight:600;">{"विशेष निराकृत" if lang=="hi" else "Special %"}</div>
                                <div style="font-size:1.15rem; font-weight:700; color:#334155;">{d_val['Special Closed %']:.1f}%</div>
                            </div>
                            <div style="background:#FFFBEB; border:1px solid #FDE68A; padding:0.5rem 0.55rem; border-radius:8px;">
                                <div style="font-size:0.70rem; color:#B45309; text-transform:uppercase; font-weight:600;">{"पुष्टि लंबित" if lang=="hi" else "Feedback Due"}</div>
                                <div style="font-size:1.15rem; font-weight:700; color:#B45309;">{int(d_val.get('Feedback Pending', d_val.get('Feedback_Pending', 0))):,}</div>
                            </div>
                            <div style="background:#FEF2F2; border:1px solid #FECACA; padding:0.5rem 0.55rem; border-radius:8px;">
                                <div style="font-size:0.70rem; color:#991B1B; text-transform:uppercase; font-weight:600;">{"लंबित" if lang=="hi" else "Pending"}</div>
                                <div style="font-size:1.15rem; font-weight:700; color:#991B1B;">{int(d_val.get('Pending', 0)):,}</div>
                            </div>
                            <div style="background:#FEF2F2; border:1px solid #FECACA; padding:0.5rem 0.55rem; border-radius:8px;">
                                <div style="font-size:0.70rem; color:#991B1B; text-transform:uppercase; font-weight:600;">{"समय-सीमा पार" if lang=="hi" else "SLA Breached"}</div>
                                <div style="font-size:1.15rem; font-weight:700; color:#991B1B;">{int(d_val.get('SLA Breached', d_val.get('SLA_Breached', 0))):,}</div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            rank_metric_opts = [
                "Positive Rate %",
                "Special Closed %",
                "Pending",
                "SLA Breached",
                "Total",
                "Disposal %",
            ]
            metric_label_map = {
                "Positive Rate %": "संतुष्ट दर % (Positive %)" if lang == "hi" else "Positive Feedback Rate %",
                "Special Closed %": "विशेष निराकृत % (Special %)" if lang == "hi" else "Special Closed %",
                "Pending": "लंबित शिकायतें (Pending)" if lang == "hi" else "Pending Backlog",
                "SLA Breached": "समय-सीमा पार (SLA Breached)" if lang == "hi" else "SLA Breached",
                "Total": "कुल संख्या (Total)" if lang == "hi" else "Total Complaints",
                "Disposal %": "निराकरण दर % (Disposal %)" if lang == "hi" else "Disposal %",
            }
            rank_metric = st.selectbox(
                t("district_metric_select", lang),
                rank_metric_opts,
                format_func=lambda m: metric_label_map.get(m, m),
                index=0,
            )
            asc = st.checkbox(t("lowest_first", lang), value=False)
            st.plotly_chart(
                chart_district_ranking(raw_dist_summary, metric=rank_metric, ascending=asc, top_n=15, lang=lang),
                width="stretch",
            )

        st.markdown(f"#### {t('district_scorecard_title', lang)}")
        st.dataframe(dist_summary, width="stretch", hide_index=True)

    # ------------------------------------------------------------------
    # TAB 3: OFFICER ACCOUNTABILITY (L1-L4)
    # ------------------------------------------------------------------
    with tab3:
        lvl_grp = fdf.groupby("Officer Level", as_index=False).agg(
            Total_Assigned=("Token Number", "count"),
            Closed_Positive=("Is Positive Closed", "sum"),
            Special_Closed=("Is Special Closed", "sum"),
            Feedback_Pending=("Is Feedback Pending", "sum"),
            Pending=("Is Pending", "sum"),
            SLA_Breached=("Is SLA Breached", "sum"),
        )
        lvl_age = (
            fdf[fdf["Is Pending"]]
            .groupby("Officer Level")
            .agg(
                Avg_Days_at_Level=("Days at Current Level", "mean"),
                Avg_Total_Age=("Total Age (Days)", "mean"),
            )
            .reset_index()
        )
        lvl_tbl = lvl_grp.merge(lvl_age, on="Officer Level", how="left").fillna(0.0)
        lvl_tbl["Officer Level"] = pd.Categorical(lvl_tbl["Officer Level"], categories=LEVEL_ORDER, ordered=True)
        lvl_tbl = lvl_tbl.sort_values("Officer Level")
        lvl_tbl["Positive %"] = (lvl_tbl["Closed_Positive"] / lvl_tbl["Total_Assigned"] * 100).round(1)
        lvl_tbl["Special Closed %"] = (lvl_tbl["Special_Closed"] / lvl_tbl["Total_Assigned"] * 100).round(1)
        lvl_tbl["Avg_Days_at_Level"] = lvl_tbl["Avg_Days_at_Level"].round(1)
        lvl_tbl["Avg_Total_Age"] = lvl_tbl["Avg_Total_Age"].round(1)

        if lang == "hi":
            lvl_tbl = lvl_tbl.rename(
                columns={
                    "Officer Level": "अधिकारी स्तर",
                    "Total_Assigned": "कुल प्राप्त",
                    "Closed_Positive": "संतुष्ट निराकृत",
                    "Special_Closed": "विशेष निराकृत",
                    "Feedback_Pending": "पुष्टि प्रतीक्षित",
                    "Pending": "लंबित",
                    "SLA_Breached": "समय-सीमा पार",
                    "Avg_Days_at_Level": "वर्तमान स्तर पर औसत दिन",
                    "Avg_Total_Age": "कुल औसत दिन (लंबित)",
                    "Positive %": "संतुष्ट %",
                    "Special Closed %": "विशेष %",
                }
            )
        else:
            lvl_tbl = lvl_tbl.rename(
                columns={
                    "Total_Assigned": "Total",
                    "Closed_Positive": "Closed Positive",
                    "Special_Closed": "Special Closed",
                    "Feedback_Pending": "Feedback Pending",
                    "SLA_Breached": "SLA Breached",
                    "Avg_Days_at_Level": "Avg Days at Level (Pending)",
                    "Avg_Total_Age": "Avg Total Age (Pending)",
                }
            )

        st.markdown(f"#### {t('tier_summary_title', lang)}")
        st.dataframe(lvl_tbl, width="stretch", hide_index=True)

        o1, o2 = st.columns([1.2, 1])
        with o1:
            lvl_pick_opts = ["All"] + LEVEL_ORDER
            lvl_pick = st.selectbox(
                t("filter_bottleneck_by_level", lang),
                lvl_pick_opts,
                format_func=lambda x: ("सभी स्तर (All)" if x == "All" and lang == "hi" else x),
                index=0,
            )
            st.plotly_chart(
                chart_officer_bottleneck(pending_df, level_filter=lvl_pick, top_n=15, lang=lang),
                width="stretch",
            )
        with o2:
            desig_grp = (
                fdf.groupby("Officer Designation", as_index=False)
                .agg(
                    Total=("Token Number", "count"),
                    Pending=("Is Pending", "sum"),
                    Breached=("Is SLA Breached", "sum"),
                )
                .sort_values("Pending", ascending=False)
            )
            desig_grp["Desig Display"] = desig_grp["Officer Designation"].apply(lambda d: truncate_label(d, 36))
            title_desig = "अधिकारी पदनाम अनुसार लंबित कार्यभार" if lang == "hi" else "Pending Workload by Officer Designation"
            fig_desig = px.bar(
                desig_grp.iloc[::-1],
                x="Pending",
                y="Desig Display",
                orientation="h",
                text="Pending",
                color="Breached",
                color_continuous_scale="OrRd",
                custom_data=["Officer Designation"],
            )
            fig_desig.update_traces(
                hovertemplate="<b>%{customdata[0]}</b><br>Pending: %{x:,}<extra></extra>"
            )
            chart_desig_h = max(420, len(desig_grp) * 38 + 80)
            fig_desig.update_layout(
                font=dict(family="Inter, 'Noto Sans Devanagari', Segoe UI, sans-serif", color="#1E293B", size=12),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=chart_desig_h,
                margin=dict(l=20, r=40, t=50, b=30),
                title=dict(
                    text=title_desig,
                    font=dict(size=14, color="#0F172A"),
                    x=0.0,
                    y=0.98,
                    xanchor="left",
                    yanchor="top",
                ),
                xaxis_title="लंबित शिकायतें" if lang == "hi" else "Pending Complaints",
                yaxis_title=None,
            )
            fig_desig.update_yaxes(automargin=True)
            st.plotly_chart(fig_desig, width="stretch")

        st.markdown(f"#### {t('officer_directory_title', lang)}")
        off_tbl = (
            fdf.groupby(["Officer Level", "District", "Assigned Officer", "Officer Designation"], as_index=False)
            .agg(
                Total=("Token Number", "count"),
                Closed_Positive=("Is Positive Closed", "sum"),
                Special_Closed=("Is Special Closed", "sum"),
                Pending=("Is Pending", "sum"),
                SLA_Breached=("Is SLA Breached", "sum"),
            )
        )
        off_tbl["Positive %"] = (off_tbl["Closed_Positive"] / off_tbl["Total"] * 100).round(1)
        off_tbl = off_tbl.sort_values(["Pending", "SLA_Breached", "Total"], ascending=[False, False, False])
        if lang == "hi":
            off_tbl = off_tbl.rename(
                columns={
                    "Officer Level": "अधिकारी स्तर",
                    "District": "जिला",
                    "Assigned Officer": "अधिकारी का नाम",
                    "Officer Designation": "पदनाम",
                    "Total": "कुल",
                    "Closed_Positive": "संतुष्ट निराकृत",
                    "Special_Closed": "विशेष निराकृत",
                    "Pending": "लंबित",
                    "SLA_Breached": "समय-सीमा पार",
                    "Positive %": "संतुष्ट %",
                }
            )
        st.dataframe(off_tbl, width="stretch", hide_index=True)

    # ------------------------------------------------------------------
    # TAB 4: SLA AGING & ESCALATION RISK
    # ------------------------------------------------------------------
    with tab4:
        if pending_df.empty:
            st.success(t("no_overdue", lang))
        else:
            s1, s2 = st.columns(2)
            with s1:
                st.plotly_chart(chart_pending_aging_by_level(pending_df, lang=lang), width="stretch")
            with s2:
                st.plotly_chart(chart_sla_breach_heatmap(pending_df, lang=lang), width="stretch")

            st.markdown(f"#### {t('priority_queue_title', lang)}")
            priority_cols = [
                "Token Number",
                "District",
                "Officer Level",
                "Assigned Officer",
                "Officer Designation",
                "Complaint Category",
                "Status",
                "Complaint Date",
                "Mapped Date",
                "Current TAT (Days)",
                "Days at Current Level",
                "Days Past TAT",
                "Total Age (Days)",
                "SLA Status",
            ]
            priority_df = (
                pending_df.sort_values(["Days Past TAT", "Total Age (Days)"], ascending=[False, False])[priority_cols]
                .reset_index(drop=True)
            )
            if lang == "hi":
                p_display = priority_df.rename(
                    columns={
                        "Token Number": "टोकन नंबर",
                        "District": "जिला",
                        "Officer Level": "स्तर",
                        "Assigned Officer": "अधिकारी",
                        "Officer Designation": "पदनाम",
                        "Complaint Category": "शिकायत श्रेणी",
                        "Status": "स्थिति",
                        "Complaint Date": "शिकायत दिनांक",
                        "Mapped Date": "मैपिंग दिनांक",
                        "Current TAT (Days)": "TAT (दिन)",
                        "Days at Current Level": "वर्तमान स्तर पर दिन",
                        "Days Past TAT": "TAT से अधिक दिन",
                        "Total Age (Days)": "कुल आयु (दिन)",
                        "SLA Status": "SLA स्थिति",
                    }
                )
            else:
                p_display = priority_df

            st.dataframe(p_display.head(200), width="stretch", hide_index=True)

    # ------------------------------------------------------------------
    # TAB 5: SCHEMES & CASE EXPLORER
    # ------------------------------------------------------------------
    with tab5:
        sc1, sc2 = st.columns([1.25, 1])
        with sc1:
            scheme_tbl = (
                fdf.groupby("Scheme Base", as_index=False)
                .agg(
                    Total=("Token Number", "count"),
                    Closed_Positive=("Is Positive Closed", "sum"),
                    Special_Closed=("Is Special Closed", "sum"),
                    Feedback_Pending=("Is Feedback Pending", "sum"),
                    Pending=("Is Pending", "sum"),
                    SLA_Breached=("Is SLA Breached", "sum"),
                )
                .sort_values("Total", ascending=False)
            )
            scheme_tbl["Positive %"] = (scheme_tbl["Closed_Positive"] / scheme_tbl["Total"] * 100).round(1)
            scheme_tbl["Special Closed %"] = (scheme_tbl["Special_Closed"] / scheme_tbl["Total"] * 100).round(1)
            scheme_tbl["Pending %"] = (scheme_tbl["Pending"] / scheme_tbl["Total"] * 100).round(1)

            pos_label = "संतुष्ट %" if lang == "hi" else "Positive %"
            spec_label = "विशेष निराकृत %" if lang == "hi" else "Special Closed %"
            pend_label = "लंबित %" if lang == "hi" else "Pending %"

            melted = scheme_tbl.rename(
                columns={
                    "Positive %": pos_label,
                    "Special Closed %": spec_label,
                    "Pending %": pend_label,
                }
            )
            top12 = melted.head(12).melt(
                id_vars="Scheme Base",
                value_vars=[pos_label, spec_label, pend_label],
                var_name="Outcome",
                value_name="Share %",
            )
            top12["Scheme Display"] = top12["Scheme Base"].apply(lambda s: truncate_label(s, 32))
            fig_out = px.bar(
                top12,
                x="Share %",
                y="Scheme Display",
                color="Outcome",
                orientation="h",
                barmode="group",
                color_discrete_map={
                    pos_label: "#15803D",
                    spec_label: "#334155",
                    pend_label: "#991B1B",
                },
                custom_data=["Scheme Base"],
            )
            fig_out.update_traces(
                hovertemplate="<b>%{customdata[0]}</b><br>%{data.name}: %{x:.1f}%<extra></extra>"
            )
            fig_out.update_layout(
                font=dict(family="Inter, 'Noto Sans Devanagari', Segoe UI, sans-serif", color="#1E293B", size=12),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=560,
                margin=dict(l=20, r=20, t=50, b=70),
                title=dict(
                    text=t("top12_schemes_chart_title", lang),
                    font=dict(size=14, color="#0F172A"),
                    x=0.0,
                    y=0.98,
                    xanchor="left",
                    yanchor="top",
                ),
                legend=dict(
                    orientation="h",
                    yanchor="top",
                    y=-0.14,
                    xanchor="center",
                    x=0.5,
                    title=None,
                    font=dict(size=11),
                ),
                xaxis_title="प्रतिशत (%)" if lang == "hi" else "Share %",
                yaxis_title=None,
            )
            fig_out.update_yaxes(automargin=True)
            st.plotly_chart(fig_out, width="stretch")

        with sc2:
            area_grp = fdf.groupby("Area Type", as_index=False).size()
            area_grp.columns = ["Area Type", "Count"]
            area_grp["Area Label"] = area_grp["Area Type"].apply(lambda a: translate_area(a, lang))
            area_col_map = {translate_area(a, lang): AREA_COLORS.get(a, "#64748B") for a in ["Rural", "Urban", "State / Institutional"]}

            fig_area = px.pie(
                area_grp,
                names="Area Label",
                values="Count",
                hole=0.52,
                color="Area Label",
                color_discrete_map=area_col_map,
            )
            fig_area.update_layout(
                font=dict(family="Inter, 'Noto Sans Devanagari', Segoe UI, sans-serif", color="#1E293B", size=12),
                paper_bgcolor="rgba(0,0,0,0)",
                height=460,
                margin=dict(l=20, r=20, t=46, b=30),
                title=dict(
                    text=t("area_split_title", lang),
                    font=dict(size=14, color="#0F172A"),
                    x=0.0,
                    y=0.98,
                    xanchor="left",
                    yanchor="top",
                ),
            )
            st.plotly_chart(fig_area, width="stretch")

        st.markdown(f"#### {t('complete_scheme_summary', lang)}")
        if lang == "hi":
            sch_disp = scheme_tbl.rename(
                columns={
                    "Scheme Base": "योजना का नाम",
                    "Total": "कुल शिकायतें",
                    "Closed_Positive": "संतुष्ट निराकृत",
                    "Special_Closed": "विशेष निराकृत",
                    "Feedback_Pending": "पुष्टि लंबित",
                    "Pending": "लंबित",
                    "SLA_Breached": "समय-सीमा पार",
                    "Positive %": "संतुष्ट %",
                    "Special Closed %": "विशेष निराकृत %",
                    "Pending %": "लंबित %",
                }
            )
        else:
            sch_disp = scheme_tbl
        st.dataframe(sch_disp, width="stretch", hide_index=True)

        st.divider()
        st.markdown(f"#### {t('search_title', lang)}")
        search_q = st.text_input(
            t("search_title", lang),
            placeholder=t("search_placeholder", lang),
            label_visibility="collapsed",
        )
        explorer_df = fdf
        if search_q.strip():
            q = search_q.strip()
            mask = (
                explorer_df["Token Number"].astype(str).str.contains(q, case=False, na=False)
                | explorer_df["Assigned Officer"].str.contains(q, case=False, na=False)
                | explorer_df["Complaint Description"].str.contains(q, case=False, na=False)
                | explorer_df["Complaint Category"].str.contains(q, case=False, na=False)
            )
            explorer_df = explorer_df[mask]
            st.caption(t("found_records", lang, count=len(explorer_df)))

        show_cols = [
            "Token Number",
            "District",
            "Complaint Date",
            "Mapped Date",
            "Status",
            "Officer Level",
            "Assigned Officer",
            "Officer Designation",
            "Complaint Category",
            "SLA Status",
            "Total Age (Days)",
            "Complaint Description",
        ]
        if lang == "hi":
            expl_disp = explorer_df[show_cols].rename(
                columns={
                    "Token Number": "टोकन नंबर",
                    "District": "जिला",
                    "Complaint Date": "शिकायत दिनांक",
                    "Mapped Date": "मैपिंग दिनांक",
                    "Status": "स्थिति",
                    "Officer Level": "स्तर",
                    "Assigned Officer": "अधिकारी का नाम",
                    "Officer Designation": "पदनाम",
                    "Complaint Category": "शिकायत श्रेणी",
                    "SLA Status": "समय-सीमा स्थिति",
                    "Total Age (Days)": "कुल दिन",
                    "Complaint Description": "शिकायत का विवरण",
                }
            )
        else:
            expl_disp = explorer_df[show_cols]

        st.dataframe(expl_disp.head(300), width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
