import { useState } from "react";
import { MessageSquare } from "lucide-react";

export default function Conversations({ records }) {
  const [selected, setSelected] = useState(null);

  return (
    <div className="studio-layout">

      <section className="panel">

        <div className="eyebrow">SESSION ARCHIVE</div>
        <h2>Conversation History</h2>

        <div className="record-list">

          {records.length === 0 && (
            <p className="muted">
              No saved conversations yet.
            </p>
          )}

          {records.map((record) => (
            <button
              className={`record ${
                selected?.session_id === record.session_id
                  ? "selected"
                  : ""
              }`}
              key={record.session_id}
              onClick={() => setSelected(record)}
            >
              <MessageSquare size={20} />

              <div>
                <strong>
                  Session {record.session_id?.slice(0, 8)}
                </strong>

                <small>
                  {record.created_at
                    ? new Date(
                        record.created_at
                      ).toLocaleString()
                    : "Unknown date"}
                </small>

                <small>
                  {record.total_messages ??
                    record.messages?.length ?? 0} messages
                </small>
              </div>

              <span className="tag">
                {record.ended ? "Ended" : "Recorded"}
              </span>
            </button>
          ))}

        </div>

      </section>

      <section className="panel">

        <div className="eyebrow">SESSION DETAILS</div>
        <h2>Transcript</h2>

        {!selected ? (
          <p className="muted">
            Select a conversation to inspect it.
          </p>
        ) : (
          <div className="transcript">

            {(selected.messages || []).map(
              (message, index) => (
                <div
                  className={`message ${message.role}`}
                  key={index}
                >
                  <small>{message.role.toUpperCase()}</small>
                  <p>{message.content}</p>
                </div>
              )
            )}

          </div>
        )}

      </section>

    </div>
  );
}