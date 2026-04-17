import argparse
from typing import List

import tensorflow as tf

from src import config
from src.data import build_datasets
from src.metrics import evaluate_multitask
from src.model import MultiTaskModel
from src.training_utils import ensure_dir, merge_final_metrics, save_representations, set_seed, write_csv_rows


def train_baseline(epochs: int, batch_size: int, learning_rate: float, results_dir: str) -> None:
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

    for epoch in range(1, epochs + 1):
        train_loss_a = tf.keras.metrics.Mean()
        train_loss_b = tf.keras.metrics.Mean()

        for x_batch, (y_a_batch, y_b_batch) in train_ds:
            with tf.GradientTape() as tape:
                pred_a, pred_b = model(x_batch, training=True)
                loss_a = loss_fn(y_a_batch, pred_a)
                loss_b = loss_fn(y_b_batch, pred_b)
                total_loss = loss_a + loss_b

            grads = tape.gradient(total_loss, model.trainable_variables)
            grad_var = [(g, v) for g, v in zip(grads, model.trainable_variables) if g is not None]
            optimizer.apply_gradients(grad_var)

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
    write_csv_rows(f"{results_dir}/baseline_metrics.csv", headers, history)

    final_val_metrics = evaluate_multitask(model, val_ds, loss_fn)
    merge_final_metrics(f"{results_dir}/final_metrics.json", "baseline", final_val_metrics)

    x_test, y_test_a, y_test_b = test_arrays
    save_representations(f"{results_dir}/representations_baseline.npz", model, x_test, y_test_a, y_test_b)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train baseline MTL model with naive loss summation.")
    parser.add_argument("--epochs", type=int, default=config.EPOCHS)
    parser.add_argument("--batch-size", type=int, default=config.BATCH_SIZE)
    parser.add_argument("--learning-rate", type=float, default=config.LEARNING_RATE)
    parser.add_argument("--results-dir", type=str, default=config.RESULTS_DIR)
    args = parser.parse_args()

    train_baseline(
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        results_dir=args.results_dir,
    )
