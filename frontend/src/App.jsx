import { useState } from "react";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);

  const startNewChat = () => {
  setMessages([]);
  setSources([]);
  setQuestion("");
};

  const askQuestion = async () => {
    if (!question.trim() || loading) return;

    const currentQuestion = question;

    setQuestion("");
    setLoading(true);
    setSources([]);

    const updatedMessages = [
      ...messages,
      {
        role: "user",
        content: currentQuestion,
      },
    ];

    setMessages(updatedMessages);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/ask",
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify({
            question: currentQuestion,
            chat_history: messages,
          }),
        }
      );

      if (!response.ok) {
        throw new Error(
          `HTTP error: ${response.status}`
        );
      }

      const data = await response.json();

      setMessages([
        ...updatedMessages,
        {
          role: "assistant",
          content: data.answer,
        },
      ]);

      setSources(data.sources || []);

    } catch (error) {

      console.error(
        "Error asking question:",
        error
      );

      setMessages([
        ...updatedMessages,
        {
          role: "assistant",
          content:
            "Sorry, something went wrong.",
        },
      ]);

    } finally {

      setLoading(false);

    }
  };


  return (
    <div className="app">

      <div className="chat-container">

        <h1>
          🤖 Company HR Assistant
        </h1>

        <p className="subtitle">
          Ask questions about company HR policies
        </p>

         <button
            className="new-chat-button"
            onClick={startNewChat}
            disabled={loading}
          >
              ＋ New Chat
         </button>


        {/* =========================
            Chat messages
        ========================= */}

        <div className="messages">

          {messages.map(
            (message, index) => (

              <div
                key={index}
                className={`message ${
                  message.role === "user"
                    ? "user-message"
                    : "ai-message"
                }`}
              >

                <strong>
                  {message.role === "user"
                    ? "You:"
                    : "AI:"}
                </strong>

                <p>
                  {message.content}
                </p>

              </div>

            )
          )}


          {/* Loading message */}

          {loading && (

            <div className="message ai-message">

              <strong>
                AI:
              </strong>

              <p>
                Thinking...
              </p>

            </div>

          )}

        </div>


        {/* =========================
            Sources
        ========================= */}

        {sources.length > 0 && (

          <div className="sources">

            <strong>
              📄 Sources:
            </strong>

            {sources.map(
              (source) => (

                <div key={source}>
                  {source}
                </div>

              )
            )}

          </div>

        )}


        {/* =========================
            Input
        ========================= */}

        <div className="input-area">

          <input
            type="text"
            placeholder="Ask your HR question..."
            value={question}
            onChange={(e) =>
              setQuestion(e.target.value)
            }
            onKeyDown={(e) => {

              if (e.key === "Enter") {
                askQuestion();
              }

            }}
          />

          <button
            onClick={askQuestion}
            disabled={loading}
          >
            {loading
              ? "Asking..."
              : "Ask"}
          </button>

        </div>

      </div>

    </div>
  );
}

export default App;