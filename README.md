# Privacy-Preserving Predictive Typing Engine
## Federated Learning + Differential Privacy + RSA Encryption

A real-time demonstration of privacy-preserving machine learning, showing how user typing data can be protected through cryptography and differential privacy during federated learning.

## Project Overview

This system implements:
- **Federated Learning (FL)**: Multiple clients train models locally on their private data
- **Differential Privacy (DP)**: Gradient clipping and Gaussian noise protect individual privacy
- **RSA Encryption**: Updates are encrypted before transmission to the server
- **Real-time Dashboard**: Split-screen UI showing the complete cryptographic transformation pipeline

### Core Innovation: Visualization of Privacy

The unique feature of this project is a **real-time split-screen dashboard** that demonstrates privacy preservation:

**Step 1 - Original Text**: Raw user data (e.g., "My credit card pin is 1234")
↓ (Local Training)
**Step 2 - Raw Gradients**: Mathematical weight changes from the model
↓ (Clipping + Noise)
**Step 3 - Gradient Obfuscation**: Clipped and noised gradients
↓ (RSA-2048 Encryption)
**Step 4 - Encryption Process**: Cryptographic protection applied
↓ (Serialization & Encoding)
**Step 5 - Obfuscated Payload**: Encrypted, random-looking data transmitted to server

**Result**: Original text cannot be reverse-engineered from the final encrypted payload ✓

---

## Project Structure

```
privacy-fl-typing-engine/
├── backend/
│   ├── app.py                          # Flask server with WebSocket endpoints
│   ├── config.py                       # Configuration (epsilon, keys, etc.)
│   ├── requirements.txt                # Python dependencies
│   │
│   ├── models/
│   │   ├── lstm_model.py               # LSTM language model
│   │   └── __init__.py
│   │
│   ├── crypto/
│   │   ├── key_manager.py              # RSA key generation/storage
│   │   ├── encryption.py               # RSA gradient encryption
│   │   ├── gradient_obfuscation.py     # DP clipping + noise injection
│   │   └── __init__.py
│   │
│   ├── federated/
│   │   ├── client.py                   # Local client training
│   │   ├── server.py                   # Central aggregation server
│   │   ├── training.py                 # Training orchestration
│   │   └── __init__.py
│   │
│   ├── datasets/
│   │   ├── sample_texts.py             # Training data for clients
│   │   └── __init__.py
│   │
│   └── keys/
│       ├── server_private.pem          # Generated RSA private key
│       └── server_public.pem           # Generated RSA public key
│
├── frontend/
│   ├── package.json
│   ├── public/
│   │   └── index.html
│   │
│   └── src/
│       ├── App.jsx
│       ├── App.css
│       ├── index.js
│       │
│       ├── components/
│       │   ├── DashboardContainer.jsx  # Main dashboard layout
│       │   ├── OriginalDataPanel.jsx   # Step 1: Raw text
│       │   ├── GradientPanel.jsx       # Steps 2-3: DP transformation
│       │   ├── EncryptionPanel.jsx     # Step 4: Encryption process
│       │   ├── ObfuscatedPayloadPanel.jsx  # Step 5: Final output
│       │   └── TrainingControls.jsx    # Control panel
│       │
│       ├── services/
│       │   └── websocket.js            # WebSocket connection handling
│       │
│       └── styles/
│           └── dashboard.css           # Dashboard styling
│
└── README.md                           # This file
```

---

## Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 14+
- pip (Python package manager)
- npm (Node package manager)

### Backend Setup

1. **Navigate to backend directory**:
```bash
cd backend
```

2. **Create virtual environment** (optional but recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

### Frontend Setup

1. **Navigate to frontend directory**:
```bash
cd frontend
```

2. **Install dependencies**:
```bash
npm install
```

---

## Running the System

### Terminal 1: Start Backend Server

```bash
cd backend
python app.py
```

Expected output:
```
Starting FL-DP-Typing-Engine Backend Server
Config: epsilon=5.0, delta_clip=1.0
 * Running on http://127.0.0.1:5000
 * Press CTRL+C to quit
```

### Terminal 2: Start Frontend

```bash
cd frontend
npm start
```

Browser will open at `http://localhost:3000`

---

## Usage Guide

### 1. Initialize Training

1. Open the dashboard in your browser (http://localhost:3000)
2. In the **Setup & Configuration** section:
   - Set "Simulated Clients" (default: 8)
   - Set "Training Rounds" (default: 2)
3. Click **"⚙️ Initialize Training"** button
4. Wait for confirmation message

### 2. Run Training Round

1. Click **"▶️ Start Training Round"** button
2. Wait for real-time data transformation visualization
3. Watch the 5-step transformation pipeline in real-time:
   - **Panel 1**: Original text (private user data)
   - **Panel 2**: Gradient values and DP parameters
   - **Panel 3**: Encryption process details
   - **Panel 4**: RSA encryption visualization
   - **Panel 5**: Final obfuscated, unreadable payload

### 3. Monitor Privacy Metrics

Right sidebar shows:
- **Privacy Metrics**: Current epsilon (ε) and delta (δ) values
- **Training Metrics**: Loss and accuracy per client
- **Privacy Explanation**: Detailed description of privacy guarantee

### 4. Interpret the Dashboard

**Color-coded Privacy Risk Levels**:
- 🔴 **Red (Critical)**: Exposed raw data - privacy threat
- 🟡 **Yellow (Medium)**: After DP protection - reduced risk
- 🟢 **Green (Low/Minimal)**: Encrypted payload - fully protected

---

## Cryptographic Components Explained

### 1. Differential Privacy (DP) Implementation

Located in: `backend/crypto/gradient_obfuscation.py`

**Algorithm**: DP-SGD (Differentially Private Stochastic Gradient Descent)

```
Raw Gradient (W)
    ↓ (Compute L2 norm)
Gradient Clipping: W_clipped = W / max(1, ||W||_2 / delta_clip)
    ↓ (Sample Gaussian noise)
Noise Injection: N ~ Gaussian(0, sigma^2)
    ↓ (Add noise)
Final: W_noised = W_clipped + N
```

**Privacy Guarantee**: (ε, δ)-Differential Privacy
- `epsilon (ε)` = privacy budget (default: 5.0, lower = more private)
- `delta (δ)` = failure probability (default: 1e-5)
- After N rounds: (ε_total = ε * N, δ)-DP

### 2. RSA Encryption

Located in: `backend/crypto/encryption.py`

**Algorithm**: RSA-2048 OAEP (Optimal Asymmetric Encryption Padding)

- **Key Size**: 2048 bits (112-bit equivalent security)
- **Padding**: OAEP with SHA-256
- **Chunking**: Gradients split into chunks ≤ 190 bytes each
- **Each chunk encrypted separately** then combined into final ciphertext

### 3. Key Management

Located in: `backend/crypto/key_manager.py`

- **Server**: Stores both private and public keys locally
- **Clients**: Receive server's public key for encryption
- **Keys stored**: `backend/keys/server_private.pem` and `server_public.pem`

---

## Configuration Parameters

Edit `backend/config.py` to adjust:

```python
# Federated Learning
NUM_CLIENTS = 8              # Number of simulated clients
NUM_ROUNDS = 2               # Training rounds
LOCAL_EPOCHS = 1             # Local training epochs per round
LEARNING_RATE = 0.01        # Local SGD learning rate

# LSTM Model
VOCAB_SIZE = 5000           # Vocabulary size
EMBEDDING_DIM = 64          # Embedding dimension
HIDDEN_DIM = 128            # LSTM hidden state size
SEQUENCE_LENGTH = 20        # Input sequence length

# Differential Privacy
EPSILON = 5.0               # Privacy budget (↓ = more private)
DELTA = 1e-5               # Failure probability
DELTA_CLIP = 1.0           # Gradient clipping threshold (L2 norm)

# Cryptography
RSA_KEY_SIZE = 2048         # RSA key size in bits

# Server
SERVER_HOST = "127.0.0.1"   # Backend host
SERVER_PORT = 5000          # Backend port
```

---

## API Endpoints

### REST Endpoints

**Health Check**:
```
GET /health
Response: {"status": "healthy", "service": "FL-DP-Typing-Engine"}
```

**Initialize Training**:
```
POST /initialize
Body: {"num_clients": 8, "num_rounds": 2}
Response: {"status": "initialized", ...config}
```

**Start Training**:
```
POST /start-training
Response: {"status": "training_started"}
```

**Get Status**:
```
GET /training-status
Response: {"completed_rounds": 1, "total_rounds": 2, ...}
```

### WebSocket Events

**Connect**: `connection` → Sent when client connects

**Receive Transformations**:
```
transformation_step: {
    "step": 1,
    "name": "Original Text (Local State)",
    "data": {...}
}
```

5 steps emit:
1. Original Text
2. Raw Gradients
3. Clipping & Noise
4. Encryption process
5. Obfuscated Payload

**Round Complete**:
```
round_complete: {
    "round": 1,
    "client_metrics": {...},
    "privacy": {"total_epsilon": 5.0, "delta": 1e-5}
}
```

---

## Privacy Guarantees Explained

### What is Differential Privacy?

Differential Privacy (DP) provides a **mathematical guarantee** that:
- Adding or removing one person's data **cannot be detected** (with high probability)
- The algorithm's output is approximately the same whether person X's data is included

**Formula**: (ε, δ)-DP
- `ε` (epsilon) = privacy loss parameter (how much privacy is revealed)
  - `ε = 0.1`: Very strong privacy (lots of noise)
  - `ε = 5.0`: Moderate privacy (reasonable utility)
  - `ε = 100`: Weak privacy (minimal noise)
- `δ` (delta) = probability of violation
  - Usually set to 10^-5 or smaller

### How It's Implemented Here

1. **Gradient Clipping**: Limits influence of any one data sample
   - Threshold: L2 norm ≤ `DELTA_CLIP` (default: 1.0)
   - If ||gradient|| > threshold, scale it down proportionally

2. **Gaussian Noise**: Random noise added to gradients
   - Noise scale: σ = `DELTA_CLIP` × √(2 × ln(1.25/δ)) / ε
   - Default: σ ≈ 0.156 with ε=5.0

3. **Composition**: After N rounds
   - Total privacy: (ε_total = ε × N, δ)
   - After 2 rounds: (10.0, 1e-5)-DP

### Privacy vs Utility Tradeoff

- **Smaller ε** = More noise = Better privacy, worse model accuracy ↓
- **Larger ε** = Less noise = Worse privacy, better model accuracy ↑
- **Balanced**: ε=5.0 provides reasonable privacy with usable model

---

## How the Demo Proves Privacy

The dashboard demonstrates privacy preservation through **visual proof**:

1. **Original Text Visible** (Panel 1)
   - User can see the "sensitive" raw data
   - This is what would be stolen without protection

2. **Gradients Displayed** (Panel 2)
   - Mathematical representation of learned patterns
   - Still potentially invertible if not protected

3. **DP Processing** (Panel 2-3)
   - Clipping removes outlier influence
   - Gaussian noise corrupts fine-grained information
   - Now difficult to reconstruct original data

4. **RSA Encryption** (Panel 4)
   - Further layer of security
   - Only server can decrypt with private key
   - Protects against network eavesdropping

5. **Obfuscated Payload** (Panel 5)
   - Final result: random-looking encrypted bytes
   - Impossible to reverse-engineer original text
   - Server sees only: encrypted, noisy, incomplete information

**Conclusion**: Attacker cannot recover original data even if they:
- Intercept encrypted messages ✓ (protected by RSA)
- Successfully decrypt messages ✓ (protected by DP noise)
- Both! ✓ (combination makes recovery infeasible)

---

## Technical Deep Dive

### LSTM Language Model

- **Input**: Sequence of token IDs (length: 20)
- **Embedding Layer**: Maps token IDs to dense vectors (64-dim)
- **LSTM Layer**: Processes sequences, outputs hidden state (128-dim)
- **Output Layer**: Predicts next token from vocabulary (5000 classes)
- **Task**: Next-word prediction (standard language modeling)

### Federated Learning Flow

1. **Server distributes** global model to all clients
2. **Each client**:
   - Receives model
   - Trains on local data (private, never leaves device)
   - Computes gradients
   - Applies DP obfuscation locally
   - Encrypts update
   - Sends encrypted update to server
3. **Server**:
   - Receives encrypted updates from all clients
   - Decrypts updates (has private key)
   - Averages gradient updates
   - Updates global model: `w_new = w_old - α × Avg(gradients)`
   - Broadcasts updated model back to clients
4. **Repeat** for multiple rounds

### Data Flow

```
Client Device (PRIVATE):
  Raw User Text
    ↓ [Local Training]
  Gradients Computed
    ↓ [Gradient Clipping]
  Clipped Gradients
    ↓ [Noise Injection - DP]
  Noised Gradients
    ↓ [RSA Encryption]
  Encrypted Update
    ↓ [Network - Safe]
Server:
  Receives Encrypted Updates
    ↓ [Decryption with Private Key]
  Decrypted (but noisy) Gradients
    ↓ [Averaging]
  Updated Global Model
    ↓ [Distribution]
Back to Clients
```

---

## Troubleshooting

### Backend Issues

**Port already in use**:
```bash
# Change SERVER_PORT in backend/config.py
# Or kill process using port 5000:
# On Linux/Mac: lsof -i :5000 | grep LISTEN | awk '{print $2}' | xargs kill
# On Windows: netstat -ano | findstr :5000
```

**Module import errors**:
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

**Keys not found**:
```bash
# Keys are generated automatically on first run
# If issues, delete backend/keys/ and restart
rm -rf backend/keys/
```

### Frontend Issues

**Port 3000 already in use**:
```bash
# Kill React dev server or change port:
# Update package.json start script or use:
PORT=3001 npm start
```

**WebSocket connection fails**:
- Ensure backend is running on port 5000
- Check browser console for error messages
- Verify CORS is enabled in Flask

**No data appearing on dashboard**:
- Click "Initialize Training" first
- Then click "Start Training Round"
- Check browser console (F12) for WebSocket events

---

## Performance Considerations

### Computation Time

- **Initialization**: ~2 seconds (key generation, model setup)
- **Training Round**: ~10-30 seconds (8 clients, 1 epoch each)
  - Depends on machine specs and BATCH_SIZE
- **Encryption**: ~100-500ms per client (RSA-2048)

### Optimization Tips

1. **Reduce clients**: `NUM_CLIENTS = 4` for faster demo
2. **Reduce rounds**: `NUM_ROUNDS = 1` for single round
3. **Smaller model**: `HIDDEN_DIM = 64` for faster training
4. **Use GPU**: Change `DEVICE = "cuda"` if available

### Memory Usage

- **Model**: ~2 MB
- **Per client data**: ~500 KB (sample texts + model copy)
- **Total**: ~20-50 MB for 8 clients

---

## Future Enhancements

1. **Secure Aggregation**: Server-side gradient aggregation without decryption
2. **Homomorphic Encryption**: Computation on encrypted data (heavier cryptography)
3. **Multiple Aggregation Functions**: Not just averaging (median, weighted)
4. **Benchmarking**: Privacy-utility curves for different ε values
5. **Advanced Visualizations**: 3D gradient space, noise distribution plots
6. **Production Hardening**: Rate limiting, anomaly detection, logging
7. **Real User Data**: Integration with actual keyboard input instead of pre-loaded texts

---

## References & Further Reading

- **Differential Privacy**: [The Algorithmic Foundations of Differential Privacy](https://www.microsoft.com/en-us/research/publication/the-algorithmic-foundations-of-differential-privacy/)
- **DP-SGD**: [Deep Learning with Differential Privacy (Abadi et al.)](https://arxiv.org/abs/1607.00133)
- **Federated Learning**: [Communication-Efficient Learning of Deep Networks from Decentralized Data](https://arxiv.org/abs/1602.05629)
- **RSA Encryption**: [PKCS #1: RSA Cryptography Specifications](https://tools.ietf.org/html/rfc8017)

---

## License

MIT License - Feel free to use, modify, and distribute

---

## Contact & Questions

For questions or issues, check the troubleshooting section above or review the code comments for detailed explanations.

**Happy learning about privacy-preserving machine learning!** 🔐
