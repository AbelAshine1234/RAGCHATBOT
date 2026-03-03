// src/components/UploadBar.jsx
import React from "react";

export default function UploadBar({ handleUpload, uploadStatus }) {
    return (
        <div className="upload-bar">
            <label className="upload-label">
                📎 Upload PDF
                <input type="file" accept=".pdf" onChange={handleUpload} />
            </label>
            {uploadStatus && (
                <span className={`upload-status ${uploadStatus.type}`}>
                    {uploadStatus.text}
                </span>
            )}
        </div>
    );
}
