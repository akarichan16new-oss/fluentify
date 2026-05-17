import { useMemo, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowLeft,
  CheckCircle2,
  Clipboard,
  ClipboardCheck,
  Copy,
  FileUp,
  RotateCcw,
  Sparkles,
} from 'lucide-react'

import Navbar from '../components/Navbar'
import { chatWithFluentify } from '../api/fluentifyApi'

const MAX_HIGHLIGHT_WORDS = 900

function countWords(v){return v.trim()?v.trim().split(/\s+/).filter(Boolean).length:0}
function tokenizeText(v){return v.match(/\s+|[^\s]+/g)||[]}
function normaliseDiffToken(t){return t.toLowerCase().replace(/[\u201C\u201D]/g,'"').replace(/[\u2018\u2019]/g,"'").replace(/[^\p{L}\p{N}'-]/gu,'')}
function buildWordList(tokens){const w=[];tokens.forEach((t,i)=>{if(/^\s+$/.test(t))return;const v=normaliseDiffToken(t);if(!v)return;w.push({tokenIndex:i,value:v})});return w}
function buildHighlightedTokens(orig,corr){
  const ot=tokenizeText(orig),ct=tokenizeText(corr),ow=buildWordList(ot),cw=buildWordList(ct),ch=new Set();
  if(!ow.length||!cw.length)return ot.map((t,i)=>({id:`${i}-${t}`,text:t,isSpace:/^\s+$/.test(t),changed:false}));
  if(ow.length>MAX_HIGHLIGHT_WORDS||cw.length>MAX_HIGHLIGHT_WORDS){
    ow.forEach((w,i)=>{if(w.value!==cw[i]?.value)ch.add(w.tokenIndex)});
  }else{
    const n=ow.length,m=cw.length,dp=Array.from({length:n+1},()=>Array(m+1).fill(0));
    for(let i=n-1;i>=0;i--)for(let j=m-1;j>=0;j--)dp[i][j]=ow[i].value===cw[j].value?dp[i+1][j+1]+1:Math.max(dp[i+1][j],dp[i][j+1]);
    const matched=new Set();let i=0,j=0;
    while(i<n&&j<m){if(ow[i].value===cw[j].value){matched.add(ow[i].tokenIndex);i++;j++}else if(dp[i+1][j]>=dp[i][j+1])i++;else j++}
    ow.forEach(w=>{if(!matched.has(w.tokenIndex))ch.add(w.tokenIndex)});
  }
  return ot.map((t,i)=>({id:`${i}-${t}`,text:t,isSpace:/^\s+$/.test(t),changed:ch.has(i)}));
}
function formatSuggestion(item){if(typeof item==='string')return item;return item?.message||item?.suggestion||item?.text||item?.description||item?.replacement||JSON.stringify(item)}
function normaliseGrammarResponse(data){
  const p=data?.result||data?.data||data||{};const isText=typeof p==='string';
  const corrected=isText?p:p.correctedText||p.corrected_text||p.output||p.response||p.result||p.humanizedText||p.message||'';
  return{title:isText?'Corrected Text':p.title||'Corrected Text',content:corrected,
    suggestions:isText?[]:p.suggestions||p.changes||[],
    note:isText?'Please review the corrected text before using it.':p.note||'Please review the corrected text before using it.'}
}

const S=`
.ry-gram{
  --bg:#09090B;--bg2:#111114;--sf:rgba(255,255,255,.04);--sf2:rgba(255,255,255,.06);
  --bd:rgba(255,255,255,.08);--bd2:rgba(255,255,255,.14);
  --tx:#F4F4F5;--tx2:rgba(255,255,255,.65);--tx3:rgba(255,255,255,.38);
  --ac:#10B981;--ac2:#34D399;--red:#EF4444;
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

.ry-hdr{display:flex;align-items:flex-start;gap:20px;margin-bottom:32px;}
.ry-hdr-icon{display:grid;place-items:center;width:50px;height:50px;border-radius:14px;
  background:rgba(16,185,129,.1);color:var(--ac);border:1px solid rgba(16,185,129,.15);flex-shrink:0;}
.ry-hdr-text .ry-k{display:inline-block;font-family:var(--mf);font-size:11px;font-weight:500;text-transform:uppercase;letter-spacing:.14em;color:var(--ac);margin-bottom:6px;}
.ry-hdr-text h1{font-family:var(--df);font-weight:700;font-size:clamp(1.6rem,3.5vw,2.2rem);line-height:1.12;letter-spacing:-.02em;margin:0 0 6px;}
.ry-hdr-text p{font-size:15px;color:var(--tx2);margin:0;max-width:520px;line-height:1.5;}

/* Toolbar */
.ry-toolbar{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-bottom:16px;padding:14px 18px;
  background:var(--sf);border:1px solid var(--bd);border-radius:14px;flex-wrap:wrap;}
.ry-toolbar h2{font-family:var(--df);font-weight:600;font-size:15px;margin:0 0 2px;}
.ry-toolbar p{font-size:13px;color:var(--tx3);margin:0;}
.ry-toolbar-stats{display:flex;gap:6px;flex-wrap:wrap;}
.ry-stat-pill{display:inline-flex;padding:4px 10px;font-family:var(--mf);font-size:11px;color:var(--tx3);
  background:var(--sf2);border:1px solid var(--bd);border-radius:999px;}

/* Card + Grid */
.ry-card{background:var(--sf);border:1px solid var(--bd);border-radius:20px;overflow:hidden;
  box-shadow:0 20px 50px -20px rgba(0,0,0,.4);}
.ry-grid{display:grid;grid-template-columns:1fr 1fr;}
.ry-pn{display:flex;flex-direction:column;min-height:540px;}
.ry-pn+.ry-pn{border-left:1px solid var(--bd);}
.ry-pn-hd{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 22px;border-bottom:1px solid var(--bd);}
.ry-pn-hd h2{font-family:var(--df);font-weight:600;font-size:16px;margin:0;}
.ry-wc{font-family:var(--mf);font-size:11px;color:var(--tx3);padding:3px 10px;background:var(--sf2);border-radius:999px;}
.ry-ta{width:100%;flex:1;min-height:320px;background:transparent;border:none;outline:none;resize:none;
  font-family:var(--bf);font-size:15px;line-height:1.7;color:var(--tx);padding:20px 22px;}
.ry-ta::placeholder{color:var(--tx3);}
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

/* Empty/loading/error */
.ry-empty{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;
  flex:1;padding:36px 24px;color:var(--tx3);}
.ry-empty h4{font-family:var(--df);font-weight:600;font-size:16px;color:var(--tx);margin:14px 0 4px;}
.ry-empty p{margin:0;font-size:14px;max-width:280px;line-height:1.5;}
.ry-pulse{color:var(--ac);animation:ryPulse 1.6s infinite;}
@keyframes ryPulse{0%,100%{opacity:1;transform:scale(1);}50%{opacity:.5;transform:scale(.95);}}
.ry-err{padding:14px 16px;background:rgba(239,68,68,.08);border:1px solid rgba(239,68,68,.2);
  border-radius:10px;color:#F87171;font-size:13.5px;font-weight:500;margin:16px 22px;}

/* Output */
.ry-out{padding:20px 22px;display:flex;flex-direction:column;gap:18px;animation:ryFade .45s ease both;}
@keyframes ryFade{from{opacity:0;transform:translateY(6px);}to{opacity:1;transform:translateY(0);}}
.ry-rcard{background:rgba(255,255,255,.02);border:1px solid var(--bd);border-radius:14px;padding:18px 20px;}
.ry-rcard.corr{border-left:3px solid var(--ac);}
.ry-rcard-hd{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin-bottom:12px;flex-wrap:wrap;}
.ry-rcard-hd h4{font-family:var(--df);font-weight:600;font-size:15px;margin:0;}
.ry-rtag{font-family:var(--mf);font-size:10.5px;text-transform:uppercase;letter-spacing:.1em;color:var(--tx3);white-space:nowrap;}
.ry-rtag.cnt{color:var(--red);}
.ry-hl-text,.ry-co-text{font-size:15px;line-height:1.7;color:var(--tx);white-space:pre-wrap;word-break:break-word;}
.ry-hl-wrong{background:rgba(239,68,68,.12);color:#F87171;padding:0 2px;border-radius:3px;
  text-decoration:underline;text-decoration-color:#F87171;text-decoration-style:wavy;text-decoration-thickness:1px;text-underline-offset:4px;}
.ry-result-acts{display:flex;gap:6px;flex-wrap:wrap;}
.ry-sug{padding:16px 20px;background:rgba(16,185,129,.06);border:1px solid rgba(16,185,129,.15);
  border-left:3px solid var(--ac);border-radius:12px;}
.ry-sug h3{display:flex;align-items:center;gap:6px;font-family:var(--mf);font-size:11px;font-weight:600;
  text-transform:uppercase;letter-spacing:.12em;color:var(--ac);margin:0 0 10px;}
.ry-sug ul{margin:0;padding:0;list-style:none;}
.ry-sug li{position:relative;padding-left:16px;margin-bottom:6px;font-size:13.5px;line-height:1.5;color:var(--tx2);}
.ry-sug li::before{content:'';position:absolute;left:0;top:10px;width:8px;height:1px;background:var(--ac);}
.ry-sug li:last-child{margin-bottom:0;}
.ry-note{margin:0;padding:12px 16px;font-size:13px;color:var(--tx3);font-style:italic;text-align:center;
  border-radius:10px;background:var(--sf);border:1px dashed var(--bd);line-height:1.5;}

@media(max-width:920px){.ry-grid{grid-template-columns:1fr;}.ry-pn+.ry-pn{border-left:none;border-top:1px solid var(--bd);}.ry-pn{min-height:420px;}}
@media(max-width:680px){.ry-sec{padding:32px 0 80px;}.ry-w{padding:0 16px;}.ry-toolbar{flex-direction:column;align-items:flex-start;}.ry-pn-hd{padding:14px 16px;}.ry-ta{padding:16px;}.ry-acts{padding:12px 14px;}}
`

export default function GrammarCheckerPage() {
  const [text, setText] = useState('')
  const [response, setResponse] = useState(null)
  const [error, setError] = useState('')
  const [copied, setCopied] = useState(false)
  const [loading, setLoading] = useState(false)
  const fileInputRef = useRef(null)

  const inputWordCount = countWords(text)
  const outputText = response?.content || ''
  const outputWordCount = countWords(outputText)

  const highlightedTokens = useMemo(() => {
    if (!response || !text || !outputText) return []
    return buildHighlightedTokens(text, outputText)
  }, [response, text, outputText])

  const highlightedMistakeCount = highlightedTokens.filter(t => t.changed).length

  function resetResult() { setResponse(null); setError(''); setCopied(false) }
  function validateInput() { if (!text.trim()) { setError('Please enter some text first.'); setResponse(null); return false } return true }

  async function requestGrammarCheck() {
    const actions = ['grammar', 'check_grammar', 'improve_grammar']
    let lastData = null
    for (const action of actions) {
      const data = await chatWithFluentify(text, action, 'natural')
      lastData = data
      if (!data?.error && data?.success !== false) return data
    }
    return lastData
  }

  async function handleGrammar() {
    resetResult(); if (!validateInput()) return; setLoading(true)
    try {
      const data = await requestGrammarCheck()
      if (data?.error) { setError(data.error); return }
      if (data?.success === false) { setError(data?.error || 'Something went wrong while checking grammar.'); return }
      const next = normaliseGrammarResponse(data)
      if (!next.content) { setError('No corrected text was returned. Please try again.'); return }
      setResponse(next)
    } catch { setError('Cannot connect to the backend. Please check that Flask is running.') }
    finally { setLoading(false) }
  }

  function handleClear() { setText(''); setResponse(null); setError(''); setCopied(false); setLoading(false); if (fileInputRef.current) fileInputRef.current.value = '' }
  async function handlePaste() { try { const t = await navigator.clipboard.readText(); setText(t); resetResult() } catch { setError('Clipboard permission was blocked. Please paste manually.') } }
  function handleFileUpload(e) { const f = e.target.files?.[0]; if (!f) return; if (!f.name.toLowerCase().endsWith('.txt')) { setError('Please upload a .txt file only for now.'); return } const r = new FileReader(); r.onload = (le) => { setText(le.target.result || ''); resetResult() }; r.readAsText(f) }
  async function handleCopy() { if (!outputText) return; try { await navigator.clipboard.writeText(outputText); setCopied(true); setTimeout(() => setCopied(false), 1500) } catch { setError('Copy failed. Please copy the result manually.') } }

  return (
    <main className="ry-gram">
      <style>{S}</style>
      <div className="ry-glow" aria-hidden="true" />
      <Navbar />

      <section className="ry-sec">
        <div className="ry-w">
          <Link to="/" className="ry-back"><ArrowLeft size={14} />Back to home</Link>

          <div className="ry-hdr">
            <div className="ry-hdr-icon"><ClipboardCheck size={24} /></div>
            <div className="ry-hdr-text">
              <span className="ry-k">Fluentify · Grammar Checker</span>
              <h1>Grammar Checker</h1>
              <p>Fix grammar, improve clarity, and keep your writing close to the original meaning.</p>
            </div>
          </div>

          <div className="ry-toolbar">
            <div><h2>Check and improve your writing</h2><p>Paste your text, run the checker, then copy the corrected result.</p></div>
            <div className="ry-toolbar-stats">
              <span className="ry-stat-pill">{inputWordCount} input words</span>
              <span className="ry-stat-pill">{outputWordCount} result words</span>
            </div>
          </div>

          <div className="ry-card">
            <div className="ry-grid">
              {/* Input */}
              <div className="ry-pn">
                <div className="ry-pn-hd"><h2>Text to check</h2><span className="ry-wc">{inputWordCount} words</span></div>
                <textarea value={text} onChange={(e) => { setText(e.target.value); resetResult() }}
                  placeholder="Paste your essay, paragraph, email, or message here..." className="ry-ta" />
                <div className="ry-acts">
                  <button type="button" onClick={handlePaste} className="ry-chip"><Clipboard size={14} />Paste</button>
                  <button type="button" onClick={() => fileInputRef.current?.click()} className="ry-chip"><FileUp size={14} />Upload .txt</button>
                  <input ref={fileInputRef} type="file" accept=".txt" onChange={handleFileUpload} hidden />
                  <button type="button" onClick={handleClear} className="ry-chip clr"><RotateCcw size={14} />Clear</button>
                  <button type="button" onClick={handleGrammar} disabled={loading} className="ry-chip pri">
                    <ClipboardCheck size={15} />{loading ? 'Checking...' : 'Improve Grammar'}
                  </button>
                </div>
              </div>

              {/* Output */}
              <div className="ry-pn">
                <div className="ry-pn-hd"><h2>Corrected result</h2><span className="ry-wc">{outputWordCount} words</span></div>

                {error && <div className="ry-err">{error}</div>}
                {!error && loading && (<div className="ry-empty"><Sparkles size={30} className="ry-pulse" /><h4>Checking your grammar...</h4><p>Please wait while Fluentify improves your text.</p></div>)}
                {!error && !loading && !response && (<div className="ry-empty"><CheckCircle2 size={30} style={{ opacity: 0.4 }} /><h4>Your corrected text will appear here</h4><p>Grammar, clarity, and writing-flow improvements show up after you run the checker.</p></div>)}

                {!error && !loading && response && (
                  <div className="ry-out">
                    <div className="ry-rcard">
                      <div className="ry-rcard-hd">
                        <h4>Original text with grammar highlights</h4>
                        <span className={`ry-rtag ${highlightedMistakeCount > 0 ? 'cnt' : ''}`}>
                          {highlightedMistakeCount > 0 ? `${highlightedMistakeCount} highlighted` : 'No major changes'}
                        </span>
                      </div>
                      <div className="ry-hl-text">
                        {highlightedTokens.map((t) => (
                          <span key={t.id} className={t.changed ? 'ry-hl-wrong' : undefined}>{t.text}</span>
                        ))}
                      </div>
                    </div>

                    <div className="ry-rcard corr">
                      <div className="ry-rcard-hd"><h4>{response.title}</h4><span className="ry-rtag">Corrected version</span></div>
                      <div className="ry-co-text">{outputText}</div>
                    </div>

                    <div className="ry-result-acts">
                      <button type="button" onClick={handleCopy} className={`ry-chip ${copied ? 'ok' : ''}`}><Copy size={14} />{copied ? 'Copied!' : 'Copy result'}</button>
                      <button type="button" onClick={handleClear} className="ry-chip"><RotateCcw size={14} />Clear</button>
                    </div>

                    {response.suggestions?.length > 0 && (
                      <div className="ry-sug"><h3><Sparkles size={12} />Grammar suggestions</h3>
                        <ul>{response.suggestions.slice(0, 5).map((item, i) => <li key={i}>{formatSuggestion(item)}</li>)}</ul>
                      </div>
                    )}
                    <p className="ry-note">{response.note}</p>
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
