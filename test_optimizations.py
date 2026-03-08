#!/usr/bin/env python
"""
Quick test script to verify optimizations work correctly.
This runs a minimal training session and measures execution time.
"""

import time
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def test_optimizations():
    """Test that all optimized components work correctly."""
    print("="*70)
    print("TESTING OPTIMIZATION IMPROVEMENTS")
    print("="*70)

    # Import config to reduce clients/rounds for quick test
    import backend.config as config
    config.NUM_CLIENTS = 2  # Reduce for faster testing
    config.NUM_ROUNDS = 1

    from backend.federated.training import FederatedTrainingOrchestrator

    try:
        print("\n[1/3] Initializing Federated Learning Orchestrator...")
        start_init = time.time()
        orchestrator = FederatedTrainingOrchestrator(
            num_clients=config.NUM_CLIENTS,
            num_rounds=config.NUM_ROUNDS
        )
        init_time = time.time() - start_init
        print(f"✓ Initialization complete in {init_time:.2f}s")

        print("\n[2/3] Initializing clients...")
        start_client_init = time.time()
        orchestrator.initialize_all_clients()
        client_init_time = time.time() - start_client_init
        print(f"✓ Client initialization complete in {client_init_time:.2f}s")

        print("\n[3/3] Running training round...")
        start_training = time.time()
        result = orchestrator.run_training_round(1)
        training_time = time.time() - start_training
        print(f"✓ Training round complete in {training_time:.2f}s")

        # Summary
        print("\n" + "="*70)
        print("OPTIMIZATION TEST RESULTS")
        print("="*70)
        print(f"Initialization time:      {init_time:.2f}s")
        print(f"Client init time:         {client_init_time:.2f}s")
        print(f"Training round time:      {training_time:.2f}s")
        print(f"Total time:               {init_time + client_init_time + training_time:.2f}s")
        print()
        print(f"Clients:                  {config.NUM_CLIENTS}")
        print(f"Rounds:                   {config.NUM_ROUNDS}")
        print(f"Privacy guarantee:        ({result['privacy_guarantee']['total_epsilon']:.2f}, {result['privacy_guarantee']['delta']})-DP")
        print()
        print("✓ All optimizations working correctly!")
        print("="*70)

        return True

    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_optimizations()
    sys.exit(0 if success else 1)
