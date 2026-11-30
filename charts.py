"""Plotly chart builders for the CM Helpline Executive Dashboard (Bilingual English / Hindi).
Engineered for clean visual alignment, single-line legible tick labels, and zero text overlap.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from data_loader import LEVEL_ORDER, STATUS_ORDER
from i18n import t, translate_area, translate_sla, translate_status

STATUS_COLORS = {
    "Closed (Positive Feedback)": "#15803D",        # Formal Forest Green (Citizen Satisfied)
    "Resolved (Feedback Pending)": "#B45309",       # Formal Antique Amber (Callback Due)
    "Special Closed": "#334155",                    # Formal Slate Navy (Admin / Negative Feedback)
    "Special Close Request Raised": "#831843",      # Formal Deep Plum / Burgundy (Review Due)
    "Pending Complaints": "#991B1B",                # Formal Crimson / Brick Red (Active Backlog)
}

SLA_COLORS = {
    "SLA Breached": "#991B1B",
    "Critical (<=3d left)": "#B45309",
    "Within SLA": "#0369A1",
}

AREA_COLORS = {
    "Rural": "#0F766E",
    "Urban": "#1E40AF",
    "State / Institutional": "#475569",
}

BASE_LAYOUT = dict(
    font=dict(family="Inter, 'Noto Sans Devanagari', Segoe UI, sans-serif", color="#1E293B", size=12),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    hoverlabel=dict(bgcolor="#0F172A", font_color="#F8FAFC", font_size=12),
)


def truncate_label(text: str, max_chars: int = 34) -> str:
    """Clean single-line label with ellipsis to prevent multi-line vertical overlaps."""
    s = str(text).strip()
    if len(s) <= max_chars:
        return s
    return s[: max_chars - 2].rstrip() + "…"


def _style_fig(fig: go.Figure, title: str = "", height: int = 400, margin: dict | None = None) -> go.Figure:
    default_margin = dict(l=16, r=20, t=52, b=40)
    final_margin = default_margin if margin is None else {**default_margin, **margin}
    fig.update_layout(
        **BASE_LAYOUT,
        title=dict(
            text=title,
            font=dict(size=14, color="#0F172A"),
            x=0.0,
            xanchor="left",
            y=0.98,
            yanchor="top",
            pad=dict(b=10),
        ),
        margin=final_margin,
        height=height,
    )
    fig.update_xaxes(showgrid=False, linecolor="#CBD5E1", tickfont=dict(color="#475569", size=11))
    fig.update_yaxes(
        gridcolor="#F1F5F9",
        linecolor="#CBD5E1",
        tickfont=dict(color="#475569", size=11),
        automargin=True,
    )
    return fig


def chart_status_breakdown(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    counts = (
        df["Status"]
        .value_counts()
        .reindex(STATUS_ORDER, fill_value=0)
        .reset_index()
    )
    counts.columns = ["Status", "Count"]
    counts["Pct"] = (counts["Count"] / max(len(df), 1) * 100).round(1)
    counts["Label"] = counts["Status"].apply(lambda s: translate_status(s, lang))
    counts = counts.sort_values("Count", ascending=True)

    fig = go.Figure(
        go.Bar(
            x=counts["Count"],
            y=counts["Label"],
            orientation="h",
            marker_color=[STATUS_COLORS.get(s, "#64748B") for s in counts["Status"]],
            text=[f"{c:,} ({p:.1f}%)" for c, p in zip(counts["Count"], counts["Pct"])],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>"
            + ("शिकायतें: %{x:,}" if lang == "hi" else "Complaints: %{x:,}")
            + "<extra></extra>",
        )
    )
    title = "शिकायत स्थिति एवं निराकरण वितरण" if lang == "hi" else "Complaint Resolution & Status Mix"
    fig = _style_fig(fig, title, height=360, margin=dict(l=15, r=60, t=50, b=30))
    fig.update_xaxes(range=[0, counts["Count"].max() * 1.25 if len(counts) else 10])
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


def chart_level_escalation(df: pd.DataFrame, lang: str = "en") -> go.Figure:
    grouped = (
        df.groupby(["Officer Level", "Status"])
        .size()
        .reset_index(name="Count")
    )
    grouped["Status Label"] = grouped["Status"].apply(lambda s: translate_status(s, lang))
    status_order_localized = [translate_status(s, lang) for s in STATUS_ORDER]
    color_map = {translate_status(s, lang): STATUS_COLORS.get(s, "#64748B") for s in STATUS_ORDER}

    fig = px.bar(
        grouped,
        x="Officer Level",
        y="Count",
        color="Status Label",
        category_orders={"Officer Level": LEVEL_ORDER, "Status Label": status_order_localized},
        color_discrete_map=color_map,
        barmode="stack",
    )
    title = (
        "अधिकारी स्तर (L1–L4) के अनुसार शिकायत स्थिति"
        if lang == "hi"
        else "Workload & Status Across Escalation Tiers (L1–L4)"
    )
    fig = _style_fig(fig, title, height=390, margin=dict(l=16, r=16, t=50, b=80))
    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
            title=None,
            font=dict(size=11),
        ),
        xaxis_title="वर्तमान अधिकारी स्तर" if lang == "hi" else "Current Officer Level",
        yaxis_title="शिकायतें" if lang == "hi" else "Complaints",
    )
    return fig


def chart_intake_trend(
    df: pd.DataFrame,
    freq: str = "W",
    lang: str = "en",
    chart_style: str = "combo",
) -> go.Figure:
    trend_df = df.dropna(subset=["Complaint Date Parsed"]).copy()
    default_title = "शिकायत आवक प्रवृत्ति" if lang == "hi" else "Complaint Intake Trend"
    if trend_df.empty:
        return _style_fig(go.Figure(), default_title, height=410)

    trend_df["Period"] = (
        trend_df["Complaint Date Parsed"]
        .dt.to_period(freq)
        .apply(lambda p: p.start_time)
    )

    piv = trend_df.pivot_table(
        index="Period",
        columns="Status",
        values="Token Number",
        aggfunc="count",
        fill_value=0,
    )
    for s in STATUS_ORDER:
        if s not in piv.columns:
            piv[s] = 0
    piv["Total"] = piv.sum(axis=1)
    piv = piv.sort_index()

    fig = go.Figure()
    total_label = t("total_inflow", lang)

    if chart_style == "line":
        # Multi-line series with markers
        for s in STATUS_ORDER:
            st_loc = translate_status(s, lang)
            color = STATUS_COLORS.get(s, "#64748B")
            fig.add_trace(
                go.Scatter(
                    x=piv.index,
                    y=piv[s],
                    name=st_loc,
                    mode="lines+markers",
                    line=dict(color=color, width=2.4),
                    marker=dict(size=5),
                    hovertemplate=f"<b>{st_loc}</b>: %{{y:,}}<extra></extra>",
                )
            )
        fig.add_trace(
            go.Scatter(
                x=piv.index,
                y=piv["Total"],
                name=total_label,
                mode="lines+markers",
                line=dict(color="#0F172A", width=3, dash="dash"),
                marker=dict(size=6, symbol="diamond"),
                hovertemplate=f"<b>{total_label}</b>: %{{y:,}}<extra></extra>",
            )
        )
    else:
        # Combo: Stacked Bar Chart with Total Trend Line
        for s in STATUS_ORDER:
            st_loc = translate_status(s, lang)
            color = STATUS_COLORS.get(s, "#64748B")
            fig.add_trace(
                go.Bar(
                    x=piv.index,
                    y=piv[s],
                    name=st_loc,
                    marker_color=color,
                    hovertemplate=f"<b>{st_loc}</b>: %{{y:,}}<extra></extra>",
                )
            )
        # Total line with markers on top
        fig.add_trace(
            go.Scatter(
                x=piv.index,
                y=piv["Total"],
                name=total_label,
                mode="lines+markers",
                line=dict(color="#0F172A", width=2.8),
                marker=dict(
                    size=6,
                    color="#0F172A",
                    line=dict(width=1, color="#FFFFFF"),
                    symbol="circle",
                ),
                hovertemplate=f"<b>{total_label}</b>: %{{y:,}}<extra></extra>",
            )
        )
        fig.update_layout(barmode="stack")

    if lang == "hi":
        freq_txt = "साप्ताहिक" if freq == "W" else "दैनिक"
        title = f"{freq_txt} शिकायत आवक (बार एवं कुल प्रवृत्ति रेखा)"
    else:
        freq_txt = "Weekly" if freq == "W" else "Daily"
        title = f"{freq_txt} Complaint Intake (Bar Breakdown & Total Trend Line)"

    fig = _style_fig(fig, title, height=410, margin=dict(l=16, r=16, t=50, b=85))
    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
            title=None,
            font=dict(size=11),
        ),
        xaxis_title="शिकायत तिथि" if lang == "hi" else "Complaint Date",
        yaxis_title="दर्ज शिकायतें" if lang == "hi" else "Complaints Registered",
    )
    return fig


def chart_monthly_feedback_trend(
    df: pd.DataFrame,
    freq: str = "M",
    bar_mode: str = "overlay",
    lang: str = "en",
) -> go.Figure:
    """Executive Dual-Axis Combo Chart: Intake Volume vs. Positive Feedback & Special Closed Rates.

    Mirrors leadership review format showing Total Complaints, Special Closed counts,
    and the trends of Positive Feedback Rate % and Special Closed Rate % among disposed cases.
    """
    trend_df = df.dropna(subset=["Complaint Date Parsed"]).copy()
    if lang == "hi":
        freq_title = "मासिक" if freq == "M" else "साप्ताहिक"
        default_title = f"{freq_title}, Special Closed, Positive Feedback दर एवं Special Closed दर"
    else:
        freq_title = "Monthly" if freq == "M" else "Weekly"
        default_title = f"{freq_title} Intake, Special Closed, Positive Feedback Rate & Special Closed Rate"

    if trend_df.empty:
        return _style_fig(go.Figure(), default_title, height=450)

    trend_df["Period"] = trend_df["Complaint Date Parsed"].dt.to_period(freq)

    grp = (
        trend_df.groupby("Period")
        .agg(
            Total=("Token Number", "count"),
            Pos=("Is Positive Closed", "sum"),
            Spec=("Is Special Closed", "sum"),
            Resolved=("Is Feedback Pending", "sum"),
            Pending=("Is Pending", "sum"),
        )
        .reset_index()
    )

    grp["Disposed"] = grp["Pos"] + grp["Spec"]
    grp["Pos_Rate"] = (grp["Pos"] / grp["Disposed"].replace(0, pd.NA) * 100).fillna(0.0).round(1)
    grp["Spec_Rate"] = (grp["Spec"] / grp["Disposed"].replace(0, pd.NA) * 100).fillna(0.0).round(1)
    grp = grp.sort_values("Period").reset_index(drop=True)

    month_hi = {
        1: "जनवरी", 2: "फ़रवरी", 3: "मार्च", 4: "अप्रैल", 5: "मई", 6: "जून",
        7: "जुलाई", 8: "अगस्त", 9: "सितंबर", 10: "अक्टूबर", 11: "नवंबर", 12: "दिसंबर"
    }

    if freq == "M":
        if lang == "hi":
            grp["Label"] = grp["Period"].apply(lambda p: f"{month_hi.get(p.month, str(p.month))}")
        else:
            grp["Label"] = grp["Period"].apply(lambda p: p.strftime("%b %Y"))
    else:
        if lang == "hi":
            grp["Label"] = grp["Period"].apply(lambda p: f"सप्ताह {p.start_time.strftime('%d %b')}")
        else:
            grp["Label"] = grp["Period"].apply(lambda p: f"Wk {p.start_time.strftime('%d %b')}")

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    label_received = "प्राप्त शिकायतें" if lang == "hi" else "Total Inflow"
    label_special = "Special Closed"
    label_pos_rate = "Positive Feedback दर (निराकृत में %)" if lang == "hi" else "Positive Feedback Rate (% of Disposed)"
    label_spec_rate = "Special Closed दर (निराकृत में %)" if lang == "hi" else "Special Closed Rate (% of Disposed)"

    is_overlay = bar_mode == "overlay"
    width_outer = 0.52 if is_overlay else None
    width_inner = 0.32 if is_overlay else None

    # Hover data packing
    customdata = grp[["Total", "Disposed", "Pos", "Pos_Rate", "Spec", "Spec_Rate", "Pending"]].values

    hovertemplate_base = (
        "<b>%{x}</b><br>"
        + ("📥 प्राप्त शिकायतें: <b>%{customdata[0]:,}</b><br>" if lang == "hi" else "📥 Total Inflow: <b>%{customdata[0]:,}</b><br>")
        + ("✅ कुल निराकृत: <b>%{customdata[1]:,}</b><br>" if lang == "hi" else "✅ Total Disposed: <b>%{customdata[1]:,}</b><br>")
        + ("🟢 Positive Feedback: <b>%{customdata[2]:,} (%{customdata[3]:.1f}%)</b><br>" if lang == "hi" else "🟢 Positive Feedback: <b>%{customdata[2]:,} (%{customdata[3]:.1f}%)</b><br>")
        + ("🟣 Special Closed: <b>%{customdata[4]:,} (%{customdata[5]:.1f}%)</b><br>" if lang == "hi" else "🟣 Special Closed: <b>%{customdata[4]:,} (%{customdata[5]:.1f}%)</b><br>")
        + ("⏳ सक्रिय लंबित: <b>%{customdata[6]:,}</b><extra></extra>" if lang == "hi" else "⏳ Active Pending: <b>%{customdata[6]:,}</b><extra></extra>")
    )

    # Trace 1: Total Received Complaints Bar
    fig.add_trace(
        go.Bar(
            x=grp["Label"],
            y=grp["Total"],
            name=label_received,
            marker_color="#93C5FD",
            marker_line=dict(color="#3B82F6", width=1.2),
            opacity=0.65 if is_overlay else 0.85,
            width=width_outer,
            text=[f"{int(v):,}" for v in grp["Total"]],
            textposition="outside",
            cliponaxis=False,
            customdata=customdata,
            hovertemplate=hovertemplate_base,
        ),
        secondary_y=False,
    )

    # Trace 2: Special Closed Bar
    fig.add_trace(
        go.Bar(
            x=grp["Label"],
            y=grp["Spec"],
            name=label_special,
            marker_color="#C2410C",
            marker_line=dict(color="#9A3412", width=1),
            width=width_inner,
            text=[f"{int(v):,}" for v in grp["Spec"]],
            textposition="inside" if is_overlay else "outside",
            textfont=dict(color="#FFFFFF" if is_overlay else "#C2410C", size=11, family="Inter, sans-serif"),
            customdata=customdata,
            hovertemplate=hovertemplate_base,
        ),
        secondary_y=False,
    )

    # Trace 3: Positive Feedback Rate Line
    fig.add_trace(
        go.Scatter(
            x=grp["Label"],
            y=grp["Pos_Rate"],
            name=label_pos_rate,
            mode="lines+markers+text",
            line=dict(color="#15803D", width=3.4),
            marker=dict(size=9, color="#15803D", symbol="circle", line=dict(color="#FFFFFF", width=1.5)),
            text=[f"{v:.0f}%" for v in grp["Pos_Rate"]],
            textposition="top center",
            textfont=dict(color="#15803D", size=11, family="Inter, sans-serif"),
            customdata=customdata,
            hovertemplate=hovertemplate_base,
        ),
        secondary_y=True,
    )

    # Trace 4: Special Closed Rate Line
    fig.add_trace(
        go.Scatter(
            x=grp["Label"],
            y=grp["Spec_Rate"],
            name=label_spec_rate,
            mode="lines+markers+text",
            line=dict(color="#991B1B", width=2.8, dash="dash"),
            marker=dict(size=8, color="#991B1B", symbol="diamond", line=dict(color="#FFFFFF", width=1.5)),
            text=[f"{v:.0f}%" for v in grp["Spec_Rate"]],
            textposition="bottom center",
            textfont=dict(color="#991B1B", size=11, family="Inter, sans-serif"),
            customdata=customdata,
            hovertemplate=hovertemplate_base,
        ),
        secondary_y=True,
    )

    fig = _style_fig(fig, default_title, height=450, margin=dict(l=16, r=16, t=55, b=90))

    fig.update_layout(
        barmode="overlay" if is_overlay else "group",
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
            title=None,
            font=dict(size=11),
        ),
    )

    y_max = grp["Total"].max() if len(grp) else 100
    fig.update_yaxes(
        title_text="शिकायत संख्या (Volume)" if lang == "hi" else "Complaints Volume",
        range=[0, y_max * 1.35],
        secondary_y=False,
        showgrid=True,
        gridcolor="#F1F5F9",
    )
    fig.update_yaxes(
        title_text="दर प्रतिशत (%)" if lang == "hi" else "Rate % (of Disposed)",
        range=[0, 115],
        ticksuffix="%",
        secondary_y=True,
        showgrid=False,
    )
    return fig


def chart_top_schemes(df: pd.DataFrame, metric_mode: str = "Total Volume", top_n: int = 10, lang: str = "en") -> go.Figure:
    work = df.copy()
    if metric_mode in ["Pending Backlog", "लंबित संख्या"]:
        work = work[work["Is Pending"]]

    if lang == "hi":
        mode_txt = "लंबित संख्या" if "Pending" in metric_mode or "लंबित" in metric_mode else "कुल आवक"
        def_title = f"शीर्ष {top_n} योजनाएं — {mode_txt}"
    else:
        def_title = f"Top {top_n} Grievance Schemes — {metric_mode}"

    if work.empty:
        return _style_fig(go.Figure(), def_title, height=450)

    top_schemes = work["Scheme Base"].value_counts().head(top_n).index.tolist()
    sub = work[work["Scheme Base"].isin(top_schemes)].copy()
    sub["Area Label"] = sub["Area Type"].apply(lambda a: translate_area(a, lang))
    sub["Scheme Display"] = sub["Scheme Base"].apply(lambda s: truncate_label(s, 32))

    scheme_display_map = {s: truncate_label(s, 32) for s in top_schemes}
    order_desc_single = [scheme_display_map[s] for s in top_schemes[::-1]]

    grouped = (
        sub.groupby(["Scheme Base", "Scheme Display", "Area Label"])
        .size()
        .reset_index(name="Count")
    )

    area_order_loc = [translate_area(a, lang) for a in ["Rural", "Urban", "State / Institutional"]]
    area_color_map = {
        translate_area(a, lang): AREA_COLORS.get(a, "#64748B")
        for a in ["Rural", "Urban", "State / Institutional"]
    }

    fig = px.bar(
        grouped,
        x="Count",
        y="Scheme Display",
        color="Area Label",
        orientation="h",
        category_orders={"Scheme Display": order_desc_single, "Area Label": area_order_loc},
        color_discrete_map=area_color_map,
        custom_data=["Scheme Base"],
        barmode="stack",
    )
    fig.update_traces(
        hovertemplate="<b>%{customdata[0]}</b><br>%{data.name}: %{x:,}<extra></extra>"
    )
    fig = _style_fig(fig, def_title, height=470, margin=dict(l=20, r=20, t=50, b=70))
    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.16,
            xanchor="center",
            x=0.5,
            title=None,
            font=dict(size=11),
        ),
        xaxis_title="शिकायतें" if lang == "hi" else "Complaints",
        yaxis_title=None,
    )
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


CHHATTISGARH_DISTRICTS_GEO: dict[str, tuple[float, float, str, str]] = {
    "BALOD": (20.7300, 81.2000, "Durg Division", "दुर्ग संभाग"),
    "BALODABAZAR-BHATAPARA": (21.6599, 82.1648, "Raipur Division", "रायपुर संभाग"),
    "BALRAMPUR-RAMANUJGANJ": (23.6167, 83.6167, "Surguja Division", "सरगुजा संभाग"),
    "BASTAR": (19.0748, 82.0315, "Bastar Division", "बस्तर संभाग"),
    "BEMETARA": (21.7000, 81.5400, "Durg Division", "दुर्ग संभाग"),
    "BIJAPUR": (18.7909, 80.8167, "Bastar Division", "बस्तर संभाग"),
    "BILASPUR": (22.0797, 82.1409, "Bilaspur Division", "बिलासपुर संभाग"),
    "DANTEWADA": (18.8967, 81.3500, "Bastar Division", "बस्तर संभाग"),
    "DHAMTARI": (20.7072, 81.5498, "Raipur Division", "रायपुर संभाग"),
    "DURG": (21.1904, 81.2849, "Durg Division", "दुर्ग संभाग"),
    "GARIYABAND": (20.9575, 82.0667, "Raipur Division", "रायपुर संभाग"),
    "GAURELA-PENDRA-MARWAHI": (22.7500, 81.9167, "Bilaspur Division", "बिलासपुर संभाग"),
    "JANJGIR-CHAMPA": (22.0075, 82.5714, "Bilaspur Division", "बिलासपुर संभाग"),
    "JASHPUR": (22.8833, 84.1333, "Surguja Division", "सरगुजा संभाग"),
    "KABIRDHAM": (22.0167, 81.2500, "Durg Division", "दुर्ग संभाग"),
    "KANKER": (20.2719, 81.4932, "Bastar Division", "बस्तर संभाग"),
    "KHAIRAGARH-CHHUIKHADAN-GANDAI": (21.4167, 80.9833, "Durg Division", "दुर्ग संभाग"),
    "KONDAGAON": (19.5986, 81.6703, "Bastar Division", "बस्तर संभाग"),
    "KORBA": (22.3595, 82.7501, "Bilaspur Division", "बिलासपुर संभाग"),
    "KORIYA": (23.2500, 82.5500, "Surguja Division", "सरगुजा संभाग"),
    "MAHASAMUND": (21.1084, 82.0967, "Raipur Division", "रायपुर संभाग"),
    "MANENDRAGARH-CHIRMIRI-BHARATPUR": (23.2167, 82.2000, "Surguja Division", "सरगुजा संभाग"),
    "MOHLA-MANPUR-AMBAGARH CHOWKI": (20.6667, 80.7500, "Durg Division", "दुर्ग संभाग"),
    "MUNGELI": (22.0667, 81.6833, "Bilaspur Division", "बिलासपुर संभाग"),
    "NARAYANPUR": (19.7167, 81.2500, "Bastar Division", "बस्तर संभाग"),
    "RAIGARH": (21.8974, 83.3950, "Bilaspur Division", "बिलासपुर संभाग"),
    "RAIPUR": (21.2514, 81.6296, "Raipur Division", "रायपुर संभाग"),
    "RAJNANDGAON": (21.1000, 81.0333, "Durg Division", "दुर्ग संभाग"),
    "SAKTI": (22.0250, 82.9600, "Bilaspur Division", "बिलासपुर संभाग"),
    "SARANGARH-BILAIGARH": (21.5850, 83.0800, "Bilaspur Division", "बिलासपुर संभाग"),
    "SUKMA": (18.3975, 81.6667, "Bastar Division", "बस्तर संभाग"),
    "SURAJPUR": (23.2200, 82.8600, "Surguja Division", "सरगुजा संभाग"),
    "SURGUJA": (23.1197, 83.1979, "Surguja Division", "सरगुजा संभाग"),
}


def _extract_rings(geom: dict) -> list[list[tuple[float, float]]]:
    gtype = geom.get("type", "")
    coords = geom.get("coordinates", [])
    rings: list[list[tuple[float, float]]] = []
    if gtype == "Polygon":
        for ring in coords:
            rings.append([(c[0], c[1]) for c in ring])
    elif gtype == "MultiPolygon":
        for poly in coords:
            for ring in poly:
                rings.append([(c[0], c[1]) for c in ring])
    return rings


def chart_chhattisgarh_state_map(
    dist_df: pd.DataFrame,
    metric: str = "Pending",
    lang: str = "en",
    selected_district: str | None = None,
) -> go.Figure:
    title = (
        "🗺️ छत्तीसगढ़ राज्य सीमा एवं जिलावार शिकायत स्थिति मानचित्र"
        if lang == "hi"
        else "🗺️ Chhattisgarh State Boundary & District Status Map"
    )
    if dist_df.empty:
        return _style_fig(go.Figure(), title, height=580)

    work = dist_df.copy()
    div_idx = 3 if lang == "hi" else 2
    work["lat"] = work["District"].map(lambda d: CHHATTISGARH_DISTRICTS_GEO.get(d, (21.27, 82.0, "", ""))[0])
    work["lon"] = work["District"].map(lambda d: CHHATTISGARH_DISTRICTS_GEO.get(d, (21.27, 82.0, "", ""))[1])
    work["Division"] = work["District"].map(lambda d: CHHATTISGARH_DISTRICTS_GEO.get(d, (21.27, 82.0, "", ""))[div_idx])

    scale = (
        "Greens"
        if ("Positive" in metric or "Disposal" in metric)
        else "Purples"
        if ("Special" in metric)
        else "Reds"
        if ("Breach" in metric or "Pending" in metric)
        else "Blues"
    )

    data_dir = Path(__file__).parent / "data"
    dist_geo_path = data_dir / "chhattisgarh_actual_33_districts.geojson"
    state_geo_path = data_dir / "chhattisgarh_actual_state_boundary.geojson"

    fig = go.Figure()

    has_geojson = dist_geo_path.exists() and state_geo_path.exists()

    if has_geojson:
        try:
            with open(dist_geo_path, "r", encoding="utf-8") as f:
                cg_geo = json.load(f)
            with open(state_geo_path, "r", encoding="utf-8") as f:
                state_geo = json.load(f)

            metric_label = (
                ("संतुष्ट निराकरण दर %" if lang == "hi" else "Positive Feedback %")
                if "Positive" in metric
                else ("विशेष निराकरण दर %" if lang == "hi" else "Special Closed %")
                if "Special" in metric
                else ("लंबित शिकायतें" if lang == "hi" else "Pending Backlog")
                if "Pending" in metric
                else ("समय-सीमा पार" if lang == "hi" else "SLA Breached")
                if "Breach" in metric
                else ("कुल शिकायतें" if lang == "hi" else "Total Complaints")
                if "Total" in metric
                else metric
            )

            # 1. Actual District Boundaries Layer
            fig.add_trace(
                go.Choroplethmap(
                    geojson=cg_geo,
                    locations=work["District"],
                    z=work[metric],
                    colorscale=scale,
                    featureidkey="id",
                    customdata=work[["District"]].values,
                    marker_opacity=0.40,
                    marker_line_width=1.0,
                    marker_line_color="#475569",
                    hovertemplate="<b>%{location}</b><br>"
                    + f"{metric_label}: "
                    + "%{z:,}<extra></extra>",
                    colorbar=dict(
                        title=dict(text=metric_label, font=dict(size=11, color="#000000")),
                        len=0.6,
                        y=0.5,
                        thickness=14,
                    ),
                    name="District Boundaries",
                )
            )

            # 2. Actual Outer Boundary of Chhattisgarh State (Thinner, sharp black line)
            state_geom = state_geo["features"][0]["geometry"]
            if state_geom["type"] == "LineString":
                coords_list = [state_geom["coordinates"]]
            else:
                coords_list = state_geom["coordinates"]

            for sc in coords_list:
                lons = [c[0] for c in sc]
                lats = [c[1] for c in sc]
                fig.add_trace(
                    go.Scattermap(
                        lon=lons,
                        lat=lats,
                        mode="lines",
                        line=dict(width=2.5, color="#000000"),
                        name="Chhattisgarh State Boundary",
                        hoverinfo="none",
                        showlegend=False,
                    )
                )

            # 3. If a district is touched / selected: Draw its actual boundary with a clean, thinner black line
            if selected_district:
                sel_clean = str(selected_district).strip().upper()
                sel_feat = next((f for f in cg_geo["features"] if f["id"].upper() == sel_clean), None)
                if sel_feat:
                    rings = _extract_rings(sel_feat["geometry"])
                    for ring_idx, ring in enumerate(rings):
                        r_lons = [pt[0] for pt in ring]
                        r_lats = [pt[1] for pt in ring]
                        fig.add_trace(
                            go.Scattermap(
                                lon=r_lons,
                                lat=r_lats,
                                mode="lines",
                                line=dict(width=2.8, color="#000000"),
                                name=f"{selected_district} Boundary",
                                hoverinfo="none",
                                showlegend=False,
                            )
                        )

            # 4. Interactive District Bubbles & Labels
            max_tot = max(work["Total"].max(), 1)
            sizes = work["Total"] / max_tot * 24 + 11

            fig.add_trace(
                go.Scattermap(
                    lon=work["lon"],
                    lat=work["lat"],
                    mode="markers+text",
                    text=work["District"],
                    textposition="top center",
                    textfont=dict(size=10, color="#000000", family="Inter, 'Noto Sans Devanagari', sans-serif"),
                    marker=dict(
                        size=sizes,
                        color=work[metric],
                        colorscale=scale,
                        opacity=0.90,
                    ),
                    customdata=work[
                        ["District", "Division", "Total", "Pending", "SLA Breached", "Positive Rate %", "Disposal %"]
                    ].values,
                    hovertemplate="<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                    + ("कुल दर्ज: %{customdata[2]:,}<br>" if lang == "hi" else "Total Grievances: %{customdata[2]:,}<br>")
                    + ("लंबित बैकलाग: %{customdata[3]:,}<br>" if lang == "hi" else "Pending Backlog: %{customdata[3]:,}<br>")
                    + ("समय-सीमा पार: %{customdata[4]:,}<br>" if lang == "hi" else "SLA Breached: %{customdata[4]:,}<br>")
                    + ("संतुष्ट दर: %{customdata[5]:.1f}%<br>" if lang == "hi" else "Positive Closure: %{customdata[5]:.1f}%<br>")
                    + ("निराकरण दर: %{customdata[6]:.1f}%<extra></extra>" if lang == "hi" else "Disposal Rate: %{customdata[6]:.1f}%<extra></extra>"),
                    name="Districts",
                    showlegend=False,
                )
            )

            # Highlight selected district centroid marker if selected
            if selected_district:
                sel_row = work[work["District"] == selected_district]
                if not sel_row.empty:
                    fig.add_trace(
                        go.Scattermap(
                            lon=sel_row["lon"],
                            lat=sel_row["lat"],
                            mode="markers",
                            marker=dict(size=22, color="#000000", symbol="circle"),
                            hoverinfo="none",
                            showlegend=False,
                        )
                    )

            fig.update_layout(
                map=dict(
                    style="open-street-map",
                    center=dict(lat=21.25, lon=82.15),
                    zoom=5.7,
                ),
                margin=dict(l=10, r=10, t=52, b=20),
                title=dict(
                    text=title,
                    font=dict(size=14, color="#000000"),
                    x=0.0,
                    y=0.98,
                    xanchor="left",
                    yanchor="top",
                ),
                height=600,
                paper_bgcolor="rgba(0,0,0,0)",
            )
            return fig
        except Exception:
            pass

    # Fallback
    fig = px.scatter_map(
        work,
        lat="lat",
        lon="lon",
        size="Total",
        color=metric,
        hover_name="District",
        color_continuous_scale=scale,
        size_max=32,
        zoom=5.6,
        center={"lat": 21.25, "lon": 82.15},
        map_style="open-street-map",
    )
    fig.update_layout(
        margin=dict(l=10, r=10, t=52, b=20),
        title=dict(
            text=title,
            font=dict(size=14, color="#000000"),
            x=0.0,
            y=0.98,
            xanchor="left",
            yanchor="top",
        ),
        height=590,
    )
    return fig


def chart_district_ranking(
    dist_df: pd.DataFrame, metric: str, ascending: bool = False, top_n: int = 15, lang: str = "en"
) -> go.Figure:
    title = (
        f"शीर्ष {top_n} जिले ({metric})"
        if lang == "hi"
        else f"Top {top_n} Districts by {metric}"
    )
    if dist_df.empty:
        return _style_fig(go.Figure(), title, height=500)

    ranked = dist_df.sort_values(metric, ascending=ascending).head(top_n)
    ranked = ranked.iloc[::-1]

    color = "#1E3A8A"
    if "Pending" in metric or "Breach" in metric or "Age" in metric or "लंबित" in metric or "पार" in metric:
        color = "#991B1B"
    elif "Positive" in metric or "Disposal" in metric or "संतुष्ट" in metric or "निराकरण" in metric:
        color = "#15803D"
    elif "Special" in metric or "विशेष" in metric:
        color = "#334155"

    is_pct = "%" in metric
    text_vals = [f"{v:.1f}%" if is_pct else f"{int(v):,}" for v in ranked[metric]]

    fig = go.Figure(
        go.Bar(
            x=ranked[metric],
            y=ranked["District"],
            orientation="h",
            marker_color=color,
            text=text_vals,
            textposition="outside",
            cliponaxis=False,
        )
    )
    fig = _style_fig(fig, title, height=500, margin=dict(l=16, r=60, t=50, b=30))
    fig.update_xaxes(range=[0, ranked[metric].max() * 1.25 if ranked[metric].max() > 0 else 10])
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


def chart_pending_aging_by_level(pending_df: pd.DataFrame, lang: str = "en") -> go.Figure:
    title = (
        "लंबित शिकायतों का स्तरवार आयु (Aging) विश्लेषण"
        if lang == "hi"
        else "Pending Complaints Age Profile Across Escalation Levels"
    )
    if pending_df.empty:
        return _style_fig(go.Figure(), title, height=390)

    grouped = (
        pending_df.groupby(["Age Bucket", "Officer Level"], observed=False)
        .size()
        .reset_index(name="Count")
    )
    level_colors = {"L1": "#0284C7", "L2": "#475569", "L3": "#C2410C", "L4": "#991B1B"}
    fig = px.bar(
        grouped,
        x="Age Bucket",
        y="Count",
        color="Officer Level",
        category_orders={"Officer Level": LEVEL_ORDER},
        color_discrete_map=level_colors,
        barmode="stack",
    )
    fig = _style_fig(fig, title, height=390, margin=dict(l=16, r=16, t=50, b=80))
    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
            title=None,
            font=dict(size=11),
        ),
        xaxis_title="शिकायत दर्ज होने के बाद बीता समय" if lang == "hi" else "Age Since Complaint Registration",
        yaxis_title="लंबित शिकायतें" if lang == "hi" else "Pending Complaints",
    )
    return fig


def chart_sla_breach_heatmap(pending_df: pd.DataFrame, lang: str = "en") -> go.Figure:
    title = (
        "शीर्ष 15 जिले: समय-सीमा पार (SLA Breached) लंबित मामले (स्तरवार)"
        if lang == "hi"
        else "Top 15 Districts: SLA-Breached Pending Cases by Level"
    )
    breached = pending_df[pending_df["Is SLA Breached"]]
    if breached.empty:
        return _style_fig(go.Figure(), title, height=450)

    piv = (
        breached.pivot_table(
            index="District",
            columns="Officer Level",
            values="Token Number",
            aggfunc="count",
            fill_value=0,
        )
        .reindex(columns=LEVEL_ORDER, fill_value=0)
    )
    piv["Total"] = piv.sum(axis=1)
    piv = piv.sort_values("Total", ascending=False).head(15).drop(columns=["Total"])

    fig = px.imshow(
        piv,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="Reds",
    )
    fig = _style_fig(fig, title, height=450, margin=dict(l=16, r=16, t=50, b=30))
    fig.update_layout(
        xaxis_title="अधिकारी स्तर" if lang == "hi" else "Officer Level",
        yaxis_title=None,
        coloraxis_showscale=False,
    )
    fig.update_yaxes(automargin=True)
    return fig


def chart_officer_bottleneck(pending_df: pd.DataFrame, level_filter: str = "All", top_n: int = 15, lang: str = "en") -> go.Figure:
    work = pending_df.copy()
    if level_filter not in ["All", "सभी"]:
        work = work[work["Officer Level"] == level_filter]
    level_txt = "सभी स्तर" if level_filter in ["All", "सभी"] and lang == "hi" else level_filter
    title = (
        f"लंबित कार्यभार अनुसार शीर्ष अधिकारी ({level_txt})"
        if lang == "hi"
        else f"Top Officers by Pending Workload ({level_filter})"
    )
    if work.empty:
        return _style_fig(go.Figure(), title, height=560)

    work["Officer Full"] = (
        work["Assigned Officer"] + " (" + work["Officer Level"] + " · " + work["District"] + ")"
    )
    work["Officer Display"] = work["Officer Full"].apply(lambda o: truncate_label(o, 36))
    work["SLA Label"] = work["SLA Status"].apply(lambda s: translate_sla(s, lang))

    top_officers_full = work["Officer Full"].value_counts().head(top_n).index.tolist()
    sub = work[work["Officer Full"].isin(top_officers_full)].copy()
    top_officers_display = [truncate_label(o, 36) for o in top_officers_full]

    grouped = (
        sub.groupby(["Officer Full", "Officer Display", "SLA Label"])
        .size()
        .reset_index(name="Count")
    )

    sla_order_loc = [translate_sla(s, lang) for s in ["SLA Breached", "Critical (<=3d left)", "Within SLA"]]
    sla_color_map = {
        translate_sla(s, lang): SLA_COLORS.get(s, "#64748B")
        for s in ["SLA Breached", "Critical (<=3d left)", "Within SLA"]
    }

    fig = px.bar(
        grouped,
        x="Count",
        y="Officer Display",
        color="SLA Label",
        orientation="h",
        category_orders={
            "Officer Display": top_officers_display[::-1],
            "SLA Label": sla_order_loc,
        },
        color_discrete_map=sla_color_map,
        custom_data=["Officer Full"],
        barmode="stack",
    )
    fig.update_traces(
        hovertemplate="<b>%{customdata[0]}</b><br>%{data.name}: %{x:,}<extra></extra>"
    )
    # 15 items * ~36px + margins = 580px
    chart_h = max(380, len(top_officers_full) * 38 + 90)
    fig = _style_fig(fig, title, height=chart_h, margin=dict(l=20, r=20, t=50, b=70))
    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.14,
            xanchor="center",
            x=0.5,
            title=None,
            font=dict(size=11),
        ),
        xaxis_title="लंबित शिकायतें" if lang == "hi" else "Pending Complaints",
        yaxis_title=None,
    )
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig
