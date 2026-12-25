export default function Navbar({ page, onNavigate, currentUser, onOpenAuth }) {
  function handleClick(e, target) {
    e.preventDefault();
    onNavigate(target);
  }

  return (
    <header className="site-header">
      <nav className="nav-inner" aria-label="Main Navigation">
        <div className="nav-left">
          <a
            href="#home"
            className="brand"
            onClick={(e) => handleClick(e, "home")}
          >
            The Last Witness
          </a>
          <ul className="nav-links">
            <li>
              <a
                href="#home"
                className={page === "home" ? "active" : ""}
                onClick={(e) => handleClick(e, "home")}
              >
                Home
              </a>
            </li>
            <li>
              <a
                href="#about"
                className={page === "about" ? "active" : ""}
                onClick={(e) => handleClick(e, "about")}
              >
                About
              </a>
            </li>
            <li>
              <a
                href="#how-to-play"
                className={page === "how-to-play" ? "active" : ""}
                onClick={(e) => handleClick(e, "how-to-play")}
              >
                How to Play
              </a>
            </li>
            <li>
              <a
                href="#game"
                className={page === "game" ? "active" : ""}
                onClick={(e) => handleClick(e, "game")}
              >
                Game
              </a>
            </li>
          </ul>
        </div>

        <button
          type="button"
          id="nav-auth-btn"
          className={currentUser ? "nav-auth-btn is-logged-in" : "nav-auth-btn"}
          onClick={onOpenAuth}
        >
          {currentUser ? currentUser.username : "Sign Up"}
        </button>
      </nav>
    </header>
  );
}
