import pandas as pd

# ── Load CSV ───────────────────────────────────────────────────────────────
# Row 0-1: title/source lines, Row 2: blank → skip first 3 rows
df = pd.read_csv('GFC_Financial_Data.csv', skiprows=3, thousands=',')

# Keep only valid data rows (drop footer/blank rows)
df = df[df['Company'].isin(['Microsoft', 'Tesla', 'Apple'])].reset_index(drop=True)

# ── Column mapping ─────────────────────────────────────────────────────────
metric_map = {
    "revenue":     "Total Revenue ($M)",
    "net income":  "Net Income ($M)",
    "assets":      "Total Assets ($M)",
    "liabilities": "Total Liabilities ($M)",
    "cash flow":   "CF from Operations ($M)",
}

METRIC_LABEL = {
    "revenue":     "total revenue",
    "net income":  "net income",
    "assets":      "total assets",
    "liabilities": "total liabilities",
    "cash flow":   "cash flow from operations",
}

# Available years per company (Apple has no FY2022)
COMPANY_YEARS = {
    "microsoft": ["2022", "2023", "2024", "2025"],
    "tesla":     ["2022", "2023", "2024", "2025"],
    "apple":     ["2023", "2024", "2025"],
}

COMPANIES = ["microsoft", "tesla", "apple"]
ALL_YEARS  = ["2022", "2023", "2024", "2025"]

# Fiscal year end dates for context
FY_END = {
    "microsoft": "June 30",
    "tesla":     "December 31",
    "apple":     "late September",
}

# ── Helpers ────────────────────────────────────────────────────────────────
def get_value(company, metric_key, year):
    """Fetch a single numeric value from the dataframe."""
    row = df[
        (df['Company'].str.lower() == company.lower()) &
        (df['Fiscal Year'] == f"FY{year}")
    ]
    if row.empty:
        return None
    val = row.iloc[0][metric_map[metric_key]]
    try:
        return float(str(val).replace(',', ''))
    except (ValueError, TypeError):
        return None

def fmt(value):
    """Format as billions or millions depending on magnitude."""
    if value >= 1_000:
        return f"${value / 1_000:,.2f} billion"
    return f"${value:,.0f} million"

def pct_str(old, new):
    """Return signed percentage change string."""
    if old == 0:
        return "N/A"
    p = (new - old) / abs(old) * 100
    sign = "+" if p >= 0 else ""
    return f"{sign}{p:.1f}%"

def fy_end(company):
    return FY_END.get(company.lower(), "year-end")

def available_years(company):
    return COMPANY_YEARS.get(company.lower(), ALL_YEARS)

# ── Main response function ─────────────────────────────────────────────────
def get_response(query):
    q = query.lower().strip()

    # ── Greeting ───────────────────────────────────────────────────────────
    if any(w in q for w in ["hello", "hi ", "hey", "greetings",
                             "good morning", "good afternoon", "good evening"]):
        return (
            "Hello! I'm the GFC Financial AI Assistant. "
            "I can provide insights on Apple, Microsoft, and Tesla's "
            "financial performance — including revenue, net income, assets, "
            "liabilities, and cash flow.\n\n"
            "Microsoft & Tesla: FY2022–FY2025 | Apple: FY2023–FY2025\n"
            "How can I help you today?"
        )

    # ── Help ───────────────────────────────────────────────────────────────
    if "help" in q or "what can you" in q or "what do you" in q:
        return (
            "Here's what you can ask me:\n"
            "• Standard lookup  → 'What was Apple's net income in 2024?'\n"
            "• Year-over-year   → 'Did Microsoft's revenue increase in 2024?'\n"
            "• Comparison       → 'Compare Apple and Microsoft revenue in 2024'\n"
            "• Best performer   → 'Whose net income was higher in 2025?'\n\n"
            "Companies : Apple, Microsoft, Tesla\n"
            "Metrics   : revenue, net income, assets, liabilities, cash flow\n"
            "Years     : Microsoft/Tesla 2022–2025 | Apple 2023–2025"
        )

    # ── Extract entities ───────────────────────────────────────────────────
    company = next((c for c in COMPANIES if c in q), None)
    metric  = next((m for m in metric_map  if m in q), None)
    year    = next((y for y in ALL_YEARS   if y in q), None)
    label   = METRIC_LABEL.get(metric, "") if metric else ""

    # ── Validate ───────────────────────────────────────────────────────────
    if not company and not metric:
        return (
            "I'm not sure how to answer that. Can you try a different question?\n"
            "Example: 'What was Microsoft's revenue in 2024?' or "
            "'Compare Apple and Tesla net income in 2023.'"
        )

    if not company:
        return (
            "Please specify a company — I cover Apple, Microsoft, and Tesla.\n"
            "Example: 'What was Tesla's cash flow in 2023?'"
        )

    if not metric:
        return (
            f"I can look up {company.capitalize()}'s financials. "
            "Which metric are you interested in?\n"
            "Options: revenue, net income, assets, liabilities, cash flow."
        )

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

        if not year:
            # find latest year both companies share
            shared = [y for y in reversed(ALL_YEARS)
                      if y in available_years(c1) and y in available_years(c2)]
            if not shared:
                return (
                    f"I don't have a common fiscal year for "
                    f"{c1.capitalize()} and {c2.capitalize()} to compare."
                )
            year = shared[0]
            year_note = f"(using latest available year FY{year})"
        else:
            year_note = ""
            # Check Apple 2022 edge case
            if c1 == "apple" and year == "2022":
                return (
                    "Apple's FY2022 data is not available in our dataset. "
                    "Apple records start from FY2023. "
                    "Would you like the comparison for 2023, 2024, or 2025?"
                )
            if c2 == "apple" and year == "2022":
                return (
                    "Apple's FY2022 data is not available in our dataset. "
                    "Apple records start from FY2023. "
                    "Would you like the comparison for 2023, 2024, or 2025?"
                )

        v1 = get_value(c1, metric, year)
        v2 = get_value(c2, metric, year)

        if v1 is None:
            return (
                f"I don't have {label} data for {c1.capitalize()} in FY{year}. "
                f"Available years: {', '.join(available_years(c1))}."
            )
        if v2 is None:
            return (
                f"I don't have {label} data for {c2.capitalize()} in FY{year}. "
                f"Available years: {', '.join(available_years(c2))}."
            )

        winner = c1 if v1 >= v2 else c2
        loser  = c2 if v1 >= v2 else c1
        diff   = abs(v1 - v2)
        pct    = abs((v1 - v2) / v2 * 100)
        note   = f" {year_note}" if year_note else ""

        return (
            f"In FY{year}{note}, {c1.capitalize()}'s {label} was {fmt(v1)}, "
            f"while {c2.capitalize()}'s {label} was {fmt(v2)}. "
            f"{winner.capitalize()} had the higher {label} for that fiscal year — "
            f"outperforming {loser.capitalize()} by {fmt(diff)} "
            f"(approximately {pct:.1f}% more)."
        )

    # ── TREND (year-over-year) ─────────────────────────────────────────────
    trend_kw = ["increase", "decrease", "change", "grow", "grew",
                "fell", "fall", "trend", "year over year", "yoy",
                "improve", "decline", "drop", "rise", "went up", "went down"]
    if any(w in q for w in trend_kw):
        if not year:
            # Use latest year available for that company
            year = avail[-1]

        prev_year = str(int(year) - 1)

        if year not in avail:
            return (
                f"I don't have {company.capitalize()} data for FY{year}. "
                f"Available years: {', '.join(avail)}."
            )
        if prev_year not in avail:
            return (
                f"I can't calculate a year-over-year trend for "
                f"{company.capitalize()} in FY{year} because FY{prev_year} "
                f"data is not available. "
                f"{'(Apple records start from FY2023.)' if company == 'apple' and prev_year == '2022' else ''}"
            )

        curr = get_value(company, metric, year)
        prev = get_value(company, metric, prev_year)

        if curr is None or prev is None:
            return (
                f"I'm sorry, I don't have enough data to calculate the "
                f"{label} trend for {company.capitalize()} "
                f"between FY{prev_year} and FY{year}."
            )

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

        return (
            f"{company.capitalize()}'s {label} {action} from {fmt(prev)} "
            f"in FY{prev_year} to {fmt(curr)} in FY{year} ({pct}). {context}"
        )

    # ── STANDARD LOOKUP ────────────────────────────────────────────────────
    if not year:
        year = avail[-1]   # Default to latest available year for this company

    # Apple FY2022 edge case
    if company == "apple" and year == "2022":
        return (
            "Apple's FY2022 data is not available in our dataset. "
            "Apple's earliest available fiscal year is FY2023 "
            "(year ended September 30, 2023). "
            "Would you like data for 2023, 2024, or 2025?"
        )

    if year not in avail:
        return (
            f"I don't have {company.capitalize()} data for FY{year}. "
            f"Available years: {', '.join(avail)}."
        )

    val = get_value(company, metric, year)

    if val is None:
        return (
            f"Sorry, I don't have {label} data for "
            f"{company.capitalize()} in FY{year}."
        )

    # Enrich with YoY context if previous year is available
    prev_year = str(int(year) - 1)
    prev_val  = get_value(company, metric, prev_year) if prev_year in avail else None

    if prev_val is not None:
        diff  = val - prev_val
        pct   = pct_str(prev_val, val)
        trend = "an increase" if diff >= 0 else "a decrease"
        return (
            f"The {label} for {company.capitalize()} in FY{year} was {fmt(val)} — "
            f"{trend} of {fmt(abs(diff))} ({pct}) compared to FY{prev_year} "
            f"({fmt(prev_val)}). "
            f"This figure is based on {company.capitalize()}'s 10-K filing "
            f"for the fiscal year ending {fy_end(company)} {year}."
        )

    # No previous year available
    return (
        f"The {label} for {company.capitalize()} in FY{year} was {fmt(val)}. "
        f"This figure is based on {company.capitalize()}'s 10-K filing "
        f"for the fiscal year ending {fy_end(company)} {year}."
    )