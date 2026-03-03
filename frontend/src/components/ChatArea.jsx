// src/components/ChatArea.jsx
import React from "react";
import MessageBubble from "./MessageBubble";

export default function ChatArea({
    messages,
    loading,
    activeSessionId,
    chatEndRef
}) {
    if (!activeSessionId) {
        return (
            <div className="chat-area">
                <div className="welcome-screen">
                    <div className="welcome-icon">🤖</div>
                    <h2>Select a Session</h2>
                    <p>
                        Choose an existing session from the sidebar or create a new one to start chatting with your documents.
                    </p>
                </div>
            </div>
        );
    }

    return (
        <div className="chat-area">
            {messages.length === 0 && !loading && (
                <div className="welcome-screen">
                    <div className="welcome-icon">💬</div>
                    <h2>Start a conversation</h2>
                    <p>
                        Ask anything about your uploaded documents. Follow-up
                        questions are context-aware within this session.
                    </p>
                </div>
            )}

            {messages.map((msg, i) => (
                <MessageBubble key={i} message={msg} />
            ))}

            {loading && (
                <div className="typing-indicator">
                    <div className="avatar">🤖</div>
                    <div className="typing-dots">
                        <span />
                        <span />
                        <span />
                    </div>
                </div>
            )}

            <div ref={chatEndRef} />
        </div>
    );
}
