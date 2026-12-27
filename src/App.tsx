
import { useEffect, useRef, useState } from "react";
import {
  AudioLines,
  Home,
  Music2,
  Disc3,
  Download,
  Users,
  Crown,
  Settings,
  Mic,
  Upload,
  Play,
  Sparkles,
  Headphones,
  Menu,
  X,
  Trash2,
  Square,
  RotateCcw,
  CircleStop
} from "lucide-react";

type Page =
  | "Home"
  | "Studio"
  | "My Songs"
  | "Downloads"
  | "Community"
  | "Subscriptions"
  | "Admin Panel";

function VoiceRecorder({ genre }: { genre: string }) {
  const [recording, setRecording] = useState(false);
  const [recordingUrl, setRecordingUrl] = useState("");
  const [error, setError] = useState("");
  const [permissionMessage, setPermissionMessage] = useState("");
  const [duration, setDuration] = useState(0);
const [recordingBlob, setRecordingBlob] = useState<Blob | null>(null);
const [uploadedAudio, setUploadedAudio] = useState<File | null>(null);
const [uploadedAudioUrl, setUploadedAudioUrl] = useState("");
const [analysis, setAnalysis] = useState<{
  duration: string;
  sampleRate: string;
  peakLevel: string;
  averageLevel: string;
  estimatedPitch: string;
  estimatedKey: string;
  estimatedBpm: string;
} | null>(null);
const [analysing, setAnalysing] = useState(false);
const [processing, setProcessing] = useState(false);
const [enhancedAudioUrl, setEnhancedAudioUrl] = useState("");
const [processingError, setProcessingError] = useState("");
  const [bpm, setBpm] = useState(110);
const [beatDuration, setBeatDuration] = useState(30);
const [generatingBeat, setGeneratingBeat] = useState(false);
const [instrumentalUrl, setInstrumentalUrl] = useState("");
  const [producingSong, setProducingSong] = useState(false);
const [productionError, setProductionError] = useState("");
const [productionAudioUrl, setProductionAudioUrl] = useState("");
  const [songLyrics, setSongLyrics] = useState("");
  const [lyricsAnalysing, setLyricsAnalysing] = useState(false);
const [lyricsError, setLyricsError] = useState("");
const [lyricsAnalysis, setLyricsAnalysis] = useState<any>(null);
const [artistVoiceSample, setArtistVoiceSample] = useState<File | null>(null);
const [voiceConsent, setVoiceConsent] = useState(false);
const [beatError, setBeatError] = useState("");
  const recorderRef = useRef<MediaRecorder | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const timerRef = useRef<number | null>(null);
  const recordingUrlRef = useRef("");

  useEffect(() => {
    return () => {
      if (timerRef.current !== null) {
        window.clearInterval(timerRef.current);
      }

      if (recorderRef.current?.state === "recording") {
        recorderRef.current.stop();
      }

      streamRef.current?.getTracks().forEach((track) => track.stop());

      if (recordingUrlRef.current) {
        URL.revokeObjectURL(recordingUrlRef.current);
      }
    };
  }, []);
useEffect(() => {
  return () => {
    if (uploadedAudioUrl) {
      URL.revokeObjectURL(uploadedAudioUrl);
    }
  };
}, [uploadedAudioUrl]);
  function clearRecording() {
    if (recordingUrl) {
      URL.revokeObjectURL(recordingUrl);
    }

    recordingUrlRef.current = "";
setRecordingUrl("");
setRecordingBlob(null);
setUploadedAudioUrl("");
setAnalysis(null);
setDuration(0);
setError("");
  }

  async function startRecording() {
    setError("");
    setPermissionMessage("");

    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      setError("Your browser does not support voice recording. Please try an updated Chrome browser.");
      return;
    }

    try {
      clearRecording();

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true
        }
      });

      streamRef.current = stream;

      const mimeTypes = [
        "audio/webm;codecs=opus",
        "audio/webm",
        "audio/mp4"
      ];

      const supportedType = mimeTypes.find((type) =>
        MediaRecorder.isTypeSupported(type)
      );

      const recorder = supportedType
        ? new MediaRecorder(stream, { mimeType: supportedType })
        : new MediaRecorder(stream);

      recorderRef.current = recorder;
      chunksRef.current = [];

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.onstop = () => {
        const blob = new Blob(chunksRef.current, {
          type: recorder.mimeType || "audio/webm"
        });

        if (blob.size > 0) {
  const url = URL.createObjectURL(blob);
  recordingUrlRef.current = url;
  setRecordingBlob(blob);
  setUploadedAudio(null);
  setAnalysis(null);
  setRecordingUrl(url);
}else {
          setError("No audio was captured. Please try recording again.");
        }

        stream.getTracks().forEach((track) => track.stop());
        streamRef.current = null;
      };

      recorder.start();
      setRecording(true);
      setDuration(0);

      timerRef.current = window.setInterval(() => {
        setDuration((previous) => previous + 1);
      }, 1000);

      setPermissionMessage("Microphone connected. You are recording.");
    } catch {
      setError("Microphone access was not granted. Check your browser permissions and try again.");
      streamRef.current?.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
  }

  function stopRecording() {
    if (recorderRef.current?.state === "recording") {
      recorderRef.current.stop();
    }

    if (timerRef.current !== null) {
      window.clearInterval(timerRef.current);
      timerRef.current = null;
    }

    setRecording(false);
    setPermissionMessage("Recording completed. You can now listen to your vocals.");
  }

async function analyseAudio() {
  const audioFile = uploadedAudio || recordingBlob;

  if (!audioFile) {
    setError("Please record or upload an audio file first.");
    return;
  }

  setError("");
  setAnalysis(null);
  setAnalysing(true);

  let audioContext: AudioContext | null = null;

  try {
    audioContext = new AudioContext();

    const audioBuffer = await audioContext.decodeAudioData(
      await audioFile.arrayBuffer()
    );

    const channel = audioBuffer.getChannelData(0);
    const sampleRate = audioBuffer.sampleRate;

    let peak = 0;
    let sumSquares = 0;
    let silentSamples = 0;

    for (let i = 0; i < channel.length; i++) {
      const value = Math.abs(channel[i]);

      if (value > peak) peak = value;
      sumSquares += channel[i] * channel[i];

      if (value < 0.005) silentSamples++;
    }

    const rms = Math.sqrt(sumSquares / channel.length);
    const peakDb = 20 * Math.log10(Math.max(peak, 0.000001));
    const averageDb = 20 * Math.log10(Math.max(rms, 0.000001));
    const silencePercent = (silentSamples / channel.length) * 100;
    // Estimate vocal pitch from five sections of the recording.
    const pitchClasses = [
      "C", "C♯", "D", "D♯", "E", "F",
      "F♯", "G", "G♯", "A", "A♯", "B"
    ];

    const detectedPitches: number[] = [];
    const pitchClassCounts = new Array(12).fill(0);
    const pitchFrameSize = 4096;

    if (channel.length >= pitchFrameSize) {
      const minPitchOffset = Math.max(1, Math.floor(sampleRate / 700));
      const maxPitchOffset = Math.min(
        Math.floor(sampleRate / 70),
        pitchFrameSize - 1
      );

      for (let section = 0; section < 5; section++) {
        const sectionStart = Math.floor(
          (channel.length - pitchFrameSize) * (section / 4)
        );

        const frame = channel.slice(
          sectionStart,
          sectionStart + pitchFrameSize
        );

        let bestPitchOffset = 0;
        let bestPitchCorrelation = 0;

        for (
          let offset = minPitchOffset;
          offset <= maxPitchOffset;
          offset++
        ) {
          let correlation = 0;
          let energy = 0;

          for (let i = 0; i < frame.length - offset; i += 2) {
            correlation += frame[i] * frame[i + offset];
            energy += frame[i] * frame[i];
          }

          const normalized =
            correlation / Math.max(energy, 0.000001);

          if (normalized > bestPitchCorrelation) {
            bestPitchCorrelation = normalized;
            bestPitchOffset = offset;
          }
        }

        if (bestPitchOffset > 0 && bestPitchCorrelation > 0.55) {
          const frequency = sampleRate / bestPitchOffset;

          if (frequency >= 70 && frequency <= 700) {
            detectedPitches.push(frequency);

            const midiNote = Math.round(
              69 + 12 * Math.log2(frequency / 440)
            );

            const pitchClass = ((midiNote % 12) + 12) % 12;
            pitchClassCounts[pitchClass]++;
          }
        }
      }
    }

    let pitchResult = "Not detected";
    let estimatedKey = "Not enough reliable pitch information";

    if (detectedPitches.length > 0) {
      detectedPitches.sort((a, b) => a - b);

      const middle = Math.floor(detectedPitches.length / 2);

      const medianPitch =
        detectedPitches.length % 2 === 0
          ? (detectedPitches[middle - 1] + detectedPitches[middle]) / 2
          : detectedPitches[middle];

      pitchResult = `${medianPitch.toFixed(1)} Hz (median estimate)`;

      const strongestPitchClass = pitchClassCounts.indexOf(
        Math.max(...pitchClassCounts)
      );

      estimatedKey =
        `${pitchClasses[strongestPitchClass]} (dominant pitch estimate, not confirmed song key)`;
    }
    // Estimate tempo from changes in short-term audio energy.
    const windowSize = 1024;
    const hopSize = 512;
    const energyEnvelope: number[] = [];

    for (
      let position = 0;
      position + windowSize < channel.length;
      position += hopSize
    ) {
      let energy = 0;

      for (let i = 0; i < windowSize; i++) {
        energy += channel[position + i] ** 2;
      }

      energyEnvelope.push(Math.sqrt(energy / windowSize));
    }

    const onsetStrength = energyEnvelope.map((value, index) =>
      Math.max(0, value - (energyEnvelope[index - 1] || 0))
    );

    const framesPerSecond = sampleRate / hopSize;
    let bestTempo = 0;
    let bestTempoScore = 0;

    for (let bpm = 60; bpm <= 180; bpm++) {
      const lag = Math.round((60 / bpm) * framesPerSecond);

      if (lag >= onsetStrength.length) continue;

      let score = 0;

      for (let i = lag; i < onsetStrength.length; i++) {
        score += onsetStrength[i] * onsetStrength[i - lag];
      }

      if (score > bestTempoScore) {
        bestTempoScore = score;
        bestTempo = bpm;
      }
    }

    const estimatedBpm =
      bestTempoScore > 0.000001
        ? `${bestTempo} BPM (rough estimate)`
        : "Not detected";

    setAnalysis({
      duration: `${audioBuffer.duration.toFixed(1)} seconds`,
      sampleRate: `${sampleRate} Hz`,
      peakLevel: `${peakDb.toFixed(1)} dB`,
      averageLevel: `${averageDb.toFixed(1)} dB`,
      estimatedPitch: pitchResult,
      estimatedKey,
      estimatedBpm
    });

    setPermissionMessage(
      `Analysis completed. Approximately ${silencePercent.toFixed(1)}% of the recording is near silence.`
    );
  } catch {
    setError(
      "We couldn't analyse this audio. Try recording again."
    );
  } finally {
    await audioContext?.close();
    setAnalysing(false);
  }
}

async function enhanceMyAudio() {
  const audioFile = uploadedAudio || recordingBlob;

  if (!audioFile) {
    setProcessingError("Please record or upload audio first.");
    return;
  }

  setProcessing(false);
  setProcessingError("");
  setProcessing(true);

  try {
    const formData = new FormData();

    const fileToSend = new File(
      [audioFile],
      uploadedAudio?.name || "recorded-vocal.wav",
      { type: audioFile.type || "audio/wav" }
    );

    formData.append("file", fileToSend);

    const response = await fetch(
      "https://dammy-vibez-audio-engine.onrender.com/enhance",
      {
        method: "POST",
        body: formData
      }
    );

    if (!response.ok) {
      const message = await response.text();
      throw new Error(message || "Audio processing failed.");
    }

    const audioBlob = await response.blob();
    const newAudioUrl = URL.createObjectURL(audioBlob);

    setEnhancedAudioUrl((previousUrl) => {
      if (previousUrl) URL.revokeObjectURL(previousUrl);
      return newAudioUrl;
    });

    setPermissionMessage("Audio enhancement completed. Listen to your enhanced vocals below.");
  } catch (error) {
    setProcessingError(
      error instanceof Error
        ? error.message
        : "Something went wrong while processing your audio."
    );
  } finally {
    setProcessing(false);
  }
}
  
async function generateInstrumental() {
  setGeneratingBeat(true);
  setBeatError("");
  setInstrumentalUrl("");

  try {
    const response = await fetch(
      "https://dammy-vibez-audio-engine.onrender.com/generate-instrumental",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded"
        },
        body: new URLSearchParams({
          bpm: String(bpm),
          genre: genre,
          duration: String(beatDuration)
        })
      }
    );

    if (!response.ok) {
      throw new Error("Instrumental generation failed. Please try again.");
    }

    const audioBlob = await response.blob();
    const audioUrl = URL.createObjectURL(audioBlob);

    setInstrumentalUrl(audioUrl);
  } catch (error) {
    setBeatError(
      error instanceof Error ? error.message : "Something went wrong."
    );
  } finally {
    setGeneratingBeat(false);
  }
}
async function produceMySong() {
  const audioFile = uploadedAudio || recordingBlob;

  if (!audioFile) {
    setProductionError("Please record or upload your vocals first.");
    return;
  }

  setProducingSong(true);
  setProductionError("");
  setProductionAudioUrl("");

  try {
    const formData = new FormData();

    const file = new File(
      [audioFile],
      uploadedAudio?.name || "my-original-vocal.webm",
      { type: audioFile.type || "audio/webm" }
    );

    formData.append("vocal", file);

    const response = await fetch(
      "https://dammy-vibez-audio-engine.onrender.com/produce-song",
      {
        method: "POST",
        body: formData
      }
    );

    if (!response.ok) {
      throw new Error(await response.text());
    }

    const result = await response.blob();
    const url = URL.createObjectURL(result);

    setProductionAudioUrl(url);
    setPermissionMessage("Your finished song is ready. Listen before downloading.");
  } catch (error) {
    setProductionError(
      error instanceof Error ? error.message : "Production failed."
    );
  } finally {
    setProducingSong(false);
  }
}
  function formatTime(seconds: number) {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;

    return `${String(minutes).padStart(2, "0")}:${String(
      remainingSeconds
    ).padStart(2, "0")}`;
  }
async function analyseMyLyrics() {
  if (!songLyrics.trim()) {
    setLyricsError("Please enter your song lyrics first.");
    setLyricsAnalysis(null);
    return;
  }

  if (songLyrics.length > 20000) {
    setLyricsError("Lyrics must not exceed 20,000 characters.");
    setLyricsAnalysis(null);
    return;
  }

  setLyricsAnalysing(true);
  setLyricsError("");
  setLyricsAnalysis(null);

  try {
    const response = await fetch(
      "https://dammy-vibez-audio-engine.onrender.com/analyse-lyrics-json",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          lyrics_lines: songLyrics.replace(/\r\n/g, "\n").split("\n"),
          genre: genre
        })
      }
    );

    const result = await response.json();

    if (!response.ok) {
      throw new Error(
        result.detail || "Lyrics analysis failed. Please try again."
      );
    }

    if (!result.ok || !result.analysis) {
      throw new Error("The analysis response was incomplete.");
    }

    setLyricsAnalysis(result.analysis);
  } catch (error) {
    setLyricsError(
      error instanceof Error
        ? error.message
        : "Unable to analyse lyrics. Please try again."
    );
  } finally {
    setLyricsAnalysing(false);
  }
}
    return (
    <>
      <section className="content-panel" style={{ marginBottom: "22px" }}>
      <span className="eyebrow">LYRICS-FIRST AI SONG WORKFLOW</span>
      <h2>Create a Complete Song from Your Lyrics</h2>
      <p>
        Provide your lyrics, your own singing voice sample and your preferred
        music style. Our planned AI workflow will create the melody,
        performance, instrumental and final mix.
      </p>

      <label className="field-label" htmlFor="song-lyrics">
        YOUR FULL SONG LYRICS
      </label>
      <textarea
        id="song-lyrics"
        value={songLyrics}
        onChange={(event) => setSongLyrics(event.target.value)}
        placeholder="Paste your lyrics here. You can use [Verse 1], [Chorus] and [Bridge]."
        rows={9}
        style={{ width: "100%", resize: "vertical" }}
      />
<div className="lyrics-intelligence-panel">
  <button
    className="primary-button"
    type="button"
    onClick={analyseMyLyrics}
    disabled={lyricsAnalysing || !songLyrics.trim()}
  >
    <Sparkles size={18} />
    {lyricsAnalysing
      ? "Analysing Your Lyrics..."
      : "Analyse My Lyrics"}
  </button>

  <p className="production-note">
    Get feedback on your song structure, emotions, language,
    repeated hooks and suggested musical direction.
  </p>

  {lyricsError && (
    <p className="recording-error">{lyricsError}</p>
  )}


{lyricsAnalysis && (
  <div className="analysis-results">
    <h3>Lyrics Intelligence V3 Report</h3>

    <p><strong>Engine:</strong> {lyricsAnalysis.engine} · Version {lyricsAnalysis.version}</p>
    <p><strong>Genre:</strong> {lyricsAnalysis.genre}</p>
    <p><strong>Language:</strong> {lyricsAnalysis.language_assessment?.label || "Not detected"}</p>
    <p>
      <strong>Primary emotions:</strong>{" "}
      {lyricsAnalysis.emotion_analysis?.primary_emotions?.join(", ") || "Not detected"}
    </p>
    <p><strong>Suggested BPM:</strong> {lyricsAnalysis.musical_direction?.suggested_bpm ?? "Not available"}</p>

    <h4>Song Structure</h4>
    {lyricsAnalysis.song_structure?.map((section: any, index: number) => (
      <div key={`${section.name}-${index}`}>
        <strong>{section.name.toUpperCase()}</strong>
        <p>{section.line_count} lines</p>
      </div>
    ))}

    <h4>Repeated Hooks</h4>
    {lyricsAnalysis.hook_analysis?.repeated_phrases?.length > 0 ? (
      lyricsAnalysis.hook_analysis.repeated_phrases.map((hook: any, index: number) => (
        <p key={`${hook.phrase}-${index}`}>
          {hook.phrase} — {hook.count} repetitions
        </p>
      ))
    ) : (
      <p>No strong repeated hook detected.</p>
    )}
    <p>{lyricsAnalysis.hook_analysis?.suggestion}</p>

    <h4>V3 Language Analysis by Section</h4>
    {lyricsAnalysis.v3_review?.language_by_section?.length > 0 ? (
      lyricsAnalysis.v3_review.language_by_section.map((item: any, index: number) => (
        <div key={`${item.section}-${index}`}>
          <strong>{item.section.toUpperCase()}</strong>
          <p>Language: {item.language_assessment}</p>
          <p>Possible code-switching: {item.possible_code_switching ? "Yes" : "Not detected"}</p>
        </div>
      ))
    ) : (
      <p>Section language analysis is unavailable.</p>
    )}

    <h4>Chorus Memorability Review</h4>
    <p>
      {lyricsAnalysis.v3_review?.chorus_memorability?.status || "Not available"}
    </p>
    {lyricsAnalysis.v3_review?.chorus_memorability?.score != null && (
      <p>
        Heuristic review score: {lyricsAnalysis.v3_review.chorus_memorability.score}/100
      </p>
    )}
    <p>
      This is a songwriting heuristic, not a prediction of a hit song.
    </p>
    {lyricsAnalysis.v3_review?.chorus_memorability?.signals?.map((signal: string, index: number) => (
      <p key={index}>• {signal}</p>
    ))}
    <p>
      {lyricsAnalysis.v3_review?.chorus_memorability?.suggestion}
    </p>

    <h4>Line-by-Line Songwriting Feedback</h4>
    {lyricsAnalysis.v3_review?.line_level_feedback?.length > 0 ? (
      lyricsAnalysis.v3_review.line_level_feedback.map((item: any, index: number) => (
        <div key={`${item.section}-${item.line_number}-${index}`}>
          <strong>{item.section.toUpperCase()} · Line {item.line_number}</strong>
          <p>{item.line}</p>
          <p>Rough syllable estimate: {item.rough_syllable_estimate}</p>
          {item.feedback?.map((note: string, noteIndex: number) => (
            <p key={noteIndex}>• {note}</p>
          ))}
        </div>
      ))
    ) : (
      <p>Line-level feedback is unavailable.</p>
    )}

    <h4>Additional Songwriting Notes</h4>
    {lyricsAnalysis.v3_review?.songwriting_notes?.map((note: string, index: number) => (
      <p key={index}>• {note}</p>
    ))}

    <h4>Analysis Limitations</h4>
    {lyricsAnalysis.limitations?.map((item: string, index: number) => (
      <p key={index}>• {item}</p>
    ))}
  </div>
)}

</div>
      <label className="field-label" htmlFor="artist-voice-sample">
        YOUR OWN SINGING VOICE SAMPLE
      </label>
      <input
        id="artist-voice-sample"
        type="file"
        accept="audio/*"
        onChange={(event) =>
          setArtistVoiceSample(event.target.files?.[0] || null)
        }
      />

      {artistVoiceSample && (
        <p className="recording-message">
          Selected voice sample: {artistVoiceSample.name}
        </p>
      )}

      <label style={{ display: "flex", gap: "10px", alignItems: "flex-start", marginTop: "16px" }}>
        <input
          type="checkbox"
          checked={voiceConsent}
          onChange={(event) => setVoiceConsent(event.target.checked)}
        />
        <span>
          I confirm this is my own voice, or I have the voice owner's
          explicit permission to use it for AI singing and music production.
        </span>
      </label>

      <button className="primary-button" type="button" disabled>
        <Sparkles size={18} />
        AI Song Generation — Provider Connection Required
      </button>

      <p className="production-note" style={{ marginTop: "12px" }}>
        Song generation will become active after we connect the licensed
        AI singing service.
      </p>
    </section>
    <section className="content-panel recorder-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">VOICE FIRST WORKFLOW</span>
          <h2>Voice Recording Studio</h2>
          <p>Record your original vocals using your device microphone.</p>
        </div>
        <span className="status-pill">
          <span />
          {recording ? "RECORDING" : "READY"}
        </span>
      </div>

      <div className="recorder-display">
        <div className={`record-circle ${recording ? "is-recording" : ""}`}>
          <Mic size={34} />
        </div>
        <div className="record-timer">{formatTime(duration)}</div>

        <p>
          {recording
            ? "Your voice is being recorded. Perform naturally."
            : recordingUrl
              ? "Your vocal recording is ready."
              : "Find a quiet place and get ready to record."}
        </p>

        <div className={`waveform ${recording ? "waveform-active" : ""}`}>
          {Array.from({ length: 35 }, (_, index) => (
            <span
              key={index}
              style={{
                height: `${12 + ((index * 17) % 36)}px`
              }}
            />
          ))}
        </div>
        <div className="content-panel">
  <span className="eyebrow">ONE-CLICK MUSIC PRODUCTION</span>
  <h2>Produce My Song</h2>
  <p>
    Your voice leads. Our production engine creates the backing,
    enhances your vocals and mixes your track automatically.
  </p>

  <button
    className="primary-button"
    onClick={produceMySong}
    disabled={producingSong || (!recordingBlob && !uploadedAudio)}
  >
    <Sparkles size={18} />
    {producingSong ? "Producing Your Song..." : "Produce My Song"}
  </button>

  {productionError && (
    <p className="recording-error">{productionError}</p>
  )}

  {productionAudioUrl && (
  <div className="recording-results">
    <h3>Your finished song is ready!</h3>
    <p>Listen to your production before downloading.</p>

    <audio
      controls
      preload="metadata"
      src={productionAudioUrl}
      style={{ width: "100%", marginTop: "12px" }}
    >
      Your browser does not support audio playback.
    </audio>

    <a
      className="primary-button download-recording"
      href={productionAudioUrl}
      download="Dammy_Vibes_Final_Mix.wav"
    >
      <Download size={17} />
      Download My Finished Song
    </a>
  </div>
)}
</div>
<div className="upload-analysis"> 
<div className="content-panel">
  <span className="eyebrow">ORIGINAL BEAT CREATION</span>
  <h2>AI Instrumental Studio</h2>
  <p>Create a rhythm using your selected music genre.</p>

  <label className="field-label">SELECTED GENRE</label>
  <p>{genre}</p>

  <label className="field-label">BEAT SPEED (BPM)</label>
  <input
    type="number"
    min="60"
    max="180"
    value={bpm}
    onChange={(event) => setBpm(Number(event.target.value))}
  />

  <label className="field-label">DURATION</label>
  <select
    value={beatDuration}
    onChange={(event) => setBeatDuration(Number(event.target.value))}
  >
    <option value={15}>15 seconds</option>
    <option value={30}>30 seconds</option>
    <option value={45}>45 seconds</option>
  </select>

  <button
    className="primary-button"
    onClick={generateInstrumental}
    disabled={generatingBeat}
  >
    <Music2 size={18} />
    {generatingBeat ? "Creating Instrumental..." : "Generate Instrumental"}
  </button>

  {beatError && (
    <p className="recording-error">{beatError}</p>
  )}

  {instrumentalUrl && (
    <div className="recording-results">
      <h3>Your Instrumental Is Ready!</h3>
      <audio controls src={instrumentalUrl}>
        Your browser does not support audio playback.
      </audio>

      <a
        className="primary-button download-recording"
        href={instrumentalUrl}
        download="dammy-vibes-instrumental.wav"
      >
        <Download size={17} />
        Download Instrumental
      </a>
    </div>
  )}
</div>

  <label className="field-label" htmlFor="vocal-upload">
    UPLOAD YOUR VOCAL OR AUDIO
  </label>

  <input
    id="vocal-upload"
    type="file"
    accept="audio/*"
    onChange={(event) => {
      const file = event.target.files?.[0];

      if (file) {
  setUploadedAudio(file);
  setUploadedAudioUrl(URL.createObjectURL(file));
  setAnalysis(null);
  setError("");
  setPermissionMessage(`Selected: ${file.name}`);
}
    }}
  />

  {uploadedAudio && (
  <div className="recording-results">
    <p className="recording-message">
      Selected audio: {uploadedAudio.name}
    </p>

    {uploadedAudioUrl && (
      <audio controls preload="metadata" src={uploadedAudioUrl}>
        Your browser does not support audio playback.
      </audio>
    )}

    {uploadedAudioUrl && (
      <a
        className="primary-button download-recording"
        href={uploadedAudioUrl}
        download={uploadedAudio.name}
      >
        <Download size={17} />
        Download Original Audio
      </a>
    )}
  </div>
)}

  <button
    className="primary-button"
    onClick={analyseAudio}
    disabled={analysing || (!recordingBlob && !uploadedAudio)}
  >
    <Sparkles size={18} />
    {analysing ? "Analysing Audio..." : "Analyse My Audio"}
  </button>

  {analysis && (
    <div className="analysis-results">
      <h3>Vocal Analysis Report</h3>
      <p>Duration: {analysis.duration}</p>
      <p>Sample rate: {analysis.sampleRate}</p>
      <p>Peak level: {analysis.peakLevel}</p>
      <p>Average level: {analysis.averageLevel}</p>
      <p>Estimated pitch: {analysis.estimatedPitch}</p>
      <p>Musical key: {analysis.estimatedKey}</p>
      <p>Tempo: {analysis.estimatedBpm}</p>
    </div>
  )}
  <button
  className="primary-button"
  onClick={enhanceMyAudio}
  disabled={processing || (!recordingBlob && !uploadedAudio)}
>
  <Sparkles size={18} />
  {processing ? "Enhancing Your Audio..." : "Enhance My Audio"}
</button>

{processingError && (
  <p className="recording-error">{processingError}</p>
)}

{enhancedAudioUrl && (
  <div className="recording-results">
    <h3>Enhanced Vocal Preview</h3>

    <audio controls preload="metadata" src={enhancedAudioUrl}>
      Your browser does not support audio playback.
    </audio>

    <a
      className="primary-button download-recording"
      href={enhancedAudioUrl}
      download="dammy-vibes-enhanced-vocal.wav"
    >
      <Download size={17} />
      Download Enhanced Vocal
    </a>
  </div>
)}
</div>
        {!recording && !recordingUrl && (
          <button className="primary-button" onClick={startRecording}>
            <Mic size={18} />
            Start Recording
          </button>
        )}

        {recording && (
          <button className="stop-button" onClick={stopRecording}>
            <Square size={17} />
            Stop Recording
          </button>
        )}

        {recordingUrl && !recording && (
          <div className="recording-results">
            <audio controls src={recordingUrl}>
              Your browser does not support audio playback.
            </audio>

            <div className="recording-actions">
              <a
                className="primary-button download-recording"
                href={recordingUrl}
                download="dammy-vibes-vocal-recording.webm"
              >
                <Download size={17} />
                Download Recording
              </a>

              <button className="secondary-button" onClick={clearRecording}>
                <Trash2 size={17} />
                Delete
              </button>

              <button className="secondary-button" onClick={startRecording}>
                <RotateCcw size={17} />
                Record Again
              </button>
            </div>
          </div>
        )}

        {permissionMessage && (
          <p className="recording-message">{permissionMessage}</p>
        )}

        {error && <p className="recording-error">{error}</p>}
      </div>

      <div className="production-note">
        <Headphones size={18} />
        <span>
          Your original voice is preserved. This recording feature does not
          send your audio to an AI service.
        </span>
            </div>
    </section>
    </>
  );
}

export default function App() {
  const [page, setPage] = useState<Page>("Home");
  const [mobileMenu, setMobileMenu] = useState(false);
  const [genre, setGenre] = useState("Afrobeats");

  const navigation = [
    { name: "Home" as Page, icon: Home },
    { name: "Studio" as Page, icon: Music2 },
    { name: "My Songs" as Page, icon: Disc3 },
    { name: "Downloads" as Page, icon: Download },
    { name: "Community" as Page, icon: Users },
    { name: "Subscriptions" as Page, icon: Crown },
    { name: "Admin Panel" as Page, icon: Settings }
  ];

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon"><Mic size={25} /></div>
          <div>
            <h2>DAMMY VIBES</h2>
            <span>MUSIC PRODUCTION STUDIO</span>
          </div>
          <button
            className="close-menu"
            onClick={() => setMobileMenu(false)}
            aria-label="Close menu"
          >
            <X />
          </button>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav>
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-item ${page === item.name ? "active" : ""}`}
                onClick={() => {
                  setPage(item.name);
                  setMobileMenu(false);
                }}
              >
                <Icon size={19} />
                <span>{item.name}</span>
              </button>
            );
          })}
        </nav>

        <div className="premium-card">
          <Crown size={25} />
          <h3>Go Premium</h3>
          <p>Unlock more productions and upload your own songs.</p>
          <button onClick={() => setPage("Subscriptions")}>
            Explore Premium
          </button>
        </div>

        <div className="sidebar-footer">YOUR VOICE. YOUR MUSIC.</div>
      </aside>

      {mobileMenu && (
        <div
          className="menu-overlay"
          onClick={() => setMobileMenu(false)}
        />
      )}

      <main className="main-area">
        <header className="topbar">
          <button
            className="menu-button"
            onClick={() => setMobileMenu(true)}
            aria-label="Open menu"
          >
            <Menu />
          </button>

          <div className="breadcrumb">
            DAMMY VIBES <span>›</span> {page.toUpperCase()}
          </div>

          <div className="profile">
            <div className="online-dot" />
            <span>ARTIST ACCOUNT</span>
            <div className="avatar">DV</div>
          </div>
        </header>

        <div className="page-content">
          <section className="welcome">
            <div>
              <div className="eyebrow">
                <Sparkles size={15} /> AI MUSIC PRODUCTION PLATFORM
              </div>

              <h1>
                {page === "Home"
                  ? "Create Music Without Limits."
                  : page}
              </h1>

              <p>Your voice. Your music. Our AI magic.</p>
            </div>

            <div className="welcome-mark">
              <AudioLines size={55} />
            </div>
          </section>
{page === "Studio" ? (
  <VoiceRecorder genre={genre} />
          ) : page === "Home" ? (
            <>
              <section className="studio-panel">
                <div className="section-heading">
                  <div>
                    <span className="eyebrow">YOUR CREATIVE SPACE</span>
                    <h2>AI Music Production Studio</h2>
                    <p>
                      Turn your vocals into a complete musical production.
                    </p>
                  </div>

                  <span className="status-pill">
                    <span /> STUDIO READY
                  </span>
                </div>

                <div className="workflow-grid">
                  <button
                    className="workflow-card"
                    onClick={() => setPage("Studio")}
                  >
                    <div className="workflow-icon">
                      <Mic size={27} />
                    </div>
                    <h3>Voice First</h3>
                    <p>
                      Record your vocals. Let AI analyse them and create a
                      matching beat.
                    </p>
                    <span>START WITH VOICE →</span>
                  </button>

                  <button
                    className="workflow-card"
                    onClick={() => setPage("Studio")}
                  >
                    <div className="workflow-icon gold">
                      <Music2 size={27} />
                    </div>
                    <h3>Beat First</h3>
                    <p>
                      Create an original instrumental, then record your
                      vocals over it.
                    </p>
                    <span>CREATE A BEAT →</span>
                  </button>
                </div>

                <div className="production-box">
                  <div className="production-title">
                    <div>
                      <h3><Sparkles size={19} /> Start a Production</h3>
                      <p>Choose your sound and begin creating.</p>
                    </div>
                    <span className="free-label">FREE STARTER</span>
                  </div>

                  <label className="field-label">SELECT MUSIC GENRE</label>

                  <select
                    value={genre}
                    onChange={(event) => setGenre(event.target.value)}
                  >
                    {[
                      "Afrobeats",
                      "Afropop",
                      "Amapiano",
                      "Hip-hop",
                      "R&B",
                      "Gospel",
                      "Dancehall",
                      "Afro-fusion"
                    ].map((item) => (
                      <option key={item}>{item}</option>
                    ))}
                  </select>

                  <div className="record-area">
                    <div className="record-circle">
                      <Mic size={32} />
                    </div>
                    <h3>Bring Your Voice to Life</h3>
                    <p>
                      Record your vocals using your phone microphone or upload
                      an existing recording with Premium.
                    </p>
                    <button
                      className="primary-button"
                      onClick={() => setPage("Studio")}
                    >
                      <Mic size={18} /> Open Recording Studio
                    </button>
                    <button
                      className="secondary-button"
                      onClick={() => setPage("Subscriptions")}
                    >
                      <Upload size={17} /> Upload Audio — Premium
                    </button>
                  </div>

                  <div className="production-note">
                    <Headphones size={17} />
                    <span>
                      Your original voice stays yours. AI enhancement is
                      designed to preserve your vocal identity.
                    </span>
                  </div>
                </div>
              </section>

              <section className="bottom-grid">
                <div className="content-panel">
                  <div className="section-heading">
                    <div>
                      <h2>My Productions</h2>
                      <p>Your latest studio activity.</p>
                    </div>
                    <button
                      className="text-button"
                      onClick={() => setPage("My Songs")}
                    >
                      View all →
                    </button>
                  </div>

                  <div className="empty-state">
                    <div><Disc3 size={30} /></div>
                    <h3>Your music journey starts here</h3>
                    <p>Your completed productions will appear here.</p>
                  </div>
                </div>

                <div className="content-panel plan-panel">
                  <Crown size={25} />
                  <h3>Your Artist Plan</h3>
                  <span>FREE STARTER</span>
                  <p>
                    Start creating and explore the studio. Upgrade when you're
                    ready for more.
                  </p>
                  <button onClick={() => setPage("Subscriptions")}>
                    View Plans
                  </button>
                </div>
              </section>
            </>
          ) : (
            <section className="content-panel secondary-page">
              <div className="secondary-icon"><Music2 size={35} /></div>
              <h2>{page}</h2>
              <p>
                This section is part of the DAMMY VIBES studio. We're building
                it step by step.
              </p>
              <button
                className="primary-button"
                onClick={() => setPage("Home")}
              >
                <Home size={17} /> Back to Home
              </button>
            </section>
          )}

          <footer className="main-footer">
            <span>© 2026 DAMMY VIBES MUSIC PRODUCTION STUDIO</span>
            <span>BUILT FOR ARTISTS ✦</span>
          </footer>
        </div>
      </main>
    </div>
  );
}
