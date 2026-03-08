"""
Training Orchestration for Federated Learning.

Coordinates training rounds:
1. Server distributes model
2. Clients train and prepare updates
3. Server receives and aggregates
4. Repeat for N rounds
"""

import torch
from typing import Dict, List, Any, Tuple
import json

from backend.models.lstm_model import NextWordLSTM, create_model
from backend.federated.client import FederatedClient
from backend.federated.server import FederatedServer
from backend.crypto.key_manager import KeyManager
from backend.crypto.gradient_obfuscation import compute_privacy_guarantee
import backend.config as config


class FederatedTrainingOrchestrator:
    """
    Orchestrates federated learning training process.

    Manages multiple clients, coordinates rounds, and tracks metrics.
    """

    def __init__(
        self,
        num_clients: int = config.NUM_CLIENTS,
        num_rounds: int = config.NUM_ROUNDS
    ):
        """
        Initialize training orchestrator.

        Args:
            num_clients: Number of simulated clients
            num_rounds: Number of training rounds
        """
        self.num_clients = num_clients
        self.num_rounds = num_rounds
        self.device = config.DEVICE

        # Initialize cryptography
        self.key_manager = KeyManager(config.KEY_STORAGE_PATH)
        self.key_manager.ensure_keys_exist(key_size=config.RSA_KEY_SIZE)

        # Load keys
        self.private_key = self.key_manager.load_private_key()
        self.public_key = self.key_manager.load_public_key()

        # Initialize global model
        self.global_model = create_model(
            vocab_size=config.VOCAB_SIZE,
            embedding_dim=config.EMBEDDING_DIM,
            hidden_dim=config.HIDDEN_DIM,
            device=self.device
        )

        # Initialize server
        self.server = FederatedServer(self.global_model, self.device)

        # Initialize clients
        self.clients: Dict[int, FederatedClient] = {}
        for client_id in range(1, num_clients + 1):
            model = create_model(
                vocab_size=config.VOCAB_SIZE,
                embedding_dim=config.EMBEDDING_DIM,
                hidden_dim=config.HIDDEN_DIM,
                device=self.device
            )
            self.clients[client_id] = FederatedClient(client_id, model, self.device)

        # Training history
        self.history = {
            'rounds': [],
            'losses': [],
            'accuracies': [],
            'privacy_guarantees': []
        }

        # OPTIMIZATION: Cache privacy calculations
        self._privacy_cache = {}

    def initialize_all_clients(self):
        """
        Distribute initial global model to all clients.
        """
        global_weights = self.server.distribute_model()

        for client_id, client in self.clients.items():
            client.update_model(global_weights)

        print(f"Initialized {len(self.clients)} clients with global model")

    def _get_privacy_guarantee_cached(self, round_num: int) -> Dict[str, Any]:
        """
        Get privacy guarantee for round, using cache to avoid recomputation.

        OPTIMIZATION: Deterministic computation, cache results.
        """
        cache_key = round_num
        if cache_key not in self._privacy_cache:
            self._privacy_cache[cache_key] = compute_privacy_guarantee(
                num_clients=self.num_clients,
                num_rounds=round_num,
                batch_size=config.BATCH_SIZE,
                epsilon=config.EPSILON,
                delta=config.DELTA
            )
        return self._privacy_cache[cache_key]

    def run_training_round(self, round_num: int) -> Dict[str, Any]:
        """
        Execute one complete training round.

        Steps:
        1. Clients train locally
        2. Clients prepare DP-encrypted updates
        3. Server receives and aggregates
        4. Server distributes new model

        Args:
            round_num: Current round number

        Returns:
            Dictionary with round results and visualization data
        """
        print(f"\n{'='*60}")
        print(f"TRAINING ROUND {round_num}")
        print(f"{'='*60}")

        # Step 1: Distribute model to clients
        global_weights = self.server.distribute_model()
        for client in self.clients.values():
            client.update_model(global_weights)

        # Step 2: Local training on all clients
        print(f"Clients training locally...")
        client_metrics = {}
        for client_id, client in self.clients.items():
            metrics = client.train_local(num_epochs=config.LOCAL_EPOCHS)
            client_metrics[client_id] = metrics
            print(f"  Client {client_id}: loss={metrics['loss']:.4f}, acc={metrics['accuracy']:.4f}")

        # Step 3: Clients prepare encrypted updates
        print(f"Clients preparing encrypted updates...")
        visualization_data = []

        for client_id, client in self.clients.items():
            encrypted_update, viz_data = client.prepare_update(self.public_key)

            # Server receives update (decrypts internally)
            self.server.receive_update(client_id, encrypted_update, self.private_key)

            # Collect visualization data (only show one client for clarity)
            if client_id == 1:  # Feature one client's transformation
                visualization_data.append(viz_data)

        # Step 4: Server aggregates updates
        print(f"Server aggregating updates...")
        agg_result = self.server.aggregate_updates()
        print(f"  Aggregation result: {agg_result}")

        # OPTIMIZATION: Use cached privacy guarantee calculation
        privacy_guarantee = self._get_privacy_guarantee_cached(round_num)

        # Prepare round result
        round_result = {
            'round': round_num,
            'num_clients': self.num_clients,
            'client_metrics': client_metrics,
            'aggregation_result': agg_result,
            'privacy_guarantee': privacy_guarantee,
            'visualization_data': visualization_data
        }

        # Update history
        avg_loss = sum(m['loss'] for m in client_metrics.values()) / len(client_metrics)
        avg_accuracy = sum(m['accuracy'] for m in client_metrics.values()) / len(client_metrics)

        self.history['rounds'].append(round_num)
        self.history['losses'].append(avg_loss)
        self.history['accuracies'].append(avg_accuracy)
        self.history['privacy_guarantees'].append(privacy_guarantee)

        print(f"\nRound Summary:")
        print(f"  Avg Loss: {avg_loss:.4f}")
        print(f"  Avg Accuracy: {avg_accuracy:.4f}")
        print(f"  Privacy: ({privacy_guarantee['total_epsilon']:.2f}, {privacy_guarantee['delta']})-DP")

        return round_result

    def run_full_training(self) -> Dict[str, Any]:
        """
        Run complete federated learning training.

        Executes all training rounds and returns final results.

        Returns:
            Dictionary with complete training history
        """
        print(f"\nStarting Federated Learning Training")
        print(f"  Clients: {self.num_clients}")
        print(f"  Rounds: {self.num_rounds}")
        print(f"  Privacy (epsilon): {config.EPSILON}")
        print(f"  Clipping threshold: {config.DELTA_CLIP}")

        self.initialize_all_clients()

        all_round_results = []
        for round_num in range(1, self.num_rounds + 1):
            round_result = self.run_training_round(round_num)
            all_round_results.append(round_result)

        # Compile final results
        final_results = {
            'completed': True,
            'num_rounds': self.num_rounds,
            'num_clients': self.num_clients,
            'total_epsilon': self.history['privacy_guarantees'][-1]['total_epsilon'],
            'all_round_results': all_round_results,
            'history': self.history,
            'final_accuracy': self.history['accuracies'][-1] if self.history['accuracies'] else 0.0
        }

        print(f"\n{'='*60}")
        print(f"TRAINING COMPLETE")
        print(f"Final Privacy Guarantee: ({final_results['total_epsilon']:.2f}, {config.DELTA})-DP")
        print(f"Final Accuracy: {final_results['final_accuracy']:.4f}")
        print(f"{'='*60}\n")

        return final_results

    def get_training_status(self) -> Dict[str, Any]:
        """Get current training status (for status endpoint)."""
        return {
            'total_rounds': self.num_rounds,
            'completed_rounds': len(self.history['rounds']),
            'num_clients': self.num_clients,
            'current_losses': self.history['losses'],
            'current_accuracies': self.history['accuracies'],
            'privacy_epsilon_so_far': (
                self.history['privacy_guarantees'][-1]['total_epsilon']
                if self.history['privacy_guarantees'] else config.EPSILON
            )
        }
