import React from 'react';

const OriginalDataPanel = ({ data, isLoading }) => {
    return (
        <div className="panel panel-1 original-text-panel">
            <div className="panel-header">
                <h2>Original Text</h2>
                <span className="step-number">Step 1</span>
            </div>
            <div className="panel-content">
                {data ? (
                    <div className="original-text-content">
                        <div className="warning-banner">
                            ⚠️ <strong>Privacy Risk:</strong> Raw user data visible here!
                        </div>
                        <div className="text-display sensitive">
                            <p>"{data.data?.text || data.data?.description}"</p>
                        </div>
                        <div className="data-info">
                            <div className="risk-meter">
                                <span>Privacy Risk:</span>
                                <div className="risk-bar">
                                    <div className="risk-level high"></div>
                                </div>
                                <span className="risk-label risk-high">🔴 CRITICAL - Exposed</span>
                            </div>
                            <div className="note">
                                This is what would be stolen by a man-in-the-middle attack
                                if transmitted without encryption or privacy protection.
                            </div>
                        </div>
                    </div>
                ) : (
                    <div className="placeholder">
                        {isLoading ? '⏳ Retrieving text...' : '⏸️ Run training to see original text'}
                    </div>
                )}
            </div>
        </div>
    );
};

export default OriginalDataPanel;
