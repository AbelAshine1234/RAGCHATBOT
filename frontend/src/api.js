// src/api.js
// Centralized API helper — all calls to the Flask backend go through here.

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:5000";

async function request(path, options = {}) {
    const res = await fetch(`${BASE_URL}${path}`, options);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
    return data;
}

// ─── PDF Management ──────────────────────────────────────────────────
export const listPdfs = () => request("/pdfs");

// ─── Sessions ────────────────────────────────────────────────────────
export const createSession = ({ sessionId, pdfId, name } = {}) =>
    request("/sessions", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            session_id: sessionId,
            pdf_id: pdfId,
            name: name
        }),
    });

export const listSessions = (pdfId) => {
    const query = pdfId ? `?pdf_id=${encodeURIComponent(pdfId)}` : "";
    return request(`/sessions${query}`);
};

export const getSession = (id) => request(`/sessions/${id}`);

export const deleteSession = (id) =>
    request(`/sessions/${id}`, { method: "DELETE" });

// ─── Upload ──────────────────────────────────────────────────────────
export const uploadPdf = (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/upload", { method: "POST", body: form });
};

// ─── Chat ────────────────────────────────────────────────────────────
export const chat = (sessionId, question, topK = 3) =>
    request("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, question, top_k: topK }),
    });
