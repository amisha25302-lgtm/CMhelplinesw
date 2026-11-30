"""Bilingual dictionary (English / हिंदी) for CM Helpline Executive Dashboard."""

from __future__ import annotations

TRANSLATIONS: dict[str, dict[str, str]] = {
    "app_title": {
        "en": "🏛️ CM Helpline — Senior Leadership Grievance Command Center",
        "hi": "🏛️ मुख्यमंत्री जन शिकायत निवारण (CM Helpline) — उच्चाधिकारी डैशबोर्ड",
    },
    "app_subtitle_prefix": {
        "en": "Report Snapshot:",
        "hi": "रिपोर्ट स्नैपशॉट:",
    },
    "active_scope": {
        "en": "Active Scope:",
        "hi": "सक्रिय दायरा:",
    },
    "districts_covered": {
        "en": "Districts Covered:",
        "hi": "शामिल जिले:",
    },
    "schemes_covered": {
        "en": "Schemes:",
        "hi": "योजनाएं:",
    },
    "complaints": {
        "en": "Complaints",
        "hi": "शिकायतें",
    },
    "of": {
        "en": "of",
        "hi": "कुल में से",
    },
    # Sidebar
    "language_selector": {
        "en": "🌐 Language / भाषा",
        "hi": "🌐 Language / भाषा",
    },
    "data_source_header": {
        "en": "📂 Data Source",
        "hi": "📂 डेटा स्रोत",
    },
    "upload_label": {
        "en": "Upload updated Excel report (.xlsx)",
        "hi": "अद्यतन एक्सेल रिपोर्ट (.xlsx) अपलोड करें",
    },
    "upload_help": {
        "en": "Leave empty to use the built-in report in data/.",
        "hi": "डेटा फ़ोल्डर में मौजूद रिपोर्ट का उपयोग करने हेतु रिक्त छोड़ें।",
    },
    "loaded": {
        "en": "Loaded",
        "hi": "लोड किया गया",
    },
    "filters_header": {
        "en": "🎛️ Executive Filters",
        "hi": "🎛️ फ़िल्टर चयन",
    },
    "date_range": {
        "en": "Complaint Date Range",
        "hi": "शिकायत दिनांक सीमा",
    },
    "district": {
        "en": "District",
        "hi": "जिला",
    },
    "all_districts": {
        "en": "All 33 Districts",
        "hi": "सभी 33 जिले",
    },
    "officer_level": {
        "en": "Officer Level",
        "hi": "अधिकारी स्तर (Level)",
    },
    "all_levels": {
        "en": "All Levels (L1–L4)",
        "hi": "सभी स्तर (L1–L4)",
    },
    "complaint_status": {
        "en": "Complaint Status",
        "hi": "शिकायत की स्थिति",
    },
    "all_statuses": {
        "en": "All Statuses",
        "hi": "सभी स्थितियां",
    },
    "area_type": {
        "en": "Area Type",
        "hi": "क्षेत्र का प्रकार",
    },
    "all_areas": {
        "en": "All Areas",
        "hi": "सभी क्षेत्र",
    },
    "intake_channel": {
        "en": "Intake Channel",
        "hi": "प्राप्ति माध्यम (Channel)",
    },
    "all_channels": {
        "en": "All Channels",
        "hi": "सभी माध्यम",
    },
    "scheme_filter": {
        "en": "Scheme / Category",
        "hi": "योजना / श्रेणी",
    },
    "all_schemes": {
        "en": "All Schemes",
        "hi": "सभी योजनाएं",
    },
    "no_matching_records": {
        "en": "No complaints match the selected sidebar filters. Please broaden your selection.",
        "hi": "चयनित फ़िल्टर के अनुसार कोई शिकायत नहीं मिली। कृपया अपने फ़िल्टर को समायोजित करें।",
    },
    # KPI Labels
    "kpi_total": {
        "en": "Total Grievances",
        "hi": "कुल दर्ज शिकायतें",
    },
    "kpi_disposal": {
        "en": "Disposal Rate",
        "hi": "कुल निराकरण दर",
    },
    "kpi_positive_closure": {
        "en": "Positive Citizen Feedback",
        "hi": "संतुष्ट नागरिक निराकरण",
    },
    "kpi_positive_sub": {
        "en": "{pct:.1f}% verified satisfied via Call Center",
        "hi": "{pct:.1f}% मामलों में नागरिक संतुष्टि प्रमाणित",
    },
    "kpi_special_closed": {
        "en": "Special Closed / Negative",
        "hi": "विशेष निराकृत (असंतोष/प्रशासनिक)",
    },
    "kpi_special_sub": {
        "en": "{pct:.1f}% closed without positive feedback (Audit)",
        "hi": "कुल का {pct:.1f}% बिना संतुष्टि निस्तारित (समीक्षाधीन)",
    },
    "kpi_resolved_pending": {
        "en": "Resolved (Feedback Pending)",
        "hi": "निराकृत (पुष्टि प्रतीक्षित)",
    },
    "kpi_resolved_sub": {
        "en": "Action complete, verification call in queue ({pct:.1f}%)",
        "hi": "कार्यवाही पूर्ण, नागरिक सत्यापन कॉल प्रतीक्षित ({pct:.1f}%)",
    },
    "quality_audit_title": {
        "en": "Secretary's Feedback Quality & Disposal Audit",
        "hi": "सचिवीय निराकरण गुणवत्ता एवं नागरिक फीडबैक समीक्षा",
    },
    "quality_audit_ratio": {
        "en": "Disposal Quality Ratio: {sat_pct:.1f}% Positive Feedback vs. {spec_pct:.1f}% Special Closed",
        "hi": "निराकरण गुणवत्ता अनुपात: {sat_pct:.1f}% संतुष्ट नागरिक vs. {spec_pct:.1f}% विशेष निराकृत",
    },
    "kpi_awaiting_feedback": {
        "en": "Awaiting Feedback",
        "hi": "फीडबैक हेतु लंबित",
    },
    "kpi_pending_backlog": {
        "en": "Active Pending Backlog",
        "hi": "सक्रिय लंबित बैकलाग",
    },
    "kpi_sla_breached": {
        "en": "SLA / TAT Breached",
        "hi": "समय-सीमा (TAT) पार",
    },
    # Subtitles in KPIs
    "kpi_total_sub": {
        "en": "Call Center: {cc:,} · Web: {wp:,}",
        "hi": "कॉल सेंटर: {cc:,} · वेब पोर्टल: {wp:,}",
    },
    "kpi_disposal_sub": {
        "en": "Positive: {pos:,} ({pos_pct:.1f}%) · Special: {spec:,}",
        "hi": "संतुष्ट निराकरण: {pos:,} ({pos_pct:.1f}%) · विशेष निराकरण: {spec:,}",
    },
    "kpi_fb_sub": {
        "en": "{pct:.1f}% resolved, citizen feedback due",
        "hi": "{pct:.1f}% निराकृत, नागरिक पुष्टि प्रतीक्षित",
    },
    "kpi_pending_sub": {
        "en": "{pct:.1f}% of total · Avg age: {avg:.1f}d (Med {med:.0f}d)",
        "hi": "कुल का {pct:.1f}% · औसत अवधि: {avg:.1f} दिन (मध्यक {med:.0f} दिन)",
    },
    "kpi_breach_sub": {
        "en": "{pct:.1f}% of pending cases past level TAT",
        "hi": "लंबित मामलों का {pct:.1f}% निर्धारित समय-सीमा के पार",
    },
    # Tabs
    "tab_overview": {
        "en": "📊 Executive Overview",
        "hi": "📊 उच्चाधिकारी अवलोकन (Overview)",
    },
    "tab_district": {
        "en": "🗺️ District Performance",
        "hi": "🗺️ जिलावार प्रगति व समीक्षा",
    },
    "tab_officer": {
        "en": "👤 Officer Accountability (L1–L4)",
        "hi": "👤 अधिकारी जवाबदेही (L1–L4)",
    },
    "tab_sla": {
        "en": "⏱️ SLA Aging & Escalation Risk",
        "hi": "⏱️ समय-सीमा व अतिलंबित मामले",
    },
    "tab_schemes": {
        "en": "📑 Schemes & Case Explorer",
        "hi": "📑 योजना विश्लेषण व खोज (Case Explorer)",
    },
    # Brief box
    "brief_title": {
        "en": "📌 Executive Summary Brief",
        "hi": "📌 प्रमुख उच्चस्तरीय निष्कर्ष एवं सारांश",
    },
    # Tab 1
    "trend_granularity": {
        "en": "Trend Granularity",
        "hi": "प्रवृत्ति अंतराल",
    },
    "weekly": {
        "en": "Weekly",
        "hi": "साप्ताहिक",
    },
    "daily": {
        "en": "Daily",
        "hi": "दैनिक",
    },
    "chart_view_mode": {
        "en": "Chart Style",
        "hi": "चार्ट प्रकार",
    },
    "combo_bar_line": {
        "en": "Bar + Total Line",
        "hi": "बार + कुल रेखा",
    },
    "pure_line": {
        "en": "Line Chart",
        "hi": "लाइन चार्ट",
    },
    "total_inflow": {
        "en": "Total Intake",
        "hi": "कुल दर्ज शिकायतें",
    },
    "rank_schemes_by": {
        "en": "Rank Schemes By",
        "hi": "योजनाओं की रैंकिंग आधार",
    },
    "total_volume": {
        "en": "Total Volume",
        "hi": "कुल संख्या",
    },
    "pending_backlog": {
        "en": "Pending Backlog",
        "hi": "लंबित संख्या",
    },
    # Tab 2
    "district_metric_select": {
        "en": "District Leaderboard Metric",
        "hi": "जिला रैंकिंग मापदंड",
    },
    "lowest_first": {
        "en": "Show lowest / best first",
        "hi": "न्यूनतम मान पहले दिखाएं",
    },
    "map_color_metric": {
        "en": "Map Metric Color",
        "hi": "मानचित्र रंग संकेतक",
    },
    "district_spotlight": {
        "en": "🎯 District Status Spotlight",
        "hi": "🎯 चयनित जिला स्थिति अवलोकन",
    },
    "select_district_spotlight": {
        "en": "Point to / Select District for Full Status",
        "hi": "विस्तृत स्थिति हेतु जिला चुनें",
    },
    "district_scorecard_title": {
        "en": "📋 District-Wise Executive Scorecard",
        "hi": "📋 जिलावार प्रगति स्कोरकार्ड",
    },
    "download_scorecard": {
        "en": "⬇️ Download District Scorecard (CSV)",
        "hi": "⬇️ जिला स्कोरकार्ड डाउनलोड करें (CSV)",
    },
    # Tab 3
    "tier_summary_title": {
        "en": "🏛️ Tier-Wise Escalation & Resolution Summary (L1 → L4)",
        "hi": "🏛️ स्तरवार (L1 → L4) निराकरण व कार्यभार सारांश",
    },
    "filter_bottleneck_by_level": {
        "en": "Filter Officer Bottleneck Chart by Level",
        "hi": "अधिकारी स्तर के अनुसार फ़िल्टर करें",
    },
    "all": {
        "en": "All",
        "hi": "सभी",
    },
    "officer_directory_title": {
        "en": "👤 Officer-Level Accountability Directory",
        "hi": "👤 अधिकारीवार जवाबदेही एवं लंबित स्थिति सूची",
    },
    # Tab 4
    "no_overdue": {
        "en": "No pending or SLA-breached complaints in the current filter selection.",
        "hi": "वर्तमान फ़िल्टर में कोई भी मामला समय-सीमा से बाहर या लंबित नहीं है।",
    },
    "priority_queue_title": {
        "en": "🚨 Priority Action Queue — Most Overdue Pending Grievances",
        "hi": "🚨 सर्वोच्च प्राथमिकता सूची — अत्यधिक विलंबित एवं समय-सीमा पार शिकायतें",
    },
    "download_priority_queue": {
        "en": "⬇️ Download Full Pending & Overdue Queue (CSV)",
        "hi": "⬇️ पूर्ण अतिलंबित सूची डाउनलोड करें (CSV)",
    },
    # Tab 5
    "top12_schemes_chart_title": {
        "en": "Top 12 Schemes: Positive Closure vs. Special Closed vs. Pending (%)",
        "hi": "शीर्ष 12 योजनाएं: संतुष्ट निराकरण vs विशेष निराकरण vs लंबित (%)",
    },
    "area_split_title": {
        "en": "Rural vs. Urban vs. Institutional Split",
        "hi": "ग्रामीण बनाम शहरी बनाम संस्थागत वितरण",
    },
    "complete_scheme_summary": {
        "en": "📊 Complete Scheme Performance Summary",
        "hi": "📊 समस्त योजनाओं का प्रदर्शन विवरण",
    },
    "search_title": {
        "en": "🔍 Grievance Description & Token Search",
        "hi": "🔍 शिकायत विवरण व टोकन नंबर खोज",
    },
    "search_placeholder": {
        "en": "Search by Token Number, Officer Name, or Keyword in Description (Hindi / English)...",
        "hi": "टोकन नंबर, अधिकारी का नाम, या विवरण में कोई भी शब्द (हिंदी / अंग्रेज़ी) खोजें...",
    },
    "found_records": {
        "en": "Found {count:,} matching records.",
        "hi": "{count:,} संबंधित शिकायतें पाई गईं।",
    },
    "download_filtered": {
        "en": "⬇️ Export Filtered Complaints (CSV)",
        "hi": "⬇️ फ़िल्टर की गई शिकायतें डाउनलोड करें (CSV)",
    },
}

# Status translation mapping
STATUS_NAMES = {
    "Closed (Positive Feedback)": {
        "en": "Closed (Positive Feedback)",
        "hi": "निराकृत (संतुष्ट नागरिक)",
    },
    "Resolved (Feedback Pending)": {
        "en": "Resolved (Feedback Pending)",
        "hi": "निराकृत (नागरिक पुष्टि लंबित)",
    },
    "Special Closed": {
        "en": "Special Closed",
        "hi": "विशेष निराकृत (Special Closed)",
    },
    "Special Close Request Raised": {
        "en": "Special Close Request Raised",
        "hi": "विशेष निराकरण हेतु प्रेषित",
    },
    "Pending Complaints": {
        "en": "Pending Complaints",
        "hi": "लंबित शिकायतें",
    },
}

AREA_NAMES = {
    "Rural": {"en": "Rural", "hi": "ग्रामीण"},
    "Urban": {"en": "Urban", "hi": "शहरी"},
    "State / Institutional": {"en": "State / Institutional", "hi": "राज्य / संस्थागत"},
}

SLA_NAMES = {
    "SLA Breached": {"en": "SLA Breached", "hi": "समय-सीमा पार"},
    "Critical (<=3d left)": {"en": "Critical (<=3d left)", "hi": "अतिसंवेदनशील (<=3 दिन शेष)"},
    "Within SLA": {"en": "Within SLA", "hi": "समय-सीमा के भीतर"},
}


def t(key: str, lang: str = "en", **kwargs) -> str:
    """Retrieve localized string with format arguments."""
    entry = TRANSLATIONS.get(key, {})
    val = entry.get(lang, entry.get("en", key))
    if kwargs:
        return val.format(**kwargs)
    return val


def translate_status(status: str, lang: str = "en") -> str:
    return STATUS_NAMES.get(status, {}).get(lang, status)


def translate_area(area: str, lang: str = "en") -> str:
    return AREA_NAMES.get(area, {}).get(lang, area)


def translate_sla(sla: str, lang: str = "en") -> str:
    return SLA_NAMES.get(sla, {}).get(lang, sla)
