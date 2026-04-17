import tensorflow as tf


class SharedBackbone(tf.keras.Model):
    def __init__(self, hidden_dim: int = 64, dropout: float = 0.15, name: str = "shared_backbone"):
        super().__init__(name=name)
        self.net = tf.keras.Sequential(
            [
                tf.keras.layers.Dense(hidden_dim, activation="relu"),
                tf.keras.layers.BatchNormalization(),
                tf.keras.layers.Dropout(dropout),
                tf.keras.layers.Dense(hidden_dim, activation="relu"),
                tf.keras.layers.BatchNormalization(),
            ],
            name="backbone_layers",
        )

    def call(self, inputs, training=False):
        return self.net(inputs, training=training)


class MultiTaskModel(tf.keras.Model):
    def __init__(self, num_features: int, hidden_dim: int = 64):
        super().__init__(name="multitask_model")
        self.num_features = num_features
        self.backbone = SharedBackbone(hidden_dim=hidden_dim)
        self.head_a = tf.keras.Sequential(
            [
                tf.keras.layers.Dense(32, activation="relu"),
                tf.keras.layers.Dense(1, activation="sigmoid", name="task_a_output"),
            ],
            name="head_a",
        )
        self.head_b = tf.keras.Sequential(
            [
                tf.keras.layers.Dense(32, activation="relu"),
                tf.keras.layers.Dense(1, activation="sigmoid", name="task_b_output"),
            ],
            name="head_b",
        )

    def call(self, inputs, training=False):
        shared = self.backbone(inputs, training=training)
        pred_a = self.head_a(shared, training=training)
        pred_b = self.head_b(shared, training=training)
        return pred_a, pred_b

    def build_graph(self):
        x = tf.keras.Input(shape=(self.num_features,))
        return tf.keras.Model(inputs=[x], outputs=self.call(x), name=self.name)
