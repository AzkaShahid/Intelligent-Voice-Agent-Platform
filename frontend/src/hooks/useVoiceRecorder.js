import { useRef, useState, useEffect } from "react";

function encodeWav(samples, sampleRate) {
  const buffer = new ArrayBuffer(
    44 + samples.length * 2
  );

  const view = new DataView(buffer);

  function writeString(offset, value) {
    for (let i = 0; i < value.length; i++) {
      view.setUint8(
        offset + i,
        value.charCodeAt(i)
      );
    }
  }

  writeString(0, "RIFF");
  view.setUint32(4, 36 + samples.length * 2, true);
  writeString(8, "WAVE");
  writeString(12, "fmt ");

  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);

  writeString(36, "data");
  view.setUint32(40, samples.length * 2, true);

  samples.forEach((sample, index) => {
    const value = Math.max(-1, Math.min(1, sample));

    view.setInt16(
      44 + index * 2,
      value < 0 ? value * 32768 : value * 32767,
      true
    );
  });

  return new Blob([buffer], {
    type: "audio/wav",
  });
}

export default function useVoiceRecorder() {
  const [recording, setRecording] = useState(false);
  const [level, setLevel] = useState(0);

  const context = useRef(null);
  const stream = useRef(null);
  const processor = useRef(null);
  const source = useRef(null);
  const chunks = useRef([]);
  const sampleCount = useRef(0);

  async function cleanup() {
    processor.current?.disconnect();
    source.current?.disconnect();

    stream.current?.getTracks().forEach(
      (track) => track.stop()
    );

    if (
      context.current &&
      context.current.state !== "closed"
    ) {
      await context.current.close();
    }

    context.current = null;
    processor.current = null;
    source.current = null;
    stream.current = null;
  }

  async function startRecording() {
    chunks.current = [];
    sampleCount.current = 0;

    try {
      stream.current =
        await navigator.mediaDevices.getUserMedia({
          audio: {
            channelCount: 1,
            echoCancellation: true,
            noiseSuppression: true,
          },
        });

      context.current = new AudioContext();

      await context.current.resume();

      source.current =
        context.current.createMediaStreamSource(
          stream.current
        );

      processor.current =
        context.current.createScriptProcessor(
          4096, 1, 1
        );

      const silentGain =
        context.current.createGain();

      silentGain.gain.value = 0;

      processor.current.onaudioprocess = (event) => {
        const input =
          event.inputBuffer.getChannelData(0);

        const limit =
          context.current.sampleRate * 29;

        const remaining =
          limit - sampleCount.current;

        if (remaining <= 0) return;

        const chunk = new Float32Array(
          input.subarray(0, remaining)
        );

        chunks.current.push(chunk);
        sampleCount.current += chunk.length;

        const rms = Math.sqrt(
          chunk.reduce(
            (sum, value) => sum + value * value,
            0
          ) / chunk.length
        );

        setLevel(Math.min(rms * 8, 1));
      };

      source.current.connect(processor.current);
      processor.current.connect(silentGain);
      silentGain.connect(context.current.destination);

      setRecording(true);

    } catch (error) {
      await cleanup();
      throw error;
    }
  }

  async function stopRecording() {
    if (!context.current) return null;

    const sampleRate = context.current.sampleRate;

    processor.current.onaudioprocess = null;

    const totalLength = chunks.current.reduce(
      (sum, chunk) => sum + chunk.length,
      0
    );

    const samples = new Float32Array(totalLength);

    let offset = 0;

    chunks.current.forEach((chunk) => {
      samples.set(chunk, offset);
      offset += chunk.length;
    });

    await cleanup();

    setRecording(false);
    setLevel(0);

    return encodeWav(samples, sampleRate);
  }

  useEffect(() => {
    return () => {
      cleanup();
    };
  }, []);

  return {
    recording,
    level,
    startRecording,
    stopRecording,
  };
}