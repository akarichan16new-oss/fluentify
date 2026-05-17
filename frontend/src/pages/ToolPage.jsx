import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowLeft,
  CheckCircle2,
  ChevronDown,
  Clipboard,
  Copy,
  FileUp,
  HelpCircle,
  RotateCcw,
  ScanSearch,
  ShieldCheck,
  Wand2,
} from 'lucide-react'

import Navbar from '../components/Navbar'
import { detectText, humanizeText } from '../api/fluentifyApi'

const humanizerModes = [
  { label: 'General', tone: 'natural', level: 'standard' },
  { label: 'Academic', tone: 'academic', level: 'standard' },
  { label: 'Blog', tone: 'friendly', level: 'standard' },
  { label: 'Formal', tone: 'professional', level: 'standard' },
  { label: 'Informal', tone: 'friendly', level: 'standard' },
  { label: 'Expand', tone: 'natural', level: 'expand' },
  { label: 'Simplify', tone: 'simple', level: 'concise' },
]

function countWords(v){return v?.trim()?v.trim().split(/\s+/).filter(Boolean).length:0}
function getOutputFromResult(r){
  if(!r)return '';if(typeof r==='string')return r;
  const c=[r.humanizedText,r.humanized_text,r.rewrittenText,r.rewritten_text,r.correctedText,r.corrected_text,r.output,r.response,typeof r.result==='string'?r.result:'',r.message,r.summary];
  return c.find(i=>typeof i==='string'&&i.trim())||'';
}
function normaliseToolResponse(r){const p=r?.result||r?.data||r||{};if(typeof p==='string')return{humanizedText:p};return p;}
function capitaliseSentences(t){return t.replace(/(^|[.!?]\s+)([a-z])/g,(m,p,l)=>`${p}${l.toUpperCase()}`)}
function tidySentence(t){if(!t)return t;let n=t.replace(/\s+([,.!?;:])/g,'$1').replace(/([,.!?;:])(?=\S)/g,'$1 ').replace(/\bi\b/g,'I').replace(/\s{2,}/g,' ').trim();n=capitaliseSentences(n);if(n&&!/[.!?)]$/.test(n))n+='.';return n;}
function applyTone(t,tone){let n=t;[[/\butilize\b/gi,'use'],[/\bcommence\b/gi,'start'],[/\bterminate\b/gi,'end'],[/\bmoreover\b/gi,'also'],[/\bfurthermore\b/gi,'also'],[/\bin conclusion\b/gi,'to conclude'],[/\bit is important to note that\b/gi,'importantly'],[/\bsignificantly enhanced\b/gi,'greatly improved'],[/\bvarious aspects of\b/gi,'many parts of'],[/\bplays a crucial role in\b/gi,'is important for'],[/\btherefore\b/gi,'so'],[/\bconsequently\b/gi,'as a result']].forEach(([p,r])=>{n=n.replace(p,r)});
  if(tone==='academic')n=n.replace(/\bvery important\b/gi,'significant').replace(/\bbig problem\b/gi,'major issue').replace(/\ba lot of\b/gi,'many');
  if(tone==='professional')n=n.replace(/\bkind of\b/gi,'somewhat').replace(/\ba lot of\b/gi,'many').replace(/\bstuff\b/gi,'areas');
  if(tone==='simple')n=n.replace(/\benvironmental concern\b/gi,'environmental problem').replace(/\bemissions\b/gi,'pollution').replace(/\bindividuals\b/gi,'people');
  return tidySentence(n);}
function localFullHumanize(t,tone){return t.split(/\n{2,}/).map(p=>{const c=p.split('\n').map(l=>l.trim()).filter(Boolean).join(' ');return applyTone(c,tone)}).filter(Boolean).join('\n\n')}
function looksIncomplete(t,o,lv){const iw=countWords(t),ow=countWords(o);if(!o.trim())return true;if(lv==='concise')return false;return(iw>=80&&ow<Math.max(45,iw*.55))||/[,;:]\s*$/.test(o.trim())||(iw>=40&&!/[.!?)]\s*$/.test(o.trim()))}

const S=`
.ry-tool{
  --bg:#09090B;--bg2:#111114;--sf:rgba(255,255,255,.04);--sf2:rgba(255,255,255,.06);
  --bd:rgba(255,255,255,.08);--bd2:rgba(255,255,255,.14);
  --tx:#F4F4F5;--tx2:rgba(255,255,255,.65);--tx3:rgba(255,255,255,.38);
  --ac:#10B981;--ac2:#34D399;--vi:#8B5CF6;--vi2:#A78BFA;--red:#EF4444;--amber:#F59E0B;
  --df:'Outfit',system-ui,sans-serif;--bf:'DM Sans',system-ui,sans-serif;
  --mf:'JetBrains Mono',ui-monospace,monospace;
  min-height:100vh;background:var(--bg);color:var(--tx);font-family:var(--bf);position:relative;overflow-x:hidden;}
.ry-glow{position:fixed;inset:0;pointer-events:none;z-index:0;
  background:radial-gradient(ellipse 55% 45% at 50% 0%,rgba(16,185,129,.1),transparent 70%),
  radial-gradient(ellipse 40% 40% at 85% 70%,rgba(139,92,246,.05),transparent 60%);}
.ry-w{max-width:1200px;margin:0 auto;padding:0 28px;position:relative;z-index:1;}
.ry-sec{padding:44px 0 120px;}
.ry-back{display:inline-flex;align-items:center;gap:8px;font-size:13px;font-weight:500;color:var(--tx3);text-decoration:none;margin-bottom:32px;transition:color .2s;}
.ry-back:hover{color:var(--tx);}

/* Header */
.ry-hdr{display:flex;align-items:flex-start;gap:20px;margin-bottom:32px;}
.ry-hdr-icon{display:grid;place-items:center;width:50px;height:50px;border-radius:14px;
  background:rgba(16,185,129,.1);color:var(--ac);border:1px solid rgba(16,185,129,.15);flex-shrink:0;}
.ry-hdr-text .ry-k{display:inline-block;font-family:var(--mf);font-size:11px;font-weight:500;text-transform:uppercase;letter-spacing:.14em;color:var(--ac);margin-bottom:6px;}
.ry-hdr-text h1{font-family:var(--df);font-weight:700;font-size:clamp(1.6rem,3.5vw,2.2rem);line-height:1.12;letter-spacing:-.02em;margin:0 0 6px;}
.ry-hdr-text p{font-size:15px;color:var(--tx2);margin:0;max-width:520px;line-height:1.5;}

/* Tool card */
.ry-card{background:var(--sf);border:1px solid var(--bd);border-radius:20px;overflow:hidden;
  box-shadow:0 20px 50px -20px rgba(0,0,0,.4);}
.ry-grid{display:grid;grid-template-columns:1fr 1fr;}

/* Panels */
.ry-pn{display:flex;flex-direction:column;min-height:520px;}
.ry-pn+.ry-pn{border-left:1px solid var(--bd);}
.ry-pn-hd{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 22px;
  border-bottom:1px solid var(--bd);}
.ry-pn-hd h2{font-family:var(--df);font-weight:600;font-size:16px;margin:0;letter-spacing:-.01em;}
.ry-wc{font-family:var(--mf);font-size:11px;color:var(--tx3);padding:3px 10px;background:var(--sf2);border-radius:999px;}
.ry-ta{width:100%;flex:1;min-height:300px;background:transparent;border:none;outline:none;resize:none;
  font-family:var(--bf);font-size:15px;line-height:1.7;color:var(--tx);padding:20px 22px;}
.ry-ta::placeholder{color:var(--tx3);}

/* Actions */
.ry-acts{display:flex;align-items:center;gap:6px;padding:14px 18px;border-top:1px solid var(--bd);flex-wrap:wrap;}
.ry-chip{display:inline-flex;align-items:center;gap:5px;padding:7px 14px;font-family:inherit;font-size:12.5px;
  font-weight:500;color:var(--tx2);background:var(--sf2);border:1px solid var(--bd);border-radius:999px;
  cursor:pointer;transition:all .15s;}
.ry-chip:hover{border-color:var(--bd2);color:var(--tx);}
.ry-chip:active{transform:scale(.97);}
.ry-chip.pri{background:linear-gradient(135deg,#10B981,#059669);color:#fff;border-color:transparent;
  box-shadow:0 0 16px rgba(16,185,129,.25);}
.ry-chip.pri:hover{box-shadow:0 0 24px rgba(16,185,129,.4);}
.ry-chip.pri:disabled{opacity:.45;cursor:not-allowed;box-shadow:none;}
.ry-chip.clr{color:var(--red);border-color:rgba(239,68,68,.2);}
.ry-chip.ok{color:var(--ac);border-color:rgba(16,185,129,.25);}

/* Tone select */
.ry-sel-wrap{position:relative;display:inline-flex;}
.ry-sel{appearance:none;padding:7px 32px 7px 14px;font-family:inherit;font-size:12.5px;font-weight:500;
  color:var(--tx);background:var(--sf2);border:1px solid var(--bd);border-radius:999px;cursor:pointer;
  outline:none;transition:border-color .15s;}
.ry-sel:hover{border-color:var(--bd2);}
.ry-sel-arr{position:absolute;right:10px;top:50%;transform:translateY(-50%);pointer-events:none;color:var(--tx3);}

/* Empty/loading */
.ry-empty{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;
  flex:1;padding:36px 24px;color:var(--tx3);}
.ry-empty p{margin:14px 0 0;font-size:14px;max-width:280px;line-height:1.5;}
.ry-spin{width:28px;height:28px;border:2px solid var(--bd);border-top-color:var(--ac);border-radius:50%;
  animation:rySpin .85s linear infinite;}
@keyframes rySpin{to{transform:rotate(360deg);}}
.ry-pulse{color:var(--ac);animation:ryPulse 1.6s infinite;}
@keyframes ryPulse{0%,100%{opacity:1;transform:scale(1);}50%{opacity:.5;transform:scale(.95);}}

/* Error */
.ry-err{padding:14px 16px;background:rgba(239,68,68,.08);border:1px solid rgba(239,68,68,.2);
  border-radius:10px;color:#F87171;font-size:13.5px;font-weight:500;margin:20px 22px;}

/* Output text */
.ry-out{padding:20px 22px;animation:ryFade .5s ease both;}
@keyframes ryFade{from{opacity:0;transform:translateY(6px);}to{opacity:1;transform:translateY(0);}}
.ry-out-text{font-size:15.5px;line-height:1.72;color:var(--tx);white-space:pre-wrap;margin-bottom:18px;}
.ry-result-acts{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:16px;}
.ry-changes{padding:16px 18px;background:rgba(16,185,129,.06);border:1px solid rgba(16,185,129,.15);
  border-radius:12px;border-left:3px solid var(--ac);margin-bottom:14px;}
.ry-changes h3{display:flex;align-items:center;gap:6px;font-family:var(--mf);font-size:11px;font-weight:600;
  text-transform:uppercase;letter-spacing:.1em;color:var(--ac);margin:0 0 10px;}
.ry-changes ul{margin:0;padding:0;list-style:none;}
.ry-changes li{position:relative;padding-left:16px;margin-bottom:6px;font-size:13px;line-height:1.5;color:var(--tx2);}
.ry-changes li::before{content:'';position:absolute;left:0;top:10px;width:8px;height:1px;background:var(--ac);}
.ry-changes li:last-child{margin-bottom:0;}
.ry-note{font-size:13px;color:var(--tx3);font-style:italic;padding:10px 0 0;}

/* Detector */
.ry-det{padding:20px 22px;animation:ryFade .5s ease both;display:flex;flex-direction:column;gap:24px;}
.ry-score-wrap{display:flex;flex-direction:column;align-items:center;gap:14px;}
.ry-ring{--p:0;width:160px;height:160px;border-radius:50%;
  background:conic-gradient(var(--ac) calc(var(--p)*1%),rgba(255,255,255,.06) 0);
  display:grid;place-items:center;box-shadow:0 0 30px rgba(16,185,129,.1);}
.ry-ring-in{width:128px;height:128px;background:var(--bg);border-radius:50%;display:flex;flex-direction:column;
  align-items:center;justify-content:center;}
.ry-ring-in strong{font-family:var(--df);font-size:36px;font-weight:800;line-height:1;letter-spacing:-.02em;}
.ry-ring-in span{font-family:var(--mf);font-size:10px;text-transform:uppercase;letter-spacing:.12em;color:var(--tx3);margin-top:6px;}
.ry-verdict{display:inline-flex;align-items:center;gap:8px;padding:8px 16px;border-radius:999px;font-size:13px;font-weight:600;}
.ry-vdot{width:8px;height:8px;border-radius:50%;}
.ry-v-good{background:rgba(16,185,129,.12);color:var(--ac2);}.ry-v-good .ry-vdot{background:var(--ac);}
.ry-v-mid{background:rgba(245,158,11,.12);color:var(--amber);}.ry-v-mid .ry-vdot{background:var(--amber);}
.ry-v-warn{background:rgba(239,68,68,.12);color:#F87171;}.ry-v-warn .ry-vdot{background:var(--red);}
.ry-bars{display:flex;flex-direction:column;gap:14px;}
.ry-bar-row{display:flex;flex-direction:column;gap:6px;}
.ry-bar-meta{display:flex;justify-content:space-between;font-size:12.5px;color:var(--tx2);}
.ry-bar-meta span:last-child{font-family:var(--mf);color:var(--tx);font-weight:500;}
.ry-bar{height:6px;background:rgba(255,255,255,.06);border-radius:3px;overflow:hidden;}
.ry-bar i{display:block;height:100%;background:var(--ac);border-radius:3px;transition:width .7s cubic-bezier(.2,.8,.2,1);}
.ry-bar.ai i{background:var(--red);}
.ry-conf{display:flex;justify-content:space-between;font-size:12.5px;color:var(--tx3);}
.ry-conf strong{color:var(--tx);font-weight:600;}
.ry-summary{font-style:italic;font-size:14.5px;line-height:1.55;color:var(--tx2);padding:14px 18px;
  background:var(--sf);border-radius:10px;border-left:2px solid var(--tx3);margin:0;}
.ry-reasons h3{font-family:var(--mf);font-size:11px;font-weight:600;text-transform:uppercase;
  letter-spacing:.1em;color:var(--tx2);margin:0 0 10px;}
.ry-reasons ul{margin:0;padding:0;list-style:none;}
.ry-reasons li{position:relative;padding-left:18px;margin-bottom:8px;font-size:13.5px;line-height:1.5;color:var(--tx2);}
.ry-reasons li::before{content:'→';position:absolute;left:0;top:0;color:var(--ac);font-weight:700;}

/* Responsive */
@media(max-width:920px){.ry-grid{grid-template-columns:1fr;}.ry-pn+.ry-pn{border-left:none;border-top:1px solid var(--bd);}.ry-pn{min-height:380px;}}
@media(max-width:680px){.ry-sec{padding:32px 0 80px;}.ry-w{padding:0 16px;}.ry-pn-hd{padding:14px 16px;}.ry-ta{padding:16px;}.ry-acts{padding:12px 14px;}}
`

export default function ToolPage({
  title = 'Fluentify Tool',
  description = 'Improve and analyse your writing.',
  buttonText = 'Run Tool',
  icon,
  mode = 'humanizer',
}) {
  const [text, setText] = useState('')
  const [selectedMode, setSelectedMode] = useState(humanizerModes[0])
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [copied, setCopied] = useState(false)
  const fileInputRef = useRef(null)

  const inputWordCount = countWords(text)
  const outputText = getOutputFromResult(result)
  const outputWordCount = countWords(outputText)
  const aiScore = result?.aiScore ?? 0
  const humanScore = result?.humanScore ?? 0

  function getVerdictTone(s) { if (s >= 70) return 'warn'; if (s >= 40) return 'mid'; return 'good' }

  async function handleSubmit() {
    setError(''); setResult(null); setCopied(false)
    if (!text.trim()) { setError('Please enter some text first.'); return }
    setLoading(true)
    try {
      let response
      if (mode === 'detector') {
        response = await detectText(text)
      } else {
        response = await humanizeText(text, selectedMode.tone, selectedMode.level,
          'rewrite the full text, keep every paragraph, do not summarise, do not cut the ending', 'general readers')
      }
      if (response?.error) { setError(response.error); return }
      if (!response?.success) { setError(response?.error || 'Something went wrong. Please try again.'); return }
      const payload = normaliseToolResponse(response)
      if (mode === 'humanizer' && looksIncomplete(text, getOutputFromResult(payload), selectedMode.level)) {
        setResult({
          ...payload,
          humanizedText: localFullHumanize(text, selectedMode.tone),
          changes: ['Kept the full input instead of returning a short summary.','Improved wording while preserving the original paragraphs and meaning.','Used a local fallback because the backend returned an incomplete result.'],
          note: 'The backend returned a short or unfinished response, so Fluentify used a full-length fallback to keep all of your text visible.',
        })
        return
      }
      setResult(payload)
    } catch { setError('Cannot connect to the backend. Please check that Flask is running.') }
    finally { setLoading(false) }
  }

  function handleClear() { setText(''); setResult(null); setError(''); setCopied(false); setLoading(false); if (fileInputRef.current) fileInputRef.current.value = '' }
  async function handlePaste() { try { const t = await navigator.clipboard.readText(); setText(t); setResult(null); setError(''); setCopied(false) } catch { setError('Clipboard permission was blocked. Please paste manually.') } }
  function handleFileUpload(e) { const f = e.target.files?.[0]; if (!f) return; if (!f.name.endsWith('.txt')) { setError('Please upload a .txt file only for now.'); return } const r = new FileReader(); r.onload = (le) => { setText(le.target.result || ''); setResult(null); setError(''); setCopied(false) }; r.readAsText(f) }
  async function handleCopy() { if (!outputText) return; try { await navigator.clipboard.writeText(outputText); setCopied(true); setTimeout(() => setCopied(false), 1500) } catch { setError('Copy failed. Please copy the result manually.') } }

  const verdictTone = getVerdictTone(aiScore)

  return (
    <main className="ry-tool">
      <style>{S}</style>
      <div className="ry-glow" aria-hidden="true" />
      <Navbar />

      <section className="ry-sec">
        <div className="ry-w">
          <Link to="/" className="ry-back"><ArrowLeft size={14} />Back to home</Link>

          <div className="ry-hdr">
            <div className="ry-hdr-icon">{icon || (mode === 'detector' ? <ShieldCheck size={24} /> : <Wand2 size={24} />)}</div>
            <div className="ry-hdr-text">
              <span className="ry-k">Fluentify · {mode === 'detector' ? 'Detector' : 'Humanizer'}</span>
              <h1>{title}</h1>
              <p>{description}</p>
            </div>
          </div>

          <div className="ry-card">
            <div className="ry-grid">
              {/* Input */}
              <div className="ry-pn">
                <div className="ry-pn-hd">
                  <h2>{mode === 'detector' ? 'Paste text for analysis' : 'Paste your text here'}</h2>
                  <span className="ry-wc">{inputWordCount} words</span>
                </div>
                <textarea value={text} onChange={(e) => { setText(e.target.value); setResult(null); setError(''); setCopied(false) }}
                  placeholder="Paste or type your text here..." className="ry-ta" />
                <div className="ry-acts">
                  <button type="button" onClick={handlePaste} className="ry-chip"><Clipboard size={14} />Paste</button>
                  <button type="button" onClick={() => fileInputRef.current?.click()} className="ry-chip"><FileUp size={14} />Upload .txt</button>
                  <input ref={fileInputRef} type="file" accept=".txt" onChange={handleFileUpload} hidden />

                  {mode === 'humanizer' && (
                    <div className="ry-sel-wrap">
                      <select className="ry-sel" value={selectedMode.label}
                        onChange={(e) => { const m = humanizerModes.find(i => i.label === e.target.value) || humanizerModes[0]; setSelectedMode(m); setResult(null); setError(''); setCopied(false) }}
                        aria-label="Choose humanizer writing style">
                        {humanizerModes.map((i) => <option key={i.label} value={i.label}>{i.label}</option>)}
                      </select>
                      <ChevronDown size={14} className="ry-sel-arr" aria-hidden="true" />
                    </div>
                  )}

                  <button type="button" onClick={handleClear} className="ry-chip clr"><RotateCcw size={14} />Clear</button>
                  <button type="button" onClick={handleSubmit} disabled={loading} className="ry-chip pri">
                    {mode === 'detector' ? <ScanSearch size={15} /> : <Wand2 size={15} />}
                    {loading ? 'Processing...' : buttonText}
                  </button>
                </div>
              </div>

              {/* Output */}
              <div className="ry-pn">
                <div className="ry-pn-hd">
                  <h2>{mode === 'detector' ? 'Analysis result' : 'Rewritten text'}</h2>
                  <span className="ry-wc">{mode === 'detector' ? 'Estimate' : `${outputWordCount} words`}</span>
                </div>

                {error && <div className="ry-err">{error}</div>}

                {!error && loading && (
                  <div className="ry-empty"><div className="ry-spin" /><p>Processing your text...</p></div>
                )}

                {!error && !loading && !result && (
                  <div className="ry-empty"><HelpCircle size={30} /><p>{mode === 'detector' ? 'Your AI-likelihood score will appear here.' : 'Your humanized text will appear here after you run the tool.'}</p></div>
                )}

                {!error && !loading && result && mode === 'detector' && (
                  <div className="ry-det">
                    <div className="ry-score-wrap">
                      <div className="ry-ring" style={{ '--p': aiScore }}>
                        <div className="ry-ring-in"><strong>{aiScore}%</strong><span>AI score</span></div>
                      </div>
                      <div className={`ry-verdict ry-v-${verdictTone}`}>
                        <span className="ry-vdot" />
                        {result.label || (verdictTone === 'good' ? 'Likely human-written' : verdictTone === 'mid' ? 'Mixed signals' : 'Likely AI-written')}
                      </div>
                    </div>

                    <div className="ry-bars">
                      <div className="ry-bar-row">
                        <div className="ry-bar-meta"><span>AI-like patterns</span><span>{aiScore}%</span></div>
                        <div className="ry-bar ai"><i style={{ width: `${aiScore}%` }} /></div>
                      </div>
                      <div className="ry-bar-row">
                        <div className="ry-bar-meta"><span>Human-like patterns</span><span>{humanScore}%</span></div>
                        <div className="ry-bar"><i style={{ width: `${humanScore}%` }} /></div>
                      </div>
                      <div className="ry-conf"><span>Confidence</span><strong>{result.confidence || 'Low'}</strong></div>
                    </div>

                    {result.summary && <p className="ry-summary">{result.summary}</p>}
                    {result.reasons?.length > 0 && (
                      <div className="ry-reasons"><h3>Why this result?</h3><ul>{result.reasons.slice(0, 4).map((r, i) => <li key={i}>{r}</li>)}</ul></div>
                    )}
                    <p className="ry-note">{result.disclaimer || 'AI detection is only an estimate and should not be used as final proof.'}</p>
                  </div>
                )}

                {!error && !loading && result && mode === 'humanizer' && (
                  <div className="ry-out">
                    <div className="ry-out-text">{outputText}</div>
                    <div className="ry-result-acts">
                      <button type="button" onClick={handleCopy} className={`ry-chip ${copied ? 'ok' : ''}`}><Copy size={14} />{copied ? 'Copied!' : 'Copy result'}</button>
                      <button type="button" onClick={handleClear} className="ry-chip"><RotateCcw size={14} />Clear</button>
                    </div>
                    {result.changes?.length > 0 && (
                      <div className="ry-changes"><h3><CheckCircle2 size={14} />What changed?</h3><ul>{result.changes.map((c, i) => <li key={i}>{c}</li>)}</ul></div>
                    )}
                    <p className="ry-note">{result.note || 'This tool improves clarity, tone, grammar, and natural writing style. It does not guarantee bypassing AI detectors.'}</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  )
}
