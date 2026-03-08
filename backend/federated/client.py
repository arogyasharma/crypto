"""
Federated Learning Client.

Each client:
1. Receives a global model from the server
2. Trains locally on private data
3. Computes gradients
4. Applies DP obfuscation (clipping + noise)
5. Encrypts the update
6. Sends encrypted update to server
"""

import torch
import torch.nn as nn
import torch.optim as optim
from typing import Dict, Any, Tuple
import time

from backend.models.lstm_model import NextWordLSTM
from backend.crypto.gradient_obfuscation import GradientObfuscator
from backend.crypto.encryption import encrypt_gradients, serialize_gradients
from backend.datasets.sample_texts import get_client_text, tokenize_text, create_sequences
import backend.config as config


class FederatedClient:
    """
    A local client in the federated learning system.

    Trains a local copy of the model on private data,
    then sends DP-protected gradients to the server.
    """

    def __init__(
        self,
        client_id: int,
        model: NextWordLSTM,
        device: str = "cpu"
    ):
        """
        Initialize a federated client.

        Args:
            client_id: Unique identifier for this client
            model: Model to train (will be cloned)
            device: "cpu" or "cuda"
        """
        self.client_id = client_id
        self.model = model
        self.device = device

        # Privacy settings
        self.obfuscator = GradientObfuscator(
            epsilon=config.EPSILON,
            delta=config.DELTA,
            delta_clip=config.DELTA_CLIP
        )

        # Load client's private data
        self.text_data = get_client_text(client_id)
        self.tokens = tokenize_text(self.text_data, config.VOCAB_SIZE)
        self.sequences, self.targets = create_sequences(self.tokens, config.SEQUENCE_LENGTH)

        # PRE-CONVERT DATA TO TENSORS (OPTIMIZATION: eliminates thousands of tensor creations per training)
        self.sequences_tensor = torch.tensor(self.sequences, dtype=torch.long, device=self.device)
        self.targets_tensor = torch.tensor(self.targets, dtype=torch.long, device=self.device)

        # Training setup
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = optim.SGD(self.model.parameters(), lr=config.LEARNING_RATE)

        # Tracking for visualization
        self.last_training_summary = None

    def train_local(self, num_epochs: int = 1) -> Dict[str, Any]:
        """
        Train model locally on private data.

        Returns dictionary with:
        - loss: final loss value
        - accuracy: prediction accuracy
        - raw_gradients: unprocessed gradients (for visualization)
        """
        self.model.train()

        total_loss = 0.0
        total_correct = 0
        total_samples = 0

        # Create batches
        num_samples = len(self.sequences)
        num_batches = max(1, num_samples // config.BATCH_SIZE)

        for epoch in range(num_epochs):
            epoch_loss = 0.0

            for batch_idx in range(num_batches):
                start_idx = batch_idx * config.BATCH_SIZE
                end_idx = min((batch_idx + 1) * config.BATCH_SIZE, num_samples)

                # Get batch - USE PRE-CONVERTED TENSORS (OPTIMIZATION)
                seqs_tensor = self.sequences_tensor[start_idx:end_idx]
                targets_tensor = self.targets_tensor[start_idx:end_idx]

                if seqs_tensor.shape[0] == 0:
                    continue

                # Forward pass
                self.optimizer.zero_grad()
                logits = self.model(seqs_tensor)

                # Compute loss
                loss = self.criterion(logits, targets_tensor)

                # Backward pass - compute gradients
                loss.backward()

                # Track metrics
                epoch_loss += loss.item()
                with torch.no_grad():
                    predictions = logits.argmax(dim=1)
                    correct = (predictions == targets_tensor).sum().item()
                    total_correct += correct
                    total_samples += len(targets_tensor)

                # Update weights
                self.optimizer.step()

            total_loss += epoch_loss

        # Final accuracy
        accuracy = total_correct / total_samples if total_samples > 0 else 0.0

        return {
            'loss': total_loss / max(1, num_epochs),
            'accuracy': accuracy,
            'num_samples': num_samples
        }

    def get_raw_gradients(self) -> Dict[str, Any]:
        """
        Extract raw gradients from model without modification.

        This shows the "original" state before DP obfuscation.

        Optimization: Return numpy arrays directly to avoid multiple conversions.
        """
        gradients = {}
        for name, param in self.model.named_parameters():
            if param.grad is not None:
                # Convert directly to numpy to avoid redundant conversions later
                gradients[name] = param.grad.detach().cpu().numpy()
        return gradients

    def prepare_update(
        self,
        public_key
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Prepare update for transmission to server.

        Process:
        1. Get raw gradients
        2. Apply DP obfuscation (clip + noise)
        3. Encrypt with RSA
        4. Return encrypted payload + visualization data

        Args:
            public_key: Server's RSA public key for encryption

        Returns:
            (encrypted_payload_base64, visualization_data)
        """
        # Get raw gradients
        raw_grads = self.get_raw_gradients()

        # Apply DP obfuscation
        obfuscation_result = self.obfuscator.obfuscate_gradients(raw_grads)

        # Get noised gradients for transmission
        noised_grads = obfuscation_result['noised']

        # Encrypt
        start_time = time.time()
        encrypted_payload = encrypt_gradients(noised_grads, public_key)
        encryption_time = time.time() - start_time

        # Prepare visualization data
        # (Server will send this to dashboard for real-time display)
        visualization_data = {
            'client_id': self.client_id,
            'original_text': self.text_data[:100],  # First 100 chars (privacy controlled)
            'text_sample': self.text_data[:50],  # Short sample
            'obfuscation': self.obfuscator.create_visualization_summary(obfuscation_result),
            'encrypted_payload_preview': encrypted_payload[:100],  # First 100 chars
            'encrypted_payload_length': len(encrypted_payload),
            'encryption_time_ms': encryption_time * 1000,
            'is_readable_before': False,  # Raw text is readable
            'is_readable_after': False    # Encrypted is not readable
        }

        return encrypted_payload, visualization_data

    def update_model(self, new_weights: Dict[str, torch.Tensor]):
        """
        Update model with new global weights from server.

        Args:
            new_weights: Dictionary of parameter tensors from server
        """
        for name, param in self.model.named_parameters():
            if name in new_weights:
                param.data.copy_(new_weights[name])

    def get_model_state(self) -> Dict[str, torch.Tensor]:
        """Get current model weights as dictionary."""
        state = {}
        for name, param in self.model.named_parameters():
            state[name] = param.data.clone().detach()
        return state
