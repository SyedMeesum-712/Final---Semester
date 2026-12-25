import "../styles/about.css";

const TEAM = [
  { name: "Syed Meesum Abbas", id: "2026-SE-62" },
  { name: "Meesam Raza", id: "2026-SE-48" },
  { name: "Farzeen Irfan", id: "2026-SE-32" },
  { name: "Rida Sarfraz", id: "2026-SE-98" }
];

export default function About({ onNavigate }) {
  function go(e, target) {
    e.preventDefault();
    onNavigate(target);
  }

  return (
    <>
      <section className="page-banner">
        <div className="container">
          <div className="page-banner-inner">
            <span className="label">Briefing and Personnel</span>
            <h1 className="page-title">About the Investigation</h1>
            <p className="page-subtitle">
              Case overview and the Software Engineering team behind The Last
              Witness.
            </p>
          </div>
        </div>
      </section>

      <div className="section-index">
        <div className="container">
          <div className="section-index-inner">
            <a href="#about-game">01. About the Game</a>
            <a href="#about-team">02. About the Team</a>
            <a href="#how-to-play" onClick={(e) => go(e, "how-to-play")}>
              03. How to Play -&gt;
            </a>
          </div>
        </div>
      </div>

      <section id="about-game" className="dossier-section">
        <div className="container">
          <div className="section-inner">
            <div className="section-head">
              <div>
                <span className="label">Section 01</span>
                <h2 className="section-title">About the Game</h2>
              </div>
              <span className="stamp stamp--brass">9 Planned Cases</span>
            </div>

            <div className="about-game-grid">
              <div className="prose">
                <p>
                  <strong>The Last Witness</strong> is a story-driven detective
                  investigation game built as a Programming Fundamentals final
                  semester project. Players take the role of an investigator
                  working through closed-room mysteries across nine cases.
                </p>
                <p>
                  Instead of guessing blindly, you gather evidence from the crime
                  scene, track every suspect's <strong>trust</strong> and
                  <strong>suspicion</strong> during interrogations, confront them
                  with contradictions, and link clues together on a live detective
                  board.
                </p>
                <p>
                  Originally drafted in Python with JSON storage and now brought
                  to the web using Vite, React, and plain CSS, the game is
                  designed so every case runs directly inside the Case Desk
                  without leaving the browser.
                </p>
              </div>

              <div className="feature-ledger" aria-label="Core Game Systems">
                <div className="feature-ledger-row">
                  <span className="feature-ledger-code">F1</span>
                  <span className="feature-ledger-text">Crime scene inspection and evidence log</span>
                </div>
                <div className="feature-ledger-row">
                  <span className="feature-ledger-code">F2</span>
                  <span className="feature-ledger-text">Suspect interrogation with trust and suspicion</span>
                </div>
                <div className="feature-ledger-row">
                  <span className="feature-ledger-code">F3</span>
                  <span className="feature-ledger-text">Live evidence presentation and confessions</span>
                </div>
                <div className="feature-ledger-row">
                  <span className="feature-ledger-code">F4</span>
                  <span className="feature-ledger-text">Evidence pairing to uncover hidden links</span>
                </div>
                <div className="feature-ledger-row">
                  <span className="feature-ledger-code">F5</span>
                  <span className="feature-ledger-text">Detective board, hint penalties and ranking</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section id="about-team" className="dossier-section">
        <div className="container">
          <div className="section-inner">
            <div className="section-head">
              <div>
                <span className="label">Section 02</span>
                <h2 className="section-title">About the Team</h2>
              </div>
              <span className="stamp">Section B - Fall 2026</span>
            </div>

            <div className="team-meta-bar">
              <div className="team-meta-cell">
                <span className="label">University</span>
                <span className="value">
                  University of Engineering and Technology (UET) Lahore (Main Campus)
                </span>
              </div>
              <div className="team-meta-cell">
                <span className="label">Department</span>
                <span className="value">Institute of Data Science</span>
              </div>
              <div className="team-meta-cell">
                <span className="label">Program and Batch</span>
                <span className="value">Software Engineering | Section B - Fall 2026</span>
              </div>
            </div>

            <div className="team-grid">
              {TEAM.map((member) => (
                <article className="team-card" key={member.id}>
                  <div>
                    <h3 className="team-name">{member.name}</h3>
                    <p className="team-program">Software Engineering | UET Lahore</p>
                  </div>
                  <span className="team-id">{member.id}</span>
                </article>
              ))}
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
