export default function Footer({ page, onNavigate }) {
  function handleClick(e, target) {
    e.preventDefault();
    onNavigate(target);
  }

  return (
    <footer className="site-footer">
      <div className="container footer-inner">
        {page === "game" ? (
          <>
            <span>The Last Witness - Case Desk</span>
            <a href="#home" onClick={(e) => handleClick(e, "home")}>
              &lt;- Back to Home
            </a>
          </>
        ) : page === "about" || page === "how-to-play" ? (
          <>
            <span>The Last Witness - PF Final Semester Project</span>
            <a href="#game" onClick={(e) => handleClick(e, "game")}>
              Proceed to Case Desk -&gt;
            </a>
          </>
        ) : (
          <>
            <span>The Last Witness - PF Final Semester Project</span>
            <span>UET Lahore (Main Campus) | Section B - Fall 2026</span>
          </>
        )}
      </div>
    </footer>
  );
}
