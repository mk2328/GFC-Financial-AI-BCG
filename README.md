# GFC Financial AI Assistant

## Overview
The **GFC Financial AI Assistant** is a rule-based data retrieval engine developed as part of the BCG GenAI Simulation. It allows users to query complex 10-K financial data (FY2022–FY2025) for Microsoft, Tesla, and Apple. The system is designed to provide accurate, deterministic responses for financial metrics, year-over-year performance, and comparative analysis.

## Core Capabilities
* **Dynamic Data Retrieval:** Retrieves metrics like Total Revenue, Net Income, Total Assets, Total Liabilities, and Cash Flow from Operations.
* **Trend Analysis:** Automatically detects and calculates Year-over-Year (YoY) growth or decline for any given metric.
* **Comparative Insights:** Enables direct performance comparison between two companies within the same fiscal year.
* **Deterministic Accuracy:** Built on a rule-based architecture to ensure 100% data fidelity, eliminating "hallucinations" common in LLM-based systems.

## Supported Query Examples
The bot is optimized to handle the following user intents:

| Query Type | Example Question |
| :--- | :--- |
| **Lookup** | "What is Apple's revenue in 2025?" |
| **Comparison** | "Who had higher revenue in 2025, Microsoft or Tesla?" |
| **Trend Analysis** | "Did Tesla's revenue increase in 2025?" |
| **Multi-Metric** | "What are Microsoft's total assets in 2024?" |

## Architecture & Design Choice
The system utilizes **Deterministic Logic** (Rule-based parsing) rather than Natural Language Processing (NLP). 
* **Design Rationale:** In financial reporting, accuracy is paramount. By using a rule-based mapping system, we guarantee that the output directly reflects the audited SEC 10-K filings without the risk of AI-generated misinformation.
* **Scalability:** The architecture uses a modular `metric_map`, allowing easy integration of new financial data points or companies without restructuring the core logic.

## Setup Instructions
1. **Prerequisites:** Ensure Python 3.x and `pandas` are installed.
    ```bash
    pip install pandas
    ```
2. **Run the Application:**
    ```bash
    python chatbot.py
    ```

## Limitations & Future Scope
* **Deterministic Constraints:** As the system uses keyword matching, it expects specific entity inputs (Company, Metric, Year). It returns a fallback message for ambiguous or complex multi-company queries.
* **Future Iterations:** Future versions may incorporate Intent Recognition (via `spaCy` or `transformers`) to handle conversational fluidity and broader analytical queries.

