# Data Analysis Assistant — Complete Generic AI Version

This version keeps the original dark/purple UI, dashboard cards, tabs, Q&A,
chart generation, chart download, data story, recommendations, and data summary.

## AI architecture

Groq understands the user's natural-language question and creates a structured
analysis plan. Pandas then calculates the result on the COMPLETE uploaded
dataframe. A second Groq call turns the computed evidence into a natural answer.

This avoids asking the model to invent numeric answers.

## Generic datasets

The dashboard, Q&A, recommendations, story, and charts no longer depend on
specific names such as Product, Sales, City, Category, or Quantity. They detect
numeric, categorical, and date-like columns automatically.

## Setup

Create/update `.env`:

```env
GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

Install:

```bash
pip install -r requirements.txt
```

Run:

```bash
streamlit run app.py
```

Use **Test AI Connection** in the sidebar.

Never commit `.env` to GitHub.
