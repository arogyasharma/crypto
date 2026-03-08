"""
Flask Backend Server for Privacy-Preserving FL System.

Provides:
- REST endpoints for model initialization and status
- WebSocket endpoints for real-time training visualization
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import json
import threading
from typing import Dict, Any

from backend.federated.training import FederatedTrainingOrchestrator
import backend.config as config

# Initialize Flask app
app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Global training orchestrator
training_orchestrator = None
training_thread = None
is_training = False


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'service': 'FL-DP-Typing-Engine'}), 200


@app.route('/initialize', methods=['POST'])
def initialize_training():
    """
    Initialize federated learning training.

    Request body:
    {
        "num_clients": 8,
        "num_rounds": 2
    }
    """
    global training_orchestrator, is_training

    if is_training:
        return jsonify({'error': 'Training already in progress'}), 400

    try:
        data = request.get_json() or {}
        num_clients = data.get('num_clients', config.NUM_CLIENTS)
        num_rounds = data.get('num_rounds', config.NUM_ROUNDS)

        print(f"Initializing training: {num_clients} clients, {num_rounds} rounds")

        # Create new orchestrator
        training_orchestrator = FederatedTrainingOrchestrator(
            num_clients=num_clients,
            num_rounds=num_rounds
        )
        training_orchestrator.initialize_all_clients()

        return jsonify({
            'status': 'initialized',
            'num_clients': num_clients,
            'num_rounds': num_rounds,
            'config': {
                'epsilon': config.EPSILON,
                'delta': config.DELTA,
                'delta_clip': config.DELTA_CLIP,
                'learning_rate': config.LEARNING_RATE
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/start-training', methods=['POST'])
def start_training():
    """Start federated training in background thread."""
    global training_orchestrator, training_thread, is_training

    if not training_orchestrator:
        return jsonify({'error': 'Training not initialized'}), 400

    if is_training:
        return jsonify({'error': 'Training already in progress'}), 400

    is_training = True

    def run_training():
        """Background training function."""
        global is_training
        try:
            results = training_orchestrator.run_full_training()

            # Emit completion event
            socketio.emit(
                'training_complete',
                {
                    'status': 'complete',
                    'final_accuracy': results['final_accuracy'],
                    'total_epsilon': results['total_epsilon']
                },
                namespace='/demo-stream'
            )
        except Exception as e:
            print(f"Training error: {e}")
            socketio.emit(
                'training_error',
                {'error': str(e)},
                namespace='/demo-stream'
            )
        finally:
            is_training = False

    # Start training in background
    training_thread = threading.Thread(target=run_training, daemon=True)
    training_thread.start()

    return jsonify({'status': 'training_started'}), 200


@app.route('/training-status', methods=['GET'])
def get_training_status():
    """Get current training status."""
    if not training_orchestrator:
        return jsonify({'status': 'not_initialized'}), 400

    status = training_orchestrator.get_training_status()
    return jsonify(status), 200


@app.route('/training-results', methods=['GET'])
def get_training_results():
    """Get complete training results."""
    if not training_orchestrator or is_training:
        return jsonify({'error': 'Training not complete'}), 400

    return jsonify(training_orchestrator.history), 200


@socketio.on('connect', namespace='/demo-stream')
def handle_connect():
    """WebSocket connection handler."""
    print("Client connected to demo stream")
    emit('response', {'data': 'Connected to demo stream'})


@socketio.on('start_round_demo', namespace='/demo-stream')
def handle_start_round_demo(data):
    """
    Start a single training round with real-time visualization.

    This is used for the interactive demo.
    """
    if not training_orchestrator:
        emit('error', {'msg': 'Training not initialized'})
        return

    try:
        round_num = data.get('round', 1)

        # Run one training round
        round_result = training_orchestrator.run_training_round(round_num)

        # Extract visualization data
        viz_data = round_result['visualization_data']

        # Emit transformation pipeline data
        if viz_data:
            event_data = viz_data[0]

            # Step 1: Show original text
            emit('transformation_step', {
                'step': 1,
                'name': 'Original Text (Local State)',
                'data': {
                    'text': event_data['text_sample'],
                    'description': 'User entered text on client device',
                    'is_readable': True,
                    'risk_level': 'high'
                }
            })

            # Step 2: Show raw gradients
            emit('transformation_step', {
                'step': 2,
                'name': 'Raw Gradients (Pre-Encryption)',
                'data': {
                    'summary': event_data['obfuscation'],
                    'description': 'Mathematical weight changes from training',
                    'is_readable': False,
                    'risk_level': 'high'
                }
            })

            # Step 3: Show clipping & noise
            emit('transformation_step', {
                'step': 3,
                'name': 'Clipping & Noise Injection (DP Process)',
                'data': {
                    'gradient_norm': event_data['obfuscation']['gradient_norm_original'],
                    'clipping_threshold': event_data['obfuscation']['clipping_threshold'],
                    'was_clipped': event_data['obfuscation']['was_clipped'],
                    'noise_magnitude': event_data['obfuscation']['noise_magnitude'],
                    'sigma': event_data['obfuscation']['sigma_used'],
                    'description': 'Differential Privacy: clipping + Gaussian noise',
                    'is_readable': False,
                    'risk_level': 'medium'
                }
            })

            # Step 4: Show encryption
            emit('transformation_step', {
                'step': 4,
                'name': 'RSA Encryption (In-Transit Protection)',
                'data': {
                    'encryption_time_ms': event_data['encryption_time_ms'],
                    'description': 'RSA encrypts all updates before transmission',
                    'is_readable': False,
                    'risk_level': 'low'
                }
            })

            # Step 5: Show final obfuscated payload
            emit('transformation_step', {
                'step': 5,
                'name': 'Obfuscated Payload (What Server Sees)',
                'data': {
                    'payload_preview': event_data['encrypted_payload_preview'],
                    'payload_length': event_data['encrypted_payload_length'],
                    'description': 'Encrypted, noisy data that cannot be reversed',
                    'is_readable': False,
                    'appears_random': True,
                    'risk_level': 'minimal'
                }
            })

        # Send round summary
        emit('round_complete', {
            'round': round_num,
            'client_metrics': round_result['client_metrics'],
            'privacy': round_result['privacy_guarantee']
        })

    except Exception as e:
        emit('error', {'msg': str(e)})


@socketio.on('disconnect', namespace='/demo-stream')
def handle_disconnect():
    """WebSocket disconnection handler."""
    print("Client disconnected from demo stream")


if __name__ == '__main__':
    print("Starting FL-DP-Typing-Engine Backend Server")
    print(f"Config: epsilon={config.EPSILON}, delta_clip={config.DELTA_CLIP}")

    # Run Flask with SocketIO
    socketio.run(
        app,
        host=config.SERVER_HOST,
        port=config.SERVER_PORT,
        debug=True,
        allow_unsafe_werkzeug=True
    )
