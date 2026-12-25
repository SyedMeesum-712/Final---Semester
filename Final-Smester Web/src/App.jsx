import { useEffect, useState } from "react";
import Navbar from "./components/Navbar.jsx";
import Footer from "./components/Footer.jsx";
import AuthModal from "./components/AuthModal.jsx";
import Home from "./pages/Home.jsx";
import About from "./pages/About.jsx";
import HowToPlay from "./pages/HowToPlay.jsx";
import Game from "./pages/Game.jsx";

const VALID_PAGES = ["home", "about", "how-to-play", "game"];

function getPageFromHash() {
  const hash = window.location.hash.replace("#", "").trim().toLowerCase();
  return VALID_PAGES.includes(hash) ? hash : "home";
}

function readStoredUser() {
  try {
    const raw = localStorage.getItem("tlw_current_user");
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export default function App() {
  const [page, setPage] = useState(getPageFromHash);
  const [currentUser, setCurrentUser] = useState(readStoredUser);
  const [authOpen, setAuthOpen] = useState(false);

  useEffect(() => {
    function handleHashChange() {
      setPage(getPageFromHash());
    }
    window.addEventListener("hashchange", handleHashChange);
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, []);

  function navigate(target) {
    setPage(target);
    window.location.hash = target === "home" ? "" : target;
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function handleLoginSuccess(user) {
    setCurrentUser(user);
    localStorage.setItem("tlw_current_user", JSON.stringify(user));
  }

  function handleLogout() {
    setCurrentUser(null);
    localStorage.removeItem("tlw_current_user");
    setAuthOpen(false);
  }

  return (
    <>
      <Navbar
        page={page}
        onNavigate={navigate}
        currentUser={currentUser}
        onOpenAuth={() => setAuthOpen(true)}
      />

      <main className="main-content">
        {page === "home" && <Home onNavigate={navigate} />}
        {page === "about" && <About onNavigate={navigate} />}
        {page === "how-to-play" && <HowToPlay onNavigate={navigate} />}
        {page === "game" && <Game onNavigate={navigate} currentUser={currentUser} />}
      </main>

      <Footer page={page} onNavigate={navigate} />

      {authOpen && (
        <AuthModal
          currentUser={currentUser}
          onClose={() => setAuthOpen(false)}
          onAuthSuccess={handleLoginSuccess}
          onLogout={handleLogout}
        />
      )}
    </>
  );
}
