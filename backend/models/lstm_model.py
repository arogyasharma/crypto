"""
LSTM Language Model for next-word prediction.
This is trained locally on each federated client.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from typing import Tuple


class NextWordLSTM(nn.Module):
    """
    LSTM-based language model for predicting the next word.

    Architecture:
    - Embedding layer: converts token IDs to dense vectors
    - LSTM layer: processes sequences and captures temporal patterns
    - Fully connected output layer: predicts logits for next token
    """

    def __init__(self, vocab_size: int, embedding_dim: int, hidden_dim: int):
        super(NextWordLSTM, self).__init__()
        self.vocab_size = vocab_size
        self.embedding_dim = embedding_dim
        self.hidden_dim = hidden_dim

        # Embedding layer: token ID -> dense vector
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)

        # LSTM layer: processes sequences
        self.lstm = nn.LSTM(
            input_size=embedding_dim,
            hidden_size=hidden_dim,
            num_layers=1,
            batch_first=True,
            dropout=0.0
        )

        # Output layer: hidden state -> vocab logits
        self.fc = nn.Linear(hidden_dim, vocab_size)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass.

        Args:
            x: input token IDs, shape [batch_size, sequence_length]

        Returns:
            logits: shape [batch_size, vocab_size]
        """
        # Embed: [batch_size, seq_len] -> [batch_size, seq_len, embed_dim]
        embedded = self.embedding(x)

        # LSTM: [batch_size, seq_len, embed_dim] -> [batch_size, seq_len, hidden_dim]
        lstm_out, (hidden, cell) = self.lstm(embedded)

        # Take last hidden state: [batch_size, hidden_dim]
        last_hidden = lstm_out[:, -1, :]

        # Output logits: [batch_size, vocab_size]
        logits = self.fc(last_hidden)

        return logits

    def get_gradients(self) -> dict:
        """
        Extract gradient tensors for transmission/obfuscation.

        Returns:
            Dictionary mapping parameter names to gradient tensors
        """
        gradients = {}
        for name, param in self.named_parameters():
            if param.grad is not None:
                gradients[name] = param.grad.clone().detach()
        return gradients

    def compute_parameter_norm(self) -> float:
        """Compute L2 norm of all gradients (used for clipping)."""
        total_norm = 0.0
        for param in self.parameters():
            if param.grad is not None:
                param_norm = param.grad.data.norm(2)
                total_norm += param_norm.item() ** 2
        return total_norm ** 0.5


def create_model(vocab_size: int, embedding_dim: int, hidden_dim: int, device: str = "cpu") -> NextWordLSTM:
    """Create and initialize LSTM model."""
    model = NextWordLSTM(vocab_size, embedding_dim, hidden_dim)
    model = model.to(device)
    return model


def save_model(model: NextWordLSTM, path: str):
    """Save model state dictionary."""
    torch.save(model.state_dict(), path)
    print(f"Model saved to {path}")


def load_model(model_path: str, vocab_size: int, embedding_dim: int, hidden_dim: int, device: str = "cpu") -> NextWordLSTM:
    """Load model from checkpoint."""
    model = create_model(vocab_size, embedding_dim, hidden_dim, device)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()
    return model
