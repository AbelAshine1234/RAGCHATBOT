// src/components/SelectionScreen.jsx
import React from "react";

export default function SelectionScreen({
    view,
    setView,
    handleChoiceUpload,
    fileInputRef,
    handleUpload,
    progress,
    handleCreateSession,
    pdfCount
}) {
    if (view === "choice") {
        return (
            <div className="selection-screen">
                <input
                    type="file"
                    ref={fileInputRef}
                    accept=".pdf"
                    style={{ display: "none" }}
                    onChange={handleUpload}
                />
                <div className="selection-card">
                    <h2>RAG Knowledge Base</h2>
                    <p>Choose how you want to start today's session</p>

                    <div className="selection-options">
                        {pdfCount > 0 ? (
                            <div className="option-btn" onClick={() => setView("main")}>
                                <div className="option-icon">📂</div>
                                <div className="option-content">
                                    <h3>Use existing session</h3>
                                    <p>Pick up where you left off with your documents</p>
                                </div>
                            </div>
                        ) : (
                            <div className="option-btn disabled" title="No documents found">
                                <div className="option-icon" style={{ opacity: 0.5 }}>📂</div>
                                <div className="option-content" style={{ opacity: 0.5 }}>
                                    <h3>No documents yet</h3>
                                    <p>Upload a PDF first to start chatting</p>
                                </div>
                            </div>
                        )}

                        <div className="option-btn primary-option" onClick={handleChoiceUpload}>
                            <div className="option-icon">📄</div>
                            <div className="option-content">
                                <h3>Upload a new PDF</h3>
                                <p>Ingest a new document into the knowledge base</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    if (view === "upload_progress") {
        return (
            <div className="selection-screen">
                <div className="selection-card">
                    <h2>Processing Document</h2>
                    <p>Please wait while we extract and embed information...</p>

                    <div className="progress-container">
                        <div className="progress-track">
                            <div className="progress-fill" style={{ width: `${progress}%` }} />
                        </div>
                        <div className="progress-label">{progress}% Embedded</div>
                    </div>
                </div>
            </div>
        );
    }

    if (view === "chat_ready") {
        return (
            <div className="selection-screen">
                <div className="selection-card chat-ready-screen">
                    <div className="check-icon">✓</div>
                    <h2>Document Ready!</h2>
                    <p>Everything is parsed, embedded, and ready for your questions.</p>
                    <button
                        className="btn btn-primary btn-full"
                        style={{ padding: "16px", fontSize: "16px" }}
                        onClick={() => {
                            handleCreateSession();
                            setView("main");
                        }}
                    >
                        Start Chatting
                    </button>
                </div>
            </div>
        );
    }

    return null;
}
