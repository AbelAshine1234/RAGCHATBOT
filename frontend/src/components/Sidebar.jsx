// src/components/Sidebar.jsx
import React from "react";

export default function Sidebar({
    pdfs,
    activePdfId,
    sessions,
    activeSessionId,
    sidebarOpen,
    handleCreateSession,
    handleSelectSession,
    handleDeleteSession,
    handleSelectPdf,
    setView
}) {
    return (
        <aside className={`sidebar ${sidebarOpen ? "open" : ""}`}>
            <div className="sidebar-header">
                <div className="sidebar-logo">
                    <div className="logo-icon">📄</div>
                    <h1>RAG Chat</h1>
                </div>
            </div>

            <div className="sidebar-section">
                <h2 className="section-title">Documents</h2>
                <div className="pdf-list">
                    {pdfs.length === 0 ? (
                        <div className="sessions-empty" style={{ padding: '12px 0' }}>
                            No documents uploaded yet.
                        </div>
                    ) : (
                        pdfs.map((pdf) => (
                            <div
                                key={pdf}
                                className={`pdf-item ${pdf === activePdfId ? "active" : ""}`}
                                onClick={() => handleSelectPdf(pdf)}
                            >
                                <span className="pdf-icon">📕</span>
                                <span className="pdf-name">{pdf}</span>
                            </div>
                        ))
                    )}
                </div>
            </div>

            {activePdfId && (
                <div className="sidebar-section">
                    <div className="section-header">
                        <h2 className="section-title">Sessions</h2>
                        <button className="btn-icon" title="New Session" onClick={handleCreateSession}>
                            ＋
                        </button>
                    </div>
                    <div className="sessions-list">
                        {sessions.length === 0 ? (
                            <div className="sessions-empty">
                                No sessions for this PDF.
                            </div>
                        ) : (
                            sessions.map((s) => (
                                <div
                                    key={s.session_id}
                                    className={`session-item ${s.session_id === activeSessionId ? "active" : ""}`}
                                    onClick={() => handleSelectSession(s.session_id)}
                                >
                                    <div className="session-icon">💬</div>
                                    <div className="session-info">
                                        <div className="session-id">{s.name || s.session_id}</div>
                                        <div className="session-meta">
                                            {s.message_count} message{s.message_count !== 1 ? "s" : ""}
                                        </div>
                                    </div>
                                    <button
                                        className="delete-btn"
                                        title="Delete session"
                                        onClick={(e) => handleDeleteSession(e, s.session_id)}
                                    >
                                        🗑
                                    </button>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            )}

            <div className="sidebar-footer">
                <button className="btn btn-secondary btn-full" onClick={() => setView("choice")}>
                    ⇠ Change View
                </button>
            </div>
        </aside>
    );
}
