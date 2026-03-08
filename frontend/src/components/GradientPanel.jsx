import React from 'react';

const GradientPanel = ({ data, isLoading }) => {
    return (
        <div className="panel panel-2 gradient-panel">
            <div className="panel-header">
                <h2>Gradient Transformation</h2>
                <span className="step-number">Step 2</span>
            </div>
            <div className="panel-content">
                {data ? (
                    <div className="gradient-content">
                        <div className="transformation-flow">
                            {/* Original Gradient */}
                            <div className="stage">
                                <h4>Original Gradient</h4>
                                <div className="gradient-heatmap">
                                    <div className="heatmap-header">L2 Norm</div>
                                    <div className="heatmap-value">
                                        {data.data?.summary?.gradient_norm_original?.toFixed(4)}
                                    </div>
                                </div>
                                <p className="stage-label">Raw weights from backprop</p>
                            </div>

                            {/* Arrow */}
                            <div className="flow-arrow">→</div>

                            {/* Clipped Gradient */}
                            <div className="stage">
                                <h4>Clipped Gradient</h4>
                                <div className="gradient-heatmap">
                                    <div className="heatmap-header">Clipping Ratio</div>
                                    <div className="heatmap-value">
                                        {data.data?.summary?.clipping_ratio?.toFixed(2)}
                                    </div>
                                </div>
                                <p className="stage-label">
                                    {data.data?.summary?.was_clipped ? '✓ Clipped' : '○ Not clipped'}
                                </p>
                            </div>

                            {/* Arrow */}
                            <div className="flow-arrow">→</div>

                            {/* Noised Gradient */}
                            <div className="stage">
                                <h4>+ Gaussian Noise</h4>
                                <div className="gradient-heatmap noise">
                                    <div className="heatmap-header">Noise σ</div>
                                    <div className="heatmap-value">
                                        {data.data?.summary?.sigma_used?.toFixed(6)}
                                    </div>
                                </div>
                                <p className="stage-label">
                                    {data.data?.summary?.noise_magnitude?.toFixed(4)} added
                                </p>
                            </div>
                        </div>

                        <div className="dp-details">
                            <h4>Differential Privacy Parameters</h4>
                            <div className="params-grid">
                                <div className="param">
                                    <span className="param-name">ε (epsilon):</span>
                                    <span className="param-value">{data.data?.summary?.privacy_budget_epsilon?.toFixed(2)}</span>
                                </div>
                                <div className="param">
                                    <span className="param-name">δ (delta):</span>
                                    <span className="param-value">{data.data?.summary?.privacy_budget_delta}</span>
                                </div>
                                <div className="param">
                                    <span className="param-name">Threshold:</span>
                                    <span className="param-value">{data.data?.summary?.clipping_threshold?.toFixed(2)}</span>
                                </div>
                            </div>
                        </div>

                        <div className="privacy-bar">
                            <span>Privacy Degradation:</span>
                            <div className="risk-bar">
                                <div className="risk-level medium"></div>
                            </div>
                            <span className="risk-label risk-medium">🟡 PROTECTED - DP Applied</span>
                        </div>
                    </div>
                ) : (
                    <div className="placeholder">
                        {isLoading ? '⏳ Computing gradients...' : '⏸️ Waiting for training...'}
                    </div>
                )}
            </div>
        </div>
    );
};

export default GradientPanel;
