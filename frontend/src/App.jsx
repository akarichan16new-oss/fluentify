import { Routes, Route, Navigate } from 'react-router-dom'
import { ShieldCheck, Wand2 } from 'lucide-react'
import './App.css'

import HomePage from './pages/HomePage'
import ToolPage from './pages/ToolPage'
import GrammarCheckerPage from './pages/GrammarCheckerPage'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />

      <Route
        path="/detector"
        element={
          <ToolPage
            title="AI Writing Analysis"
            description="Analyse whether your text shows patterns commonly linked with AI-generated writing. Results are estimates only and should not be used as final proof."
            buttonText="Analyse Text"
            icon={<ShieldCheck size={18} />}
            mode="detector"
          />
        }
      />

      <Route
        path="/humanizer"
        element={
          <ToolPage
            title="Humanizer"
            description="Rewrite your text with clearer grammar, better flow, and a more natural tone while keeping your original meaning."
            buttonText="Humanize Text"
            icon={<Wand2 size={18} />}
            mode="humanizer"
          />
        }
      />

      <Route path="/grammar-checker" element={<GrammarCheckerPage />} />

      {/* Old chatbot links redirect to Grammar Checker */}
      <Route path="/chatbot" element={<Navigate to="/grammar-checker" replace />} />
      <Route path="/chat" element={<Navigate to="/grammar-checker" replace />} />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}