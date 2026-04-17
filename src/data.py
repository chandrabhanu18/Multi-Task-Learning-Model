from typing import Tuple

import numpy as np
import tensorflow as tf


def generate_synthetic_multitask_data(
    n_samples: int,
    n_features: int,
    seed: int,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n_samples, n_features)).astype(np.float32)

    noise_a = 0.35 * rng.normal(size=n_samples)
    noise_b = 0.35 * rng.normal(size=n_samples)

    # Task A and Task B use partially opposing signal from feature 0.
    logit_a = 1.2 * x[:, 0] + 0.9 * x[:, 1] - 0.7 * x[:, 2] + noise_a
    logit_b = -1.2 * x[:, 0] + 0.8 * x[:, 1] + 0.6 * x[:, 3] + noise_b

    y_a = (logit_a > 0.0).astype(np.float32).reshape(-1, 1)
    y_b = (logit_b > 0.0).astype(np.float32).reshape(-1, 1)
    return x, y_a, y_b


def create_dataset(
    x: np.ndarray,
    y_a: np.ndarray,
    y_b: np.ndarray,
    batch_size: int,
    shuffle: bool,
    seed: int,
) -> tf.data.Dataset:
    ds = tf.data.Dataset.from_tensor_slices((x, (y_a, y_b)))
    if shuffle:
        ds = ds.shuffle(buffer_size=len(x), seed=seed, reshuffle_each_iteration=True)
    return ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)


def build_datasets(
    train_samples: int,
    val_samples: int,
    test_samples: int,
    n_features: int,
    batch_size: int,
    seed: int,
):
    x_train, y_train_a, y_train_b = generate_synthetic_multitask_data(
        train_samples, n_features, seed
    )
    x_val, y_val_a, y_val_b = generate_synthetic_multitask_data(
        val_samples, n_features, seed + 1
    )
    x_test, y_test_a, y_test_b = generate_synthetic_multitask_data(
        test_samples, n_features, seed + 2
    )

    train_ds = create_dataset(x_train, y_train_a, y_train_b, batch_size, True, seed)
    val_ds = create_dataset(x_val, y_val_a, y_val_b, batch_size, False, seed)
    test_ds = create_dataset(x_test, y_test_a, y_test_b, batch_size, False, seed)

    test_arrays = (x_test, y_test_a, y_test_b)
    return train_ds, val_ds, test_ds, test_arrays
