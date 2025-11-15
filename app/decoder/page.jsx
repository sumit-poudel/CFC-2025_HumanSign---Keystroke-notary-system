// app/decoder/page.jsx
'use client';
import { useState, useCallback } from 'react';
import { FileHandler } from '../libs/fshandel';
import { predictFromKeystrokeAndPaste } from '../libs/post';
import DropFile from '../components/dropFile';
import { AlertTriangle, CheckCircle, Clock, Type, Activity } from 'lucide-react';

export default function Decoder() {
    const [analysis, setAnalysis] = useState(null);
    const [fileData, setFileData] = useState(null);
    const [isProcessing, setIsProcessing] = useState(false);
    const [error, setError] = useState(null);

    const onDrop = useCallback(async (acceptedFiles) => {
        setError(null);
        setAnalysis(null);
        setFileData(null);

        if (acceptedFiles.length === 0) return;

        const file = acceptedFiles[0];
        if (!file.name.endsWith('.humansign')) {
            setError('Please upload a .humansign file');
            return;
        }

        setIsProcessing(true);
        try {
            // Read the .humansign file
            const { text, metadata, manifest } = await FileHandler.readHumanSignFile(file);
            setFileData({ text, metadata, manifest });

            // Run AI detection analysis
            const mlAnalysis = await predictFromKeystrokeAndPaste(metadata, manifest);
            setAnalysis(mlAnalysis);

        } catch (err) {
            setError(`Failed to process file: ${err.message}`);
        } finally {
            setIsProcessing(false);
        }
    }, []);

    const getVerdictColor = (verdict) => {
        switch (verdict) {
            case 'VERIFIED_HUMAN': return 'text-green-600 bg-green-100';
            case 'LIKELY_HUMAN': return 'text-green-500 bg-green-50';
            case 'SUSPICIOUS': return 'text-yellow-600 bg-yellow-100';
            case 'LIKELY_AI': return 'text-orange-600 bg-orange-100';
            case 'DETECTED_AI': return 'text-red-600 bg-red-100';
            default: return 'text-gray-600 bg-gray-100';
        }
    };

    const getVerdictIcon = (verdict) => {
        switch (verdict) {
            case 'VERIFIED_HUMAN':
            case 'LIKELY_HUMAN':
                return <CheckCircle className="w-5 h-5" />;
            default:
                return <AlertTriangle className="w-5 h-5" />;
        }
    };

    return (
        <div className="min-h-screen p-6">
            <div className="max-w-6xl mx-auto">
                {/* Header */}
                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-gray-900 mb-2">Document Verification</h1>
                    <p className="text-gray-600">
                        Upload a .humansign file to verify human authorship and detect AI-generated content
                    </p>
                </div>

                {/* Drop Zone */}
                <div className="mb-8">
                    <DropFile onDrop={onDrop} />
                </div>

                {/* Processing State */}
                {isProcessing && (
                    <div className="bg-blue-50 border border-blue-200 rounded-xl p-6 text-center">
                        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
                        <p className="text-blue-800">Analyzing document biometrics...</p>
                    </div>
                )}

                {/* Error State */}
                {error && (
                    <div className="bg-red-50 border border-red-200 rounded-xl p-6">
                        <div className="flex items-center space-x-2 text-red-800 mb-2">
                            <AlertTriangle className="w-5 h-5" />
                            <h3 className="font-semibold">Error</h3>
                        </div>
                        <p className="text-red-700">{error}</p>
                    </div>
                )}

                {/* Analysis Results */}
                {analysis && fileData && (
                    <div className="space-y-6 animate-fade-in">
                        {/* Verdict Card */}
                        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
                            <div className="flex items-center justify-between mb-4">
                                <h2 className="text-xl font-semibold text-gray-900">Analysis Result</h2>
                                <div className={`flex items-center space-x-2 px-4 py-2 rounded-full ${getVerdictColor(fileData.manifest.analysis.verdict)}`}>
                                    {getVerdictIcon(fileData.manifest.analysis.verdict)}
                                    <span className="font-medium">
                                        {fileData.manifest.analysis.verdict.replace(/_/g, ' ')}
                                    </span>
                                </div>
                            </div>

                            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                                <div className="stat-card">
                                    <Type className="w-4 h-4 text-blue-600" />
                                    <div>
                                        <p className="text-sm font-medium text-gray-900">{fileData.manifest.analysis.humanScore}%</p>
                                        <p className="text-xs text-gray-500">Human Confidence</p>
                                    </div>
                                </div>
                                <div className="stat-card">
                                    <Activity className="w-4 h-4 text-green-600" />
                                    <div>
                                        <p className="text-sm font-medium text-gray-900">{fileData.manifest.analysis.metrics.keyEvents}</p>
                                        <p className="text-xs text-gray-500">Keystrokes</p>
                                    </div>
                                </div>
                                <div className="stat-card">
                                    <Clock className="w-4 h-4 text-purple-600" />
                                    <div>
                                        <p className="text-sm font-medium text-gray-900">
                                            {fileData.manifest.analysis.metrics.sessionDuration.toFixed(1)}s
                                        </p>
                                        <p className="text-xs text-gray-500">Session Duration</p>
                                    </div>
                                </div>
                            </div>

                            {/* ML Analysis Results */}
                            {analysis && (
                                <div className="mt-4 p-4 bg-slate-50 rounded-lg">
                                    <h4 className="text-sm font-semibold text-gray-900 mb-2">ML Model Analysis</h4>
                                    <pre className="text-xs bg-white p-3 rounded border">
                                        {JSON.stringify(analysis, null, 2)}
                                    </pre>
                                </div>
                            )}
                        </div>

                        {/* Content Preview */}
                        <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
                            <div className="bg-slate-50 px-6 py-4 border-b border-slate-200">
                                <h3 className="text-lg font-semibold text-gray-900">Document Content</h3>
                            </div>
                            <div className="p-6">
                                <pre className="whitespace-pre-wrap text-sm text-gray-700 font-mono leading-relaxed">
                                    {fileData.text}
                                </pre>
                            </div>
                        </div>

                        {/* Biometric Details */}
                        <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
                            <div className="bg-slate-50 px-6 py-4 border-b border-slate-200">
                                <h3 className="text-lg font-semibold text-gray-900">Biometric Details</h3>
                            </div>
                            <div className="p-6">
                                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                                    <div>
                                        <p className="text-sm font-medium text-gray-900">Backspaces</p>
                                        <p className="text-2xl font-bold text-gray-700">
                                            {fileData.manifest.analysis.metrics.backspaceCount}
                                        </p>
                                    </div>
                                    <div>
                                        <p className="text-sm font-medium text-gray-900">Paste Events</p>
                                        <p className="text-2xl font-bold text-gray-700">
                                            {fileData.manifest.analysis.metrics.pasteEvents}
                                        </p>
                                    </div>
                                    <div>
                                        <p className="text-sm font-medium text-gray-900">Timing Variance</p>
                                        <p className="text-2xl font-bold text-gray-700">
                                            {fileData.manifest.analysis.metrics.timingVariance.toFixed(2)}
                                        </p>
                                    </div>
                                    <div>
                                        <p className="text-sm font-medium text-gray-900">Total Events</p>
                                        <p className="text-2xl font-bold text-gray-700">
                                            {fileData.manifest.analysis.metrics.totalEvents}
                                        </p>
                                    </div>
                                </div>

                                {/* Anomalies */}
                                {fileData.manifest.analysis.anomalies.length > 0 && (
                                    <div className="mt-4">
                                        <h4 className="text-sm font-semibold text-amber-800 mb-2">Detected Anomalies</h4>
                                        <ul className="space-y-1">
                                            {fileData.manifest.analysis.anomalies.map((anomaly, index) => (
                                                <li key={index} className="flex items-start space-x-2 text-sm text-amber-700">
                                                    <AlertTriangle className="w-4 h-4 mt-0.5 " />
                                                    <span>{anomaly}</span>
                                                </li>
                                            ))}
                                        </ul>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}