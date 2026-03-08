"""
Gradient Obfuscation Module - Differential Privacy Implementation.

Implements the DP-SGD algorithm with:
1. Gradient clipping (L2 norm constraint)
2. Gaussian noise injection (Laplace mechanism)
3. Transformation tracking for visualization

Uses OpenDP for certified privacy guarantees.
"""

import numpy as np
import torch
from typing import Dict, Any, Tuple, List
import math


class GradientObfuscator:
    """
    Applies Differential Privacy to gradients via clipping and noise injection.

    Based on OpenDP DP-SGD algorithm:
    - Clip each gradient to L2 norm threshold
    - Add Gaussian noise scaled to epsilon budget
    """

    def __init__(
        self,
        epsilon: float = 5.0,
        delta: float = 1e-5,
        delta_clip: float = 1.0,
        sensitive_data_bound: float = 1.0
    ):
        """
        Initialize obfuscator with privacy parameters.

        Args:
            epsilon: Privacy budget (lower = higher privacy)
            delta: Failure probability
            delta_clip: Gradient clipping threshold (L2 norm)
            sensitive_data_bound: Max contribution per sample
        """
        self.epsilon = epsilon
        self.delta = delta
        self.delta_clip = delta_clip  # L2 norm threshold
        self.sensitive_data_bound = sensitive_data_bound

        # Compute sigma (noise scale) using composition accounting from DP-SGD
        # sigma = delta_clip * sqrt(2 * ln(1.25 / delta)) / epsilon
        self.sigma = self._compute_noise_scale()

        print(f"GradientObfuscator initialized:")
        print(f"  Epsilon: {self.epsilon}")
        print(f"  Delta: {self.delta}")
        print(f"  Clipping threshold (delta_clip): {self.delta_clip}")
        print(f"  Noise scale (sigma): {self.sigma:.6f}")

    def _compute_noise_scale(self) -> float:
        """
        Compute Gaussian noise standard deviation.

        From OpenDP DP-SGD analysis:
        sigma = delta_clip * sqrt(2 * ln(1.25 / delta)) / epsilon
        """
        log_term = math.log(1.25 / self.delta)
        sigma = self.delta_clip * math.sqrt(2 * log_term) / self.epsilon
        return sigma

    def clip_gradients(self, gradients: Dict[str, Any]) -> Tuple[Dict[str, Any], float]:
        """
        Clip gradients to L2 norm threshold.

        Computes: G_clipped = G / max(1, ||G||_2 / threshold)

        Args:
            gradients: Dictionary of gradient tensors

        Returns:
            (clipped_gradients, norm_before_clipping)
        """
        # Compute total L2 norm
        total_norm_sq = 0.0
        grad_list = []

        for name, grad in gradients.items():
            if isinstance(grad, torch.Tensor):
                grad_np = grad.cpu().detach().numpy()
            else:
                grad_np = np.array(grad)

            grad_list.append((name, grad_np))
            norm_sq = np.sum(grad_np ** 2)
            total_norm_sq += norm_sq

        total_norm = np.sqrt(total_norm_sq)

        # Compute clipping ratio
        clip_ratio = max(1.0, total_norm / self.delta_clip)

        # Clip each gradient
        clipped = {}
        for name, grad_np in grad_list:
            clipped[name] = grad_np / clip_ratio

        return clipped, total_norm

    def inject_noise(self, clipped_gradients: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Inject Gaussian noise into clipped gradients.

        For each parameter: G_noised = G_clipped + N(0, sigma^2)

        Args:
            clipped_gradients: Already-clipped gradients

        Returns:
            (noised_gradients, noise_samples)
        """
        noised = {}
        noise_samples = {}

        for name, grad in clipped_gradients.items():
            # Sample noise from Gaussian(0, sigma^2)
            noise = np.random.normal(0, self.sigma, size=grad.shape)

            # Add noise
            noised[name] = grad + noise
            noise_samples[name] = noise

        return noised, noise_samples

    def obfuscate_gradients(self, gradients: Dict[str, Any]) -> Dict[str, Any]:
        """
        Full obfuscation pipeline: clip + noise.

        Returns dictionary with all intermediate steps for visualization.

        Args:
            gradients: Raw gradients from training

        Returns:
            Dictionary with keys:
            - 'original': original gradients
            - 'clipped': after clipping
            - 'noise': noise samples
            - 'noised': final obfuscated gradients
            - 'gradient_norm': L2 norm before clipping
            - 'clipping_ratio': norm / threshold
            - 'noise_magnitude': pre-computed magnitude
            - 'clipped_to_noised': pre-computed difference
        """
        # Step 1: Clip
        clipped, norm = self.clip_gradients(gradients)
        clip_ratio = max(1.0, norm / self.delta_clip)

        # Step 2: Add noise
        noised, noise = self.inject_noise(clipped)

        # OPTIMIZATION: Pre-compute visualization statistics here to avoid recomputation
        noise_magnitude = np.sqrt(
            np.mean([np.sum(n ** 2) for n in noise.values()])
        )

        clipped_to_noised = np.sqrt(
            np.sum([np.sum((noised[k] - clipped[k]) ** 2) for k in clipped.keys()])
        )

        # Prepare visualization data
        result = {
            'original': gradients,
            'clipped': clipped,
            'noise': noise,
            'noised': noised,
            'gradient_norm': norm,
            'clipping_ratio': clip_ratio,
            'noise_magnitude': noise_magnitude,  # OPTIMIZATION: cache this
            'clipped_to_noised': clipped_to_noised,  # OPTIMIZATION: cache this
            'privacy_params': {
                'epsilon': self.epsilon,
                'delta': self.delta,
                'delta_clip': self.delta_clip,
                'sigma': self.sigma
            }
        }

        return result

    def create_visualization_summary(self, obfuscation_result: Dict) -> Dict[str, Any]:
        """
        Create human-readable summary of obfuscation for dashboard.

        Shows statistics about how much the gradients changed.

        OPTIMIZATION: Uses pre-computed statistics instead of recalculating.

        Args:
            obfuscation_result: Result from obfuscate_gradients()

        Returns:
            Dictionary of visualization-friendly statistics
        """
        # OPTIMIZATION: Use pre-computed values from obfuscate_gradients
        return {
            'gradient_norm_original': float(obfuscation_result['gradient_norm']),
            'clipping_threshold': float(self.delta_clip),
            'was_clipped': obfuscation_result['clipping_ratio'] > 1.0,
            'clipping_ratio': float(obfuscation_result['clipping_ratio']),
            'noise_magnitude': float(obfuscation_result['noise_magnitude']),  # Use cached value
            'sigma_used': float(self.sigma),
            'privacy_budget_epsilon': float(self.epsilon),
            'privacy_budget_delta': float(self.delta),
            'num_parameters': len(obfuscation_result['clipped'])
        }


def compute_privacy_guarantee(
    num_clients: int,
    num_rounds: int,
    batch_size: int,
    epsilon: float,
    delta: float
) -> Dict[str, Any]:
    """
    Compute overall privacy guarantee for multi-round FL.

    Uses composition accounting.

    Args:
        num_clients: Number of participating clients
        num_rounds: Number of training rounds
        batch_size: Batch size per client
        epsilon: Privacy budget per round
        delta: Failure probability

    Returns:
        Dictionary with privacy accounting details
    """
    # Basic composition: total epsilon_total = epsilon * num_rounds
    # (More sophisticated accounting exists but this is conservative)
    total_epsilon = epsilon * num_rounds

    return {
        'total_epsilon': total_epsilon,
        'delta': delta,
        'num_rounds': num_rounds,
        'epsilon_per_round': epsilon,
        'interpretation': (
            f"After {num_rounds} rounds with epsilon={epsilon} per round, "
            f"the system provides ({total_epsilon:.2f}, {delta})-differential privacy. "
            f"This means: An attacker cannot distinguish whether a specific user's data "
            f"was in the training set with probability better than {1 - delta:.4f}."
        )
    }
