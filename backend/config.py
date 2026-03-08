# Configuration for Privacy-Preserving Predictive Typing Engine

# Federated Learning Configuration
NUM_CLIENTS = 8
NUM_ROUNDS = 2
LOCAL_EPOCHS = 1
LEARNING_RATE = 0.01
BATCH_SIZE = 8

# LSTM Model Configuration
VOCAB_SIZE = 5000
EMBEDDING_DIM = 64
HIDDEN_DIM = 128
SEQUENCE_LENGTH = 20

# Differential Privacy Configuration
EPSILON = 5.0  # Privacy budget
DELTA = 1e-5   # Probability of privacy violation
DELTA_CLIP = 1.0  # Gradient clipping threshold (L2 norm)

# Cryptography Configuration
RSA_KEY_SIZE = 2048
KEY_STORAGE_PATH = "backend/keys"

# Server Configuration
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5000
WEBSOCKET_NAMESPACE = "/demo-stream"

# Training Configuration
SEED = 42
DEVICE = "cpu"  # Use "cuda" for GPU
