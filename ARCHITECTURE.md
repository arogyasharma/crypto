# Architecture Overview

## System Design

```
┌─────────────────────────────────────────────────────────────────┐
│                     CLIENT DEVICES (Simulated)                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Client 1-N                                                │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │                                                            │  │
│  │  1. Load Private Text Data                                │  │
│  │     ├─ Client 1: "My credit card pin is 1234..."         │  │
│  │     ├─ Client 2: "I visited the bank today..."           │  │
│  │     └─ Client 3-N: ...                                   │  │
│  │                                                            │  │
│  │  2. Train LSTM Model Locally                              │  │
│  │     ├─ Input: Sequence of tokens (20-word window)        │  │
│  │     ├─ Forward pass: Embedding → LSTM → Output          │  │
│  │     ├─ Loss: Cross-entropy (next word prediction)       │  │
│  │     └─ Backward: Compute gradients via backprop         │  │
│  │                                                            │  │
│  │  3. Compute Raw Gradients                                 │  │
│  │     ├─ Shape: (vocab, embedding_dim) + (hidden, vocab)  │  │
│  │     ├─ Values: Weight changes from one training step     │  │
│  │     └─ Risk: Could potentially be inverted to data       │  │
│  │                                                            │  │
│  │  4. Apply Differential Privacy (DP-SGD)                  │  │
│  │     ├─ STEP A: Gradient Clipping                         │  │
│  │     │   ├─ Compute L2 norm: ||G||_2                     │  │
│  │     │   └─ Clip: G' = G / max(1, ||G||/threshold)      │  │
│  │     │                                                      │  │
│  │     └─ STEP B: Gaussian Noise Injection                  │  │
│  │         ├─ Sample: N ~ Gaussian(0, σ²)                  │  │
│  │         └─ Add: G_noised = G' + N                        │  │
│  │             (Now statistically private!)                  │  │
│  │                                                            │  │
│  │  5. Encrypt Gradients (RSA-2048)                          │  │
│  │     ├─ Serialize: {param_name: tensor_values, ...}      │  │
│  │     ├─ Encrypt: Each chunk with server's public key     │  │
│  │     ├─ Encode: Base64 for transmission                   │  │
│  │     └─ Result: Unreadable ciphertext                     │  │
│  │                                                            │  │
│  │  6. Send Encrypted Update                                 │  │
│  │     └─ HTTP POST: Only encrypted bytes leave device      │  │
│  │                                                            │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                 ↓                               │
│                         Encrypted Updates                       │
│                                 ↓                               │
└─────────────────────────────────────────────────────────────────┘
                                 ↓
                    Network (HTTPS - Safe)
                                 ↓
┌─────────────────────────────────────────────────────────────────┐
│                    CENTRAL SERVER (Flask)                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Server Aggregation                                        │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │                                                            │  │
│  │  1. Receive Encrypted Updates                             │  │
│  │     └─ Ciphertext from all N clients                      │  │
│  │                                                            │  │
│  │  2. Decrypt Updates (Private Key Only)                    │  │
│  │     ├─ Uses RSA private key (kept secret)                │  │
│  │     └─ Result: Decrypted, but still DP-noised gradients │  │
│  │         (Can't reverse-engineer original data!)           │  │
│  │                                                            │  │
│  │  3. Aggregate Gradients                                   │  │
│  │     ├─ Simple average: G_avg = (1/N) × Σ(G_i)           │  │
│  │     └─ Could use other aggregation methods               │  │
│  │                                                            │  │
│  │  4. Update Global Model                                   │  │
│  │     ├─ w_new = w_old - lr × G_avg                        │  │
│  │     └─ Model improves despite DP noise                   │  │
│  │                                                            │  │
│  │  5. Broadcast Updated Model                               │  │
│  │     └─ Send to all clients (no encryption needed)        │  │
│  │                                                            │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                   │
│  REST Endpoints:                 WebSocket Stream:              │
│  - POST /initialize              - /demo-stream                 │
│  - POST /start-training          - transformation_step event    │
│  - GET /training-status          - round_complete event         │
│  - GET /training-results         - training_complete event      │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
                                 ↓
                     Updated Global Model
                                 ↓
                         React Dashboard
                                 ↓
┌─────────────────────────────────────────────────────────────────┐
│                      VISUALIZATION LAYER                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  SPLIT-SCREEN DASHBOARD (Real-time Updates via WebSocket)      │
│                                                                   │
│  ┌────────┬────────┬────────┬────────┬────────┐               │
│  │ Panel1 │ Panel2 │ Panel3 │ Panel4 │ Panel5 │               │
│  │ ┌────┐ │ ┌────┐ │ ┌────┐ │ ┌────┐ │ ┌────┐ │               │
│  │ │ ▼  │ │ │ ▼  │ │ │ ▼  │ │ │ ▼  │ │ │ ▼  │ │               │
│  │ │Raw │ │ │Grad│ │ │Clip│ │ │RSA │ │ │Enc │ │               │
│  │ │Text│ │ │DP  │ │ │Noise│ │ │Enc │ │ │Out │ │               │
│  │ │    │ │ │    │ │ │    │ │ │    │ │ │    │ │               │
│  │ │🔴  │ │ │🟡  │ │ │🟡  │ │ │🟢  │ │ │🟢  │ │               │
│  │ └────┘ │ └────┘ │ └────┘ │ └────┘ │ └────┘ │               │
│  │        │        │        │        │        │               │
│  │ Origin │ Grad   │DP Proc │ RSA    │ Final  │               │
│  │ Text   │+Range  │ Param  │ Encrypt│ Output │               │
│  │ EXPOSED│ MEDIUM │ MEDIUM │ SAFE   │ SAFE   │               │
│  └────────┴────────┴────────┴────────┴────────┘               │
│                                                                   │
│  Right Sidebar: Metrics                                         │
│  - Privacy Guarantee (ε, δ)                                    │
│  - Client Loss/Accuracy                                        │
│  - Training Progress                                           │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Breakdown

### Backend Components

#### 1. Configuration (`config.py`)
- FL parameters (clients, rounds, learning rate)
- DP parameters (epsilon, delta, clipping threshold)
- LSTM architecture parameters
- Cryptography settings (RSA key size)
- Server settings (host, port)

#### 2. Models (`models/lstm_model.py`)
- **Input**: Token sequences (batch_size, 20)
- **Layers**:
  - Embedding(5000, 64): Maps token IDs to dense vectors
  - LSTM(64, 128): Processes sequences
  - Linear(128, 5000): Predicts next token
- **Training**: Cross-entropy loss, SGD optimizer
- **Forward**: Embedding → LSTM → Output
- **Gradients**: Computed via backpropagation

#### 3. Cryptography Modules

**Key Manager** (`crypto/key_manager.py`):
- Generates RSA-2048 keypair
- Stores private key (server only)
- Serves public key to clients
- Singleton pattern for easy access

**Encryption** (`crypto/encryption.py`):
- Serializes gradients to JSON (human-readable)
- RSA-encrypts in chunks (190 bytes each)
- OAEP padding with SHA-256
- Base64 encodes final ciphertext
- Encryption time tracking for visualization

**Gradient Obfuscation** (`crypto/gradient_obfuscation.py`):
- **Clipping**: L2 norm normalization
- **Noise**: Gaussian(0, σ²) sampling
- **σ Computation**: Based on DP-SGD theoretical bounds
- **Visualization**: Statistics for dashboard display
- **Privacy Accounting**: Composition across rounds

#### 4. Federated Learning

**Client** (`federated/client.py`):
- Holds copy of global model
- Trains on local private data for N epochs
- Extracts raw gradients
- Applies DP obfuscation
- Encrypts and returns update

**Server** (`federated/server.py`):
- Distributes global model to clients
- Receives encrypted gradient updates
- Decrypts (has private key)
- Aggregates via averaging
- Updates global model
- Broadcasts new model

**Training Orchestrator** (`federated/training.py`):
- Manages multiple clients
- Orchestrates training rounds
- Tracks metrics (loss, accuracy, privacy)
- Coordinates client-server communication
- Emits WebSocket events for visualization

#### 5. Flask Server (`app.py`)
- **REST Endpoints**:
  - `GET /health`: Server status
  - `POST /initialize`: Setup training
  - `POST /start-training`: Begin training loop
  - `GET /training-status`: Current progress
  - `GET /training-results`: Complete history

- **WebSocket Events** (`/demo-stream` namespace):
  - `transformation_step`: 5 steps emitted per round
  - `round_complete`: Round finished with metrics
  - `training_complete`: All rounds done
  - `error`: Error handling

---

### Frontend Components

#### Structure
```
frontend/
├── App.jsx (Root component)
├── App.css (Global styles)
├── index.js (React entry point)
│
├── components/
│   ├── DashboardContainer.jsx (Main layout, WebSocket listener)
│   ├── OriginalDataPanel.jsx (Step 1: Raw text, privacy risk)
│   ├── GradientPanel.jsx (Steps 2-3: DP transformation)
│   ├── EncryptionPanel.jsx (Step 4: RSA encryption)
│   ├── ObfuscatedPayloadPanel.jsx (Step 5: Final output)
│   └── TrainingControls.jsx (Setup & demo controls)
│
└── styles/
    └── dashboard.css (850+ lines of responsive styling)
```

#### DashboardContainer (Main Component)
- Connects to WebSocket on mount
- Listens for `transformation_step` events
- Stores step data in state
- Updates panels in real-time
- Manages training status

#### Panel Components
- **OriginalDataPanel**: Shows raw user text, warns about exposure risk
- **GradientPanel**: Displays DP transformation with parameters
- **EncryptionPanel**: Visualizes RSA encryption process
- **ObfuscatedPayloadPanel**: Shows final encrypted output, comparison table
- **TrainingControls**: Initialize training, start demo, configuration UI

#### Styling (`dashboard.css`)
- **Design**: Modern gradient background, glass-morphism cards
- **Layout**: Split-screen with responsive grid
- **Colors**: Risk-based (🔴 Red unsafe → 🟢 Green safe)
- **Animations**: Pulse effect for training status
- **Responsive**: Works on desktop, tablet, mobile

---

## Data Flow in One Round

```
1. CLIENT SIDE:

   Input Text: "My credit card pin is 1234..."
        ↓
   Tokenize: [4532, 23401, 456, ...]
        ↓
   Create Sequences: [[token1...20] → token21], ...
        ↓
   Forward Pass: Embedding(tokens) → LSTM → LogitsForNextWord
        ↓
   Compute Loss: CrossEntropy(predictions, targets)
        ↓
   Backward Pass: loss.backward() → Compute gradients
        ↓
   Raw Gradients Extracted:
   {
     'embedding.weight': tensor(shape=[5000, 64]),
     'lstm.weight_ih_l0': tensor(shape=[512, 64]),
     'lstm.weight_hh_l0': tensor(shape=[512, 128]),
     'fc.weight': tensor(shape=[128, 5000]),
     ...
   }
        ↓
   APPLY DP-SGD:
        ↓
   STEP 1 - Clip:
   - Compute L2 norm: ||G||_2 = sqrt(sum(g² for all g))
   - If norm > 1.0: G' = G * (1.0 / norm)
   - Else: G' = G (no clipping needed)
        ↓
   STEP 2 - Add Noise:
   - Sample N ~ Gaussian(0, σ²) same shape as G'
   - σ ≈ 0.156 (computed from epsilon=5.0)
   - G_noised = G' + N
        ↓
   ENCRYPT:
   - Serialize to JSON (human-readable format)
   - Split into 190-byte chunks
   - For each chunk:
     * RSA encrypt with server's public key
   - Combine all encrypted chunks
   - Base64 encode → Ciphertext
        ↓
   TRANSMISSION:
   - POST /update with encrypted payload
   - Network sees only: random bytes, indecipherable
        ↓

2. SERVER SIDE:

   Receive Encrypted Update (from client)
        ↓
   Store for later aggregation
        ↓
   (Repeat for all N clients)
        ↓
   AGGREGATE:
   - Decrypt all updates using server's private key
   - Average: G_avg = (1/N) * Σ(G_i)
   - Note: Due to DP noise, gradients are noisy
   - This noise provides privacy!
        ↓
   UPDATE MODEL:
   - w_new = w_old - lr * G_avg (0.01 learning rate)
   - Model learns despite noise (convergence!)
        ↓
   BROADCAST:
   - Send updated w_new to all clients
   - Clients receive and update their local model
        ↓

3. VISUALIZATION:

   (Parallel to training, WebSocket streams events)

   emit('transformation_step', {step: 1, data: {text: "..."}})
        ↓ [150ms]
   emit('transformation_step', {step: 2, data: {gradients: {...}}})
        ↓ [100ms]
   emit('transformation_step', {step: 3, data: {clipped: {...}, noise: {...}}})
        ↓ [100ms]
   emit('transformation_step', {step: 4, data: {encryption_time: 245}})
        ↓ [100ms]
   emit('transformation_step', {step: 5, data: {payload: "yZ3K..."}})
        ↓
   Dashboard updates all 5 panels simultaneously
   Metrics sidebar shows privacy guarantee
```

---

## Privacy & Security Properties

### Differential Privacy (DP-SGD)

**How It Works**:
1. **Clipping**: Limits any one user's influence to ≤ 1.0 unit
2. **Noise**: Random Gaussian noise "drowns out" individual signals
3. **Composition**: After N rounds, total privacy budget = ε × N

**Math**:
- σ = δ_clip × √(2 × ln(1.25/δ)) / ε
- With ε=5.0, δ=1e-5: σ ≈ 0.156
- Privacy guarantee: (εN, δ)-DP after N rounds

**Interpretation**:
- An attacker cannot distinguish:
  - "Did user X's data contribute?" with >99.9% probability
  - Because the output looks the same both ways (due to noise)

**Privacy-Utility Tradeoff**:
- ε=0.1: Ultra-private (massive noise, unusable model)
- ε=5.0: Balanced (this project - moderate privacy, workable model)
- ε=100: Weak privacy (minimal noise, excellent model)

### RSA Encryption

**Security**:
- 2048-bit RSA = 112-bit equivalent key strength
- OAEP padding prevents chosen plaintext attacks
- Only entity with private key can decrypt

**In This System**:
- Protects against network eavesdropping
- Server gets encrypted updates
- Even if attacker intercepts, can't read without private key
- Adds **defense in depth** with DP (dual protection)

### Combined Security

**If DP alone** (no RSA):
- Noise prevents exact reconstruction
- But sophisticated attacks might still work
- Privacy relies on statistical guarantees

**If RSA alone** (no DP):
- Encryption prevents reading
- But if server is compromised, attacker sees actual gradients
- Could potentially invert to recover training data

**DP + RSA Combined** (this project):
- Attacker cannot reverse gradients (DP noise)
- Attacker cannot read ciphertexts (RSA encryption)
- Double protection! ✓

---

## Performance Characteristics

### Computation Time (8 clients, 1 epoch each)

| Stage | Time | Notes |
|-------|------|-------|
| Server startup | 2-3s | Key generation (one-time) |
| Client initialization | 5-10s | Model creation, data loading |
| Local training (per client) | 3-5s | Forward + backward pass |
| DP obfuscation | 10-50ms | Clipping + noise injection |
| RSA encryption | 100-500ms | 2048-bit encryption overhead |
| Server aggregation | 50-100ms | Averaging gradients |
| **Total per round** | **10-30s** | Depends on machine |

### Memory Usage

| Component | Size |
|-----------|------|
| LSTM model | ~2 MB |
| Embedding matrix (5000×64) | ~1.3 MB |
| LSTM weights | ~0.5 MB |
| Per client (model + data) | ~500 KB |
| Total (8 clients) | ~6 MB |
| **Total system** | **~20-50 MB** |

### Scalability Notes

- Clients are simulated (no network latency)
- Real-world: Network communication would be dominant
- Gradient encryption is CPU-bound (can use GPU with CUDA)
- Model averaging is O(num_params)

---

## Testing & Validation

### Unit Tests (Recommended)

```python
# Test gradient clipping
test_clip_gradients():
    g = torch.randn(100)
    obf = GradientObfuscator()
    clipped, norm = obf.clip_gradients({'test': g})
    assert norm > 0
    assert clipped['test'].norm() <= 1.0

# Test encryption round-trip
test_encrypt_decrypt():
    public_key = key_manager.load_public_key()
    private_key = key_manager.load_private_key()

    encrypted = encrypt_gradients(grads, public_key)
    decrypted = decrypt_gradients(encrypted, private_key)

    assert_tensors_close(decrypted, grads, rtol=1e-5)

# Test DP-SGD composition
test_privacy_composition():
    privacy = compute_privacy_guarantee(
        num_clients=8, num_rounds=2, batch_size=8,
        epsilon=5.0, delta=1e-5
    )
    assert privacy['total_epsilon'] == 10.0
```

### Integration Tests (Recommended)

1. **Single round training**:
   - Initialize system
   - Run 1 training round
   - Verify model weights change
   - Verify no raw data leaked

2. **Multi-round convergence**:
   - Run 2-3 rounds
   - Check accuracy improves despite DP noise
   - Verify privacy budget increases

3. **Dashboard connectivity**:
   - Start both backend and frontend
   - Run training round
   - Verify all 5 panels update
   - Inspect WebSocket messages in browser devtools

---

## Deployment Considerations

### For Production

1. **Key Management**:
   - Store private key securely (not in repository!)
   - Rotate keys periodically
   - Use HSM (Hardware Security Module) if available

2. **Secure Aggregation**:
   - Current: Server decrypts (has key)
   - Production: Multi-party secure aggregation (server never sees decrypted gradients)

3. **Differential Privacy**:
   - Current: Per-round accounting (composition)
   - Production: Renyi DP for tighter bounds

4. **Authentication**:
   - Current: None (demo only)
   - Production: SSL/TLS, API keys, client certificates

5. **Audit Logging**:
   - Log all training rounds
   - Track privacy budget consumption
   - Monitor model performance

---

## References

- **DP-SGD**: [Deep Learning with Differential Privacy (Abadi et al., 2016)](https://arxiv.org/abs/1607.00133)
- **Federated Learning**: [Communication-Efficient Learning of Deep Networks from Decentralized Data (McMahan et al., 2017)](https://arxiv.org/abs/1602.05629)
- **Differential Privacy**: [The Algorithmic Foundations of Differential Privacy (Dwork & Roth, 2014)](https://www.microsoft.com/en-us/research/publication/the-algorithmic-foundations-of-differential-privacy/)
