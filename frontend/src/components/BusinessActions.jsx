import {
  CalendarCheck,
  Headset,
} from "lucide-react";

export default function BusinessActions({ events }) {
  return (
    <section className="panel">

      <div className="eyebrow">
        DETERMINISTIC AUTOMATION
      </div>

      <h2>Business Actions</h2>

      <p className="muted">
        Persisted appointment requests and human escalations.
      </p>

      <div className="event-grid">

        {events.length === 0 && (
          <p className="muted">
            No business events recorded.
          </p>
        )}

        {events.map((event) => {
          const appointment =
            event.event_type === "appointment_requested";

          return (
            <article
              className="event-card"
              key={event.event_id}
            >

              <div className="event-heading">

                {appointment
                  ? <CalendarCheck size={23} />
                  : <Headset size={23} />}

                <span className="tag">
                  {event.status || "pending"}
                </span>

              </div>

              <h3>
                {appointment
                  ? "Appointment Request"
                  : "Human Assistance"}
              </h3>

              <small className="muted">
                {event.session_id}
              </small>

              {Object.entries(
                event.payload || {}
              ).map(([key, value]) => (
                <div className="detail-row" key={key}>
                  <span>{key.replaceAll("_", " ")}</span>
                  <strong>{String(value)}</strong>
                </div>
              ))}

              <small className="muted">
                {event.created_at
                  ? new Date(
                      event.created_at
                    ).toLocaleString()
                  : ""}
              </small>

            </article>
          );
        })}

      </div>

    </section>
  );
}