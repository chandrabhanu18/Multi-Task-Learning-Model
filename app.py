from pathlib import Path
import json

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

RESULTS_DIR = Path("results")


@st.cache_data
def load_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


@st.cache_data
def load_json(path: Path):
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def reduce_representation(rep: np.ndarray, method: str) -> np.ndarray:
    if rep.shape[0] < 3:
        return np.column_stack([rep[:, 0], np.zeros(rep.shape[0])])

    if method == "PCA":
        reducer = PCA(n_components=2, random_state=42)
        return reducer.fit_transform(rep)

    if method == "t-SNE":
        perplexity = min(30, max(5, rep.shape[0] // 20))
        reducer = TSNE(n_components=2, random_state=42, perplexity=perplexity)
        return reducer.fit_transform(rep)

    try:
        import umap

        reducer = umap.UMAP(n_components=2, random_state=42)
        return reducer.fit_transform(rep)
    except Exception:
        reducer = PCA(n_components=2, random_state=42)
        return reducer.fit_transform(rep)


def render_gradient_monitor() -> None:
    st.markdown('<div data-testid="gradient-conflict-monitor"></div>', unsafe_allow_html=True)
    st.subheader("Gradient Conflict Monitor")
    grad_df = load_csv(RESULTS_DIR / "gradient_conflict.csv")

    if grad_df.empty:
        st.warning("No gradient conflict log found at results/gradient_conflict.csv")
        return

    fig = px.line(
        grad_df,
        x="step",
        y="cosine_similarity",
        title="Cosine Similarity Between Task Gradients",
    )
    fig.add_hline(y=0.0, line_dash="dash", line_color="red")
    st.plotly_chart(fig, use_container_width=True)

    conflict_ratio = float((grad_df["cosine_similarity"] < 0).mean() * 100.0)
    st.metric("Conflict Frequency (%)", f"{conflict_ratio:.2f}")


def render_performance_dashboard() -> None:
    st.markdown('<div data-testid="performance-dashboard"></div>', unsafe_allow_html=True)
    st.subheader("Task Performance Dashboard")

    baseline_df = load_csv(RESULTS_DIR / "baseline_metrics.csv")
    pcgrad_df = load_csv(RESULTS_DIR / "pcgrad_metrics.csv")

    if baseline_df.empty or pcgrad_df.empty:
        st.warning("Baseline or PCGrad metrics are missing in results/.")
        return

    merged = baseline_df[["epoch", "val_accuracy_a", "val_accuracy_b"]].copy()
    merged = merged.rename(
        columns={"val_accuracy_a": "baseline_task_a", "val_accuracy_b": "baseline_task_b"}
    )
    merged["pcgrad_task_a"] = pcgrad_df["val_accuracy_a"]
    merged["pcgrad_task_b"] = pcgrad_df["val_accuracy_b"]

    fig = px.line(
        merged,
        x="epoch",
        y=["baseline_task_a", "pcgrad_task_a", "baseline_task_b", "pcgrad_task_b"],
        title="Validation Accuracy Comparison",
    )
    st.plotly_chart(fig, use_container_width=True)

    final_metrics_path = RESULTS_DIR / "final_metrics.json"
    if final_metrics_path.exists():
        final_metrics = load_json(final_metrics_path)
        st.json(final_metrics)


def render_representation_inspector() -> None:
    st.markdown('<div data-testid="representation-inspector"></div>', unsafe_allow_html=True)
    st.subheader("Shared Representation Inspector")

    model_choice = st.selectbox("Representation Source", ["pcgrad", "baseline"])
    color_choice = st.selectbox("Color Points By", ["task_a", "task_b"])
    method = st.selectbox("Dimensionality Reduction", ["UMAP", "t-SNE", "PCA"])

    rep_file = RESULTS_DIR / f"representations_{model_choice}.npz"
    if not rep_file.exists():
        st.warning(f"Representation file missing: {rep_file}")
        return

    data = np.load(rep_file)
    representation = data["representation"]
    labels = data[color_choice]

    projection = reduce_representation(representation, method)
    vis_df = pd.DataFrame(
        {
            "x": projection[:, 0],
            "y": projection[:, 1],
            "label": labels.astype(int),
        }
    )

    fig = px.scatter(
        vis_df,
        x="x",
        y="y",
        color=vis_df["label"].astype(str),
        title=f"{method} Projection Colored by {color_choice}",
        opacity=0.8,
    )
    st.plotly_chart(fig, use_container_width=True)


def main() -> None:
    st.set_page_config(page_title="MTL + PCGrad Monitor", layout="wide")
    st.title("Multi-Task Learning with Gradient Surgery")

    tab1, tab2, tab3 = st.tabs(
        ["Gradient Conflicts", "Performance", "Representations"]
    )

    with tab1:
        render_gradient_monitor()

    with tab2:
        render_performance_dashboard()

    with tab3:
        render_representation_inspector()


if __name__ == "__main__":
    main()
