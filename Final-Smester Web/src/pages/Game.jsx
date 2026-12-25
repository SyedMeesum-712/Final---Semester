import { useState } from "react";
import "../styles/game.css";

const ACTIONS = [
  { id: "scene", idx: "01", label: "Investigate Crime Scene" },
  { id: "interrogate", idx: "02", label: "Interrogate Suspects" },
  { id: "board", idx: "03", label: "Detective Board" },
  { id: "connect", idx: "04", label: "Connect Evidence" },
  { id: "accusation", idx: "05", label: "Final Accusation" },
  { id: "hint", idx: "06", label: "Request Hint" }
];

const SUSPECTS = [
  { num: "S-01", name: "Evelyn", role: "Business partner" },
  { num: "S-02", name: "Marcus", role: "Employee" },
  { num: "S-03", name: "Sophia", role: "Former partner" },
  { num: "S-04", name: "Daniel Cross", role: "Financial advisor" },
  { num: "S-05", name: "Nathan", role: "Younger brother" }
];

export default function Game({ onNavigate, currentUser }) {
  const [activeAction, setActiveAction] = useState("scene");

  function go(e, target) {
    e.preventDefault();
    onNavigate(target);
  }

  return (
    <section className="case-desk">
      <div className="container">
        <div className="case-desk-inner">
          <div className="case-topbar">
            <div className="case-title-block">
              <span className="label">
                File No. LW-01 | {currentUser ? currentUser.username : "Guest Desk"}
              </span>
              <h1 className="case-heading">Case 01: The Perfect Lie</h1>
            </div>

            <div className="case-metrics">
              <div className="metric-item">
                <span className="label">Score</span>
                <span className="metric-val" id="game-score">0 / 100</span>
              </div>
              <div className="metric-item">
                <span className="label">Evidence</span>
                <span className="metric-val" id="game-evidence-count">0 / 9</span>
              </div>
              <div className="metric-item">
                <span className="label">Attempts Left</span>
                <span className="metric-val" id="game-attempts">3</span>
              </div>
            </div>
          </div>

          <div className="case-layout">
            <aside className="case-sidebar" aria-label="Investigation Actions">
              <div className="sidebar-label">Investigation Menu</div>
              <div className="action-list">
                {ACTIONS.map((action) => (
                  <button
                    key={action.id}
                    type="button"
                    className={activeAction === action.id ? "action-btn active" : "action-btn"}
                    onClick={() => setActiveAction(action.id)}
                  >
                    <span className="idx">{action.idx}</span> {action.label}
                  </button>
                ))}
              </div>
            </aside>

            <section className="case-stage" id="game-stage" aria-live="polite">
              <div className="stage-brief">
                <span className="stamp">Case Briefing</span>
                <h2>A businessman has been found dead inside his private office.</h2>
                <p>
                  Five suspects. Multiple hidden motives. Someone is lying.
                  Your mission is to uncover the truth before closing the file.
                </p>
                <p>
                  This Case Desk is wired for the upcoming case engine. Once
                  connected, selecting any command on the left will update this
                  stage live with crime scene locations, suspect interrogations,
                  your detective board, and final accusation.
                </p>

                <div className="suspect-strip" aria-label="Suspect Roster">
                  {SUSPECTS.map((suspect) => (
                    <div className="suspect-slot" key={suspect.num}>
                      <div className="s-num">{suspect.num}</div>
                      <div className="s-name">{suspect.name}</div>
                      <div className="s-role">{suspect.role}</div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="stage-footer-bar">
                <span>STATUS: AWAITING CASE ENGINE ({activeAction.toUpperCase()})</span>
                <a
                  href="#how-to-play"
                  className="btn btn-secondary"
                  onClick={(e) => go(e, "how-to-play")}
                >
                  Read How to Play
                </a>
              </div>
            </section>
          </div>
        </div>
      </div>
    </section>
  );
}
