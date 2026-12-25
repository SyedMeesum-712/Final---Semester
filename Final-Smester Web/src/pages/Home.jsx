import "../styles/home.css";

export default function Home({ onNavigate }) {
  function go(e, target) {
    e.preventDefault();
    onNavigate(target);
  }

  return (
    <>
      <section className="hero">
        <div className="container">
          <div className="hero-grid">
            <div className="hero-primary">
              <div className="hero-meta">
                <span className="stamp">Open Dossier</span>
                <span className="file-code">Archive Series // 09 Cases</span>
              </div>

              <h1 className="hero-hook">
                Every room keeps a secret. <em>Every suspect</em> keeps a lie.
              </h1>

              <div className="hero-divider"></div>

              <p className="hero-description">
                A private office. A shattered watch stopped at 9:20 PM. Five people
                with carefully rehearsed alibis. Step behind the yellow tape, pull
                contradictions straight out of testimony, and pin the truth to the
                board before your last accusation runs out.
              </p>

              <div className="hero-actions">
                <a
                  href="#how-to-play"
                  className="btn btn-secondary"
                  onClick={(e) => go(e, "how-to-play")}
                >
                  How to Play
                </a>
                <a
                  href="#game"
                  className="btn btn-primary"
                  onClick={(e) => go(e, "game")}
                >
                  Play Now
                </a>
              </div>
            </div>

            <aside className="hero-aside" aria-label="Case Archive Summary">
              <div className="dossier-block">
                <span className="label">Case Ledger</span>
                <div className="dossier-stat-row">
                  <span>Active Files</span>
                  <span>09 Cases</span>
                </div>
                <div className="dossier-stat-row">
                  <span>Featured File</span>
                  <span>Case 01</span>
                </div>
                <div className="dossier-stat-row">
                  <span>Max Attempts</span>
                  <span>03 Accusations</span>
                </div>
                <div className="dossier-stat-row">
                  <span>Scoring Cap</span>
                  <span>100 Points</span>
                </div>
              </div>

              <div className="dossier-block">
                <p className="dossier-quote">
                  "A good detective never chases the loudest lie. They wait
                  for two quiet facts to disagree."
                </p>
                <span className="dossier-quote-attr">- Case File 01: The Perfect Lie</span>
              </div>
            </aside>
          </div>
        </div>
      </section>

      <section className="home-strip">
        <div className="container">
          <div className="strip-grid">
            <div className="strip-item">
              <div className="strip-num">01 / SCENE</div>
              <h2 className="strip-title">Inspect the Room</h2>
              <p className="strip-text">
                Search desks, security logs, phones, and visitor registers to
                secure physical evidence before questioning begins.
              </p>
            </div>
            <div className="strip-item">
              <div className="strip-num">02 / INTERROGATION</div>
              <h2 className="strip-title">Corner the Suspects</h2>
              <p className="strip-text">
                Press five suspects on their alibis and present evidence face to
                face to shift trust, raise suspicion, and force confessions.
              </p>
            </div>
            <div className="strip-item">
              <div className="strip-num">03 / BOARD</div>
              <h2 className="strip-title">Expose the Motive</h2>
              <p className="strip-text">
                Connect matching clues on your detective board to prove who had
                the motive, the access, and the lie to cover it up.
              </p>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
