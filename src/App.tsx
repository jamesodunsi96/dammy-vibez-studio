
import { useState } from "react";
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
  Star,
  Plus
} from "lucide-react";

type Page = "Home" | "Studio" | "My Songs" | "Downloads" | "Community" | "Subscriptions" | "Admin Panel";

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
          <button className="close-menu" onClick={() => setMobileMenu(false)}><X /></button>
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
          <button onClick={() => setPage("Subscriptions")}>Explore Premium</button>
        </div>

        <div className="sidebar-footer">YOUR VOICE. YOUR MUSIC.</div>
      </aside>

      {mobileMenu && <div className="menu-overlay" onClick={() => setMobileMenu(false)} />}

      <main className="main-area">
        <header className="topbar">
          <button className="menu-button" onClick={() => setMobileMenu(true)}><Menu /></button>
          <div className="breadcrumb">DAMMY VIBES <span>›</span> {page.toUpperCase()}</div>
          <div className="profile">
            <div className="online-dot" />
            <span>ARTIST ACCOUNT</span>
            <div className="avatar">DV</div>
          </div>
        </header>

        <div className="page-content">
          <section className="welcome">
            <div>
              <div className="eyebrow"><Sparkles size={15} /> AI MUSIC PRODUCTION PLATFORM</div>
              <h1>{page === "Home" ? "Create Music Without Limits." : page}</h1>
              <p>Your voice. Your music. Our AI magic.</p>
            </div>
            <div className="welcome-mark"><AudioLines size={55} /></div>
          </section>

          {page === "Home" || page === "Studio" ? (
            <>
              <section className="studio-panel">
                <div className="section-heading">
                  <div>
                    <span className="eyebrow">YOUR CREATIVE SPACE</span>
                    <h2>AI Music Production Studio</h2>
                    <p>Turn your vocals into a complete musical production.</p>
                  </div>
                  <span className="status-pill"><span /> STUDIO READY</span>
                </div>

                <div className="workflow-grid">
                  <button className="workflow-card" onClick={() => setPage("Studio")}>
                    <div className="workflow-icon"><Mic size={27} /></div>
                    <h3>Voice First</h3>
                    <p>Record your vocals. Let AI analyse them and create a matching beat.</p>
                    <span>START WITH VOICE <span>→</span></span>
                  </button>
                  <button className="workflow-card" onClick={() => setPage("Studio")}>
                    <div className="workflow-icon gold"><Music2 size={27} /></div>
                    <h3>Beat First</h3>
                    <p>Create an original instrumental, then record your vocals over it.</p>
                    <span>CREATE A BEAT <span>→</span></span>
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
                  <select value={genre} onChange={(e) => setGenre(e.target.value)}>
                    {["Afrobeats", "Afropop", "Amapiano", "Hip-hop", "R&B", "Gospel", "Dancehall", "Afro-fusion"].map((g) => (
                      <option key={g}>{g}</option>
                    ))}
                  </select>

                  <div className="record-area">
                    <div className="record-circle"><Mic size={32} /></div>
                    <h3>Bring Your Voice to Life</h3>
                    <p>Record your vocals using your phone microphone or upload an existing recording with Premium.</p>
                    <button className="primary-button" onClick={() => setPage("Studio")}><Mic size={18} /> Open Recording Studio</button>
                    <button className="secondary-button" onClick={() => setPage("Subscriptions")}><Upload size={17} /> Upload Audio — Premium</button>
                  </div>

                  <div className="production-note">
                    <Headphones size={17} />
                    <span>Your original voice stays yours. AI enhancement is designed to preserve your vocal identity.</span>
                  </div>
                </div>
              </section>

              <section className="bottom-grid">
                <div className="content-panel">
                  <div className="section-heading">
                    <div><h2>My Productions</h2><p>Your latest studio activity.</p></div>
                    <button className="text-button" onClick={() => setPage("My Songs")}>View all →</button>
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
                  <p>Start creating and explore the studio. Upgrade when you're ready for more.</p>
                  <button onClick={() => setPage("Subscriptions")}>View Plans</button>
                </div>
              </section>
            </>
          ) : (
            <section className="content-panel secondary-page">
              <div className="secondary-icon"><Music2 size={35} /></div>
              <h2>{page}</h2>
              <p>This section is part of the DAMMY VIBES studio. We're building it step by step.</p>
              <button className="primary-button" onClick={() => setPage("Home")}><Home size={17} /> Back to Home</button>
            </section>
          )}

          <footer className="main-footer">
            <span>© 2026 DAMMY VIBES MUSIC PRODUCTION STUDIO</span>
            <span>BUILT FOR ARTISTS <span>✦</span></span>
          </footer>
        </div>
      </main>
    </div>
  );
}
