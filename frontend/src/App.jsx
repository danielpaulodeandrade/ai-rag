import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import {
  Save,
  Send,
  Bot,
  User,
  BookOpen,
  Loader2,
  Settings,
  Sparkles,
  MessageSquare,
} from 'lucide-react';
import SettingsModal from './components/SettingsModal';
import SaveKnowledgeModal from './components/SaveKnowledgeModal';

const API_URL = `${import.meta.env.VITE_API_URL}/rag/query`;

function App() {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content:
        'Hello! Connected to Brain Enterprise?',
      sources: [],
    },
  ]);
  const [loading, setLoading] = useState(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const bottomRef = useRef(null);

  const [saveModalOpen, setSaveModalOpen] = useState(false);
  const [dataToSave, setDataToSave] = useState({ content: '', question: '' });

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMsg = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const { data } = await axios.post(API_URL, {
        question: userMsg.content,
        top_k: 3,
      });

      const botMsg = {
        role: 'assistant',
        content: data.answer,
        sources: data.sources || [],
        time: data.processing_time,
      };

      setMessages((prev) => [...prev, botMsg]);
    } catch (error) {
      console.error(error);
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content:
            '❌ Error connecting to RAG server. Check configuration.',
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleOpenSave = (content, index) => {
    const questionMsg = messages[index - 1];
    const questionText =
      questionMsg && questionMsg.role === 'user'
        ? questionMsg.content
        : 'General Context';

    setDataToSave({ content, question: questionText });
    setSaveModalOpen(true);
  };

  return (
    <div className="flex flex-col h-screen max-w-5xl mx-auto bg-gradient-to-br from-gray-50 via-blue-50 to-purple-50 relative">
      {/* Decorative Background */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none opacity-30">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-blue-300 rounded-full blur-3xl"></div>
        <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-purple-300 rounded-full blur-3xl"></div>
      </div>

      {/* Settings Modal */}
      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
      />

      {/* Header */}
      <header className="p-6 border-b border-gray-200 bg-white bg-opacity-90 backdrop-blur-lg z-10 sticky top-0 flex items-center justify-between shadow-sm relative">
        <div className="flex items-center gap-4">
          <div className="bg-gradient-to-br from-blue-600 to-purple-600 p-3 rounded-2xl shadow-lg">
            <Bot className="text-white w-7 h-7" />
          </div>
          <div>
            <h1 className="font-bold text-2xl text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-purple-600">
              AI RAG Enterprise
            </h1>
            <p className="text-xs text-green-600 font-semibold flex items-center gap-2 mt-1">
              <span className="relative flex h-3 w-3">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
              </span>
              Online • Server-Side
            </p>
          </div>
        </div>
        <button
          onClick={() => setIsSettingsOpen(true)}
          className="p-3 hover:bg-gradient-to-br hover:from-blue-50 hover:to-purple-50 rounded-2xl transition-all text-gray-600 hover:text-blue-600 group relative"
          title="Configure Server and Models"
        >
          <Settings className="w-6 h-6 transform group-hover:rotate-90 transition-transform duration-300" />
          <span className="absolute -top-1 -right-1 w-2.5 h-2.5 bg-blue-500 rounded-full animate-pulse"></span>
        </button>
      </header>

      {/* Chat Area */}
      {/* MESSAGES AREA START */}
<div className="flex-1 overflow-y-auto p-6 space-y-8">
  {messages.map((msg, idx) => {
    
    // --- BUTTON DISPLAY LOGIC ---
    // 1. Is it a Bot message?
    const isBot = msg.role === "assistant";
    // 2. Is it NOT the welcome message? (Index 0)
    const isNotWelcome = idx !== 0;
    // 3. System is NOT processing a new answer?
    const isNotLoading = !loading;

    // Final Result: Show or not?
    const showSaveButton = isBot && isNotWelcome && isNotLoading;

    return (
      <div
        key={idx}
        className={`flex gap-4 animate-in slide-in-from-bottom-2 ${
          msg.role === "user" ? "flex-row-reverse" : "flex-row"
        }`}
      >
        {/* Avatar */}
        <div
          className={`w-10 h-10 rounded-2xl flex items-center justify-center shrink-0 shadow-lg ${
            msg.role === "user"
              ? "bg-slate-800"
              : "bg-gradient-to-br from-blue-600 to-purple-600"
          }`}
        >
          {msg.role === "user" ? (
            <User className="w-6 h-6 text-white" />
          ) : (
            <Bot className="w-6 h-6 text-white" />
          )}
        </div>

        {/* Text Bubble */}
        <div
          className={`max-w-[85%] rounded-3xl p-6 shadow-md transition-all ${
            msg.role === "user"
              ? "bg-slate-800 text-white rounded-tr-sm"
              : "bg-white/90 backdrop-blur-sm border border-white/60 text-slate-800 rounded-tl-sm hover:shadow-xl"
          }`}
        >
          {msg.role === "assistant" && (
            <Sparkles className="w-5 h-5 text-purple-600 mb-2" />
          )}

          <div className="prose prose-sm max-w-none prose-headings:font-bold prose-a:text-blue-600">
            <ReactMarkdown>{msg.content}</ReactMarkdown>
          </div>

          {/* Consulted Sources */}
          {msg.sources && msg.sources.length > 0 && (
            <div className="mt-4 pt-4 border-t border-slate-100">
              <p className="text-xs font-bold text-slate-500 flex items-center gap-1 mb-2 uppercase tracking-wider">
                <BookOpen className="w-3 h-3" /> Sources:
              </p>
              <div className="space-y-2">
                {msg.sources.map((src, i) => (
                  <div
                    key={i}
                    className="bg-slate-50 p-2 rounded-lg text-xs border border-slate-100"
                  >
                    <strong className="block text-blue-600 mb-0.5">
                      {src.source}
                    </strong>
                    <p className="line-clamp-2 text-slate-600 italic">
                      "{src.content}"
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* OFFICIALIZE BUTTON (Clean Conditional Rendering) */}
          {showSaveButton && (
            <div className="mt-4 flex justify-end gap-2 border-t border-slate-100 pt-2">
              {msg.time && (
                <span className="text-[10px] text-slate-400 self-center mr-auto">
                  ⏱ {msg.time.toFixed(2)}s
                </span>
              )}

              <button
                onClick={() => handleOpenSave(msg.content, idx)}
                className="text-xs flex items-center gap-2 text-slate-500 hover:text-green-600 transition-all border border-transparent hover:border-green-200 hover:bg-green-50 px-3 py-1.5 rounded-xl group"
                title="Save this answer as documentation"
              >
                <Save className="w-3.5 h-3.5 group-hover:scale-110 transition-transform" />
                Officialize
              </button>
            </div>
          )}
        </div>
      </div>
    );
  })}

  {/* Loading State */}
  {loading && (
    <div className="flex gap-4">
      <div className="w-10 h-10 rounded-2xl flex items-center justify-center shrink-0 bg-gradient-to-br from-blue-600 to-purple-600 shadow-lg">
        <Loader2 className="w-5 h-5 text-white animate-spin" />
      </div>
      <div className="bg-white/80 p-4 rounded-3xl rounded-tl-sm shadow-sm flex items-center gap-3">
        <span className="text-sm text-slate-500 font-medium animate-pulse">
          Consulting 4090...
        </span>
      </div>
    </div>
  )}
  <div ref={bottomRef} />
</div>
{/* END OF MESSAGES AREA */}

      {/* Input Area */}
      <div className="p-6 bg-white bg-opacity-90 backdrop-blur-lg border-t border-gray-200 shadow-lg relative">
        <div className="flex gap-3 max-w-4xl mx-auto">
          <div className="flex-1 relative group">
            <MessageSquare className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400 group-focus-within:text-blue-600 transition-colors" />
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              placeholder="Ask the documents..."
              className="w-full pl-12 pr-4 py-4 border-2 border-gray-300 rounded-2xl focus:outline-none focus:ring-4 focus:ring-blue-200 focus:border-blue-400 bg-white shadow-sm transition-all"
              disabled={loading}
            />
          </div>
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 disabled:from-gray-300 disabled:to-gray-400 text-white px-6 py-4 rounded-2xl transition-all shadow-lg hover:shadow-xl transform hover:scale-105 disabled:hover:scale-100 disabled:cursor-not-allowed"
          >
            <Send className="w-5 h-5" />
          </button>
        </div>
      </div>

      <SaveKnowledgeModal
        isOpen={saveModalOpen}
        onClose={() => setSaveModalOpen(false)}
        contentToSave={dataToSave.content}
        originalQuestion={dataToSave.question}
      />
    </div>
  );
}

export default App;