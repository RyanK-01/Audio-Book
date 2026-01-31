import React, { useState, useRef } from 'react';
import { useDropzone } from 'react-dropzone';
import { Loader2, UploadCloud, Download, Play, Pause } from 'lucide-react';
import './App.css'; // We will style this next

function App() {
  // === STATE MANAGEMENT ===
  // These variables store the "memory" of the app
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState('idle'); // Options: 'idle', 'processing', 'ready'
  const [audioUrl, setAudioUrl] = useState(null);
  
  // Audio Player State
  const audioRef = useRef(null); // Connects to the HTML <audio> tag
  const [playbackRate, setPlaybackRate] = useState(1.0);

  // === HANDLERS ===
  
  // 1. Handle File Upload (Section 2.1 in PDF)
  const onDrop = (acceptedFiles) => {
    const uploadedFile = acceptedFiles[0];
    setFile(uploadedFile);
    
    // SIMULATION: Since we don't have the Backend (Section 3) yet,
    // we will fake the process to show the UI working.
    handleProcessFile();
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({ 
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'text/plain': ['.txt'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    },
    maxFiles: 1
  });

  // 2. Handle Processing (Section 2.2 in PDF)
  const handleProcessFile = () => {
    setStatus('processing');
    
    // Fake a 3-second delay to simulate AI "Reading" and "Recording"
    setTimeout(() => {
      setStatus('ready');
      // For now, we use a dummy audio file. Later, this comes from the API.
      setAudioUrl("https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"); 
    }, 3000);
  };

  // 3. Audio Player Controls (Section 2.3 in PDF)
  const changeSpeed = () => {
    const newRate = playbackRate === 1.0 ? 1.25 : playbackRate === 1.25 ? 1.5 : 1.0;
    audioRef.current.playbackRate = newRate;
    setPlaybackRate(newRate);
  };

  return (
    <div className="container">
      <h1>AI Audio Notes (Lite)</h1>
      <p className="subtitle">Turn your notes into a podcast.</p>

      {/* VIEW 1: UPLOAD ZONE */}
      {status === 'idle' && (
        <div {...getRootProps()} className={`upload-zone ${isDragActive ? 'active' : ''}`}>
          <input {...getInputProps()} />
          <UploadCloud size={48} color="#646cff" />
          {isDragActive ? (
            <p>Drop the notes here...</p>
          ) : (
            <p>Drag & drop PDF, DOCX, or TXT here, or click to select</p>
          )}
        </div>
      )}

      {/* VIEW 2: PROCESSING STATE */}
      {status === 'processing' && (
        <div className="processing-zone">
          <Loader2 className="spinner" size={48} />
          <p>Reading your notes...</p>
          <p className="sub-text">Writing script & recording audio...</p>
        </div>
      )}

      {/* VIEW 3: AUDIO PLAYER */}
      {status === 'ready' && audioUrl && (
        <div className="player-zone">
          <h2>Your Audio Brief is Ready!</h2>
          
          <audio ref={audioRef} controls src={audioUrl} className="main-audio" />

          <div className="controls">
            {/* Speed Button */}
            <button onClick={changeSpeed} className="speed-btn">
              Speed: {playbackRate}x
            </button>

            {/* Download Button */}
            <a href={audioUrl} download="audio-brief.mp3" className="download-btn">
              <Download size={16} /> Download Brief
            </a>
          </div>

          <button onClick={() => setStatus('idle')} className="reset-btn">
            Create Another
          </button>
        </div>
      )}
    </div>
  );
}

export default App;