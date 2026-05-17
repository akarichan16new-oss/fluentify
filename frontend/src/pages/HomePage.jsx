import { Link } from 'react-router-dom'
import {
  ArrowRight,
  CheckCircle2,
  FileText,
  Lock,
  ScanLine,
  ShieldCheck,
  Sliders,
  Sparkles,
  Wand2,
  Zap,
} from 'lucide-react'

import Navbar from '../components/Navbar'

const features = [
  { icon: Wand2, title: 'AI Text Humanizer', body: 'Rewrite stiff, formulaic output into prose that sounds natural and clear — without losing meaning.' },
  { icon: ShieldCheck, title: 'AI Detection', body: 'Estimate whether a passage shows patterns commonly linked with AI generation. Results are guidance, not final proof.' },
  { icon: Sliders, title: 'Tone Adjustment', body: 'Switch between Natural, Academic, Professional, Friendly, or Simple writing styles.' },
  { icon: FileText, title: 'Clearer Writing', body: 'Trim filler, sharpen sentences, and make your message easier to understand.' },
  { icon: Zap, title: 'Fast Results', body: 'Paste your text, choose a tool, and get a useful result quickly without a complicated setup.' },
  { icon: Lock, title: 'Secure & Simple', body: 'Your app handles text carefully and avoids storing user input unless clearly explained.' },
]

const whyList = [
  { bold: 'Simple by design.', rest: ' Paste, pick a tone, and review the result.' },
  { bold: 'Fast writing support.', rest: ' Improve text quickly for study, work, or online content.' },
  { bold: 'Useful for everyone.', rest: ' Students, writers, bloggers, marketers, and product teams.' },
  { bold: 'Honest results.', rest: ' AI detection is treated as an estimate, not final proof.' },
]

const S = `
.ry-home {
  --bg: #09090B; --bg2: #111114;
  --sf: rgba(255,255,255,0.04); --sf2: rgba(255,255,255,0.06);
  --bd: rgba(255,255,255,0.08); --bd2: rgba(255,255,255,0.14);
  --tx: #F4F4F5; --tx2: rgba(255,255,255,0.65); --tx3: rgba(255,255,255,0.38);
  --ac: #10B981; --ac2: #34D399; --vi: #8B5CF6; --vi2: #A78BFA;
  --df: 'Outfit',system-ui,sans-serif;
  --bf: 'DM Sans',system-ui,sans-serif;
  --mf: 'JetBrains Mono',ui-monospace,monospace;
  min-height:100vh; background:var(--bg); color:var(--tx);
  font-family:var(--bf); position:relative; overflow-x:hidden;
}
.ry-glow{position:fixed;inset:0;pointer-events:none;z-index:0;
  background:radial-gradient(ellipse 55% 45% at 50% 0%,rgba(16,185,129,.13),transparent 70%),
  radial-gradient(ellipse 40% 40% at 18% 65%,rgba(139,92,246,.06),transparent 60%),
  radial-gradient(ellipse 40% 35% at 85% 70%,rgba(16,185,129,.05),transparent 60%);}
.ry-w{max-width:1200px;margin:0 auto;padding:0 28px;position:relative;z-index:1;}

/* HERO */
.ry-hero{padding:80px 0 96px;text-align:center;}
.ry-badge{display:inline-flex;align-items:center;gap:8px;padding:5px 16px 5px 6px;
  background:var(--sf);border:1px solid var(--bd);border-radius:999px;
  font-size:12.5px;font-weight:500;color:var(--tx2);margin-bottom:28px;}
.ry-badge-dot{display:inline-flex;padding:3px 10px;
  background:linear-gradient(135deg,var(--ac),#059669);color:#fff;border-radius:999px;
  font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;}
.ry-hero h1{font-family:var(--df);font-weight:800;
  font-size:clamp(2.6rem,6.5vw,5rem);line-height:1.04;letter-spacing:-.035em;
  margin:0 auto 22px;max-width:900px;}
.ry-hero h1 em{font-style:normal;
  background:linear-gradient(135deg,var(--ac),var(--ac2),var(--vi2));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;}
.ry-hero-lead{font-size:17.5px;line-height:1.65;color:var(--tx2);margin:0 auto 36px;max-width:640px;}
.ry-hero-actions{display:inline-flex;gap:12px;flex-wrap:wrap;justify-content:center;margin-bottom:48px;}

/* Buttons */
.ry-btn{display:inline-flex;align-items:center;gap:8px;padding:13px 24px;
  font-family:inherit;font-size:14.5px;font-weight:600;text-decoration:none;
  border-radius:12px;border:1px solid transparent;cursor:pointer;transition:all .22s;white-space:nowrap;}
.ry-btn-p{background:linear-gradient(135deg,#10B981,#059669);color:#fff;
  box-shadow:0 0 30px rgba(16,185,129,.3),0 4px 14px rgba(0,0,0,.3);}
.ry-btn-p:hover{box-shadow:0 0 40px rgba(16,185,129,.45),0 6px 20px rgba(0,0,0,.35);transform:translateY(-1px);}
.ry-btn-g{background:var(--sf);color:var(--tx);border-color:var(--bd);}
.ry-btn-g:hover{background:var(--sf2);border-color:var(--bd2);}
.ry-btn-light{background:var(--tx);color:var(--bg);}
.ry-btn-light:hover{opacity:.9;transform:translateY(-1px);}

/* Stats row */
.ry-sr{display:inline-flex;border:1px solid var(--bd);border-radius:14px;background:var(--sf);overflow:hidden;margin-bottom:64px;}
.ry-si{padding:18px 32px;text-align:center;border-right:1px solid var(--bd);}
.ry-si:last-child{border-right:none;}
.ry-si strong{display:block;font-family:var(--df);font-weight:800;font-size:24px;letter-spacing:-.02em;
  background:linear-gradient(135deg,var(--ac),var(--ac2));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;margin-bottom:2px;}
.ry-si span{font-size:12.5px;color:var(--tx3);}

/* Demo */
.ry-demo{max-width:900px;margin:0 auto;background:var(--sf);border:1px solid var(--bd);border-radius:20px;
  overflow:hidden;box-shadow:0 25px 60px -20px rgba(0,0,0,.5);position:relative;}
.ry-demo-hd{display:flex;align-items:center;gap:10px;padding:14px 20px;border-bottom:1px solid var(--bd);}
.ry-demo-dots{display:flex;gap:6px;}
.ry-demo-dots span{width:10px;height:10px;border-radius:50%;background:rgba(255,255,255,.1);}
.ry-demo-dots span:nth-child(1){background:#EF4444;opacity:.7;}
.ry-demo-dots span:nth-child(2){background:#F59E0B;opacity:.7;}
.ry-demo-dots span:nth-child(3){background:#10B981;opacity:.7;}
.ry-demo-lbl{flex:1;text-align:center;font-family:var(--mf);font-size:11.5px;color:var(--tx3);letter-spacing:.04em;}
.ry-demo-bd{display:grid;grid-template-columns:1fr 1fr;}
.ry-demo-pn{padding:24px;}
.ry-demo-pn+.ry-demo-pn{border-left:1px solid var(--bd);background:rgba(16,185,129,.02);}
.ry-demo-tag{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:6px;
  font-family:var(--mf);font-size:10.5px;font-weight:600;text-transform:uppercase;letter-spacing:.08em;margin-bottom:14px;}
.ry-demo-tag.ai{background:rgba(239,68,68,.12);color:#F87171;}
.ry-demo-tag.hu{background:rgba(16,185,129,.12);color:var(--ac2);}
.ry-demo-pn p{font-size:14.5px;line-height:1.65;color:var(--tx2);margin:0;}
.ry-demo-pn+.ry-demo-pn p{color:var(--tx);}
.ry-demo-ft{display:flex;gap:8px;padding:12px 20px;border-top:1px solid var(--bd);}
.ry-demo-chip{display:inline-flex;align-items:center;gap:5px;padding:5px 12px;font-size:11.5px;font-weight:600;
  border-radius:999px;background:rgba(16,185,129,.1);color:var(--ac2);border:1px solid rgba(16,185,129,.2);}

/* FEATURES */
.ry-feat{padding:96px 0;position:relative;}
.ry-feat::before{content:'';position:absolute;top:0;left:50%;transform:translateX(-50%);width:60%;height:1px;
  background:linear-gradient(90deg,transparent,var(--bd),transparent);}
.ry-sh{text-align:center;max-width:640px;margin:0 auto 56px;}
.ry-sh .ry-k{display:inline-block;font-family:var(--mf);font-size:11.5px;font-weight:500;
  text-transform:uppercase;letter-spacing:.14em;color:var(--ac);margin-bottom:14px;}
.ry-sh h2{font-family:var(--df);font-weight:700;font-size:clamp(1.8rem,4vw,2.6rem);line-height:1.12;
  letter-spacing:-.025em;margin:0 0 14px;color:var(--tx);}
.ry-sh h2 em{font-style:normal;background:linear-gradient(135deg,var(--ac),var(--ac2));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;}
.ry-sh p{font-size:16px;line-height:1.6;color:var(--tx2);margin:0;}
.ry-fg{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;}
.ry-fc{padding:28px 26px;background:var(--sf);border:1px solid var(--bd);border-radius:16px;
  transition:border-color .25s,background .25s,transform .25s;}
.ry-fc:hover{border-color:var(--bd2);background:var(--sf2);transform:translateY(-2px);}
.ry-fi{display:grid;place-items:center;width:42px;height:42px;border-radius:10px;
  background:rgba(16,185,129,.1);color:var(--ac);margin-bottom:18px;border:1px solid rgba(16,185,129,.15);}
.ry-fc h3{font-family:var(--df);font-weight:600;font-size:17px;margin:0 0 8px;letter-spacing:-.01em;}
.ry-fc p{font-size:14px;line-height:1.55;color:var(--tx2);margin:0;}

/* WHY */
.ry-why{padding:96px 0;}
.ry-wg{display:grid;grid-template-columns:1.1fr 1fr;gap:64px;align-items:center;}
.ry-why h2{font-family:var(--df);font-weight:700;font-size:clamp(1.8rem,4vw,2.6rem);line-height:1.12;
  letter-spacing:-.025em;margin:8px 0 16px;}
.ry-why h2 em{font-style:normal;background:linear-gradient(135deg,var(--ac),var(--ac2));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;}
.ry-wl{font-size:16px;line-height:1.65;color:var(--tx2);margin:0 0 28px;max-width:480px;}
.ry-ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:16px;}
.ry-ul li{display:flex;align-items:flex-start;gap:12px;font-size:14.5px;line-height:1.55;color:var(--tx2);}
.ry-ul li b{color:var(--tx);font-weight:600;}
.ry-tk{display:grid;place-items:center;flex-shrink:0;width:22px;height:22px;border-radius:6px;
  background:rgba(16,185,129,.12);color:var(--ac);margin-top:1px;}
.ry-sg{display:grid;grid-template-columns:1fr 1fr;gap:14px;}
.ry-sc{padding:28px 24px;background:var(--sf);border:1px solid var(--bd);border-radius:16px;}
.ry-sc.ga{background:linear-gradient(135deg,rgba(16,185,129,.12),rgba(16,185,129,.04));border-color:rgba(16,185,129,.2);}
.ry-sc.gv{background:linear-gradient(135deg,rgba(139,92,246,.1),rgba(139,92,246,.03));border-color:rgba(139,92,246,.2);}
.ry-sc strong{display:block;font-family:var(--df);font-weight:800;font-size:clamp(2rem,3.5vw,2.8rem);
  line-height:1;letter-spacing:-.03em;margin-bottom:6px;}
.ry-sc.ga strong{background:linear-gradient(135deg,var(--ac),var(--ac2));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;}
.ry-sc.gv strong{background:linear-gradient(135deg,var(--vi),var(--vi2));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;}
.ry-sc span{font-size:13px;color:var(--tx3);}

/* CTA */
.ry-cta{padding:96px 0;}
.ry-cc{position:relative;padding:64px 56px;border-radius:24px;text-align:center;overflow:hidden;
  background:var(--bg2);border:1px solid var(--bd);}
.ry-cc::before{content:'';position:absolute;inset:0;
  background:radial-gradient(ellipse 50% 60% at 50% 0%,rgba(16,185,129,.15),transparent 60%),
  radial-gradient(ellipse 40% 50% at 80% 100%,rgba(139,92,246,.08),transparent 50%);pointer-events:none;}
.ry-cc>*{position:relative;z-index:1;}
.ry-cc h2{font-family:var(--df);font-weight:700;font-size:clamp(2rem,4vw,3rem);line-height:1.08;
  letter-spacing:-.025em;margin:0 auto 14px;max-width:640px;}
.ry-cc h2 em{font-style:normal;background:linear-gradient(135deg,var(--ac),var(--ac2));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;}
.ry-cc p{font-size:16px;line-height:1.6;color:var(--tx2);margin:0 auto 32px;max-width:520px;}
.ry-ca{display:inline-flex;gap:12px;flex-wrap:wrap;justify-content:center;}

/* FOOTER */
.ry-ft{padding:56px 0 28px;border-top:1px solid var(--bd);}
.ry-ftg{display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr;gap:40px;margin-bottom:40px;}
.ry-ftb{display:flex;flex-direction:column;gap:14px;}
.ry-ft p{font-size:14px;line-height:1.55;color:var(--tx3);max-width:260px;margin:0;}
.ry-ftc h4{font-family:var(--mf);font-size:10.5px;font-weight:500;text-transform:uppercase;
  letter-spacing:.14em;color:var(--tx3);margin:0 0 16px;}
.ry-ftc ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px;}
.ry-ftc a{font-size:14px;color:var(--tx2);text-decoration:none;transition:color .2s;}
.ry-ftc a:hover{color:var(--ac);}
.ry-ftbot{padding-top:20px;border-top:1px solid var(--bd);font-size:12px;color:var(--tx3);text-align:center;}

/* Anim */
.ry-f{opacity:0;transform:translateY(16px);animation:ryU .65s cubic-bezier(.2,.8,.2,1) forwards;}
.ry-d1{animation-delay:.05s;}.ry-d2{animation-delay:.12s;}.ry-d3{animation-delay:.2s;}
.ry-d4{animation-delay:.3s;}.ry-d5{animation-delay:.4s;}.ry-d6{animation-delay:.5s;}
@keyframes ryU{to{opacity:1;transform:translateY(0);}}

/* Brand inline */
.ry-fb-brand{display:inline-flex;align-items:center;gap:9px;text-decoration:none;color:var(--tx);}
.ry-fb-mark{display:grid;place-items:center;width:30px;height:30px;border-radius:8px;
  background:linear-gradient(135deg,#10B981,#059669);color:#fff;}
.ry-fb-name{font-family:var(--df);font-size:17px;font-weight:700;letter-spacing:-.02em;}
.ry-fb-name b{background:linear-gradient(135deg,#10B981,#34D399);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;font-weight:700;}

/* Responsive */
@media(max-width:1024px){.ry-fg{grid-template-columns:repeat(2,1fr);}.ry-wg{grid-template-columns:1fr;gap:48px;}.ry-ftg{grid-template-columns:1fr 1fr;gap:32px;}}
@media(max-width:680px){.ry-w{padding:0 18px;}.ry-hero{padding:48px 0 64px;}.ry-feat,.ry-why,.ry-cta{padding:64px 0;}
  .ry-fg{grid-template-columns:1fr;}.ry-sr{flex-direction:column;width:100%;}
  .ry-si{border-right:none;border-bottom:1px solid var(--bd);}.ry-si:last-child{border-bottom:none;}
  .ry-demo-bd{grid-template-columns:1fr;}.ry-demo-pn+.ry-demo-pn{border-left:none;border-top:1px solid var(--bd);}
  .ry-sg{grid-template-columns:1fr;}.ry-cc{padding:40px 24px;}.ry-ftg{grid-template-columns:1fr;gap:24px;}}
`

export default function HomePage() {
  return (
    <main className="ry-home">
      <style>{S}</style>
      <div className="ry-glow" aria-hidden="true" />
      <Navbar />

      {/* HERO */}
      <section className="ry-hero" id="top">
        <div className="ry-w">
          <div className="ry-f ry-d1">
            <span className="ry-badge">
              <span className="ry-badge-dot">New</span>
              AI Writing &amp; Detection · v2.6
            </span>
          </div>

          <h1 className="ry-f ry-d2">
            Humanize <em>AI Text</em><br />with clarity and confidence.
          </h1>

          <p className="ry-hero-lead ry-f ry-d3">
            Fluentify helps you transform robotic, generic text into natural,
            readable, and human-friendly writing. Built for students, writers,
            marketers, and teams who care how they sound.
          </p>

          <div className="ry-hero-actions ry-f ry-d4">
            <Link to="/humanizer" className="ry-btn ry-btn-p"><Wand2 size={17} />Start Humanizing</Link>
            <Link to="/detector" className="ry-btn ry-btn-g"><ShieldCheck size={17} />Try AI Detector</Link>
          </div>

          <div className="ry-f ry-d5">
            <div className="ry-sr">
              <div className="ry-si"><strong>12,000+</strong><span>Writers</span></div>
              <div className="ry-si"><strong>1.8s</strong><span>Avg. Rewrite</span></div>
              <div className="ry-si"><strong>5</strong><span>Tone Styles</span></div>
            </div>
          </div>

          <div className="ry-f ry-d6">
            <div className="ry-demo">
              <div className="ry-demo-hd">
                <div className="ry-demo-dots"><span /><span /><span /></div>
                <span className="ry-demo-lbl">Fluentify · Live Preview</span>
                <div style={{ width: 30 }} />
              </div>
              <div className="ry-demo-bd">
                <div className="ry-demo-pn">
                  <span className="ry-demo-tag ai">100% AI</span>
                  <p>Furthermore, it is important to note that artificial intelligence has significantly enhanced various aspects of modern communication.</p>
                </div>
                <div className="ry-demo-pn">
                  <span className="ry-demo-tag hu">Humanized</span>
                  <p>AI has changed how we communicate. It helps make writing clearer, smoother, and easier to understand.</p>
                </div>
              </div>
              <div className="ry-demo-ft">
                <span className="ry-demo-chip"><CheckCircle2 size={13} />Natural tone</span>
                <span className="ry-demo-chip"><Zap size={13} />Clearer writing</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* FEATURES */}
      <section className="ry-feat" id="features">
        <div className="ry-w">
          <div className="ry-sh">
            <span className="ry-k">Capabilities</span>
            <h2>Everything you need to <em>sound human</em>.</h2>
            <p>Six focused tools, one elegant workspace. Fluentify is designed to help you write better — not just faster.</p>
          </div>
          <div className="ry-fg">
            {features.map((item) => {
              const Icon = item.icon
              return (
                <article key={item.title} className="ry-fc">
                  <div className="ry-fi"><Icon size={20} /></div>
                  <h3>{item.title}</h3>
                  <p>{item.body}</p>
                </article>
              )
            })}
          </div>
        </div>
      </section>

      {/* WHY */}
      <section className="ry-why">
        <div className="ry-w">
          <div className="ry-wg">
            <div>
              <span className="ry-k" style={{ display:'inline-block',fontFamily:"var(--mf)",fontSize:'11.5px',fontWeight:500,textTransform:'uppercase',letterSpacing:'.14em',color:'var(--ac)',marginBottom:14 }}>Why Fluentify</span>
              <h2>Built for people who <em>care how they sound</em>.</h2>
              <p className="ry-wl">Whether you are a student polishing an essay, a writer drafting a post, or a marketer preparing copy, Fluentify gives you a quiet, fast, and beautiful workspace to improve your words.</p>
              <ul className="ry-ul">
                {whyList.map((item, i) => (
                  <li key={i}><span className="ry-tk"><CheckCircle2 size={12} /></span><span><b>{item.bold}</b>{item.rest}</span></li>
                ))}
              </ul>
            </div>
            <div className="ry-sg">
              <div className="ry-sc ga"><strong>12k+</strong><span>writers using Fluentify weekly</span></div>
              <div className="ry-sc"><strong>1.8s</strong><span>average rewrite time</span></div>
              <div className="ry-sc"><strong>5</strong><span>tones, one workspace</span></div>
              <div className="ry-sc gv"><strong>0</strong><span>false bypass promises</span></div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="ry-cta">
        <div className="ry-w">
          <div className="ry-cc">
            <h2>Make every sentence <em>sound like you</em>.</h2>
            <p>Get started with the Humanizer, analyse your writing, or use the Grammar Checker for cleaner, corrected writing.</p>
            <div className="ry-ca">
              <Link to="/humanizer" className="ry-btn ry-btn-p">Start Humanizing<ArrowRight size={15} /></Link>
              <Link to="/detector" className="ry-btn ry-btn-g"><ScanLine size={15} />Try the Detector</Link>
            </div>
          </div>
        </div>
      </section>

      {/* FOOTER */}
      <footer className="ry-ft">
        <div className="ry-w">
          <div className="ry-ftg">
            <div className="ry-ftb">
              <Link to="/" className="ry-fb-brand">
                <span className="ry-fb-mark"><Sparkles size={15} /></span>
                <span className="ry-fb-name">Fluentify</span>
              </Link>
              <p>A quiet, fast workspace for humanizing AI text and checking how human your writing sounds. Built for clarity.</p>
            </div>
            <div className="ry-ftc"><h4>Product</h4><ul>
              <li><Link to="/humanizer">Humanizer</Link></li>
              <li><Link to="/detector">Detector</Link></li>
              <li><Link to="/grammar-checker">Grammar Checker</Link></li>
              <li><a href="#features">Features</a></li>
            </ul></div>
            <div className="ry-ftc"><h4>Company</h4><ul>
              <li><a href="#">About</a></li><li><a href="#">Changelog</a></li>
              <li><a href="#">Blog</a></li><li><a href="#">Contact</a></li>
            </ul></div>
            <div className="ry-ftc"><h4>Legal</h4><ul>
              <li><a href="#">Privacy</a></li><li><a href="#">Terms</a></li>
              <li><a href="#">Security</a></li><li><a href="#">Cookies</a></li>
            </ul></div>
          </div>
          <div className="ry-ftbot">© 2026 Fluentify · Crafted with care.</div>
        </div>
      </footer>
    </main>
  )
}
