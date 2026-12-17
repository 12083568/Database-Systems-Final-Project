import streamlit as st
import pandas as pd
import numpy as np

from sqlalchemy import select
from database import SessionLocal
from models import GeoArea, CountyHealthPrediction

st.set_page_config(
    page_title="Insurance Health Analytics",
    layout="wide"
)

st.title("Insurance Health Analytics")
st.caption("County-Level Diabetes Risk Assessment")


@st.cache_data(ttl=60)
def load_options():
    with SessionLocal() as session:
        states = session.scalars(
            select(GeoArea.state_code)
            .join(CountyHealthPrediction,
                  GeoArea.geo_area_id ==
                  CountyHealthPrediction.geo_area_id)
            .distinct()
            .order_by(GeoArea.state_code)
        ).all()

        models = session.scalars(
            select(CountyHealthPrediction.model_name)
            .distinct()
            .order_by(CountyHealthPrediction.model_name)
        ).all()

    return states, models


@st.cache_data(ttl=60)
def load_predictions(state, model):
    p = CountyHealthPrediction
    g = GeoArea

    query = select(
        g.geography_code.label("county_fips"),
        g.state_code,
        p.period_year,
        p.model_name,
        p.actual_prevalence,
        p.predicted_prevalence
    ).join(g, p.geo_area_id == g.geo_area_id)

    if state != "All States":
        query = query.where(g.state_code == state)

    if model != "All Models":
        query = query.where(p.model_name == model)

    with SessionLocal() as session:
        rows = session.execute(query).mappings().all()

    return pd.DataFrame(rows)


states, models = load_options()

st.sidebar.header("Filters")

state = st.sidebar.selectbox(
    "Select State",
    ["All States"] + states
)

model = st.sidebar.selectbox(
    "Select Model",
    models
)

tab1, tab2, tab3, tab4 = st.tabs([
    "County Risk Analysis",
    "Model Performance",
    "State Health Summary",
    "Pipeline Status"
])

with tab1:
    df = load_predictions(state, model)

    if df.empty:
        st.warning("No records found.")
    else:
        df["prediction_error"] = abs(
            df["actual_prevalence"] -
            df["predicted_prevalence"]
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Counties",
            df["county_fips"].nunique()
        )

        c2.metric(
            "Avg. Actual Prevalence",
            f'{df["actual_prevalence"].mean():.2f}%'
        )

        c3.metric(
            "Avg. Predicted Prevalence",
            f'{df["predicted_prevalence"].mean():.2f}%'
        )

        c4.metric(
            "Mean Absolute Error",
            f'{df["prediction_error"].mean():.2f}'
        )

        st.subheader("Counties with Highest Observed Prevalence")

        top = df.nlargest(10, "actual_prevalence")

        st.bar_chart(
            top.set_index("county_fips")[
                ["actual_prevalence",
                 "predicted_prevalence"]
            ],
            stack=False
        )

        st.subheader("County Health Records")

        st.dataframe(
            df.sort_values(
                "actual_prevalence",
                ascending=False
            ).round(2),
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "Download Results",
            df.to_csv(index=False),
            "county_health_results.csv",
            "text/csv"
        )

with tab2:
    st.subheader("Model Performance Comparison")

    comparison = load_predictions(state, "All Models")

    if not comparison.empty:
        comparison["absolute_error"] = abs(
            comparison["actual_prevalence"] -
            comparison["predicted_prevalence"]
        )

        comparison["squared_error"] = (
            comparison["actual_prevalence"] -
            comparison["predicted_prevalence"]
        ) ** 2

        metrics = comparison.groupby("model_name").agg(
            MAE=("absolute_error", "mean"),
            MSE=("squared_error", "mean"),
            Records=("county_fips", "count")
        )

        metrics["RMSE"] = np.sqrt(metrics["MSE"])

        st.dataframe(
            metrics.round(3),
            width="stretch"
        )

        st.bar_chart(metrics[["MAE", "RMSE"]], stack=False)

        st.caption(
            "Lower MAE and RMSE indicate "
            "better prediction accuracy."
        )

st.divider()

st.caption(
    "Data source: CDC PLACES and SVI. "
    "County-level estimates are intended for "
    "aggregate health resource planning, "
    "not individual insurance pricing."
)

from sqlalchemy import text
from database import engine


@st.cache_data(ttl=60)
def load_state_summary():
    with engine.connect() as conn:
        return pd.read_sql(
            text("""
                SELECT state_code,
                       period_year,
                       measure_label,
                       county_count,
                       avg_prevalence,
                       min_prevalence,
                       max_prevalence
                FROM insurance.state_health_summary
                ORDER BY state_code, measure_label
            """),
            conn
        )


with tab3:
    st.subheader("State Health Summary")

    st.caption(
        "Aggregated statistics retrieved directly "
        "from the PostgreSQL materialized view."
    )

    summary = load_state_summary()

    selected_measure = st.selectbox(
        "Select Health Measure",
        sorted(summary["measure_label"].unique())
    )

    filtered = summary[
        summary["measure_label"] == selected_measure
    ].copy()

    if state != "All States":
        filtered = filtered[
            filtered["state_code"] == state
        ]

    if filtered.empty:
        st.warning("No records found.")
    else:
        st.metric(
            "States",
            filtered["state_code"].nunique()
        )

        st.bar_chart(
            filtered.set_index("state_code")[
                "avg_prevalence"
            ]
        )

        st.dataframe(
            filtered.round(2),
            width="stretch",
            hide_index=True
        )


with tab4:
    st.subheader("Automated Data Pipeline")

    st.caption(
        "Data changes are detected using SHA-256 "
        "checksums. New data triggers model retraining "
        "and database updates."
    )

    with engine.connect() as conn:
        history = pd.read_sql(
            text("""
                SELECT run_id, completed_at,
                       prediction_count,
                       status, data_checksum
                FROM insurance.pipeline_run
                ORDER BY run_id DESC
            """),
            conn
        )

    if history.empty:
        st.info("No pipeline executions recorded.")
    else:
        latest = history.iloc[0]

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Latest Status",
            latest["status"]
        )

        c2.metric(
            "Predictions",
            int(latest["prediction_count"])
        )

        c3.metric(
            "Successful Runs",
            int((history["status"] == "SUCCESS").sum())
        )

        st.write(
            "Last completed:",
            str(latest["completed_at"])
        )

        st.code(
            latest["data_checksum"],
            language=None
        )

        st.subheader("Pipeline Execution History")

        st.dataframe(
            history,
            width="stretch",
            hide_index=True
        )
