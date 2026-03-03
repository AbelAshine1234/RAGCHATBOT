import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import * as api from '../api';

// ─── Thunks ──────────────────────────────────────────────────────────

export const fetchPdfs = createAsyncThunk('chat/fetchPdfs', async () => {
    return await api.listPdfs();
});

export const fetchSessions = createAsyncThunk('chat/fetchSessions', async (pdfId) => {
    return await api.listSessions(pdfId);
});

export const createNewSession = createAsyncThunk('chat/createNewSession', async ({ pdfId, name }, { dispatch }) => {
    const session = await api.createSession({ pdfId, name });
    dispatch(fetchSessions(pdfId));
    return session;
});

export const fetchSessionDetails = createAsyncThunk('chat/fetchSessionDetails', async (sessionId) => {
    return await api.getSession(sessionId);
});

export const removeSession = createAsyncThunk('chat/removeSession', async (sessionId, { dispatch, getState }) => {
    const { chat } = getState();
    await api.deleteSession(sessionId);
    dispatch(fetchSessions(chat.activePdfId));
    return sessionId;
});

export const sendChatMessage = createAsyncThunk('chat/sendChatMessage', async ({ sessionId, question }, { dispatch, getState }) => {
    const { chat } = getState();
    const result = await api.chat(sessionId, question);
    dispatch(fetchSessions(chat.activePdfId)); // Refresh updated_at and names
    return result;
});

// ─── Slice ───────────────────────────────────────────────────────────

const chatSlice = createSlice({
    name: 'chat',
    initialState: {
        pdfs: [],
        activePdfId: null,
        sessions: [],
        activeSessionId: null,
        messages: [],
        loading: false,
        uploading: false,
        error: null,
    },
    reducers: {
        setActivePdfId: (state, action) => {
            state.activePdfId = action.payload;
            state.activeSessionId = null;
            state.messages = [];
        },
        setActiveSessionId: (state, action) => {
            state.activeSessionId = action.payload;
        },
        addLocalMessage: (state, action) => {
            state.messages.push(action.payload);
        },
        clearMessages: (state) => {
            state.messages = [];
        }
    },
    extraReducers: (builder) => {
        builder
            // Fetch PDFs
            .addCase(fetchPdfs.fulfilled, (state, action) => {
                state.pdfs = action.payload;
            })
            // Fetch Sessions
            .addCase(fetchSessions.fulfilled, (state, action) => {
                state.sessions = action.payload;
            })
            // Fetch Session Details
            .addCase(fetchSessionDetails.pending, (state) => {
                state.loading = true;
            })
            .addCase(fetchSessionDetails.fulfilled, (state, action) => {
                state.messages = action.payload.messages || [];
                state.loading = false;
            })
            .addCase(fetchSessionDetails.rejected, (state, action) => {
                state.loading = false;
                state.error = action.error.message;
            })
            // Send Message
            .addCase(sendChatMessage.pending, (state) => {
                state.loading = true;
            })
            .addCase(sendChatMessage.fulfilled, (state, action) => {
                state.messages.push({
                    role: 'assistant',
                    content: action.payload.answer,
                    sources: action.payload.sources,
                });
                state.loading = false;
            })
            .addCase(sendChatMessage.rejected, (state, action) => {
                state.loading = false;
                state.error = action.error.message;
                state.messages.push({
                    role: 'assistant',
                    content: `Error: ${action.error.message}`,
                });
            })
            // Remove Session
            .addCase(removeSession.fulfilled, (state, action) => {
                if (state.activeSessionId === action.payload) {
                    state.activeSessionId = null;
                    state.messages = [];
                }
            });
    },
});

export const { setActivePdfId, setActiveSessionId, addLocalMessage, clearMessages } = chatSlice.actions;
export default chatSlice.reducer;
