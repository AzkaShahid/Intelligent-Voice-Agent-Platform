import { useState, useEffect, useRef } from "react";

import {
  Mic,
  Square,
  PhoneOff,
  AudioWaveform,
  LoaderCircle,
  PhoneCall,
} from "lucide-react";

import useVoiceRecorder from "../hooks/useVoiceRecorder";

import {
  createSession,
  closeSession,
  sendAudio,
} from "../api/voiceApi";

export default function VoiceStudio({ onUpdate }) {
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [busy, setBusy] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [error, setError] = useState("");

  const sessionRef = useRef(null);
  const transcriptRef = useRef(null);

  const {
    recording,
    level,
    startRecording,
    stopRecording,
  } = useVoiceRecorder();

  function speak(text) {
    if (!window.speechSynthesis || !text) return;

    window.speechSynthesis.cancel();

    const utterance =
      new SpeechSynthesisUtterance(text);

    utterance.lang = "en-US";
    utterance.rate = 1;

    utterance.onstart = () => setSpeaking(true);
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);

    window.speechSynthesis.speak(utterance);
  }

  async function startSession() {
    setBusy(true);
    setError("");

    try {
      const result = await createSession();

      sessionRef.current = result.session_id;

      setSessionId(result.session_id);
      setMetrics(null);

      setMessages([
        {
          role: "assistant",
          content: result.greeting,
        },
      ]);

      speak(result.greeting);

    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleMicrophone() {
    setError("");

    if (!recording) {
      try {
        window.speechSynthesis?.cancel();
        setSpeaking(false);

        await startRecording();

      } catch (err) {
        setError(err.message);
      }

      return;
    }

    setBusy(true);

    try {
      const audio = await stopRecording();

      if (!audio) return;

      const result = await sendAudio(
        sessionId,
        audio
      );

      setMessages((previous) => [
        ...previous,
        {
          role: "user",
          content: result.transcript || "(No speech)",
        },
        {
          role: "assistant",
          content: result.response,
          status: result.status,
        },
      ]);

      setMetrics(result.metrics);

      speak(result.response);

      if (result.status === "CALL_ENDED") {
        await closeSession(sessionId);

        sessionRef.current = null;
        setSessionId(null);
      }

      onUpdate?.();

    } catch (err) {
      setError(err.message);

    } finally {
      setBusy(false);
    }
  }

  async function endSession() {
    setBusy(true);

    try {
      if (recording) await stopRecording();

      window.speechSynthesis?.cancel();

      await closeSession(sessionId);

      sessionRef.current = null;
      setSessionId(null);
      setSpeaking(false);

      onUpdate?.();

    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    transcriptRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages]);

  useEffect(() => {
    return () => {
      window.speechSynthesis?.cancel();

      if (sessionRef.current) {
        closeSession(sessionRef.current).catch(
          () => {}
        );
      }
    };
  }, []);

  const status = recording
    ? "Listening"
    : busy
      ? "Processing"
      : speaking
        ? "Speaking"
        : sessionId
          ? "Ready"
          : "Standby";

  return (
    <div className="studio-layout">

      <section className="panel voice-panel">

        <div className="eyebrow">
          <AudioWaveform size={16} />
          LOCAL VOICE ENGINE
        </div>

        <h2>Voice Studio</h2>

        <p className="muted">
          Your intelligent business receptionist.
        </p>

        <div className={`waveform ${status.toLowerCase()}`}>
          {Array.from({ length: 65 }, (_, index) => (
            <span
              key={index}
              style={{
                height: recording
                  ? `${8 + level * 100 *
                    Math.abs(Math.sin(index * 1.4))}px`
                  : `${8 + Math.abs(
                    Math.sin(index * 0.65)
                  ) * 24}px`,
                animationDelay: `${index * 35}ms`,
              }}
            />
          ))}
        </div>

        <div className="voice-status">
          <span className="status-dot" />
          {status}
        </div>

        <div className="voice-controls">

          {!sessionId ? (
            <button
              className="primary-button"
              onClick={startSession}
              disabled={busy || speaking}
            >
              <PhoneCall size={18} />
              Start Session
            </button>
          ) : (
            <>
              <button
                className={`mic-button ${
                  recording ? "recording" : ""
                }`}
                onClick={handleMicrophone}
                disabled={busy}
                title={recording
                  ? "Stop recording and send"
                  : "Start recording"}
              >
                {busy ? (
                  <LoaderCircle className="spin" />
                ) : recording ? (
                  <Square />
                ) : (
                  <Mic />
                )}
              </button>

              <button
                className="end-button"
                onClick={endSession}
                disabled={busy}
              >
                <PhoneOff size={18} />
              </button>
            </>
          )}

        </div>

        <p className="muted center">
          {recording
            ? "Click stop when you finish speaking."
            : "Speak in turns using your microphone."}
        </p>

        {error && (
          <div className="error">{error}</div>
        )}

        <div className="metrics-grid">

          {[
            ["Speech recognition", metrics?.stt_seconds],
            ["Agent processing", metrics?.agent_seconds],
            ["Response ready", metrics?.response_ready_seconds],
          ].map(([label, value]) => (
            <div className="metric" key={label}>
              <small>{label}</small>
              <strong>
                {value == null ? "—" : `${value}s`}
              </strong>
            </div>
          ))}

        </div>

      </section>

      <section className="panel transcript-panel">

        <div className="eyebrow">
          CONVERSATION STREAM
        </div>

        <h2>Live Transcript</h2>

        <div className="transcript">

          {messages.length === 0 && (
            <p className="muted">
              Start a voice session to begin.
            </p>
          )}

          {messages.map((message, index) => (
            <div
              className={`message ${message.role}`}
              key={index}
            >
              <small>
                {message.role === "user"
                  ? "CUSTOMER"
                  : "VOXAI"}
              </small>

              <p>{message.content}</p>

              {message.status && (
                <span className="tag">
                  {message.status}
                </span>
              )}
            </div>
          ))}

          <div ref={transcriptRef} />

        </div>

      </section>

    </div>
  );
}