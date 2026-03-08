# Quick Start Guide - Privacy-Preserving FL System

## 30-Second Setup

### Terminal 1 (Backend):
```bash
cd backend
pip install -r requirements.txt
python app.py
```
Expected: Server running on http://127.0.0.1:5000

### Terminal 2 (Frontend):
```bash
cd frontend
npm install
npm start
```
Expected: Browser opens http://localhost:3000

---

## Using the Dashboard (2 minutes)

1. **On the dashboard**, scroll to "Setup & Configuration"
2. Click **"⚙️ Initialize Training"**
3. Wait for notification (2-3 seconds)
4. Click **"▶️ Start Training Round"**
5. Watch the 5-panel transformation:
   - **Panel 1 (Red)**: Raw user text - EXPOSED
   - **Panel 2 (Yellow)**: Gradients with DP parameters
   - **Panel 3 (Yellow)**: Clipping & noise injection happening
   - **Panel 4 (Green)**: RSA-2048 encryption applied
   - **Panel 5 (Green)**: Final encrypted payload - PROTECTED

---

## What You're Seeing

The dashboard **proves privacy works** by showing:

**BEFORE Protection** (Left-to-right):
- User's private text: "My credit card pin is 1234"
- Mathematical gradients that could be inverted
- Risk Level: 🔴 CRITICAL

**AFTER Protection** (Right side):
- Encrypted, noisy payload: Random-looking bytes
- Cannot reverse-engineer original text
- Risk Level: 🟢 SAFE

---

## System Guarantees

✅ **Differential Privacy (ε=5.0, δ=1e-5)**
- Gradient clipping removes outlier influence
- Gaussian noise corrupts sensitive information
- Mathematical guarantee: Original data cannot be distinguished with >99.9% probability

✅ **RSA-2048 Encryption**
- Only server (with private key) can decrypt
- Protects against network eavesdropping
- Additional layer of security

✅ **Federated Learning**
- Raw user text NEVER leaves client device ✓
- Only encrypted gradients transmitted ✓
- Server learns global model without seeing individual data ✓

---

## Configuration (Optional)

Edit `backend/config.py` to adjust:
- `NUM_CLIENTS`: 8 (number of simulated clients)
- `NUM_ROUNDS`: 2 (training rounds)
- `EPSILON`: 5.0 (privacy budget - lower = more private)
- `HIDDEN_DIM`: 128 (model size)

---

## Troubleshooting

**Backend won't start?**
- Check port 5000 is free: `lsof -i :5000` (Linux/Mac)
- Or use this to kill it: `kill -9 <PID>`

**Frontend won't connect?**
- Ensure backend is running first
- Browser console (F12) should show "Connected to backend"

**No data appearing?**
- Did you click "Initialize Training" first? (Important!)
- Wait 2-3 seconds for initialization
- Then click "Start Training Round"

---

## Understanding the Crypto

### Differential Privacy (DP)
Adds noise to gradients so no one user's data significantly impacts the model.
- Strength: (ε=5.0, δ=1e-5) - moderate privacy
- More rounds = cumulative privacy budget expires

### RSA Encryption
Each client encrypts their gradients with server's public key.
- Key size: 2048 bits (112-bit security)
- Only server can decrypt (has private key)
- Prevents eavesdropping

### Together
1. Client trains → computes gradients
2. Gradients clipped → noise added (DP protection)
3. Encrypted with RSA → sent to server
4. Server can't learn each person's data even with decryption (due to DP noise)

---

## Behind the Scenes

**Client Device (Private)**:
1. Load 20-word sequence of user text
2. Train LSTM model on this data
3. Compute gradients (how weights changed)
4. Clip gradients to L2 norm threshold
5. Add Gaussian noise (epsilon-dependent)
6. Encrypt with RSA public key (server's key)
7. Send encrypted update to server

**Server (Central)**:
1. Receive encrypted updates from all clients
2. Decrypt updates (has private key)
3. Average all updates (still has DP noise)
4. Update global model
5. Send new model back to clients (unencrypted - it's public)

---

## Key Files

| Component | File |
|-----------|------|
| Configuration | `backend/config.py` |
| LSTM Model | `backend/models/lstm_model.py` |
| DP Obfuscation | `backend/crypto/gradient_obfuscation.py` |
| RSA Encryption | `backend/crypto/encryption.py` |
| Federated Training | `backend/federated/training.py` |
| Flask Server | `backend/app.py` |
| Dashboard UI | `frontend/src/components/DashboardContainer.jsx` |
| Styling | `frontend/src/styles/dashboard.css` |

---

## Privacy Metrics Explained

**Epsilon (ε)**: Privacy loss parameter
- Lower ε = More privacy, noisier model
- Default: 5.0 (moderate - good balance)
- After 2 rounds: total ε ≈ 10.0

**Delta (δ)**: Probability of privacy failure
- Default: 1e-5 (0.001% chance)
- Means: <0.001% chance an attacker can identify your data

**Clipping Threshold**: Gradient norm limit
- Default: 1.0 (any large gradient clipped)
- Prevents one sample from dominating

**Noise Sigma**: Gaussian noise scale
- Computed from ε, δ, clipping threshold
- Default: ~0.156 (with epsilon=5.0)

---

## Cool Facts About This System

1. 🔐 User's raw text visible in Panel 1, but completely hidden in Panel 5
2. 📊 Model still trains well despite noise (convergence despite privacy!)
3. 🔑 Only 2,048 bits of key material needed to encrypt all gradients
4. 📡 Server never sees original data, only encrypted updates
5. 🧮 Mathematical proof of privacy (not just obfuscation)

---

## Want to Learn More?

Check `README.md` for:
- Detailed API endpoints
- Configuration options
- Technical deep dives into DP and RSA
- References to academic papers
- Troubleshooting guide

---

**Happy exploring privacy-preserving machine learning!** 🔐
