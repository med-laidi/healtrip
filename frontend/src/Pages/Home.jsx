import { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";

import { getCurrentUser } from "../api/users.js";
import { sendMessage } from "../api/chat.js";

const translations = {
  en: {
    greeting: (name) => `Hi ${name}! Ask me anything.`,
    logout: "Log out",
    placeholder: "Type a message…",
    send: "Send",
    thinking: "Thinking…",
    noResponse: "No response from server.",
    serverError: "An error occurred while contacting the server.",
    user: "User",
    langButton: "العربية",
  },
  ar: {
    greeting: (name) => `مرحباً ${name}! اسألني أي شيء.`,
    logout: "تسجيل الخروج",
    placeholder: "اكتب رسالة…",
    send: "إرسال",
    thinking: "جارٍ التفكير…",
    noResponse: "لا يوجد رد من الخادم.",
    serverError: "حدث خطأ أثناء الاتصال بالخادم.",
    user: "مستخدم",
    langButton: "English",
  },
};

export default function Home() {
  const navigate = useNavigate();

  const [user, setUser] = useState(null);
  const [messages, setMessages] = useState([]);
  const [discussionId, setDiscussionId] = useState(null);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [lang, setLang] = useState("en");
  const [hasConversation, setHasConversation] = useState(false);

  const bottomRef = useRef(null);
  const t = translations[lang];
  const isRtl = lang === "ar";

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const response = await getCurrentUser();
        const currentUser = response.data;

        setUser(currentUser);

        setMessages([
          {
            role: "assistant",
            content: translations[lang].greeting(
              currentUser.username || currentUser.email || "there"
            ),
          },
        ]);
      } catch (error) {
        console.error("Error loading user:", error);

        if (error.response?.status === 401) {
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");

          navigate("/");
        }
      }
    };

    fetchUser();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [navigate]);

  useEffect(() => {
    if (!user || hasConversation) return;

    setMessages([
      {
        role: "assistant",
        content: translations[lang].greeting(
          user.username || user.email || "there"
        ),
      },
    ]);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [lang, user, hasConversation]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, busy]);

  useEffect(() => {
    document.documentElement.lang = lang;
    document.documentElement.dir = isRtl ? "rtl" : "ltr";
  }, [lang, isRtl]);

  const logout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");

    navigate("/");
  };

  const toggleLang = () => {
    setLang((prev) => (prev === "en" ? "ar" : "en"));
  };

  const send = async (ev) => {
    ev.preventDefault();

    const text = input.trim();

    if (!text || busy) {
      return;
    }

    const nextMessages = [
      ...messages,
      {
        role: "user",
        content: text,
      },
    ];

    setMessages(nextMessages);
    setInput("");
    setBusy(true);
    setHasConversation(true);

    try {
      const response = await sendMessage(text, discussionId);

      console.log("Chat API response:", response.data);

      if (discussionId === null && response.data.conversation) {
        setDiscussionId(response.data.conversation);
      }

      const assistantResponse =
        response.data.response ||
        response.data.message ||
        response.data.answer ||
        t.noResponse;

      setMessages([
        ...nextMessages,
        {
          role: "assistant",
          content: assistantResponse,
        },
      ]);
    } catch (error) {
      console.error("Chat error:", error);

      if (error.response?.status === 401) {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");

        navigate("/");
        return;
      }

      setMessages([
        ...nextMessages,
        {
          role: "assistant",
          content:
            error.response?.data?.detail ||
            error.response?.data?.message ||
            t.serverError,
        },
      ]);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div
      dir={isRtl ? "rtl" : "ltr"}
      className="flex min-h-screen flex-col bg-[#0f0d1a] text-white"
    >
      <header className="flex items-center justify-between border-b border-white/10 px-6 py-4">
        <div className="flex items-center gap-3">
          <span
            aria-hidden="true"
            className="grid h-9 w-9 place-items-center rounded-full bg-amber-400 font-bold text-[#0f0d1a]"
          >
            {(
              user?.email?.[0] ||
              user?.username?.[0] ||
              "U"
            ).toUpperCase()}
          </span>

          <div className="text-sm">
            <p className="font-semibold">
              {user?.username || user?.email || t.user}
            </p>

            {user?.email && (
              <p className="text-xs text-white/50">
                {user.email}
              </p>
            )}
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={toggleLang}
            className="cursor-pointer rounded-lg border border-white/10 px-3.5 py-2 text-sm font-medium outline-none transition hover:bg-white/5 focus-visible:ring-2 focus-visible:ring-sky-400"
          >
            {t.langButton}
          </button>

          <button
            type="button"
            onClick={logout}
            className="cursor-pointer rounded-lg border border-white/10 px-3.5 py-2 text-sm font-medium outline-none transition hover:bg-white/5 focus-visible:ring-2 focus-visible:ring-sky-400"
          >
            {t.logout}
          </button>
        </div>
      </header>

      <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col px-4">
        <ul className="flex-1 space-y-4 overflow-y-auto py-6">
          {messages.map((message, index) => (
            <li
              key={index}
              className={`flex ${
                message.role === "user"
                  ? "justify-end"
                  : "justify-start"
              }`}
            >
              <div
                className={`max-w-[80%] whitespace-pre-wrap rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
                  message.role === "user"
                    ? "bg-amber-400 text-[#0f0d1a]"
                    : "bg-[#1a172b] text-white ring-1 ring-white/10"
                }`}
              >
                {message.content}
              </div>
            </li>
          ))}

          {busy && (
            <li className="flex justify-start">
              <div className="rounded-2xl bg-[#1a172b] px-4 py-2.5 text-sm text-white/60 ring-1 ring-white/10">
                {t.thinking}
              </div>
            </li>
          )}

          <div ref={bottomRef} />
        </ul>

        <form
          onSubmit={send}
          className="sticky bottom-0 flex items-center gap-2 border-t border-white/10 bg-[#0f0d1a] py-4"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={t.placeholder}
            disabled={busy}
            autoComplete="off"
            className="flex-1 rounded-xl border border-white/10 bg-[#1a172b] px-4 py-3 text-sm text-white placeholder:text-white/30 outline-none transition focus:border-sky-400 focus:ring-4 focus:ring-sky-400/20 disabled:cursor-not-allowed disabled:opacity-60"
          />

          <button
            type="submit"
            disabled={busy || !input.trim()}
            className="cursor-pointer rounded-xl bg-amber-400 px-5 py-3 text-sm font-semibold text-[#0f0d1a] outline-none transition hover:brightness-110 focus-visible:ring-4 focus-visible:ring-amber-400/40 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {busy ? "..." : t.send}
          </button>
        </form>
      </main>
    </div>
  );
}