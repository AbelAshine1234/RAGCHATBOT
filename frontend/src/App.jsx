// src/App.jsx
import { useState, useEffect, useRef } from "react";
import { useSelector, useDispatch } from "react-redux";
import * as api from "./api";
import {
  fetchPdfs,
  fetchSessions,
  setActivePdfId,
  setActiveSessionId,
  fetchSessionDetails,
  createNewSession,
  removeSession,
  sendChatMessage,
  addLocalMessage
} from "./store/chatSlice";
import "./App.css";

// Components
import Sidebar from "./components/Sidebar";
import ChatArea from "./components/ChatArea";
import SelectionScreen from "./components/SelectionScreen";
import InputBar from "./components/InputBar";
import UploadBar from "./components/UploadBar";

export default function App() {
  const dispatch = useDispatch();

  // ─── Redux State ──────────────────────────────────────────────────
  const { pdfs, activePdfId, sessions, activeSessionId, messages, loading } = useSelector((state) => state.chat);

  // ─── Local UI State ───────────────────────────────────────────────
  const [input, setInput] = useState("");
  const [uploadStatus, setUploadStatus] = useState(null); // {type, text}
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [view, setView] = useState("choice"); // choice, upload_progress, chat_ready, main
  const [progress, setProgress] = useState(0);

  const chatEndRef = useRef(null);
  const textareaRef = useRef(null);
  const fileInputRef = useRef(null);

  // ─── Load initial data on mount ───────────────────────────────────
  useEffect(() => {
    dispatch(fetchPdfs());
  }, [dispatch]);

  // If activePdfId changes, fetch its sessions
  useEffect(() => {
    if (activePdfId) {
      dispatch(fetchSessions(activePdfId));
    }
  }, [activePdfId, dispatch]);

  // ─── Create session ─────────────────────────────────────────────────
  const handleCreateSession = async () => {
    if (!activePdfId) return;
    try {
      const result = await dispatch(createNewSession({ pdfId: activePdfId })).unwrap();
      handleSelectSession(result.session_id);
    } catch (err) {
      console.error(err);
    }
  };

  // ─── Select session ────────────────────────────────────────────────
  const handleSelectSession = (id) => {
    dispatch(setActiveSessionId(id));
    dispatch(fetchSessionDetails(id));
    setSidebarOpen(false);
    setView("main");
  };

  // ─── Select PDF ───────────────────────────────────────────────────
  const handleSelectPdf = (pdfId) => {
    dispatch(setActivePdfId(pdfId));
    setView("main");
  };

  // ─── Delete session ────────────────────────────────────────────────
  const handleDeleteSession = (e, id) => {
    e.stopPropagation();
    dispatch(removeSession(id));
  };

  // ─── Upload PDF Logic ───────────────────────────────────────────────
  const handleChoiceUpload = () => {
    fileInputRef.current?.click();
  };

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setView("upload_progress");
    setProgress(10);

    const interval = setInterval(() => {
      setProgress((prev) => (prev < 90 ? prev + 5 : prev));
    }, 400);

    try {
      const result = await api.uploadPdf(file);
      clearInterval(interval);
      setProgress(100);

      // Select the newly uploaded PDF
      dispatch(setActivePdfId(result.pdf_id));
      dispatch(fetchPdfs());

      setTimeout(() => {
        setView("chat_ready");
      }, 500);

      setUploadStatus({
        type: "success",
        text: `✓ ${result.pages_parsed} pages · ${result.chunks_created} chunks`,
      });
      setTimeout(() => setUploadStatus(null), 6000);
    } catch (err) {
      clearInterval(interval);
      setView("choice");
      setUploadStatus({ type: "error", text: `✗ ${err.message}` });
      setTimeout(() => setUploadStatus(null), 6000);
    }
    e.target.value = "";
  };

  // ─── Send message ──────────────────────────────────────────────────
  const handleSend = async () => {
    const question = input.trim();
    if (!question || !activeSessionId || loading) return;

    setInput("");
    dispatch(addLocalMessage({ role: "user", content: question }));
    dispatch(sendChatMessage({ sessionId: activeSessionId, question }));
  };

  // ─── Auto-scroll ───────────────────────────────────────────────────
  useEffect(() => {
    if (chatEndRef.current) {
      chatEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, loading]);

  // ─── Textarea auto-resize + Enter to send ──────────────────────────
  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height =
        Math.min(textareaRef.current.scrollHeight, 150) + "px";
    }
  }, [input]);

  // ─── Selection View Rendering ──────────────────────────────
  if (["choice", "upload_progress", "chat_ready"].includes(view)) {
    return (
      <SelectionScreen
        view={view}
        setView={setView}
        handleChoiceUpload={handleChoiceUpload}
        fileInputRef={fileInputRef}
        handleUpload={handleUpload}
        progress={progress}
        handleCreateSession={handleCreateSession}
        pdfCount={pdfs.length}
      />
    );
  }

  // ─── Main Render ────────────────────────────────────────────────────
  return (
    <div className="app-layout">
      {/* Mobile hamburger */}
      <button
        className="mobile-toggle"
        onClick={() => setSidebarOpen((o) => !o)}
      >
        ☰
      </button>

      {/* ── Sidebar ── */}
      <Sidebar
        pdfs={pdfs}
        activePdfId={activePdfId}
        sessions={sessions}
        activeSessionId={activeSessionId}
        sidebarOpen={sidebarOpen}
        handleCreateSession={handleCreateSession}
        handleSelectSession={handleSelectSession}
        handleDeleteSession={handleDeleteSession}
        handleSelectPdf={handleSelectPdf}
        setView={setView}
      />

      {/* ── Main ── */}
      <main className="main-content">
        <UploadBar
          handleUpload={handleUpload}
          uploadStatus={uploadStatus}
        />

        <div className="pdf-header">
          <span className="pdf-icon">📕</span>
          <span className="pdf-name">{activePdfId || "No Document Selected"}</span>
        </div>

        <ChatArea
          messages={messages}
          loading={loading}
          activeSessionId={activeSessionId}
          chatEndRef={chatEndRef}
        />

        {activeSessionId && (
          <InputBar
            input={input}
            setInput={setInput}
            handleKeyDown={handleKeyDown}
            handleSend={handleSend}
            loading={loading}
            textareaRef={textareaRef}
          />
        )}
      </main>
    </div>
  );
}
