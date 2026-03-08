import React, { useState, useEffect } from 'react';
import { io } from 'socket.io-client';
import OriginalDataPanel from './OriginalDataPanel';
import GradientPanel from './GradientPanel';
import EncryptionPanel from './EncryptionPanel';
import ObfuscatedPayloadPanel from './ObfuscatedPayloadPanel';
import TrainingControls from './TrainingControls';
import '../styles/dashboard.css';

const DashboardContainer = () => {
    const [socket, setSocket] = useState(null);
    const [isConnected, setIsConnected] = useState(false);
    const [isTraining, setIsTraining] = useState(false);
    const [transformationSteps, setTransformationSteps] = useState({});
    const [roundData, setRoundData] = useState(null);
    const [currentRound, setCurrentRound] = useState(0);

    // Connect to WebSocket on mount
    useEffect(() => {
        console.log('Connecting to WebSocket...');
        const newSocket = io('http://localhost:5000', {
            path: '/socket.io/',
            transports: ['websocket', 'polling']
        });

        newSocket.on('connect', () => {
            console.log('Connected to backend');
            setIsConnected(true);
        });

        newSocket.on('disconnect', () => {
            console.log('Disconnected from backend');
            setIsConnected(false);
        });

        // Listen for transformation steps
        newSocket.on('transformation_step', (data) => {
            console.log('Received transformation step:', data.step);
            setTransformationSteps(prev => ({
                ...prev,
                [data.step]: data
            }));
        });

        // Listen for round completion
        newSocket.on('round_complete', (data) => {
            console.log('Round completed:', data);
            setRoundData(data);
        });

        // Listen for training completion
        newSocket.on('training_complete', (data) => {
            console.log('Training complete:', data);
            setIsTraining(false);
        });

        // Listen for errors
        newSocket.on('error', (data) => {
            console.error('Backend error:', data.msg);
        });

        setSocket(newSocket);

        return () => {
            newSocket.close();
        };
    }, []);

    const handleStartDemo = async () => {
        if (!socket || !isConnected) {
            alert('Not connected to backend');
            return;
        }

        setIsTraining(true);
        setTransformationSteps({});
        setCurrentRound(currentRound + 1);

        // Emit start_round_demo event
        socket.emit('start_round_demo', { round: currentRound + 1 });
    };

    return (
        <div className="dashboard-container">
            <header className="dashboard-header">
                <h1>🔐 Privacy-Preserving Predictive Typing Engine</h1>
                <p>Real-time Cryptographic Transformation Pipeline</p>
                <div className="status">
                    <span className={`connection-status ${isConnected ? 'connected' : 'disconnected'}`}>
                        {isConnected ? '● Connected' : '● Disconnected'}
                    </span>
                    <span className={`training-status ${isTraining ? 'training' : 'idle'}`}>
                        {isTraining ? '⏱️ Training Round ' + currentRound : '✓ Ready'}
                    </span>
                </div>
            </header>

            <TrainingControls
                isTraining={isTraining}
                onStartDemo={handleStartDemo}
                isConnected={isConnected}
                currentRound={currentRound}
            />

            <div className="split-screen">
                <div className="panels-grid">
                    {/* Panel 1: Original Data */}
                    <OriginalDataPanel
                        data={transformationSteps[1]}
                        isLoading={isTraining}
                    />

                    {/* Panel 2: Gradient Visualization */}
                    <GradientPanel
                        data={transformationSteps[2]}
                        isLoading={isTraining}
                    />

                    {/* Panel 3: Encryption Process */}
                    <EncryptionPanel
                        data={transformationSteps[3]}
                        isLoading={isTraining}
                    />

                    {/* Panel 4: More Encryption Details */}
                    <div className="panel panel-4">
                        <div className="panel-header">
                            <h2>Encryption Security</h2>
                            <span className="step-number">Step 4</span>
                        </div>
                        <div className="panel-content">
                            {transformationSteps[4] ? (
                                <div className="encryption-details">
                                    <div className="detail-row">
                                        <span className="label">Encryption Method:</span>
                                        <span className="value">RSA-2048</span>
                                    </div>
                                    <div className="detail-row">
                                        <span className="label">Time:</span>
                                        <span className="value">{transformationSteps[4]?.data?.encryption_time_ms?.toFixed(2)}ms</span>
                                    </div>
                                    <div className="detail-row">
                                        <span className="label">Security Level:</span>
                                        <span className="value risk-low">🟢 Protected</span>
                                    </div>
                                    <p className="description">
                                        {transformationSteps[4]?.data?.description}
                                    </p>
                                </div>
                            ) : (
                                <div className="placeholder">
                                    {isTraining ? '⏳ Processing...' : '⏸️ Start training to see encryption process'}
                                </div>
                            )}
                        </div>
                    </div>

                    {/* Panel 5: Obfuscated Payload */}
                    <ObfuscatedPayloadPanel
                        data={transformationSteps[5]}
                        isLoading={isTraining}
                    />
                </div>

                {/* Right Sidebar: Metrics */}
                <div className="metrics-sidebar">
                    <div className="metrics-card">
                        <h3>Privacy Metrics</h3>
                        {roundData ? (
                            <div className="metrics-content">
                                <div className="metric">
                                    <span className="metric-label">Epsilon (ε):</span>
                                    <span className="metric-value">{roundData.privacy?.total_epsilon?.toFixed(2)}</span>
                                </div>
                                <div className="metric">
                                    <span className="metric-label">Delta (δ):</span>
                                    <span className="metric-value">{roundData.privacy?.delta}</span>
                                </div>
                                <p className="privacy-explanation">
                                    {roundData.privacy?.interpretation}
                                </p>
                            </div>
                        ) : (
                            <p className="placeholder">Run a training round to see privacy metrics</p>
                        )}
                    </div>

                    <div className="metrics-card">
                        <h3>Training Metrics</h3>
                        {roundData ? (
                            <div className="metrics-content">
                                <div className="metric">
                                    <span className="metric-label">Round:</span>
                                    <span className="metric-value">{roundData.round}</span>
                                </div>
                                <div className="metric">
                                    <span className="metric-label">Clients:</span>
                                    <span className="metric-value">{Object.keys(roundData.client_metrics || {}).length}</span>
                                </div>
                                {Object.entries(roundData.client_metrics || {}).slice(0, 3).map(([cid, metrics]) => (
                                    <div key={cid} className="metric">
                                        <span className="metric-label">Client {cid} Loss:</span>
                                        <span className="metric-value">{metrics.loss?.toFixed(4)}</span>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <p className="placeholder">Training metrics will appear here</p>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default DashboardContainer;
