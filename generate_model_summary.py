import io
from pathlib import Path

import tensorflow as tf

from src import config
from src.model import MultiTaskModel


def capture_summary(model: tf.keras.Model, title: str) -> str:
    stream = io.StringIO()
    stream.write(f"{title}\n")
    stream.write("=" * len(title) + "\n")
    model.summary(print_fn=lambda x: stream.write(x + "\n"))
    stream.write("\n")
    return stream.getvalue()


def main() -> None:
    Path(config.RESULTS_DIR).mkdir(parents=True, exist_ok=True)

    multitask_model = MultiTaskModel(num_features=config.NUM_FEATURES)
    graph_model = multitask_model.build_graph()

    dummy_input = tf.keras.Input(shape=(config.NUM_FEATURES,))
    backbone_model = tf.keras.Model(
        inputs=dummy_input,
        outputs=multitask_model.backbone(dummy_input),
        name="shared_backbone_model",
    )

    output_text = ""
    output_text += capture_summary(backbone_model, "Shared Backbone Summary")
    output_text += capture_summary(graph_model, "Full Multi-Task Model Summary")

    output_path = Path(config.RESULTS_DIR) / "model_architecture.txt"
    output_path.write_text(output_text, encoding="utf-8")

    print(output_text)


if __name__ == "__main__":
    main()
