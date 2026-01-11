import plotly.express as px
import streamlit as st
import pandas as pd

def auto_generate_visuals(df):
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns

    if len(numeric_cols) == 0 and len(categorical_cols) == 0:
        st.warning("⚠️ No numeric or categorical columns found for visualization.")
        return

    # ----------------------------------------
    # NUMERICAL DISTRIBUTIONS
    # ----------------------------------------
    if len(numeric_cols) > 0:
        st.markdown("#### 📉 Numerical Column Distributions")
        for col in numeric_cols[:3]:
            fig = px.histogram(
                df,
                x=col,
                title=f"Distribution of {col}",
                color_discrete_sequence=["#00CC96"]
            )
            st.plotly_chart(fig, use_container_width=True)

    # ----------------------------------------
    # CATEGORICAL COUNTS
    # ----------------------------------------
    if len(categorical_cols) > 0:
        st.markdown("#### 📊 Categorical Breakdown")
        for col in categorical_cols[:2]:
            value_counts = df[col].value_counts().reset_index()
            value_counts.columns = [col, "count"]

            fig = px.bar(
                value_counts,
                x=col,
                y="count",
                title=f"Count of {col}",
                color_discrete_sequence=["#1E90FF"]
            )
            st.plotly_chart(fig, use_container_width=True)
