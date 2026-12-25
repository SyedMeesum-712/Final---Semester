import { useState } from "react";
import "../styles/auth.css";

function loadUsers() {
  try {
    const raw = localStorage.getItem("tlw_users");
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function saveUsers(users) {
  localStorage.setItem("tlw_users", JSON.stringify(users));
}

function checkPasswordRules(password) {
  return {
    hasLower: /[a-z]/.test(password),
    hasUpper: /[A-Z]/.test(password),
    hasSpecial: /[^a-zA-Z0-9\s]/.test(password),
    noSpaces: !password.includes(" ")
  };
}

function checkUsernameValid(username, users) {
  if (!username.trim()) {
    return { valid: false, message: "Username is required." };
  }
  for (const ch of username) {
    if (ch !== "@" && ch !== "_" && !/[a-zA-Z0-9]/.test(ch)) {
      return { valid: false, message: "Only letters, numbers, '@' and '_' are allowed." };
    }
  }
  const exists = users.some((u) => u.username.toLowerCase() === username.toLowerCase());
  if (exists) {
    return { valid: false, message: "This username is already taken." };
  }
  return { valid: true, message: "" };
}

export default function AuthModal({ currentUser, onClose, onAuthSuccess, onLogout }) {
  const [mode, setMode] = useState("signup");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [statusMsg, setStatusMsg] = useState("");

  const rules = checkPasswordRules(password);
  const passwordValid =
    password.length > 0 &&
    rules.hasLower &&
    rules.hasUpper &&
    rules.hasSpecial &&
    rules.noSpaces;

  function switchMode(nextMode) {
    setMode(nextMode);
    setError("");
    setStatusMsg("");
  }

  function handleBackdropClick(e) {
    if (e.target === e.currentTarget) {
      onClose();
    }
  }

  function handleSignup(e) {
    e.preventDefault();
    setError("");
    setStatusMsg("");

    const users = loadUsers();
    const trimmedUser = username.trim();
    const trimmedEmail = email.trim();

    const userCheck = checkUsernameValid(trimmedUser, users);
    if (!userCheck.valid) {
      setError(userCheck.message);
      return;
    }

    if (!trimmedEmail || !trimmedEmail.includes("@")) {
      setError("Please enter a valid email address.");
      return;
    }

    if (!passwordValid) {
      setError("Password must meet all four security rules below.");
      return;
    }

    const newUser = {
      username: trimmedUser,
      email: trimmedEmail,
      password: password,
      totalScore: 0
    };

    users.push(newUser);
    saveUsers(users);
    onAuthSuccess({
      username: newUser.username,
      email: newUser.email,
      totalScore: newUser.totalScore
    });
    setStatusMsg("Detective profile registered successfully.");
    setPassword("");
  }

  function handleLogin(e) {
    e.preventDefault();
    setError("");
    setStatusMsg("");

    const users = loadUsers();
    const trimmedUser = username.trim();
    const found = users.find(
      (u) => u.username.toLowerCase() === trimmedUser.toLowerCase()
    );

    if (!found || found.password !== password) {
      setError("Invalid username or password.");
      return;
    }

    onAuthSuccess({
      username: found.username,
      email: found.email,
      totalScore: found.totalScore || 0
    });
    setStatusMsg("Access granted.");
    setPassword("");
  }

  if (currentUser) {
    return (
      <div className="auth-overlay" onClick={handleBackdropClick}>
        <div className="auth-modal" role="dialog" aria-modal="true" aria-labelledby="profile-heading">
          <div className="auth-header">
            <div>
              <span className="label">Active Clearance</span>
              <h2 id="profile-heading" className="auth-title">Detective Profile</h2>
            </div>
            <button type="button" className="auth-close" onClick={onClose} aria-label="Close">
              X
            </button>
          </div>

          <div className="auth-body">
            {statusMsg && <div className="auth-success">{statusMsg}</div>}

            <div className="profile-ledger">
              <div className="profile-row">
                <span className="profile-key">Username</span>
                <span className="profile-val">{currentUser.username}</span>
              </div>
              <div className="profile-row">
                <span className="profile-key">Email</span>
                <span className="profile-val">{currentUser.email}</span>
              </div>
              <div className="profile-row">
                <span className="profile-key">Total Score</span>
                <span className="profile-val">{currentUser.totalScore || 0}</span>
              </div>
            </div>

            <div className="auth-actions">
              <button type="button" className="btn btn-secondary auth-submit" onClick={onClose}>
                Return to Dossier
              </button>
              <button type="button" className="btn btn-primary auth-submit" onClick={onLogout}>
                Log Out
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="auth-overlay" onClick={handleBackdropClick}>
      <div className="auth-modal" role="dialog" aria-modal="true" aria-labelledby="auth-heading">
        <div className="auth-header">
          <div>
            <span className="label">Detective Registry</span>
            <h2 id="auth-heading" className="auth-title">
              {mode === "signup" ? "Create Account" : "Sign In"}
            </h2>
          </div>
          <button type="button" className="auth-close" onClick={onClose} aria-label="Close">
            X
          </button>
        </div>

        <div className="auth-tabs">
          <button
            type="button"
            className={mode === "signup" ? "auth-tab active" : "auth-tab"}
            onClick={() => switchMode("signup")}
          >
            Sign Up
          </button>
          <button
            type="button"
            className={mode === "login" ? "auth-tab active" : "auth-tab"}
            onClick={() => switchMode("login")}
          >
            Login
          </button>
        </div>

        <form className="auth-body" onSubmit={mode === "signup" ? handleSignup : handleLogin}>
          {error && <div className="auth-error">{error}</div>}
          {statusMsg && <div className="auth-success">{statusMsg}</div>}

          <div className="auth-field">
            <label htmlFor="auth-username">Username</label>
            <input
              id="auth-username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="e.g. detective_01"
              autoComplete="username"
            />
            {mode === "signup" && (
              <span className="auth-hint">Unique. Letters, numbers, @ and _ only.</span>
            )}
          </div>

          {mode === "signup" && (
            <div className="auth-field">
              <label htmlFor="auth-email">Email</label>
              <input
                id="auth-email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@example.com"
                autoComplete="email"
              />
            </div>
          )}

          <div className="auth-field">
            <div className="auth-label-row">
              <label htmlFor="auth-password">Password</label>
              <button
                type="button"
                className="auth-toggle-pw"
                onClick={() => setShowPassword(!showPassword)}
              >
                {showPassword ? "Hide" : "Show"}
              </button>
            </div>
            <input
              id="auth-password"
              type={showPassword ? "text" : "password"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter password"
              autoComplete={mode === "signup" ? "new-password" : "current-password"}
            />
          </div>

          {mode === "signup" && (
            <div className="pw-rules">
              <div className={rules.hasLower ? "pw-rule pass" : "pw-rule"}>
                [{rules.hasLower ? "OK" : "  "}] At least 1 lowercase letter
              </div>
              <div className={rules.hasUpper ? "pw-rule pass" : "pw-rule"}>
                [{rules.hasUpper ? "OK" : "  "}] At least 1 uppercase letter
              </div>
              <div className={rules.hasSpecial ? "pw-rule pass" : "pw-rule"}>
                [{rules.hasSpecial ? "OK" : "  "}] At least 1 special character
              </div>
              <div className={password.length > 0 && rules.noSpaces ? "pw-rule pass" : "pw-rule"}>
                [{password.length > 0 && rules.noSpaces ? "OK" : "  "}] No spaces allowed
              </div>
            </div>
          )}

          <button type="submit" className="btn btn-primary auth-submit">
            {mode === "signup" ? "Register Detective" : "Enter Case Desk"}
          </button>

          <p className="auth-note">
            Demo accounts are saved locally in your browser (localStorage).
          </p>
        </form>
      </div>
    </div>
  );
}
