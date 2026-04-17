from typing import List, Tuple

import tensorflow as tf


def _zeros_like_or_none(grad, var):
    if grad is None:
        return tf.zeros_like(var)
    return grad


def flatten_gradients(grads: List[tf.Tensor], vars_list: List[tf.Variable]) -> tf.Tensor:
    flat_parts = []
    for grad, var in zip(grads, vars_list):
        g = _zeros_like_or_none(grad, var)
        flat_parts.append(tf.reshape(g, [-1]))
    return tf.concat(flat_parts, axis=0)


def cosine_similarity(grads_a: List[tf.Tensor], grads_b: List[tf.Tensor], vars_list: List[tf.Variable], eps: float = 1e-12) -> tf.Tensor:
    flat_a = flatten_gradients(grads_a, vars_list)
    flat_b = flatten_gradients(grads_b, vars_list)

    dot = tf.reduce_sum(flat_a * flat_b)
    denom = tf.norm(flat_a) * tf.norm(flat_b)
    return dot / (denom + eps)


def apply_pcgrad(
    grads_a: List[tf.Tensor],
    grads_b: List[tf.Tensor],
    vars_list: List[tf.Variable],
    eps: float = 1e-12,
) -> Tuple[List[tf.Tensor], List[tf.Tensor], tf.Tensor]:
    flat_a = flatten_gradients(grads_a, vars_list)
    flat_b = flatten_gradients(grads_b, vars_list)

    dot_ab = tf.reduce_sum(flat_a * flat_b)
    norm_a_sq = tf.reduce_sum(flat_a * flat_a)
    norm_b_sq = tf.reduce_sum(flat_b * flat_b)
    cosine = dot_ab / (tf.sqrt(norm_a_sq) * tf.sqrt(norm_b_sq) + eps)

    if dot_ab >= 0:
        # Keep gradient shapes stable for downstream summation.
        proc_a = [_zeros_like_or_none(g, v) for g, v in zip(grads_a, vars_list)]
        proc_b = [_zeros_like_or_none(g, v) for g, v in zip(grads_b, vars_list)]
        return proc_a, proc_b, cosine

    scale_a = dot_ab / (norm_b_sq + eps)

    scale_b = dot_ab / (norm_a_sq + eps)

    proc_a = []
    proc_b = []
    for g_a, g_b, var in zip(grads_a, grads_b, vars_list):
        ga = _zeros_like_or_none(g_a, var)
        gb = _zeros_like_or_none(g_b, var)
        proj_a = ga - scale_a * gb
        proj_b = gb - scale_b * ga
        proc_a.append(proj_a)
        proc_b.append(proj_b)

    return proc_a, proc_b, cosine
