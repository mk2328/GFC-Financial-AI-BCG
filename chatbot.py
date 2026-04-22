import pandas as pd

# Load data with proper cleanup
df = pd.read_csv('GFC_Financial_Data.csv', skiprows=3, thousands=',')

# Metric mapping
metric_map = {
    "revenue": "Total Revenue ($M)",
    "net income": "Net Income ($M)",
    "assets": "Total Assets ($M)",
    "liabilities": "Total Liabilities ($M)",
    "cash flow": "CF from Operations ($M)"
}

def get_value(company, metric_key, year):
    # Data check: Ensure company and year exist
    search_year = f"FY{year}"
    row = df[(df['Company'].str.lower() == company.lower()) & (df['Fiscal Year'] == search_year)]
    
    if row.empty: return None
    return row.iloc[0][metric_map[metric_key]]

def chatbot():
    print("--- GFC Financial AI Bot (Updated) ---")
    
    while True:
        query = input("\nYou: ").lower()
        if query == 'exit': break
        
        # 1. Identify Company, Metric, Year
        company = next((c for c in ['microsoft', 'tesla', 'apple'] if c in query), None)
        metric = next((m for m in metric_map.keys() if m in query), None)
        year = next((y for y in ['2022', '2023', '2024', '2025'] if y in query), None)

        if not company or not metric:
            print("Chatbot: Sorry, I couldn't understand. Try: 'What is Apple's revenue in 2025?'")
            continue

        # Logic for Comparisons
        if "higher" in query or "compare" in query:
            comp1 = company
            comp2 = 'tesla' if 'microsoft' in comp1 else 'microsoft'
            val1, val2 = get_value(comp1, metric, year), get_value(comp2, metric, year)
            if val1 and val2:
                print(f"Chatbot: {comp1.capitalize()}'s {metric} in {year} was ${val1:,.0f}M, while {comp2.capitalize()}'s was ${val2:,.0f}M.")
            else:
                print("Chatbot: I don't have data to compare those companies for that year.")

        # Logic for Trends
        elif "increase" in query or "change" in query or "decrease" in query:
            if not year: year = "2025" # Default to latest
            prev_year = str(int(year) - 1)
            curr_val, prev_val = get_value(company, metric, year), get_value(company, metric, prev_year)
            
            if curr_val and prev_val:
                diff = curr_val - prev_val
                action = "increased" if diff > 0 else "decreased"
                print(f"Chatbot: {company.capitalize()}'s {metric} {action} from ${prev_val:,.0f}M in {prev_year} to ${curr_val:,.0f}M in {year}.")
            else:
                print(f"Chatbot: I'm sorry, I don't have enough year-over-year data for {company} to compare {prev_year} and {year}.")

        # Standard Retrieval
        else:
            if not year: year = "2025"
            val = get_value(company, metric, year)
            if val:
                print(f"Chatbot: {company.capitalize()}'s {metric} for {year} was ${val:,.0f} Million USD.")
            else:
                print(f"Chatbot: Sorry, I don't have data for {company} in {year}. My records only go from 2022 to 2025.")

chatbot()