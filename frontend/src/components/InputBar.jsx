// src/components/InputBar.jsx
import React from "react";

export default function InputBar({
    input,
    setInput,
    handleKeyDown,
    handleSend,
    loading,
    textareaRef
}) {
    return (
        <div className="input-bar">
            <div className="input-container">
                <textarea
                    ref={textareaRef}
                    rows={1}
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask about your documents…"
                    disabled={loading}
                />
                <button
                    className="send-btn"
                    onClick={handleSend}
                    disabled={!input.trim() || loading}
                    title="Send message"
                >
                    {loading ? <div className="spinner" /> : "➤"}
                </button>
            </div>
            <div className="input-hint">
                Press Enter to send · Shift+Enter for new line
            </div>
        </div>
    );
}
