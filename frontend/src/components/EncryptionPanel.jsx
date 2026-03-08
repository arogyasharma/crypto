import React from 'react';

const EncryptionPanel = ({ data, isLoading }) => {
    return (
        <div className="panel panel-3 encryption-panel">
            <div className="panel-header">
                <h2>RSA Encryption Process</h2>
                <span className="step-number">Step 3</span>
            </div>
            <div className="panel-content">
                {data ? (
                    <div className="encryption-process">
                        <div className="encryption-flow">
                            <div className="encryption-stage">
                                <h4>Input</h4>
                                <div className="crypto-box">
                                    <div className="crypto-label">Clipped + Noised</div>
                                    <div className="crypto-content">Gradient Matrix</div>
                                </div>
                            </div>

                            <div className="encryption-arrow">
                                <span>🔒</span>
                                <p>RSA-2048</p>
                            </div>

                            <div className="encryption-stage">
                                <h4>Output</h4>
                                <div className="crypto-box encrypted">
                                    <div className="crypto-label">Encrypted</div>
                                    <div className="crypto-content">Random bits</div>
                                </div>
                            </div>
                        </div>

                        <div className="encryption-details">
                            <h4>Encryption Details</h4>
                            <div className="details-grid">
                                <div className="detail">
                                    <span className="detail-name">Algorithm:</span>
                                    <span className="detail-value">RSA-2048 OAEP</span>
                                </div>
                                <div className="detail">
                                    <span className="detail-name">Padding:</span>
                                    <span className="detail-value">OAEP (SHA-256)</span>
                                </div>
                                <div className="detail">
                                    <span className="detail-name">Time:</span>
                                    <span className="detail-value">{data.data?.encryption_time_ms?.toFixed(2)}ms</span>
                                </div>
                                <div className="detail">
                                    <span className="detail-name">Key Size:</span>
                                    <span className="detail-value">2048 bits</span>
                                </div>
                            </div>
                        </div>

                        <div className="crypto-guarantee">
                            <h4>Cryptographic Guarantee</h4>
                            <p>
                                🔐 RSA-2048 provides 112-bit equivalent security.
                                Only the server can decrypt this message using its private key.
                            </p>
                        </div>

                        <div className="privacy-bar">
                            <span>Encryption Strength:</span>
                            <div className="risk-bar">
                                <div className="risk-level low"></div>
                            </div>
                            <span className="risk-label risk-low">🟢 ENCRYPTED - Secure</span>
                        </div>
                    </div>
                ) : (
                    <div className="placeholder">
                        {isLoading ? '⏳ Encrypting...' : '⏸️ Waiting for encryption process...'}
                    </div>
                )}
            </div>
        </div>
    );
};

export default EncryptionPanel;
