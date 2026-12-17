import {
  AudioWaveform,
  Network,
  Workflow,
} from "lucide-react";

export default function Integrations({ providers }) {
  return (
    <section className="panel">

      <div className="eyebrow">
        PROVIDER ARCHITECTURE
      </div>

      <h2>Integration Hub</h2>

      <p className="muted">
        Local voice processing and provider-compatible
        webhook adapters.
      </p>

      <div className="event-grid">

        {providers.map((provider) => (
          <article
            className="event-card"
            key={provider.name}
          >

            <div className="event-heading">

              {provider.mode === "local"
                ? <AudioWaveform />
                : provider.name === "n8n"
                  ? <Workflow />
                  : <Network />}

              <span className={`tag ${provider.mode}`}>
                {provider.mode.replaceAll("_", " ")}
              </span>

            </div>

            <h3>{provider.name}</h3>

            <p>{provider.type}</p>

            <small className="muted">
              {provider.description || provider.endpoint}
            </small>

          </article>
        ))}

      </div>

      <div className="notice">
        Vapi, Retell AI and Twilio are verified using
        local simulated webhook requests.
        No commercial voice calls are made.
      </div>

    </section>
  );
}