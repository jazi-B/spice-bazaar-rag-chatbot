import React, { useState, useEffect, useRef } from 'react'
import { 
  Bot, User, Send, CheckCircle, AlertCircle, 
  Trash2, MessageSquare, RefreshCw
} from 'lucide-react'

const BACKEND_URL = 'http://127.0.0.1:8000'

function App() {
  const [healthStatus, setHealthStatus] = useState(null)
  const [chatQuestion, setChatQuestion] = useState('')
  const [chatHistory, setChatHistory] = useState([
    {
      role: 'bot',
      text: "Welcome to Spice Bazaar. I am your virtual assistant. How may I assist you today? Feel free to ask about our traditional street food specialties, menu offerings, operating hours, reservations, or policies.",
      chunks: []
    }
  ])
  const [querying, setQuerying] = useState(false)
  const [ingesting, setIngesting] = useState(false)
  const [ingestStatus, setIngestStatus] = useState(null)
  
  const chatEndRef = useRef(null)

  // Auto-scroll chat window
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [chatHistory, querying])

  // Periodic health check
  useEffect(() => {
    checkBackendHealth()
  }, [])

  const checkBackendHealth = async () => {
    try {
      const res = await fetch(`${BACKEND_URL}/health`)
      const data = await res.json()
      setHealthStatus(data)
    } catch (err) {
      setHealthStatus({ status: 'offline', error: err.message })
    }
  }

  const handleIngest = async () => {
    setIngesting(true)
    setIngestStatus(null)
    try {
      const res = await fetch(`${BACKEND_URL}/ingest`, { method: 'POST' })
      const data = await res.json()
      if (res.ok) {
        setIngestStatus({ status: 'success', message: data.message })
        checkBackendHealth()
      } else {
        setIngestStatus({ status: 'error', message: data.detail || 'Ingestion failed.' })
      }
    } catch (err) {
      setIngestStatus({ status: 'error', message: err.message })
    } finally {
      setIngesting(false)
    }
  }

  const handleChat = async (e) => {
    e?.preventDefault()
    if (!chatQuestion.trim()) return
    
    const question = chatQuestion
    setChatHistory(prev => [...prev, { role: 'user', text: question }])
    setChatQuestion('')
    setQuerying(true)
    
    try {
      const res = await fetch(`${BACKEND_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
      })
      const data = await res.json()
      
      if (res.ok) {
        setChatHistory(prev => [...prev, { 
          role: 'bot', 
          text: data.answer,
          chunks: data.retrieved_chunks || []
        }])
      } else {
        setChatHistory(prev => [...prev, { 
          role: 'bot', 
          text: `Error: ${data.detail || 'Could not query assistant.'}`,
          chunks: []
        }])
      }
    } catch (err) {
      setChatHistory(prev => [...prev, { 
        role: 'bot', 
        text: `Network Error: ${err.message}. Please check if backend is running.`,
        chunks: []
      }])
    } finally {
      setQuerying(false)
    }
  }

  const clearChat = () => {
    setChatHistory([
      {
        role: 'bot',
        text: "Chat history cleared! How can I assist you with Spice Bazaar today?",
        chunks: []
      }
    ])
  }

  return (
    <div className="relative min-h-screen flex flex-col bg-[#0b0b0d] text-gray-200">
      
      {/* Luxury Gold & Crimson Radial Backdrop */}
      <div className="fixed inset-0 z-[-1] opacity-30 pointer-events-none" style={{
        background: 'radial-gradient(circle at 50% -20%, rgba(217, 119, 6, 0.12) 0%, transparent 60%), radial-gradient(circle at 10% 80%, rgba(153, 27, 27, 0.05) 0%, transparent 50%)'
      }}></div>

      {/* Luxury Minimalist Header */}
      <header className="bg-[#121215]/80 backdrop-blur-md border-b border-[#221c15] px-6 py-4 flex items-center justify-between sticky top-0 z-50 shadow-md">
        <div className="flex items-center gap-3">
          <div className="bg-[#d97706] p-2.5 rounded-lg flex items-center justify-center shadow-lg">
            <span className="font-serif font-bold text-black text-sm tracking-widest uppercase">SB</span>
          </div>
          <div>
            <h1 className="text-base font-bold text-white tracking-widest uppercase m-0 leading-none">Spice Bazaar</h1>
            <span className="text-[10px] text-[#d97706] font-semibold tracking-widest uppercase mt-1 block">Culinary Assistant</span>
          </div>
        </div>

        {/* Sync & Connection Status */}
        <div className="flex items-center gap-3">
          <button 
            onClick={handleIngest}
            disabled={ingesting}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[10px] font-bold tracking-widest uppercase bg-[#d97706]/10 border border-[#d97706]/20 text-[#d97706] hover:bg-[#d97706]/20 transition-all cursor-pointer disabled:opacity-50"
          >
            {ingesting ? (
              <RefreshCw className="w-3 h-3 animate-spin" />
            ) : (
              <span>Sync Database</span>
            )}
          </button>
          
          <button 
            onClick={checkBackendHealth} 
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[10px] font-bold bg-[#18181c] border border-slate-800 text-gray-400 cursor-pointer"
          >
            {healthStatus?.status === 'healthy' ? (
              <CheckCircle className="w-3.5 h-3.5 text-emerald-500" />
            ) : (
              <AlertCircle className="w-3.5 h-3.5 text-rose-500" />
            )}
            <span>{healthStatus?.status === 'healthy' ? 'Online' : 'Offline'}</span>
          </button>
        </div>
      </header>

      {/* Main Single Centered Chat Interface */}
      <main className="flex-1 max-w-4xl w-full mx-auto p-4 md:p-6 flex flex-col justify-stretch items-center">
        
        {/* Chat Pane */}
        <div className="w-full flex-1 bg-[#121215]/50 border border-[#221c15] rounded-2xl flex flex-col shadow-2xl relative min-h-[500px] overflow-hidden">
          
          {/* Active Chat Header */}
          <div className="px-6 py-4 bg-[#18181c]/60 border-b border-[#221c15] flex justify-between items-center">
            <div className="flex items-center gap-2">
              <MessageSquare className="w-4 h-4 text-[#d97706]" />
              <span className="text-[10px] font-bold uppercase tracking-widest text-gray-300">Spice Bazaar Guest Support</span>
            </div>
            <button
              onClick={clearChat}
              className="p-1.5 hover:bg-[#d97706]/10 rounded-lg text-gray-500 hover:text-rose-400 transition-all cursor-pointer"
              title="Clear chat"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          </div>

          {/* Messages list */}
          <div className="flex-1 overflow-y-auto p-6 flex flex-col gap-5">
            {chatHistory.map((msg, index) => (
              <div
                key={index}
                className={`flex gap-3.5 max-w-[85%] ${
                  msg.role === 'user' ? 'ml-auto flex-row-reverse' : ''
                }`}
              >
                <div className={`w-9 h-9 rounded-lg flex items-center justify-center flex-shrink-0 ${
                  msg.role === 'user' ? 'bg-[#d97706] text-black font-bold' : 'bg-[#18181c] text-[#d97706] border border-[#221c15]'
                }`}>
                  {msg.role === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
                </div>

                <div className="flex flex-col gap-1">
                  <div className={`p-4 rounded-xl text-sm leading-relaxed ${
                    msg.role === 'user'
                      ? 'bg-[#d97706]/95 text-black font-medium rounded-tr-none shadow-md'
                      : 'bg-[#18181c]/80 text-gray-200 border border-[#221c15] rounded-tl-none'
                  }`}>
                    {msg.text}
                  </div>
                  
                  {/* Subtle audit source tags */}
                  {msg.role === 'bot' && msg.chunks && msg.chunks.length > 0 && (
                    <div className="text-[9px] text-gray-500 flex flex-wrap gap-x-2 pl-1 mt-0.5">
                      <span className="font-semibold text-[#d97706]/70">Context:</span>
                      {msg.chunks.map((c, i) => (
                        <span key={i}>[{c.source} | Score: {c.score.toFixed(3)}]</span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {querying && (
              <div className="flex gap-3.5 max-w-[80%]">
                <div className="w-9 h-9 rounded-lg bg-[#18181c] text-[#d97706] border border-[#221c15] flex items-center justify-center animate-pulse">
                  <Bot className="w-4 h-4" />
                </div>
                <div className="bg-[#18181c]/80 p-4 rounded-xl rounded-tl-none border border-[#221c15] flex items-center gap-1.5">
                  <div className="w-2 h-2 bg-[#d97706] rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                  <div className="w-2 h-2 bg-[#d97706] rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                  <div className="w-2 h-2 bg-[#d97706] rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                </div>
              </div>
            )}
            
            <div ref={chatEndRef} />
          </div>

          {/* Form input */}
          <form onSubmit={handleChat} className="p-4 bg-[#141417]/80 border-t border-[#221c15] flex gap-3">
            <input
              type="text"
              value={chatQuestion}
              onChange={(e) => setChatQuestion(e.target.value)}
              disabled={querying || healthStatus?.status !== 'healthy'}
              placeholder={healthStatus?.status === 'healthy' ? "Ask about traditional dishes, pricing, hours, reservations..." : "Checking helper connection..."}
              className="flex-1 bg-[#1a1a1f]/50 border border-[#221c15] rounded-xl px-4 py-3 text-sm text-gray-200 placeholder-gray-500 focus:outline-none focus:border-[#d97706] transition-all disabled:opacity-50"
            />
            <button
              type="submit"
              disabled={querying || !chatQuestion.trim() || healthStatus?.status !== 'healthy'}
              className="bg-[#d97706] hover:bg-[#c26a05] disabled:bg-[#1a1a1f] disabled:text-gray-600 text-black px-6 py-3 rounded-xl font-bold text-xs uppercase tracking-widest flex items-center justify-center gap-1.5 cursor-pointer transition-all shadow-md active:scale-95 disabled:scale-100 disabled:cursor-not-allowed"
            >
              <Send className="w-4 h-4" />
              <span>Send</span>
            </button>
          </form>
        </div>

      </main>

      {/* Footer */}
      <footer className="bg-[#121215] border-t border-[#221c15] px-6 py-4 text-center text-[10px] text-gray-600 tracking-widest uppercase">
        <p>Spice Bazaar Traditional Street Food AI Assistant &copy; 2026. All rights reserved.</p>
      </footer>
    </div>
  )
}

export default App
