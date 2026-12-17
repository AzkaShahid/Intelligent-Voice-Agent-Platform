import { useState, useEffect, useCallback } from "react";

import {
  AudioWaveform,
  Mic,
  MessagesSquare,
  CalendarCheck,
  Network,
  RefreshCw,
} from "lucide-react";

import VoiceStudio from "./components/VoiceStudio";
import Conversations from "./components/Conversations";
import BusinessActions from "./components/BusinessActions";
import Integrations from "./components/Integrations";

import {
  getSummary,
  getConversations,
  getEvents,
  getIntegrations,
} from "./api/voiceApi";

import "./App.css";

const navigation = [
  ["studio", "Voice Studio", Mic],
  ["conversations", "Conversations", MessagesSquare],
  ["actions", "Business Actions", CalendarCheck],
  ["integrations", "Integrations", Network],
];

export default function App() {
  const [page, setPage] = useState("studio");
  const [summary, setSummary] = useState({});
  const [conversations, setConversations] = useState([]);
  const [events, setEvents] = useState([]);
  const [providers, setProviders] = useState([]);
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState("");

  const refresh = useCallback(async () => {
    try {
      const [stats, history, actions, integrations] =
        await Promise.all([
          getSummary(),
          getConversations(),
          getEvents(),
          getIntegrations(),
        ]);

      setSummary(stats);
      setConversations(history);
      setEvents(actions);
      setProviders(integrations);
      setConnected(true);
      setError("");

    } catch (err) {
      setConnected(false);
      setError(err.message);
    }
  }, []);

  useEffect(() => {
    const timeoutId = window.setTimeout(() => {
      void refresh();
    }, 0);

    return () => window.clearTimeout(timeoutId);
  }, [refresh]);

  const statistics = [
    ["Conversations", summary.total_conversations],
    ["Voice turns", summary.total_turns],
    ["Appointment requests", summary.appointment_requests],
    ["Human escalations", summary.human_escalations],
  ];

  const intents = Object.entries(
    summary.intent_distribution || {}
  );

  const maxIntent = Math.max(
    1,
    ...intents.map(([, count]) => count)
  );

  return (
    <div className="app">

      <header className="header">

        <div className="brand">

          <div className="brand-icon">
            <AudioWaveform size={27} />
          </div>

          <div>
            <h1>VoxAI</h1>
            <small>VOICE INTELLIGENCE PLATFORM</small>
          </div>

        </div>

        <div className="header-actions">

          <span className={`connection ${
            connected ? "online" : "offline"
          }`}>
            ● {connected ? "Backend online" : "Backend offline"}
          </span>

          <button
            className="icon-button"
            onClick={refresh}
            title="Refresh dashboard"
          >
            <RefreshCw size={18} />
          </button>

        </div>

      </header>

      <nav className="navigation">

        {navigation.map(([id, label, Icon]) => (
          <button
            key={id}
            className={page === id ? "active" : ""}
            onClick={() => setPage(id)}
          >
            <Icon size={17} />
            {label}
          </button>
        ))}

      </nav>

      <main>

        <div className="page-heading">
          <div>
            <div className="eyebrow">
              NOVA BUSINESS SOLUTIONS
            </div>
            <h2>Voice Operations Center</h2>
          </div>

          <span className="tag">
            Local deployment
          </span>
        </div>

        {error && (
          <div className="error">{error}</div>
        )}

        <div className="overview-grid">

          {statistics.map(([label, value]) => (
            <div className="overview-card" key={label}>
              <small>{label}</small>
              <strong>{value ?? "—"}</strong>
            </div>
          ))}

        </div>

        <div hidden={page !== "studio"}>

          <VoiceStudio onUpdate={refresh} />

          <section className="panel analytics">

            <div className="eyebrow">
              CONVERSATION INTELLIGENCE
            </div>

            <h2>Intent Distribution</h2>

            {intents.length === 0 && (
              <p className="muted">
                No conversation analytics available yet.
              </p>
            )}

            {intents.map(([intent, count]) => (
              <div className="intent-row" key={intent}>

                <span>{intent.replaceAll("_", " ")}</span>

                <div className="bar-track">
                  <div
                    className="bar-fill"
                    style={{
                      width: `${count / maxIntent * 100}%`,
                    }}
                  />
                </div>

                <strong>{count}</strong>

              </div>
            ))}

            <p className="muted">
              Average agent processing:
              {" "}
              {summary.average_agent_seconds == null
                ? "Unavailable"
                : `${summary.average_agent_seconds}s`}
            </p>

          </section>

        </div>

        {page === "conversations" && (
          <Conversations records={conversations} />
        )}

        {page === "actions" && (
          <BusinessActions events={events} />
        )}

        {page === "integrations" && (
          <Integrations providers={providers} />
        )}

      </main>

      <footer>
        VoxAI · Local-first Voice Intelligence
      </footer>

    </div>
  );
}