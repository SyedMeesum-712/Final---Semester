import { useCallback, useEffect, useRef, useState } from "react";
import "../styles/game.css";

const SCENE_IMAGES = {
  menu: "/scenes/menu-bg.jpg",
  "crime-scene": "/scenes/crime-scene-bg.jpg",
  interrogation: "/scenes/interrogation-bg.jpg"
};

function OptionIcon({ name }) {
  switch (name) {
    case "play":
      return <span className="noir-glyph">▷</span>;
    case "refresh":
      return <span className="noir-glyph">↻</span>;
    case "star":
      return <span className="noir-glyph">★</span>;
    case "folder":
    case "file":
      return <span className="noir-glyph">▤</span>;
    case "help":
      return <span className="noir-glyph">?</span>;
    case "search":
      return <span className="noir-glyph">⌕</span>;
    case "user":
      return <span className="noir-glyph">◎</span>;
    case "board":
      return <span className="noir-glyph">▦</span>;
    case "link":
      return <span className="noir-glyph">◈</span>;
    case "gavel":
      return <span className="noir-glyph">!</span>;
    case "save":
      return <span className="noir-glyph">▣</span>;
    case "pin":
      return <span className="noir-glyph">◆</span>;
    case "check":
      return <span className="noir-glyph check">✓</span>;
    case "chat":
      return <span className="noir-glyph">›</span>;
    case "back":
      return <span className="noir-glyph">←</span>;
    case "home":
      return <span className="noir-glyph">⌂</span>;
    default:
      return <span className="noir-glyph">◇</span>;
  }
}

export default function Game({ currentUser }) {
  const windowRef = useRef(null);
  const [sessionId, setSessionId] = useState(() => localStorage.getItem("tlw_session_id") || "");
  const [view, setView] = useState(null);
  const [connectionLost, setConnectionLost] = useState(false);
  const [loading, setLoading] = useState(false);
  const [selectedIds, setSelectedIds] = useState([]);
  const [isFullscreen, setIsFullscreen] = useState(false);

  const username = currentUser ? currentUser.username : null;

  const sendAction = useCallback(
    async (action, value = null, sidOverride = null) => {
      setLoading(true);
      try {
        const res = await fetch("/api/game/action", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            session_id: sidOverride ?? sessionId,
            username,
            action,
            value
          })
        });
        if (!res.ok) {
          throw new Error("Request failed");
        }
        const data = await res.json();
        setConnectionLost(false);
        setView(data);
        setSelectedIds([]);
        if (data.session_id) {
          setSessionId(data.session_id);
          localStorage.setItem("tlw_session_id", data.session_id);
        }
      } catch {
        setConnectionLost(true);
      } finally {
        setLoading(false);
      }
    },
    [sessionId, username]
  );

  useEffect(() => {
    let active = true;
    async function boot() {
      try {
        const statusRes = await fetch("/api/status");
        if (!statusRes.ok) throw new Error("Offline");
        if (active) setConnectionLost(false);
      } catch {
        if (active) setConnectionLost(true);
        return;
      }
      if (active) {
        sendAction("init", null, localStorage.getItem("tlw_session_id") || "");
      }
    }
    boot();
    return () => {
      active = false;
    };
  }, [username]);

  useEffect(() => {
    function onFsChange() {
      setIsFullscreen(Boolean(document.fullscreenElement));
    }
    document.addEventListener("fullscreenchange", onFsChange);
    return () => document.removeEventListener("fullscreenchange", onFsChange);
  }, []);

  async function toggleFullscreen() {
    const el = windowRef.current;
    if (!el) return;
    try {
      if (document.fullscreenElement) {
        await document.exitFullscreen();
        setIsFullscreen(false);
      } else if (el.requestFullscreen) {
        await el.requestFullscreen();
        setIsFullscreen(true);
      } else {
        setIsFullscreen((prev) => !prev);
      }
    } catch {
      setIsFullscreen((prev) => !prev);
    }
  }

  function toggleMulti(id) {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  }

  const sceneKey = view?.scene_bg || "menu";
  const bgUrl = SCENE_IMAGES[sceneKey] || SCENE_IMAGES.menu;
  const isMainMenu = !view || view.screen === "main_menu";
  const navOptions = view?.nav_options || [];
  const hasSplitNav = navOptions.length > 0;

  return (
    <section className="noir-shell">
      <div
        ref={windowRef}
        className={isFullscreen ? "noir-window is-fullscreen" : "noir-window"}
        style={{ backgroundImage: `url("${bgUrl}")` }}
      >
        <div className="noir-scrim" />

        <div className="noir-topbar">
          <div className="noir-topbar-left">
            <span className="noir-diamond">◇</span>
            <span className="noir-brand-txt">CRIMINAL INVESTIGATION BUREAU</span>
          </div>

          <div className="noir-topbar-right">
            {view?.metrics && (
              <div className="noir-topbar-metrics" aria-label="Case Stats">
                <span className="noir-tm-case">{view.metrics.case_title}</span>
                <span>{view.metrics.score}/100</span>
                <span>{view.metrics.evidence}/{view.metrics.total_evidence} CLUES</span>
                <span className="noir-crimson">{view.metrics.attempts} LEFT</span>
              </div>
            )}

            <button
              type="button"
              className="noir-fs-btn"
              onClick={toggleFullscreen}
              title={isFullscreen ? "Exit Fullscreen" : "Fullscreen"}
            >
              {isFullscreen ? "EXIT" : "⛶ FULL"}
            </button>
          </div>
        </div>

        <div className="noir-stage">
          {isMainMenu ? (
            <header className="noir-hero">
              <div className="noir-hero-split">
                <div className="noir-hero-left">
                  <h1 className="noir-wordmark">
                    <span className="noir-word-light">THE LAST</span>
                    <span className="noir-word-red">WITNESS</span>
                  </h1>
                  <p className="noir-sub">THE TRUTH IS NEVER SILENT</p>
                </div>

                <div className="noir-hero-right">
                  <p className="noir-eyebrow">A MYSTERY AWAITS YOU</p>
                  <div className="noir-tagline">
                    <span>Every room keeps a secret.</span>
                    <span>Every suspect keeps a lie.</span>
                  </div>
                </div>
              </div>

              <div className="noir-menu-divider">
                <span>— MAIN MENU —</span>
              </div>
            </header>
          ) : (
            <header className="noir-screen-head">
              <p className="noir-eyebrow">{view.badge}</p>
              <h1 className="noir-screen-title">{view.title}</h1>
              {view.subtitle && <p className="noir-screen-sub">{view.subtitle}</p>}
            </header>
          )}

          {view?.message && (
            <div className={`noir-alert ${view.message_type || "info"}`}>
              {view.message.split("\n").map((line, i) => (
                <p key={i}>{line}</p>
              ))}
            </div>
          )}

          <div className="noir-scroll">
            <div className={hasSplitNav ? "noir-split" : "noir-single"}>
              {hasSplitNav && (
                <aside className="noir-nav-col" aria-label="Case Navigation">
                  {navOptions.map((opt) => (
                    <button
                      key={`nav-${opt.id}`}
                      type="button"
                      className="noir-nav-btn"
                      disabled={loading}
                      onClick={() => sendAction(opt.id, opt.value ?? null)}
                    >
                      <OptionIcon name={opt.icon} />
                      <span>{opt.label}</span>
                    </button>
                  ))}
                </aside>
              )}

              <div className="noir-main-col">
                {view?.text && view.text.length > 0 && (
                  <div className="noir-readout" aria-live="polite">
                    {view.text.map((line, idx) => (
                      <p key={idx} className={line === "" ? "noir-gap" : "noir-line"}>
                        {line}
                      </p>
                    ))}
                  </div>
                )}

                {view?.multi_select && (
                  <div className="noir-multi">
                    <div className="noir-multi-list">
                      {view.multi_select.items.map((item) => {
                        const checked = selectedIds.includes(item.id);
                        return (
                          <button
                            key={item.id}
                            type="button"
                            className={checked ? "noir-check-row checked" : "noir-check-row"}
                            onClick={() => toggleMulti(item.id)}
                            disabled={loading}
                          >
                            <span className="noir-box">{checked ? "✓" : ""}</span>
                            <span className="noir-check-text">{item.label}</span>
                          </button>
                        );
                      })}
                    </div>
                    <button
                      type="button"
                      className="noir-btn primary"
                      disabled={loading || selectedIds.length < (view.multi_select.min || 1)}
                      onClick={() => sendAction(view.multi_select.action, selectedIds)}
                    >
                      <span className="noir-btn-left">
                        <span className="noir-glyph">◈</span>
                        <span>{view.multi_select.button_label}</span>
                      </span>
                      <span className="noir-btn-idx">{selectedIds.length} SEL</span>
                    </button>
                  </div>
                )}

                {view?.options && view.options.length > 0 && (
                  <nav className="noir-menu" aria-label="Game Menu">
                    {view.options.map((opt) => (
                      <button
                        key={`${opt.id}-${opt.value ?? opt.label}`}
                        type="button"
                        className={opt.primary ? "noir-btn primary" : "noir-btn"}
                        disabled={loading}
                        onClick={() => sendAction(opt.id, opt.value ?? null)}
                      >
                        <span className="noir-btn-left">
                          <OptionIcon name={opt.icon} />
                          <span className="noir-btn-label">
                            <span>{opt.label}</span>
                            {opt.meta && <small className="noir-btn-meta">{opt.meta}</small>}
                          </span>
                        </span>
                      </button>
                    ))}
                  </nav>
                )}
              </div>
            </div>
          </div>

          <div className="noir-bottombar">
            <span>{currentUser ? currentUser.username : "Please login to use Save game feature."}</span>
          </div>
        </div>

        {connectionLost && (
          <div className="noir-modal-backdrop" role="dialog" aria-modal="true">
            <div className="noir-modal">
              <span className="noir-modal-tag">OFFLINE</span>
              <h2>Connection lost to server</h2>
              <p>Please check your connection and try again.</p>
              <button
                type="button"
                className="noir-modal-retry"
                disabled={loading}
                onClick={() => sendAction("init", null, localStorage.getItem("tlw_session_id") || "")}
              >
                {loading ? "RETRYING..." : "RETRY"}
              </button>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
