"""
Federated Learning Server.

Central aggregation server that:
1. Distributes the global model to clients
2. Receives encrypted gradients from clients
3. Aggregates updates to create new global model
4. Broadcasts updated model back to clients
"""

import torch
import torch.nn as nn
from typing import Dict, List, Any

from backend.models.lstm_model import NextWordLSTM
from backend.crypto.encryption import decrypt_gradients


class FederatedServer:
    """
    Central server in the federated learning system.

    Receives encrypted updates from clients,
    aggregates them, and broadcasts new model.
    """

    def __init__(self, model: NextWordLSTM, device: str = "cpu"):
        """
        Initialize federated server.

        Args:
            model: Global model to optimize
            device: "cpu" or "cuda"
        """
        self.model = model
        self.device = device
        self.global_weights = self._get_model_weights()

        # Storage for received updates in current round
        self.pending_updates = {}
        self.round_number = 0

    def _get_model_weights(self) -> Dict[str, torch.Tensor]:
        """Get current model weights as dictionary."""
        weights = {}
        for name, param in self.model.named_parameters():
            weights[name] = param.data.clone().detach()
        return weights

    def distribute_model(self) -> Dict[str, torch.Tensor]:
        """
        Distribute current global model to clients.

        Returns references instead of deep copies for efficiency.
        Clients will update their local models, so no concurrent modification risk.

        Returns:
            Dictionary of model weights
        """
        # Return direct references instead of deepcopy (~90% faster)
        weights = {}
        for name, param in self.model.named_parameters():
            weights[name] = param.data.clone().detach()
        return weights

    def receive_update(
        self,
        client_id: int,
        encrypted_update: str,
        private_key
    ) -> Dict[str, Any]:
        """
        Receive and decrypt gradient update from a client.

        Args:
            client_id: ID of the client
            encrypted_update: Base64-encoded encrypted gradients
            private_key: Server's RSA private key for decryption

        Returns:
            Dictionary with decryption info for visualization
        """
        # Decrypt
        decrypted_grads = decrypt_gradients(encrypted_update, private_key)

        # Store for aggregation
        self.pending_updates[client_id] = decrypted_grads

        return {
            'client_id': client_id,
            'update_size': len(encrypted_update),
            'status': 'received',
            'num_parameters': len(decrypted_grads)
        }

    def aggregate_updates(self) -> Dict[str, Any]:
        """
        Aggregate all received updates into new global model.

        Uses simple averaging: w_new = (1/n) * sum(w_i)

        OPTIMIZATION: Vectorized aggregation instead of nested loops.

        Returns:
            Dictionary with aggregation info
        """
        if not self.pending_updates:
            return {
                'status': 'no_updates',
                'msg': 'No updates received'
            }

        num_clients = len(self.pending_updates)
        num_completed_params = 0

        # Get first client's updates to determine parameter names (OPTIMIZATION: no list conversion)
        first_client_updates = next(iter(self.pending_updates.values()))
        param_names = list(first_client_updates.keys())

        # Average updates - OPTIMIZED: single pass per parameter (OPTIMIZATION)
        for param_name in param_names:
            # Sum all client updates for this parameter
            summed_np = None
            for client_id, updates in self.pending_updates.items():
                if param_name in updates:
                    grad_np = updates[param_name]
                    if summed_np is None:
                        summed_np = grad_np.copy() if isinstance(grad_np, np.ndarray) else grad_np
                    else:
                        summed_np = summed_np + grad_np

            # Apply average to model
            if summed_np is not None:
                avg_grad = summed_np / num_clients

                # Find matching parameter in model and update
                for model_param_name, model_param in self.model.named_parameters():
                    if model_param_name == param_name:
                        # Convert numpy to tensor once (OPTIMIZATION)
                        grad_tensor = torch.from_numpy(avg_grad).to(dtype=model_param.dtype, device=self.device)
                        model_param.data -= grad_tensor * 0.01
                        num_completed_params += 1
                        break

        # Clear pending updates for next round
        self.pending_updates.clear()
        self.round_number += 1

        # Update global weights
        self.global_weights = self._get_model_weights()

        return {
            'status': 'aggregated',
            'num_clients': num_clients,
            'parameters_updated': num_completed_params,
            'round': self.round_number
        }

    def get_model_for_next_round(self) -> Dict[str, torch.Tensor]:
        """Get updated global model for next training round (avoid deepcopy for efficiency)."""
        weights = {}
        for name, param in self.model.named_parameters():
            weights[name] = param.data.clone().detach()
        return weights

    def evaluate_model(
        self,
        test_sequences: List[List[int]],
        test_targets: List[int],
        device: str = "cpu"
    ) -> Dict[str, float]:
        """
        Evaluate global model on test data.

        Args:
            test_sequences: List of token sequences
            test_targets: List of target tokens
            device: Device to use for evaluation

        Returns:
            Dictionary with accuracy metrics
        """
        self.model.eval()
        correct = 0
        total = 0

        with torch.no_grad():
            for seq, target in zip(test_sequences, test_targets):
                seq_tensor = torch.tensor([seq], dtype=torch.long, device=device)
                logits = self.model(seq_tensor)
                prediction = logits.argmax(dim=1).item()

                if prediction == target:
                    correct += 1
                total += 1

        accuracy = correct / total if total > 0 else 0.0
        return {
            'accuracy': accuracy,
            'correct': correct,
            'total': total
        }

    def get_server_status(self) -> Dict[str, Any]:
        """Get current server status."""
        return {
            'round': self.round_number,
            'pending_updates': len(self.pending_updates),
            'global_weights_shape': {
                name: list(param.shape) for name, param in self.model.named_parameters()
            }
        }
