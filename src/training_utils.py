import csv
import json
import os
import random
from pathlib import Path
from typing import Dict, Iterable, List

import numpy as np
import tensorflow as tf


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    tf.random.set_seed(seed)


def ensure_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def write_csv_rows(path: str, headers: List[str], rows: Iterable[Dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_gradient_conflicts(path: str, conflicts: List[Dict[str, float]]) -> None:
    headers = ["step", "cosine_similarity"]
    write_csv_rows(path, headers, conflicts)


def merge_final_metrics(path: str, model_key: str, metrics: Dict[str, float]) -> None:
    existing = {}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            existing = json.load(f)

    existing[model_key] = {
        "task_a": {
            "accuracy": metrics["accuracy_a"],
            "f1_score": metrics["f1_a"],
        },
        "task_b": {
            "accuracy": metrics["accuracy_b"],
            "f1_score": metrics["f1_b"],
        },
    }

    with open(path, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2)


def save_representations(path: str, model, x: np.ndarray, y_a: np.ndarray, y_b: np.ndarray) -> None:
    rep = model.backbone(tf.convert_to_tensor(x), training=False).numpy()
    np.savez(path, representation=rep, task_a=y_a.squeeze(), task_b=y_b.squeeze())
