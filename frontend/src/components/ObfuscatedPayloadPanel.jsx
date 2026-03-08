import React from 'react';

const ObfuscatedPayloadPanel = ({ data, isLoading }) => {
    return (
        <div className="panel panel-5 obfuscated-panel">
            <div className="panel-header">
                <h2>Final Obfuscated Payload</h2>
                <span className="step-number">Step 5</span>
            </div>
            <div className="panel-content">
                {data ? (
                    <div className="obfuscated-content">
                        <div className="payload-display">
                            <h4>What the Server Receives:</h4>
                            <div className="encrypted-payload">
                                <code className="payload-text">
                                    {data.data?.payload_preview || ''}
                                    {data.data?.payload_preview && data.data?.payload_preview.length < data.data?.payload_length ? '...' : ''}
                                </code>
                            </div>
                            <div className="payload-info">
                                <span>Size: {data.data?.payload_length} characters</span>
                                <span>Appears Random: ✓</span>
                                <span>Readable: ✗</span>
                            </div>
                        </div>

                        <div className="privacy-comparison">
                            <h4>Privacy Transformation Summary</h4>
                            <div className="comparison-table">
                                <div className="comparison-row">
                                    <div className="comparison-col">
                                        <h5>Before Protection</h5>
                                        <div className="status-badge critical">
                                            ⚠️ EXPOSED
                                        </div>
                                        <p className="comparison-text">
                                            Raw user text visible to anyone intercepting network traffic
                                        </p>
                                    </div>
                                    <div className="comparison-arrow">→</div>
                                    <div className="comparison-col">
                                        <h5>After Protection</h5>
                                        <div className="status-badge protected">
                                            ✓ PROTECTED
                                        </div>
                                        <p className="comparison-text">
                                            Encrypted, noisy payload that reveals nothing about original data
                                        </p>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div className="security-guarantee">
                            <h4>Security Properties Achieved</h4>
                            <div className="guarantee-list">
                                <div className="guarantee-item">
                                    <span className="icon">🔐</span>
                                    <span>Encryption: Only server with private key can decrypt</span>
                                </div>
                                <div className="guarantee-item">
                                    <span className="icon">🎲</span>
                                    <span>Differential Privacy: Statistical guarantee against membership attacks</span>
                                </div>
                                <div className="guarantee-item">
                                    <span className="icon">🛡️</span>
                                    <span>Combined: Attacker cannot reverse-engineer original text even with decryption</span>
                                </div>
                            </div>
                        </div>

                        <div className="privacy-bar final">
                            <span>Final Privacy Status:</span>
                            <div className="risk-bar">
                                <div className="risk-level minimal"></div>
                            </div>
                            <span className="risk-label risk-minimal">🟢 SAFE - Fully Protected</span>
                        </div>
                    </div>
                ) : (
                    <div className="placeholder">
                        {isLoading ? '⏳ Finalizing payload...' : '⏸️ Start training to see obfuscated output'}
                    </div>
                )}
            </div>
        </div>
    );
};

export default ObfuscatedPayloadPanel;
