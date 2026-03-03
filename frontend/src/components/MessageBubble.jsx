// src/components/MessageBubble.jsx
import { useState } from "react";

export default function MessageBubble({ message }) {
    const [showSources, setShowSources] = useState(false);

    return (
        <div className={`message ${message.role}`}>
            <div className="avatar">
                {message.role === "assistant" ? "🤖" : "👤"}
            </div>
            <div>
                <div className="bubble">{message.content}</div>
                {message.sources && message.sources.length > 0 && (
                    <>
                        <button
                            className="sources-toggle"
                            onClick={() => setShowSources((s) => !s)}
                        >
                            📑 {message.sources.length} source{message.sources.length > 1 ? "s" : ""}{" "}
                            {showSources ? "▲" : "▼"}
                        </button>
                        {showSources && (
                            <div className="sources-list">
                                {message.sources.map((src, i) => (
                                    <div key={i} className="source-chip">
                                        <span className="page-badge">Page {src.page}</span>
                                        {src.text?.slice(0, 200)}
                                        {src.text?.length > 200 ? "…" : ""}
                                    </div>
                                ))}
                            </div>
                        )}
                    </>
                )}
            </div>
        </div>
    );
}
