import argparse
from typing import List

import tensorflow as tf

from src import config
from src.data import build_datasets
from src.metrics import evaluate_multitask
from src.model import MultiTaskModel
from src.pcgrad import apply_pcgrad
from src.training_utils import (
    ensure_dir,
    merge_final_metrics,
    save_representations,
    set_seed,
    write_csv_rows,
    write_gradient_conflicts,
)


def train_pcgrad(epochs: int, batch_size: int, learning_rate: float, results_dir: str) -> None:
    set_seed(config.SEED)
    ensure_dir(results_dir)

    train_ds, val_ds, _, test_arrays = build_datasets(
        train_samples=config.TRAIN_SAMPLES,
        val_samples=config.VAL_SAMPLES,
        test_samples=config.TEST_SAMPLES,
        n_features=config.NUM_FEATURES,
        batch_size=batch_size,
        seed=config.SEED,
    )

    model = MultiTaskModel(num_features=config.NUM_FEATURES)
    optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)
    loss_fn = tf.keras.losses.BinaryCrossentropy()

    history: List[dict] = []
    conflicts: List[dict] = []

    step = 0
    for epoch in range(1, epochs + 1):
        train_loss_a = tf.keras.metrics.Mean()
        train_loss_b = tf.keras.metrics.Mean()

        for x_batch, (y_a_batch, y_b_batch) in train_ds:
            step += 1
            with tf.GradientTape(persistent=True) as tape:
                pred_a, pred_b = model(x_batch, training=True)
                loss_a = loss_fn(y_a_batch, pred_a)
                loss_b = loss_fn(y_b_batch, pred_b)

            shared_vars = model.backbone.trainable_variables
            head_a_vars = model.head_a.trainable_variables
            head_b_vars = model.head_b.trainable_variables

            grad_shared_a = tape.gradient(loss_a, shared_vars)
            grad_shared_b = tape.gradient(loss_b, shared_vars)
            grad_head_a = tape.gradient(loss_a, head_a_vars)
            grad_head_b = tape.gradient(loss_b, head_b_vars)
            del tape

            proc_a, proc_b, cosine = apply_pcgrad(grad_shared_a, grad_shared_b, shared_vars)
            final_shared = [g_a + g_b for g_a, g_b in zip(proc_a, proc_b)]

            all_vars = shared_vars + head_a_vars + head_b_vars
            all_grads = final_shared + grad_head_a + grad_head_b

            clipped_grads = [tf.clip_by_norm(g, 5.0) if g is not None else None for g in all_grads]
            grad_var = [(g, v) for g, v in zip(clipped_grads, all_vars) if g is not None]
            optimizer.apply_gradients(grad_var)

            conflicts.append({"step": step, "cosine_similarity": float(cosine.numpy())})
            train_loss_a.update_state(loss_a)
            train_loss_b.update_state(loss_b)

        val_metrics = evaluate_multitask(model, val_ds, loss_fn)
        history.append(
            {
                "epoch": epoch,
                "train_loss_a": float(train_loss_a.result().numpy()),
                "train_loss_b": float(train_loss_b.result().numpy()),
                "val_loss_a": val_metrics["loss_a"],
                "val_loss_b": val_metrics["loss_b"],
                "val_accuracy_a": val_metrics["accuracy_a"],
                "val_f1_a": val_metrics["f1_a"],
                "val_accuracy_b": val_metrics["accuracy_b"],
                "val_f1_b": val_metrics["f1_b"],
            }
        )

    headers = [
        "epoch",
        "train_loss_a",
        "train_loss_b",
        "val_loss_a",
        "val_loss_b",
        "val_accuracy_a",
        "val_f1_a",
        "val_accuracy_b",
        "val_f1_b",
    ]
    write_csv_rows(f"{results_dir}/pcgrad_metrics.csv", headers, history)
    write_gradient_conflicts(f"{results_dir}/gradient_conflict.csv", conflicts)

    final_val_metrics = evaluate_multitask(model, val_ds, loss_fn)
    merge_final_metrics(f"{results_dir}/final_metrics.json", "pcgrad", final_val_metrics)

    x_test, y_test_a, y_test_b = test_arrays
    save_representations(f"{results_dir}/representations_pcgrad.npz", model, x_test, y_test_a, y_test_b)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train MTL model with PCGrad gradient surgery.")
    parser.add_argument("--epochs", type=int, default=config.EPOCHS)
    parser.add_argument("--batch-size", type=int, default=config.BATCH_SIZE)
    parser.add_argument("--learning-rate", type=float, default=config.LEARNING_RATE)
    parser.add_argument("--results-dir", type=str, default=config.RESULTS_DIR)
    args = parser.parse_args()

    train_pcgrad(
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        results_dir=args.results_dir,
    )
