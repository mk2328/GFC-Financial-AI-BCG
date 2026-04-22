import pandas as pd

# ── Load CSV ───────────────────────────────────────────────────────────────
df = pd.read_csv('GFC_Financial_Data.csv', skiprows=3, thousands=',')
df = df[df['Company'].isin(['Microsoft', 'Tesla', 'Apple'])].reset_index(drop=True)

# ── Mappings ───────────────────────────────────────────────────────────────
metric_map = {
    "revenue":     "Total Revenue ($M)",
    "net income":  "Net Income ($M)",
    "assets":      "Total Assets ($M)",
    "liabilities": "Total Liabilities ($M)",
    "cash flow":   "CF from Operations ($M)",
}

METRIC_LABEL = {
    "revenue":     "Total Revenue",
    "net income":  "Net Income",
    "assets":      "Total Assets",
    "liabilities": "Total Liabilities",
    "cash flow":   "Cash Flow from Operations",
}

COMPANY_YEARS = {
    "microsoft": ["2022", "2023", "2024", "2025"],
    "tesla":     ["2022", "2023", "2024", "2025"],
    "apple":     ["2023", "2024", "2025"],
}

COMPANIES  = ["microsoft", "tesla", "apple"]
ALL_YEARS  = ["2022", "2023", "2024", "2025"]

COMPANY_COLORS = {
    "microsoft": {"bg": "rgba(0, 120, 212, 0.8)",   "border": "#0078d4"},
    "tesla":     {"bg": "rgba(204, 0, 0, 0.8)",     "border": "#cc0000"},
    "apple":     {"bg": "rgba(52, 52, 52, 0.8)",    "border": "#343434"},
}

FY_END = {
    "microsoft": "June 30",
    "tesla":     "December 31",
    "apple":     "late September",
}

# ── Helpers ────────────────────────────────────────────────────────────────
def get_value(company, metric_key, year):
    row = df[
        (df['Company'].str.lower() == company.lower()) &
        (df['Fiscal Year'] == f"FY{year}")
    ]
    if row.empty:
        return None
    try:
        return float(str(row.iloc[0][metric_map[metric_key]]).replace(',', ''))
    except:
        return None

def fmt(value):
    if value >= 1_000:
        return f"${value / 1_000:,.2f} billion"
    return f"${value:,.0f} million"

def pct_str(old, new):
    if old == 0:
        return "N/A"
    p = (new - old) / abs(old) * 100
    sign = "+" if p >= 0 else ""
    return f"{sign}{p:.1f}%"

def available_years(company):
    return COMPANY_YEARS.get(company.lower(), ALL_YEARS)

# ── Chart builders ─────────────────────────────────────────────────────────

def build_bar_chart(companies, metric, year, title):
    """Bar chart comparing companies for one metric in one year."""
    labels, data, colors, borders = [], [], [], []
    for c in companies:
        val = get_value(c, metric, year)
        if val is not None:
            labels.append(c.capitalize())
            data.append(round(val / 1000, 2))   # convert to billions
            colors.append(COMPANY_COLORS[c]["bg"])
            borders.append(COMPANY_COLORS[c]["border"])
    if not data:
        return None
    return {
        "type": "bar",
        "title": title,
        "yLabel": "USD (Billions)",
        "labels": labels,
        "datasets": [{
            "label": METRIC_LABEL[metric] + f" FY{year}",
            "data": data,
            "backgroundColor": colors,
            "borderColor": borders,
            "borderWidth": 2,
            "borderRadius": 6,
        }]
    }


def build_line_chart(company, metric, years, title):
    """Line chart showing one company's metric across multiple years."""
    labels, data = [], []
    for y in years:
        val = get_value(company, metric, y)
        if val is not None:
            labels.append(f"FY{y}")
            data.append(round(val / 1000, 2))
    if len(data) < 2:
        return None
    c = COMPANY_COLORS[company]
    return {
        "type": "line",
        "title": title,
        "yLabel": "USD (Billions)",
        "labels": labels,
        "datasets": [{
            "label": f"{company.capitalize()} — {METRIC_LABEL[metric]}",
            "data": data,
            "borderColor": c["border"],
            "backgroundColor": c["border"].replace(")", ", 0.1)").replace("rgb", "rgba") if "rgb" in c["border"] else c["bg"].replace("0.8", "0.1"),
            "pointBackgroundColor": c["border"],
            "pointRadius": 5,
            "pointHoverRadius": 7,
            "fill": True,
            "tension": 0.35,
            "borderWidth": 2.5,
        }]
    }


def build_multi_line_chart(companies, metric, title):
    """Line chart with multiple companies across all their available years."""
    all_years_set = set()
    for c in companies:
        all_years_set.update(available_years(c))
    sorted_years = sorted(all_years_set)
    labels = [f"FY{y}" for y in sorted_years]

    datasets = []
    for c in companies:
        data = []
        for y in sorted_years:
            val = get_value(c, metric, y)
            data.append(round(val / 1000, 2) if val is not None else None)
        col = COMPANY_COLORS[c]
        datasets.append({
            "label": c.capitalize(),
            "data": data,
            "borderColor": col["border"],
            "backgroundColor": col["bg"].replace("0.8", "0.15"),
            "pointBackgroundColor": col["border"],
            "pointRadius": 5,
            "pointHoverRadius": 7,
            "fill": False,
            "tension": 0.35,
            "borderWidth": 2.5,
            "spanGaps": True,
        })
    return {
        "type": "line",
        "title": title,
        "yLabel": "USD (Billions)",
        "labels": labels,
        "datasets": datasets,
    }


def build_doughnut_chart(companies, metric, year, title):
    """Doughnut chart showing metric share among companies in one year."""
    labels, data, colors = [], [], []
    for c in companies:
        val = get_value(c, metric, year)
        if val is not None:
            labels.append(c.capitalize())
            data.append(round(val / 1000, 2))
            colors.append(COMPANY_COLORS[c]["border"])
    if not data:
        return None
    return {
        "type": "doughnut",
        "title": title,
        "labels": labels,
        "datasets": [{
            "data": data,
            "backgroundColor": colors,
            "borderColor": "#ffffff",
            "borderWidth": 3,
            "hoverOffset": 8,
        }]
    }


def build_dashboard_charts(metric):
    """Returns all 3 chart types for the top dashboard panel."""
    charts = {}

    # 1. Bar — all companies latest year (2025 for MSFT/TSLA, 2025 for Apple)
    bar = build_bar_chart(COMPANIES, metric, "2025",
                          f"{METRIC_LABEL[metric]} — FY2025 Comparison")
    if bar:
        charts["bar"] = bar

    # 2. Line — all companies over time
    line = build_multi_line_chart(COMPANIES, metric,
                                  f"{METRIC_LABEL[metric]} — Historical Trend")
    if line:
        charts["line"] = line

    # 3. Doughnut — share in 2025
    donut = build_doughnut_chart(COMPANIES, metric, "2025",
                                 f"{METRIC_LABEL[metric]} Share — FY2025")
    if donut:
        charts["doughnut"] = donut

    return charts


# ── Main response function ─────────────────────────────────────────────────
def get_response(query):
    """Returns dict: { 'text': str, 'charts': list, 'dashboard': dict }"""
    q = query.lower().strip()
    charts = []       # charts for chat bubble
    dashboard = {}    # charts for dashboard panel

    # ── Greeting ───────────────────────────────────────────────────────────
    if any(w in q for w in ["hello", "hi ", "hey", "greetings",
                             "good morning", "good afternoon"]):
        return {
            "text": (
                "Hello! I'm the GFC Financial AI Assistant.\n"
                "Ask me about Apple, Microsoft, or Tesla — revenue, net income, "
                "assets, liabilities, or cash flow (FY2022–FY2025).\n"
                "I'll show you text answers AND charts!"
            ),
            "charts": [], "dashboard": {}
        }

    # ── Help ───────────────────────────────────────────────────────────────
    if "help" in q or "what can you" in q:
        return {
            "text": (
                "Here's what you can ask:\n"
                "• 'What was Apple's net income in 2024?' → text + bar chart\n"
                "• 'Did Microsoft's revenue increase?' → text + line chart\n"
                "• 'Compare Apple and Tesla revenue 2024' → text + bar + doughnut\n"
                "• 'Show all companies net income trend' → multi-line chart\n\n"
                "Years: Microsoft/Tesla FY2022–2025 | Apple FY2023–2025"
            ),
            "charts": [], "dashboard": {}
        }

    # ── Extract entities ───────────────────────────────────────────────────
    company  = next((c for c in COMPANIES if c in q), None)
    metric   = next((m for m in metric_map  if m in q), None)
    year     = next((y for y in ALL_YEARS   if y in q), None)
    label    = METRIC_LABEL.get(metric, "") if metric else ""

    # ── Validate ───────────────────────────────────────────────────────────
    if not company and not metric:
        return {
            "text": (
                "I'm not sure how to answer that. Can you try a different question?\n"
                "Example: 'What was Apple's revenue in 2024?'"
            ),
            "charts": [], "dashboard": {}
        }

    if not company:
        return {
            "text": (
                "Please specify a company — Apple, Microsoft, or Tesla.\n"
                "Example: 'What was Tesla's cash flow in 2023?'"
            ),
            "charts": [], "dashboard": {}
        }

    if not metric:
        return {
            "text": (
                f"Which metric for {company.capitalize()}?\n"
                "Options: revenue, net income, assets, liabilities, cash flow."
            ),
            "charts": [], "dashboard": {}
        }

    avail = available_years(company)

    # ── COMPARISON ─────────────────────────────────────────────────────────
    compare_kw = ["compare", "higher", "better", "vs", "versus",
                  "greater", "more", "whose", "which company",
                  "who had", "who has", "larger", "bigger"]
    if any(w in q for w in compare_kw):
        companies_found = [c for c in COMPANIES if c in q]
        if len(companies_found) >= 2:
            c1, c2 = companies_found[0], companies_found[1]
        else:
            c1 = company
            c2 = next((c for c in COMPANIES if c != c1), "microsoft")

        comp_list = [c1, c2]

        if not year:
            shared = [y for y in reversed(ALL_YEARS)
                      if y in available_years(c1) and y in available_years(c2)]
            year = shared[0] if shared else None
            if not year:
                return {"text": "No common year found for comparison.",
                        "charts": [], "dashboard": {}}
            year_note = f" (latest shared year FY{year})"
        else:
            year_note = ""
            for cx in [c1, c2]:
                if cx == "apple" and year == "2022":
                    return {"text": "Apple FY2022 data not available. Records start FY2023.",
                            "charts": [], "dashboard": {}}

        v1 = get_value(c1, metric, year)
        v2 = get_value(c2, metric, year)

        if v1 is None or v2 is None:
            return {"text": f"Missing data for comparison in FY{year}.",
                    "charts": [], "dashboard": {}}

        winner = c1 if v1 >= v2 else c2
        loser  = c2 if v1 >= v2 else c1
        diff   = abs(v1 - v2)
        pct    = abs((v1 - v2) / v2 * 100)

        text = (
            f"In FY{year}{year_note}, {c1.capitalize()}'s {label.lower()} was {fmt(v1)}, "
            f"while {c2.capitalize()}'s was {fmt(v2)}. "
            f"{winner.capitalize()} had the higher {label.lower()} — "
            f"outperforming {loser.capitalize()} by {fmt(diff)} ({pct:.1f}% more)."
        )

        # Charts for chat bubble
        bar = build_bar_chart(comp_list, metric, year,
                              f"{label} Comparison — FY{year}")
        if bar:
            charts.append(bar)

        donut = build_doughnut_chart(comp_list, metric, year,
                                     f"{label} Share — FY{year}")
        if donut:
            charts.append(donut)

        # Multi-line trend for both companies
        mline = build_multi_line_chart(comp_list, metric,
                                       f"{label} Historical Trend")
        if mline:
            charts.append(mline)

        dashboard = build_dashboard_charts(metric)
        return {"text": text, "charts": charts, "dashboard": dashboard}

    # ── TREND ──────────────────────────────────────────────────────────────
    trend_kw = ["increase", "decrease", "change", "grow", "grew",
                "fell", "fall", "trend", "year over year", "yoy",
                "improve", "decline", "drop", "rise", "went up", "went down",
                "show trend", "history", "historical", "over time", "all years",
                "graph", "visualize", "visualise", "chart", "plot", "show me",
                "display", "draw", "show graph", "show chart"]
    if any(w in q for w in trend_kw):
        if not year:
            year = avail[-1]

        prev_year = str(int(year) - 1)

        if year not in avail:
            return {"text": f"No data for {company.capitalize()} in FY{year}. Available: {', '.join(avail)}.",
                    "charts": [], "dashboard": {}}
        if prev_year not in avail:
            return {
                "text": (
                    f"Can't calculate trend for {company.capitalize()} in FY{year} — "
                    f"FY{prev_year} data not available."
                    f"{' Apple records start from FY2023.' if company == 'apple' and prev_year == '2022' else ''}"
                ),
                "charts": [], "dashboard": {}
            }

        curr = get_value(company, metric, year)
        prev = get_value(company, metric, prev_year)

        if curr is None or prev is None:
            return {"text": f"Insufficient data for trend analysis.",
                    "charts": [], "dashboard": {}}

        diff   = curr - prev
        pct    = pct_str(prev, curr)
        action = "increased" if diff >= 0 else "decreased"
        context = (
            f"This represents a growth of {fmt(abs(diff))} ({pct}), "
            f"reflecting a positive financial trajectory for {company.capitalize()} in FY{year}."
            if diff >= 0 else
            f"This reflects a decline of {fmt(abs(diff))} ({pct}), "
            f"indicating headwinds in {company.capitalize()}'s performance during FY{year}."
        )

        text = (
            f"{company.capitalize()}'s {label.lower()} {action} from {fmt(prev)} "
            f"in FY{prev_year} to {fmt(curr)} in FY{year} ({pct}). {context}"
        )

        # Line chart across all available years
        line = build_line_chart(company, metric, avail,
                                f"{company.capitalize()} — {label} Trend")
        if line:
            charts.append(line)

        # Bar chart for prev vs current year
        bar = build_bar_chart([company], metric, year,
                              f"{company.capitalize()} {label} — FY{year}")
        # Override to show two years side by side
        labels, data = [], []
        for y in [prev_year, year]:
            v = get_value(company, metric, y)
            if v:
                labels.append(f"FY{y}")
                data.append(round(v / 1000, 2))
        if len(data) == 2:
            c = COMPANY_COLORS[company]
            charts.append({
                "type": "bar",
                "title": f"{company.capitalize()} {label} — FY{prev_year} vs FY{year}",
                "yLabel": "USD (Billions)",
                "labels": labels,
                "datasets": [{
                    "label": label,
                    "data": data,
                    "backgroundColor": [c["bg"].replace("0.8", "0.4"), c["bg"]],
                    "borderColor": [c["border"], c["border"]],
                    "borderWidth": 2,
                    "borderRadius": 6,
                }]
            })

        dashboard = build_dashboard_charts(metric)
        return {"text": text, "charts": charts, "dashboard": dashboard}

    # ── STANDARD LOOKUP ────────────────────────────────────────────────────
    if not year:
        year = avail[-1]

    if company == "apple" and year == "2022":
        return {
            "text": "Apple FY2022 data not available. Records start from FY2023.",
            "charts": [], "dashboard": {}
        }

    if year not in avail:
        return {
            "text": (f"No data for {company.capitalize()} in FY{year}. "
                     f"Available: {', '.join(avail)}."),
            "charts": [], "dashboard": {}
        }

    val = get_value(company, metric, year)
    if val is None:
        return {
            "text": f"Sorry, no {label.lower()} data for {company.capitalize()} in FY{year}.",
            "charts": [], "dashboard": {}
        }

    prev_year = str(int(year) - 1)
    prev_val  = get_value(company, metric, prev_year) if prev_year in avail else None

    if prev_val is not None:
        diff  = val - prev_val
        pct   = pct_str(prev_val, val)
        trend = "an increase" if diff >= 0 else "a decrease"
        text = (
            f"The {label.lower()} for {company.capitalize()} in FY{year} was {fmt(val)} — "
            f"{trend} of {fmt(abs(diff))} ({pct}) compared to FY{prev_year} ({fmt(prev_val)}). "
            f"This is based on {company.capitalize()}'s 10-K filing "
            f"for the fiscal year ending {FY_END[company]} {year}."
        )
    else:
        text = (
            f"The {label.lower()} for {company.capitalize()} in FY{year} was {fmt(val)}. "
            f"Based on 10-K filing, fiscal year ending {FY_END[company]} {year}."
        )

    # Charts for chat bubble — bar (all companies same year) + line (this company trend)
    bar = build_bar_chart(COMPANIES, metric, year,
                          f"{label} — All Companies FY{year}")
    if bar:
        charts.append(bar)

    line = build_line_chart(company, metric, avail,
                            f"{company.capitalize()} — {label} Trend")
    if line:
        charts.append(line)

    dashboard = build_dashboard_charts(metric)
    return {"text": text, "charts": charts, "dashboard": dashboard}