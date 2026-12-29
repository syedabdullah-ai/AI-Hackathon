"""Deterministic dataframe operations for the assistant.

The planner is untrusted: validate every field instead of silently dropping
unknown columns, filters or aggregations. No network, code execution or eval.
"""
import json
import re

import numpy as np
import pandas as pd


AGGREGATIONS = {"sum", "mean", "median", "min", "max", "std", "count", "nunique"}


def error(message):
    return {"kind": "error", "message": message}


def _numeric(series):
    return pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan)


def _filter(series, operator, value):
    if operator == "contains":
        return series.astype("string").str.contains(str(value), case=False, regex=False, na=False)
    if operator not in {"==", "!=", ">", ">=", "<", "<="}:
        raise ValueError("Unsupported filter operator.")
    if value is None:
        if operator not in {"==", "!="}:
            raise ValueError("Missing values support equality filters only.")
        return series.isna() if operator == "==" else series.notna()
    if pd.api.types.is_numeric_dtype(series):
        left = _numeric(series)
        right = pd.to_numeric(pd.Series([value]), errors="coerce").iat[0]
        if pd.isna(right) or not np.isfinite(right):
            raise ValueError("Numeric filter requires a finite number.")
    elif pd.api.types.is_datetime64_any_dtype(series):
        left = series
        right = pd.to_datetime(value, errors="coerce")
        if pd.isna(right):
            raise ValueError("Date filter requires a valid date.")
    else:
        left, right = series.astype("string"), str(value)
    methods = {"==": "eq", "!=": "ne", ">": "gt", ">=": "ge", "<": "lt", "<=": "le"}
    return getattr(left, methods[operator])(right).fillna(False) & left.notna()


def execute_plan(df, plan):
    """Run a validated plan on the complete dataset, respecting filters."""
    if not isinstance(plan, dict) or plan.get("answerable") is not True:
        return None
    try:
        return _execute(df, plan)
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        return error(f"Cannot run this analysis: {exc}")


def _execute(df, plan):
    if not df.columns.is_unique:
        return error("Column names must be unique.")
    valid = {str(c): c for c in df.columns}

    def checked_columns(field):
        names = plan.get(field)
        if names is None:
            names = []
        if not isinstance(names, list) or any(not isinstance(c, str) or c not in valid for c in names):
            raise ValueError(f"Unknown column or invalid {field}.")
        return list(dict.fromkeys(valid[c] for c in names))

    columns = checked_columns("columns")
    groups = checked_columns("group_by")
    metric_name = plan.get("metric")
    if metric_name is not None and (not isinstance(metric_name, str) or metric_name not in valid):
        raise ValueError("Unknown metric column.")
    metric = valid[metric_name] if metric_name is not None else None
    filters = plan.get("filters")
    if filters is None:
        filters = []
    if not isinstance(filters, list):
        raise ValueError("Invalid filters.")
    work = df
    for f in filters:
        if not isinstance(f, dict) or not isinstance(f.get("column"), str) or f["column"] not in valid:
            raise ValueError("Unknown filter column.")
        if "value" not in f or not isinstance(f.get("operator"), str):
            raise ValueError("Incomplete filter.")
        work = work.loc[_filter(work[valid[f["column"]]], f["operator"], f["value"])]

    intent = plan.get("intent")
    agg = plan.get("aggregation")
    if agg is not None and (not isinstance(agg, str) or agg not in AGGREGATIONS):
        raise ValueError("Unsupported aggregation.")
    sort = plan.get("sort")
    if sort not in {None, "asc", "desc"}:
        raise ValueError("Unsupported sort direction.")
    limit = max(1, min(int(plan.get("limit") or 10), 100))

    if intent in {"summary", "describe"}:
        return {"kind": "summary", "rows": len(work), "columns": len(work.columns),
                "missing": int(work.isna().sum().sum()), "duplicates": int(work.duplicated().sum())}
    if intent == "missing":
        return {"kind": "missing", "data": {str(k): int(v) for k, v in work.isna().sum().items() if v}}
    if intent == "duplicate":
        return {"kind": "metric", "label": "duplicate rows", "value": int(work.duplicated().sum())}
    if intent == "unique" and metric is None and not groups:
        if not columns:
            return error("Select a column for a distinct count.")
        return {"kind": "unique", "data": {str(c): int(work[c].nunique(dropna=True)) for c in columns}}
    if intent == "correlation":
        if len(columns) != 2 or columns[0] == columns[1]:
            return error("Select exactly two different numeric columns.")
        a, b = columns
        pair = pd.DataFrame({"a": _numeric(work[a]), "b": _numeric(work[b])}).dropna()
        if len(pair) < 2 or pair["a"].nunique() < 2 or pair["b"].nunique() < 2:
            return error("Correlation needs two non-constant numeric series with at least two valid paired rows.")
        return {"kind": "metric", "label": f"correlation between {a} and {b}",
                "value": float(pair["a"].corr(pair["b"]))}
    if intent == "trend":
        if len(columns) != 1 or metric is None or metric == columns[0]:
            return error("Select a date column and a different numeric metric.")
        date_col = columns[0]
        temp = pd.DataFrame({"date": pd.to_datetime(work[date_col], errors="coerce", utc=True),
                             "value": _numeric(work[metric])}).dropna().sort_values("date")
        if len(temp) < 2:
            return error("At least two valid date/metric observations are required.")
        first, last = temp.iloc[0], temp.iloc[-1]
        return {"kind": "trend", "date_column": str(date_col), "metric": str(metric),
                "start": str(first["date"]), "end": str(last["date"]),
                "start_value": float(first["value"]), "end_value": float(last["value"]),
                "change": float(last["value"] - first["value"])}

    if intent not in {"count", "aggregate", "groupby", "filter", "sort", "comparison", "unique"}:
        return None
    if intent == "unique":
        if metric is None:
            return error("A metric column is required for grouped distinct counts.")
        agg = "nunique"
    if groups:
        # Group using actual column values: concatenating labels can merge distinct
        # tuples that contain the separator. Keep rows missing their group labels.
        keys = work[groups].copy()
        aliases = [f"group_{i}" for i in range(len(groups))]
        keys.columns = aliases
        grouper = aliases[0] if len(aliases) == 1 else aliases
        if metric is None:
            if agg not in {None, "count"}:
                return error("Select a metric column for this aggregation.")
            result = keys.groupby(grouper, dropna=False, observed=True).size()
            actual = "row count"
        else:
            actual = agg or "count"
            keys["value"] = work[metric] if actual in {"count", "nunique"} else _numeric(work[metric])
            values = keys.groupby(grouper, dropna=False, observed=True)["value"]
            result = values.sum(min_count=1) if actual == "sum" else values.agg(actual)
        result = result.dropna().sort_values(ascending=sort == "asc").head(limit)
        data = []
        for index, value in result.items():
            parts = (index,) if len(groups) == 1 else index
            label = [None if pd.isna(x) else str(x) for x in parts]
            data.append({"group": label, "value": float(value)})
        return {"kind": "grouped", "groups": [str(c) for c in groups],
                "metric": str(metric) if metric is not None else None,
                "aggregation": actual, "data": data}

    if metric is None:
        if intent == "count":
            return {"kind": "metric", "label": "row count", "value": int(len(work))}
        if intent == "filter":
            show = columns or list(work.columns)
            return {"kind": "table", "columns": [str(c) for c in show],
                    "data": json.loads(work[show].head(limit).to_json(orient="records", date_format="iso"))}
        return error("Select a metric column.")
    if agg in {"count", "nunique"}:
        value = work[metric].count() if agg == "count" else work[metric].nunique(dropna=True)
        return {"kind": "metric", "label": f"{agg} of {metric}", "value": int(value)}
    values = _numeric(work[metric])
    clean = values.dropna()
    if clean.empty:
        return error(f"{metric} has no usable numeric values.")
    if agg:
        value = clean.agg(agg)
        if not np.isfinite(value):
            return error(f"{agg} cannot be calculated for the usable values.")
        return {"kind": "metric", "label": f"{agg} of {metric}", "value": float(value)}
    if intent in {"sort", "comparison", "filter"}:
        positions = np.argsort(clean.to_numpy(), kind="stable")
        if sort != "asc":
            positions = np.argsort(-clean.to_numpy(), kind="stable")
        # Position-based selection also works when the dataframe index has duplicates.
        valid_positions = np.flatnonzero(values.notna().to_numpy())
        ranked = work.iloc[valid_positions[positions[:limit]]]
        show = list(dict.fromkeys(columns + [metric]))
        return {"kind": "table", "columns": [str(c) for c in show],
                "data": json.loads(ranked[show].to_json(orient="records", date_format="iso"))}
    return error("Specify an aggregation for the selected metric.")


def format_evidence(evidence):
    """Keep actual computed values visible even if the optional AI call fails."""
    kind = evidence.get("kind")
    if kind == "error":
        return evidence["message"]
    if kind == "summary":
        return (f"The dataset contains **{evidence['rows']:,} rows** and **{evidence['columns']:,} columns**. "
                f"It has **{evidence['missing']:,} missing values** and **{evidence['duplicates']:,} duplicate rows**.")
    if kind == "metric":
        value = evidence["value"]
        return f"**{evidence['label']}:** {value:,.4f}" if isinstance(value, float) else f"**{evidence['label']}:** {value:,}"
    if kind in {"missing", "unique"}:
        data = evidence["data"]
        if not data:
            return "There are no missing values." if kind == "missing" else "No distinct-count results."
        label = "Missing values" if kind == "missing" else "Distinct values (excluding missing)"
        return f"**{label}:**\n\n" + "\n".join(f"- {k}: {v:,}" for k, v in data.items())
    if kind == "grouped":
        label = f"{evidence['aggregation']} by {', '.join(evidence['groups'])}"
        return f"**{label}:**\n\n" + ("\n".join(
            f"- {' / '.join('(missing)' if x is None else x for x in row['group'])}: {row['value']:,.4g}"
            for row in evidence["data"]) or "No matching groups.")
    if kind == "trend":
        return (f"From **{evidence['start']}** to **{evidence['end']}**, "
                f"**{evidence['metric']}** changed by **{evidence['change']:,.2f}**.")
    if kind == "table":
        data = evidence["data"]
        return ("**Matching rows (limited):**\n\n" + "\n".join(
            "- " + ", ".join(f"{c}: {row.get(c)}" for c in evidence["columns"]) for row in data)
            if data else "No matching rows.")
    return "No computable result."


def local_answer(df, question):
    """Answer exact, unambiguous starter questions without any network call."""
    q = re.sub(r"[?.!]+$", "", question.strip().lower())
    if q in {"give me a complete overview of this dataset", "overview", "summary",
             "are there missing values or duplicate rows", "are there missing or duplicate rows"}:
        return format_evidence(execute_plan(df, {"answerable": True, "intent": "summary"}))
    if q in {"how many rows", "number of rows", "row count"}:
        return f"The dataset contains **{len(df):,} rows**."
    if q in {"how many columns", "number of columns", "column count"}:
        return f"The dataset contains **{len(df.columns):,} columns**."
    if q in {"missing values", "are there missing values", "how many missing values"}:
        return format_evidence(execute_plan(df, {"answerable": True, "intent": "missing"}))
    if q in {"duplicate rows", "how many duplicate rows", "are there duplicate rows"}:
        return format_evidence(execute_plan(df, {"answerable": True, "intent": "duplicate"}))
    if q == "which numeric column has the highest average":
        means = {str(c): _numeric(df[c]).mean() for c in df.select_dtypes(include=np.number).columns}
        means = {c: v for c, v in means.items() if np.isfinite(v)}
        if not means:
            return "No finite numeric values are available."
        col = max(means, key=means.get)
        return f"**{col}** has the highest numeric average: **{means[col]:,.4f}**. Columns may use different units."
    if q == "what is the relationship between the numeric columns":
        columns = df.select_dtypes(include=np.number).columns.tolist()
        if len(columns) != 2:
            return "Please choose two specific numeric columns using the local analysis controls."
        return format_evidence(execute_plan(df, {"answerable": True, "intent": "correlation",
                                                 "columns": [str(c) for c in columns]}))
    return None
