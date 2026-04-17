import os

SEED = int(os.getenv("SEED", "42"))

NUM_FEATURES = int(os.getenv("NUM_FEATURES", "20"))
TRAIN_SAMPLES = int(os.getenv("TRAIN_SAMPLES", "6000"))
VAL_SAMPLES = int(os.getenv("VAL_SAMPLES", "1500"))
TEST_SAMPLES = int(os.getenv("TEST_SAMPLES", "1500"))

BATCH_SIZE = int(os.getenv("BATCH_SIZE", "64"))
EPOCHS = int(os.getenv("EPOCHS", "15"))
LEARNING_RATE = float(os.getenv("LEARNING_RATE", "0.001"))

RESULTS_DIR = os.getenv("RESULTS_DIR", "results")
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))
