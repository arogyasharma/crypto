import React, { useState } from 'react';
import axios from 'axios';

const TrainingControls = ({ isTraining, onStartDemo, isConnected, currentRound }) => {
    const [isInitializing, setIsInitializing] = useState(false);
    const [numClients, setNumClients] = useState(8);
    const [numRounds, setNumRounds] = useState(2);

    const handleInitialize = async () => {
        setIsInitializing(true);
        try {
            const response = await axios.post('http://localhost:5000/initialize', {
                num_clients: numClients,
                num_rounds: numRounds
            });
            console.log('Training initialized:', response.data);
            alert('Training initialized successfully!');
        } catch (error) {
            console.error('Initialization error:', error);
            alert('Failed to initialize training: ' + error.message);
        } finally {
            setIsInitializing(false);
        }
    };

    return (
        <div className="training-controls">
            <div className="controls-section setup-section">
                <h3>Setup & Configuration</h3>
                <div className="control-group">
                    <label htmlFor="clients">Simulated Clients:</label>
                    <input
                        id="clients"
                        type="number"
                        min="1"
                        max="20"
                        value={numClients}
                        onChange={(e) => setNumClients(parseInt(e.target.value))}
                        disabled={isTraining || isInitializing}
                    />
                </div>
                <div className="control-group">
                    <label htmlFor="rounds">Training Rounds:</label>
                    <input
                        id="rounds"
                        type="number"
                        min="1"
                        max="10"
                        value={numRounds}
                        onChange={(e) => setNumRounds(parseInt(e.target.value))}
                        disabled={isTraining || isInitializing}
                    />
                </div>
                <button
                    className="btn btn-initialize"
                    onClick={handleInitialize}
                    disabled={isTraining || isInitializing || !isConnected}
                >
                    {isInitializing ? '⏳ Initializing...' : '⚙️ Initialize Training'}
                </button>
            </div>

            <div className="controls-section demo-section">
                <h3>Run Demo</h3>
                <div className="demo-info">
                    <p>
                        Click "Start Demo" to run one training round and see the real-time
                        cryptographic transformation pipeline.
                    </p>
                    <p>
                        Watch as raw user data transforms through clipping, noise injection,
                        and encryption into an unreadable, protected payload.
                    </p>
                </div>
                <div className="round-display">
                    <span className="label">Round:</span>
                    <span className="round-number">{currentRound}</span>
                </div>
                <button
                    className="btn btn-primary btn-start-demo"
                    onClick={onStartDemo}
                    disabled={isTraining || !isConnected}
                >
                    {isTraining ? '⏱️ Training in progress...' : '▶️ Start Training Round'}
                </button>
            </div>

            <div className="controls-section info-section">
                <h3>System Status</h3>
                <div className="status-items">
                    <div className="status-item">
                        <span className="status-label">Backend Connection:</span>
                        <span className={`status-value ${isConnected ? 'connected' : 'disconnected'}`}>
                            {isConnected ? '● Connected' : '● Disconnected'}
                        </span>
                    </div>
                    <div className="status-item">
                        <span className="status-label">Training Status:</span>
                        <span className={`status-value ${isTraining ? 'training' : 'idle'}`}>
                            {isTraining ? '⏱️ Running' : '✓ Ready'}
                        </span>
                    </div>
                    <div className="status-item">
                        <span className="status-label">Privacy Budget (ε):</span>
                        <span className="status-value">5.0</span>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default TrainingControls;
