import { useState, useRef, useEffect } from 'react';
import { Send, Plus, MessageSquare, Upload } from 'lucide-react';
import './App.css';

const API_BASE = "http://127.0.0.1:8000/api/v1";

function App() {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  
  const [sessions, setSessions] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [personas, setPersonas] = useState(['default']);
  const [currentPersona, setCurrentPersona] = useState('default');
  const [uploading, setUploading] = useState(false);
  const [uploadedFile, setUploadedFile] = useState(null);

  const chatEndRef = useRef(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    fetch(`${API_BASE}/personas`)
      .then(res => res.json())
      .then(data => setPersonas(data.personas))
      .catch(console.error);
      
    loadSessions();
  }, []);

  const loadSessions = () => {
    fetch(`${API_BASE}/sessions`)
      .then(res => res.json())
      .then(data => setSessions(data.sessions))
      .catch(console.error);
  };

  const loadSessionHistory = (sessionId) => {
    fetch(`${API_BASE}/sessions/${sessionId}`)
      .then(res => res.json())
      .then(data => {
        setCurrentSessionId(sessionId);
        setMessages(data.history || []);
      })
      .catch(console.error);
  };

  const createNewSession = () => {
    setCurrentSessionId(null);
    setMessages([]);
  };

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);
    
    try {
      const res = await fetch(`${API_BASE}/documents/upload`, {
        method: 'POST',
        body: formData,
      });
      if (res.ok) {
        setUploadedFile(file.name);
      } else {
        alert("Failed to upload PDF.");
      }
    } catch (err) {
      console.error(err);
      alert("Error uploading file.");
    } finally {
      setUploading(false);
      e.target.value = null;
    }
  };

  const handleSend = async () => {
    if (!inputValue.trim()) return;

    const userMsg = { role: 'user', content: inputValue.trim() };
    const newMessages = [...messages, userMsg];
    
    setMessages(newMessages);
    setInputValue('');
    setIsTyping(true);

    let activeSessionId = currentSessionId;
    if (!activeSessionId) {
       activeSessionId = "session_" + Date.now();
       setCurrentSessionId(activeSessionId);
    }

    setMessages(prev => [...prev, { role: 'assistant', content: '' }]);

    try {
      const payloadMessages = [userMsg];
      
      const response = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          messages: payloadMessages,
          stream: true,
          session_id: activeSessionId,
          persona: currentPersona
        })
      });

      if (!response.ok) throw new Error(`HTTP Error`);

      const reader = response.body.getReader();
      const decoder = new TextDecoder('utf-8');

      let done = false;
      let assistantResponse = "";

      while (!done) {
        const { value, done: readerDone } = await reader.read();
        done = readerDone;
        
        if (value) {
          const chunk = decoder.decode(value, { stream: true });
          const lines = chunk.split('\n');
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const dataStr = line.slice(6);
              try {
                const dataJson = JSON.parse(dataStr);
                if (dataJson.error) {
                  assistantResponse = `[API Error]: ${dataJson.error}`;
                  break;
                }
                if (dataJson.message && typeof dataJson.message.content !== 'undefined') {
                  assistantResponse += dataJson.message.content;
                  setMessages(prev => {
                    const updated = [...prev];
                    updated[updated.length - 1] = { role: 'assistant', content: assistantResponse };
                    return updated;
                  });
                }
              } catch (e) { }
            }
          }
        }
      }
      
      loadSessions();
      
    } catch (err) {
      console.error(err);
      setMessages(prev => {
        const updated = [...prev];
        updated[updated.length - 1] = { role: 'assistant', content: "Network error." };
        return updated;
      });
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="app-container">
      <aside className="sidebar">
        <button className="new-chat-btn" onClick={createNewSession}>
          <Plus size={18} /> New Session
        </button>
        <div className="session-list">
          {sessions.map(s => (
            <div 
              key={s.session_id} 
              className={`session-item ${currentSessionId === s.session_id ? 'active' : ''}`}
              onClick={() => loadSessionHistory(s.session_id)}
            >
              <MessageSquare size={16} />
              <div className="session-text">
                <div className="session-preview">{s.last_message || "Empty chat"}</div>
              </div>
            </div>
          ))}
        </div>
      </aside>

      <main className="main-chat">
        <header className="header">
          <h2>Offline AI Assistant</h2>
          <div className="header-controls">
            <select 
                className="persona-select" 
                value={currentPersona} 
                onChange={(e) => setCurrentPersona(e.target.value)}
            >
                {personas.map(p => (
                  <option key={p} value={p}>{p.charAt(0).toUpperCase() + p.slice(1)}</option>
                ))}
            </select>
            <input 
                type="file" 
                accept="application/pdf" 
                style={{ display: 'none' }} 
                ref={fileInputRef}
                onChange={handleFileUpload}
            />
            <button 
                className="upload-btn" 
                onClick={() => fileInputRef.current?.click()}
                disabled={uploading}
            >
                <Upload size={18} /> Upload PDF
            </button>
          </div>
        </header>

        <div className="chat-window">
          {messages.length === 0 && !uploadedFile && (
            <div className="empty-state">
              <h3>Welcome back!</h3>
              <p>Upload a document or just say hello.</p>
            </div>
          )}
          {messages.map((msg, idx) => (
            <div key={idx} className={`message ${msg.role}`}>
              {msg.content.split('\n').map((text, i) => (
                <span key={i}>{text}<br /></span>
              ))}
            </div>
          ))}
          {isTyping && (
            <div className="message assistant">
              <span className="typing-indicator">...</span>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        {uploadedFile && (
          <div className="pinned-file">
            <span className="file-icon">📄</span>
            <span className="file-name">{uploadedFile}</span>
            <button className="clear-file" onClick={() => setUploadedFile(null)}>✕</button>
          </div>
        )}

        <div className="input-area">
          <input
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend(); } }}
            placeholder="Type a message..."
            disabled={isTyping}
          />
          <button onClick={handleSend} disabled={!inputValue.trim() || isTyping}>
            <Send size={18} />
          </button>
        </div>
      </main>
    </div>
  );
}

export default App;
