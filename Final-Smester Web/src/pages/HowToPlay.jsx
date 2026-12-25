import "../styles/howtoplay.css";

const STEPS = [
  {
    num: "STEP 01",
    points: "+5 PTS / CLUE",
    title: "Investigate the Crime Scene",
    body: "Inspect locations inside the office - such as the Victim's Desk, Security Camera, Broken Watch, Phone, Financial Cabinet, and Visitor Register - to collect physical evidence."
  },
  {
    num: "STEP 02",
    points: "+5 PTS / FIRST Q",
    title: "Interrogate Suspects",
    body: "Question all five suspects on their alibi, relationship to the victim, and statement. Present collected evidence directly to unlock confessions and shift each suspect's trust and suspicion."
  },
  {
    num: "STEP 03",
    points: "CASE LOG",
    title: "Review the Detective Board",
    body: "Check your collected evidence, discovered connections, suspect trust/suspicion scores (0-100), and full interrogation history at any time."
  },
  {
    num: "STEP 04",
    points: "+10 / -5 PTS",
    title: "Connect Evidence",
    body: "Pair two collected pieces of evidence to expose contradictions or motives. Meaningful links earn 10 points; wrong pairings cost 5 points."
  },
  {
    num: "STEP 05",
    points: "-5 PTS / NEW HINT",
    title: "Request Hints",
    body: "If stuck, request a Crime Scene, Suspect, or Evidence Connection hint. Each new hint deducts 5 points from your score; re-reading an unlocked hint is free."
  },
  {
    num: "STEP 06",
    points: "MAX 3 ATTEMPTS",
    title: "Make the Final Accusation",
    body: "Name the culprit, choose the motive, and submit your three strongest pieces of evidence. Wrong culprits cost 20 points; insufficient proof costs 10. Solving the case awards +15 points."
  }
];

const RANKS = [
  { rank: "Master Detective", range: "90 - 100", standing: "Air-tight case closed with minimal errors" },
  { rank: "Elite Investigator", range: "75 - 89", standing: "Strong deduction and evidence linking" },
  { rank: "Senior Detective", range: "60 - 74", standing: "Case solved with solid proof" },
  { rank: "Detective", range: "40 - 59", standing: "Solved after notable hints or penalties" },
  { rank: "Rookie Investigator", range: "0 - 39", standing: "Closed with major gaps or failed attempts" }
];

export default function HowToPlay({ onNavigate }) {
  function go(e, target) {
    e.preventDefault();
    onNavigate(target);
  }

  return (
    <>
      <section className="htp-banner">
        <div className="container">
          <div className="htp-banner-inner">
            <span className="label">Field Manual</span>
            <h1 className="htp-title">How to Play</h1>
            <p className="htp-subtitle">
              Standard investigation procedure, scoring rules, and detective
              ranks for closing cases in The Last Witness.
            </p>
          </div>
        </div>
      </section>

      <section className="htp-section">
        <div className="container">
          <div className="htp-inner">
            <div className="htp-head">
              <div>
                <span className="label">Investigation Protocol</span>
                <h2 className="htp-section-title">Six-Step Procedure</h2>
              </div>
              <span className="stamp stamp--brass">Sample - In Progress</span>
            </div>

            <div className="draft-notice">
              <strong>FIELD MANUAL DRAFT:</strong> This guide reflects the current
              mid-progress build of <em>Case 01: The Perfect Lie</em>. Exact rules
              and final case mechanics will be updated once all cases are complete.
            </div>

            <div className="steps-grid">
              {STEPS.map((step) => (
                <div className="step-card" key={step.num}>
                  <div className="step-header">
                    <span className="step-num">{step.num}</span>
                    <span className="step-points">{step.points}</span>
                  </div>
                  <h3 className="step-title">{step.title}</h3>
                  <p className="step-body">{step.body}</p>
                </div>
              ))}
            </div>

            <span className="label htp-rank-label">Final Detective Ranks (Score 0 - 100)</span>
            <table className="rank-table">
              <thead>
                <tr>
                  <th>Rank</th>
                  <th>Score Range</th>
                  <th>Standing</th>
                </tr>
              </thead>
              <tbody>
                {RANKS.map((item) => (
                  <tr key={item.rank}>
                    <td>{item.rank}</td>
                    <td>{item.range}</td>
                    <td>{item.standing}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            <div className="htp-cta">
              <a
                href="#game"
                className="btn btn-primary"
                onClick={(e) => go(e, "game")}
              >
                Open Case Desk
              </a>
              <a
                href="#home"
                className="btn btn-secondary"
                onClick={(e) => go(e, "home")}
              >
                Back to Home
              </a>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
