from typing import Dict

import numpy as np
import tensorflow as tf


def _f1_from_arrays(y_true: np.ndarray, y_prob: np.ndarray, threshold: float = 0.5) -> float:
    y_pred = (y_prob >= threshold).astype(np.int32)
    y_true = y_true.astype(np.int32)

    tp = int(((y_pred == 1) & (y_true == 1)).sum())
    fp = int(((y_pred == 1) & (y_true == 0)).sum())
    fn = int(((y_pred == 0) & (y_true == 1)).sum())

    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    if precision + recall == 0:
        return 0.0
    return 2.0 * precision * recall / (precision + recall)


def evaluate_multitask(model: tf.keras.Model, dataset: tf.data.Dataset, loss_fn) -> Dict[str, float]:
    loss_a_metric = tf.keras.metrics.Mean()
    loss_b_metric = tf.keras.metrics.Mean()

    acc_a_metric = tf.keras.metrics.BinaryAccuracy()
    acc_b_metric = tf.keras.metrics.BinaryAccuracy()

    all_y_a = []
    all_p_a = []
    all_y_b = []
    all_p_b = []

    for x_batch, (y_a_batch, y_b_batch) in dataset:
        pred_a, pred_b = model(x_batch, training=False)
        loss_a = loss_fn(y_a_batch, pred_a)
        loss_b = loss_fn(y_b_batch, pred_b)

        loss_a_metric.update_state(loss_a)
        loss_b_metric.update_state(loss_b)
        acc_a_metric.update_state(y_a_batch, pred_a)
        acc_b_metric.update_state(y_b_batch, pred_b)

        all_y_a.append(y_a_batch.numpy())
        all_p_a.append(pred_a.numpy())
        all_y_b.append(y_b_batch.numpy())
        all_p_b.append(pred_b.numpy())

    y_a = np.vstack(all_y_a)
    p_a = np.vstack(all_p_a)
    y_b = np.vstack(all_y_b)
    p_b = np.vstack(all_p_b)

    return {
        "loss_a": float(loss_a_metric.result().numpy()),
        "loss_b": float(loss_b_metric.result().numpy()),
        "accuracy_a": float(acc_a_metric.result().numpy()),
        "accuracy_b": float(acc_b_metric.result().numpy()),
        "f1_a": float(_f1_from_arrays(y_a, p_a)),
        "f1_b": float(_f1_from_arrays(y_b, p_b)),
    }
