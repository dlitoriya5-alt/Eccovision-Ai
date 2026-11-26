import { useEffect, useRef, useState } from "react";
import {
  AlertTriangle,
  Bot,
  Loader2,
  Send,
  Sparkles,
  Trash2,
  User,
} from "lucide-react";
import { sendChatMessage } from "../api/ecovisionApi";
import { ErrorBanner } from "../components/FeedbackStates";

const SUGGESTED_QUESTIONS = [
  "How should I safely dispose of old lithium or AA batteries?",
  "Can greasy pizza boxes go in paper recycling or compost?",
  "What plastics are usually accepted in curbside recycling?",
  "Why shouldn't old clothes go into curbside recycling bins?",
];

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);
  const [providerUnconfigured, setProviderUnconfigured] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const handleSend = async (textOverride) => {
    const rawText = typeof textOverride === "string" ? textOverride : input;
    const trimmed = rawText.trim();
    if (!trimmed || sending) return;

    if (trimmed.length > 2000) {
      setError({ message: "Message cannot exceed 2000 characters." });
      return;
    }

    setError(null);
    setProviderUnconfigured(false);
    setInput("");

    const userMsg = {
      id: `user-${Date.now()}`,
      role: "user",
      text: trimmed,
    };
    setMessages((prev) => [...prev, userMsg]);
    setSending(true);

    try {
      const response = await sendChatMessage(trimmed);
      setMessages((prev) => [
        ...prev,
        {
          id: `ai-${Date.now()}`,
          role: "assistant",
          text: response.reply,
          model: response.model,
          provider: response.provider,
        },
      ]);
    } catch (err) {
      if (err.status === 503 || err.code === "ai_provider_unavailable") {
        setProviderUnconfigured(true);
      }
      setError(err);
    } finally {
      setSending(false);
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSend();
    }
  };

  const handleClear = () => {
    setMessages([]);
    setError(null);
    setProviderUnconfigured(false);
  };

  return (
    <div className="flex h-[calc(100vh-8.5rem)] min-h-[540px] flex-col gap-4 lg:h-[calc(100vh-4.5rem)]">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">
            EcoChat AI Assistant
          </h1>
          <p className="mt-0.5 text-sm text-slate-600">
            Ask questions about waste segregation, recycling, composting,
            e-waste, and sustainability.
          </p>
        </div>

        {messages.length > 0 && (
          <button
            type="button"
            onClick={handleClear}
            className="inline-flex items-center gap-1.5 rounded-xl border border-[#E3EBE6] bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 shadow-xs transition hover:bg-slate-50"
          >
            <Trash2 className="h-3.5 w-3.5" />
            Clear Conversation
          </button>
        )}
      </div>

      {providerUnconfigured && (
        <div className="flex items-start gap-3 rounded-2xl border border-amber-300 bg-amber-50 p-4 text-amber-950">
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />
          <div className="text-sm">
            <p className="font-bold">
              EcoChat AI requires backend API configuration
            </p>
            <p className="mt-0.5 text-amber-900">
              The backend returned <span className="font-mono">503</span>{" "}
              because no Gemini or Mistral API key is configured yet. Add{" "}
              <span className="font-mono">CHAT_LLM_API_KEY</span> (or{" "}
              <span className="font-mono">GEMINI_API_KEY</span> /{" "}
              <span className="font-mono">MISTRAL_API_KEY</span>) in{" "}
              <span className="font-mono">backend/.env</span> and restart the
              backend server.
            </p>
          </div>
        </div>
      )}

      {error && !providerUnconfigured && (
        <ErrorBanner title="EcoChat request failed" message={error.message} />
      )}

      <div className="flex flex-1 flex-col overflow-hidden rounded-2xl border border-[#E3EBE6] bg-white shadow-card">
        <div className="flex-1 space-y-4 overflow-y-auto p-4 sm:p-6">
          {messages.length === 0 ? (
            <div className="flex h-full flex-col items-center justify-center py-8 text-center">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-700">
                <Sparkles className="h-7 w-7" />
              </div>
              <h2 className="mt-4 text-lg font-bold text-slate-900">
                Ask EcoChat anything about waste & recycling
              </h2>
              <p className="mt-1.5 max-w-md text-sm text-slate-500">
                Get clear, practical guidance on sorting materials, battery
                safety, composting, and reducing plastic waste.
              </p>

              <div className="mt-6 grid w-full max-w-2xl grid-cols-1 gap-2.5 sm:grid-cols-2">
                {SUGGESTED_QUESTIONS.map((question) => (
                  <button
                    key={question}
                    type="button"
                    disabled={sending}
                    onClick={() => handleSend(question)}
                    className="rounded-xl border border-[#E3EBE6] bg-[#F9FBFA] px-4 py-3 text-left text-xs font-medium text-slate-700 transition hover:border-emerald-400 hover:bg-emerald-50/60"
                  >
                    {question}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <>
              {messages.map((msg) => {
                const isUser = msg.role === "user";
                return (
                  <div
                    key={msg.id}
                    className={`flex items-start gap-3 ${
                      isUser ? "flex-row-reverse" : ""
                    }`}
                  >
                    <div
                      className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl ${
                        isUser
                          ? "bg-forest-800 text-white"
                          : "bg-emerald-100 text-emerald-800"
                      }`}
                    >
                      {isUser ? (
                        <User className="h-4 w-4" />
                      ) : (
                        <Bot className="h-4 w-4" />
                      )}
                    </div>

                    <div
                      className={`max-w-[82%] rounded-2xl px-4 py-3 text-sm leading-relaxed sm:max-w-[75%] ${
                        isUser
                          ? "bg-forest-800 text-white"
                          : "border border-[#E3EBE6] bg-[#F8FAF9] text-slate-800"
                      }`}
                    >
                      <p className="whitespace-pre-wrap">{msg.text}</p>
                      {!isUser && (msg.provider || msg.model) && (
                        <p className="mt-2 border-t border-slate-200/70 pt-1.5 font-mono text-[10px] text-slate-400">
                          {[msg.provider, msg.model].filter(Boolean).join(" • ")}
                        </p>
                      )}
                    </div>
                  </div>
                );
              })}

              {sending && (
                <div className="flex items-start gap-3">
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-emerald-100 text-emerald-800">
                    <Bot className="h-4 w-4" />
                  </div>
                  <div className="inline-flex items-center gap-2 rounded-2xl border border-[#E3EBE6] bg-[#F8FAF9] px-4 py-3 text-sm text-slate-600">
                    <Loader2 className="h-4 w-4 animate-spin text-emerald-600" />
                    EcoChat is thinking...
                  </div>
                </div>
              )}
              <div ref={bottomRef} />
            </>
          )}
        </div>

        <div className="border-t border-[#E3EBE6] bg-[#FAFBFB] p-3 sm:p-4">
          <div className="flex items-end gap-2.5">
            <div className="flex-1">
              <textarea
                rows={2}
                maxLength={2000}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask a waste sorting or sustainability question... (Enter to send)"
                className="w-full resize-none rounded-xl border border-[#D7E2DC] bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-500/20"
              />
              <div className="mt-1 flex items-center justify-between px-1 text-[11px] text-slate-400">
                <span>Press Enter to send • Shift+Enter for new line</span>
                <span className="font-mono">{input.length}/2000</span>
              </div>
            </div>

            <button
              type="button"
              disabled={sending || !input.trim()}
              onClick={() => handleSend()}
              className="mb-5 inline-flex h-11 shrink-0 items-center gap-2 rounded-xl bg-emerald-600 px-4 text-sm font-bold text-white shadow-xs transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {sending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Send className="h-4 w-4" />
              )}
              <span className="hidden sm:inline">Send</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
