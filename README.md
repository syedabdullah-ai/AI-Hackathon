# Data Analysis Assistant — Generic AI Version

An interactive Streamlit dashboard for arbitrary tabular datasets. It includes
dataset health and summary, chart generation and PNG download, a local analysis
builder, and optional conversational Q&A. The bundled `sample_data.csv` is a
fictional eight-record example.

## Run locally

Python 3.11 or 3.12 is recommended.

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Choose **Use Sample Data** or upload a CSV, Excel (.xlsx/.xls), JSON, text,
Markdown, log, or Parquet file in the sidebar. The app does not need an API key
for charts, summaries, recommendations, starter questions, or the structured
local calculation controls.

In **Q&A → Local analysis controls**, select a calculation, metric, optional
grouping and filter. Counts of rows, non-missing cells and distinct IDs are
different operations. For example, select **Count distinct values**, an Order ID
column, and a Region grouping to get unique orders per region even when the
dataset contains multiple items for one order.

## Optional AI Q&A

Create a local `.env` if you want to use Groq:

```dotenv
GROQ_API_KEY=your_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

Use **Test AI Connection** (does not send a dataset). Enable optional Groq Q&A
only for a dataset you're permitted to share. By default, the application sends
no dataset information to Groq. When enabled, the service receives your
question, a column-level profile (including frequent values), and selected
computed evidence. It does not need the full uploaded file. Never use cloud
Q&A for sensitive data without permission.

Groq plans an analysis. A validated, deterministic Pandas executor calculates
the result on matching rows of the complete dataframe; unsupported columns,
filters and aggregations do not silently fall through. The computed result is
always shown separately from the optional AI explanation, which can contain
mistakes. Cloud consent and previous answers reset when the active dataset
changes. Charts export directly to PNG in memory.

Never commit `.env` or an API key to GitHub.

## Test

```bash
python -m unittest discover -s tests -v
```

Tests include row vs distinct counts, grouped IDs, invalid filters, literal
contains, filtered summaries, values with separator characters, and Streamlit
sample/load/clear behavior. Tests do not contact Groq.
