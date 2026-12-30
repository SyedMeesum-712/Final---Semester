import json
import os
import time
import uuid
import bcrypt
from flask import Flask, jsonify, request, send_from_directory

import the_stolen_answers
import the_perfect_lie
import the_last_phone_call
import the_missing_bride
import ashes_of_the_past
import the_midnight_alibi
import the_man_who_died_twice
import the_vanishing_guest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(BASE_DIR, "dist")
if not os.path.isdir(DIST_DIR):
    DIST_DIR = os.path.join(BASE_DIR, "Final-Smester Web", "dist")
PROFILES_PATH = os.path.join(BASE_DIR, "user_profiles.json")
LOG_PATH = os.path.join(BASE_DIR, "log.txt")

ADMIN_USERNAME = "Admin"
ADMIN_EMAIL = "admin@thelastwitness.com"
ADMIN_PASSWORD_PLAIN = "Admin@1234"

ACHIEVEMENTS = [
    ("First Case Closed", "Complete 1 case."),
    ("Veteran Detective", "Complete 5 cases."),
    ("Case Closer", "Solve any case correctly."),
    ("Speed Investigator", "Solve a case in 5 minutes or less."),
    ("Evidence Master", "Collect all evidence in a case."),
    ("Mastermind", "Discover all clue connections in a case."),
    ("Zero Hints", "Solve a case without using any hints."),
    ("Flawless Accusation", "Solve a case with 0 wrong accusations."),
    ("Master Detective", "Score 90 or higher in a case."),
]

app = Flask(__name__, static_folder=DIST_DIR, static_url_path="")


def write_log(tag, message):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{tag}] {message}\n"
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line)
    except OSError:
        pass


def load_json_file(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return default


def save_json_file(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        return True
    except OSError as exc:
        write_log("ERROR", f"Failed writing {os.path.basename(path)}: {exc}")
        return False


def get_user_file(username):
    safe = "".join(ch for ch in username if ch.isalnum() or ch in "@_")
    return os.path.join(BASE_DIR, f"{safe}.json")


def sort_by_key_desc(items, key_name):
    result = list(items)
    for i in range(len(result)):
        for j in range(i + 1, len(result)):
            if result[j].get(key_name, 0) > result[i].get(key_name, 0):
                result[i], result[j] = result[j], result[i]
    return result


def extract_case_data(module, func_name):
    captured = {}
    original_run = module.run_case

    def capture_only(case_data, saved_state=None, header_func=None):
        captured["data"] = case_data
        return None

    module.run_case = capture_only
    try:
        getattr(module, func_name)()
    finally:
        module.run_case = original_run
    return captured["data"]


CASE_MODULES = [
    ("Easy", the_stolen_answers, "play_the_stolen_answers"),
    ("Medium", the_perfect_lie, "play_the_perfect_lie"),
    ("Medium", the_last_phone_call, "play_the_last_phone_call"),
    ("Medium", the_missing_bride, "play_the_missing_bride"),
    ("Medium", ashes_of_the_past, "play_ashes_of_the_past"),
    ("Hard", the_midnight_alibi, "play_the_midnight_alibi"),
    ("Hard", the_man_who_died_twice, "play_the_man_who_died_twice"),
    ("Hard", the_vanishing_guest, "play_the_vanishing_guest"),
]

CASES_BY_TITLE = {}
CASE_ORDER = []
for diff, mod, fn in CASE_MODULES:
    data = extract_case_data(mod, fn)
    title = data["title"]
    CASES_BY_TITLE[title] = data
    CASE_ORDER.append({
        "title": title,
        "difficulty": diff,
        "suspect_count": len(data["suspects"]),
        "evidence_count": len(data["evidence"]),
        "location_count": len(data["locations"]),
    })


def check_username_valid(username, profiles):
    if not username:
        return [False, "Username is required."]
    if username.lower() == ADMIN_USERNAME.lower():
        return [False, "This username is reserved."]
    for ch in username:
        if ch not in ("@", "_") and not ch.isalnum():
            return [False, "Only letters, numbers, '@' and '_' are allowed."]
    for p in profiles:
        if p.get("username", "").lower() == username.lower():
            return [False, "This username is already taken."]
    return [True, "valid"]


def ensure_admin_account():
    profiles = load_json_file(PROFILES_PATH, [])
    if not isinstance(profiles, list):
        profiles = []
    found = False
    for p in profiles:
        if p.get("username") == ADMIN_USERNAME:
            p["email"] = ADMIN_EMAIL
            p["role"] = "admin"
            stored = p.get("password_hashed", "")
            try:
                ok = bool(stored) and bcrypt.checkpw(ADMIN_PASSWORD_PLAIN.encode("utf-8"), stored.encode("utf-8"))
            except ValueError:
                ok = False
            if not ok:
                p["password_hashed"] = bcrypt.hashpw(ADMIN_PASSWORD_PLAIN.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            found = True
    if not found:
        profiles.append({
            "username": ADMIN_USERNAME,
            "email": ADMIN_EMAIL,
            "password_hashed": bcrypt.hashpw(ADMIN_PASSWORD_PLAIN.encode("utf-8"), bcrypt.gensalt()).decode("utf-8"),
            "total_score": 0,
            "role": "admin",
        })
    save_json_file(PROFILES_PATH, profiles)


def award_achievements(player_data, finish_data):
    if "achievements" not in player_data or not isinstance(player_data["achievements"], list):
        player_data["achievements"] = []
    unlocked = player_data["achievements"]
    newly = []

    def unlock(title):
        if title not in unlocked:
            unlocked.append(title)
            newly.append(title)

    completed = player_data.get("completed_cases", [])
    if len(completed) >= 1:
        unlock("First Case Closed")
    if len(completed) >= 5:
        unlock("Veteran Detective")
    if finish_data.get("solved"):
        unlock("Case Closer")
        if finish_data.get("elapsed_seconds", 9999) <= 300:
            unlock("Speed Investigator")
        if finish_data.get("hints_used_count", 1) == 0:
            unlock("Zero Hints")
        if finish_data.get("wrong_accusations", 1) == 0:
            unlock("Flawless Accusation")
    total_ev = finish_data.get("total_evidence_count", 0)
    if total_ev > 0 and len(finish_data.get("collected_evidence", [])) >= total_ev:
        unlock("Evidence Master")
    total_conn = finish_data.get("total_connections_count", 0)
    if total_conn > 0 and len(finish_data.get("discovered_links", [])) >= total_conn:
        unlock("Mastermind")
    if finish_data.get("score", 0) >= 90:
        unlock("Master Detective")
    return newly


def verify_one_evidence(case_data, ev_id):
    sol = case_data["solution"]
    if ev_id in sol.get("required_all", []) or ev_id in sol.get("required_pool", []):
        return "RELIABLE"
    for pair, text, target, pts in case_data["connections"]:
        if ev_id in pair:
            return "RELIABLE"
    return "MISLEADING"


def check_password_rules(password):
    has_lower = any(ch != ch.upper() for ch in password)
    has_upper = any(ch != ch.lower() for ch in password)
    has_special = any(not ch.isalnum() for ch in password)
    no_spaces = " " not in password and len(password) > 0
    return has_lower and has_upper and has_special and no_spaces


def get_rank(score):
    if score >= 90:
        return "Master Detective"
    if score >= 75:
        return "Elite Investigator"
    if score >= 60:
        return "Senior Detective"
    if score >= 40:
        return "Detective"
    return "Rookie Investigator"


def new_session(username=None):
    return {
        "username": username,
        "screen": "main_menu",
        "difficulty": None,
        "case_title": None,
        "case_data": None,
        "score": 0,
        "wrong_accusations": 0,
        "collected_evidence": [],
        "interrogated": [],
        "discovered_links": [],
        "used_hints": [],
        "interrogation_history": {},
        "verified_evidence": {},
        "elapsed_seconds": 0,
        "case_start_time": None,
        "suspect_stats": {},
        "active_location": None,
        "active_suspect": None,
        "accusation_draft": {},
        "last_message": "",
        "last_message_type": "info",
    }


SESSIONS = {}


def get_session(session_id, username=None):
    if not session_id or session_id not in SESSIONS:
        sid = session_id or str(uuid.uuid4())
        SESSIONS[sid] = new_session(username)
        write_log("SESSION", f"Created new web game session '{sid[:8]}' for user={username or 'Guest'}")
        return sid, SESSIONS[sid]
    sess = SESSIONS[session_id]
    if username and sess.get("username") != username:
        sess["username"] = username
    return session_id, sess


def load_case_into_session(sess, title, saved_state=None):
    data = CASES_BY_TITLE[title]
    sess["case_title"] = title
    sess["case_data"] = data
    sess["active_location"] = None
    sess["active_suspect"] = None
    sess["accusation_draft"] = {}

    suspect_stats = {}
    for key, s in data["suspects"].items():
        suspect_stats[key] = {"trust": s["trust"], "suspicion": s["suspicion"]}

    if saved_state:
        sess["score"] = saved_state.get("score", 0)
        sess["wrong_accusations"] = saved_state.get("wrong_accusations", 0)
        sess["collected_evidence"] = list(saved_state.get("collected_evidence", []))
        sess["interrogated"] = list(saved_state.get("interrogated", []))
        sess["discovered_links"] = list(saved_state.get("discovered_links", []))
        sess["used_hints"] = list(saved_state.get("used_hints", []))
        sess["interrogation_history"] = dict(saved_state.get("interrogation_history", {}))
        sess["verified_evidence"] = dict(saved_state.get("verified_evidence", {}))
        sess["elapsed_seconds"] = saved_state.get("elapsed_seconds", 0)
        saved_stats = saved_state.get("suspect_stats", {})
        for key in suspect_stats:
            if key in saved_stats:
                suspect_stats[key]["trust"] = saved_stats[key].get("trust", suspect_stats[key]["trust"])
                suspect_stats[key]["suspicion"] = saved_stats[key].get("suspicion", suspect_stats[key]["suspicion"])
    else:
        sess["score"] = 0
        sess["wrong_accusations"] = 0
        sess["collected_evidence"] = []
        sess["interrogated"] = []
        sess["discovered_links"] = []
        sess["used_hints"] = []
        sess["interrogation_history"] = {}
        sess["verified_evidence"] = {}
        sess["elapsed_seconds"] = 0

    sess["case_start_time"] = time.time()
    sess["suspect_stats"] = suspect_stats


def get_elapsed_seconds(sess):
    base = sess.get("elapsed_seconds", 0)
    start = sess.get("case_start_time")
    if start is None:
        return int(base)
    return int(base + (time.time() - start))


def add_score(sess, points, reason):
    prev = sess["score"]
    sess["score"] = max(0, min(100, sess["score"] + points))
    diff = sess["score"] - prev
    if diff > 0:
        return f"[SCORE +{diff}] {reason} (Score: {sess['score']}/100)"
    if diff < 0:
        return f"[SCORE {diff}] {reason} (Score: {sess['score']}/100)"
    return f"[SCORE 0] {reason} (Score: {sess['score']}/100)"


def update_stat(sess, suspect_id, stat, points):
    cur = sess["suspect_stats"][suspect_id][stat]
    sess["suspect_stats"][suspect_id][stat] = max(0, min(100, cur + points))


def record_question(sess, suspect_id, question, answer):
    hist = sess["interrogation_history"]
    if suspect_id not in hist:
        hist[suspect_id] = []
    entry = [question, answer]
    if entry not in hist[suspect_id]:
        hist[suspect_id].append(entry)


def save_unfinished_game(sess):
    username = sess.get("username")
    if not username or not sess.get("case_title"):
        return False
    user_path = get_user_file(username)
    player_data = load_json_file(user_path, {"unfinished_games": {}, "completed_cases": [], "total_score": 0})
    if "unfinished_games" not in player_data or not isinstance(player_data["unfinished_games"], dict):
        player_data["unfinished_games"] = {}
    player_data["unfinished_games"][sess["case_title"]] = {
        "case_name": sess["case_title"],
        "score": sess["score"],
        "wrong_accusations": sess["wrong_accusations"],
        "collected_evidence": sess["collected_evidence"],
        "interrogated": sess["interrogated"],
        "discovered_links": sess["discovered_links"],
        "used_hints": sess["used_hints"],
        "interrogation_history": sess["interrogation_history"],
        "verified_evidence": sess.get("verified_evidence", {}),
        "elapsed_seconds": get_elapsed_seconds(sess),
        "suspect_stats": sess["suspect_stats"],
    }
    ok = save_json_file(user_path, player_data)
    if ok:
        write_log("SAVE", f"Saved unfinished game '{sess['case_title']}' -> {username}.json (score={sess['score']})")
    return ok


def save_finished_game(sess, solved):
    username = sess.get("username")
    title = sess["case_title"]
    data = sess["case_data"]
    finish_data = {
        "case_name": title,
        "solved": solved,
        "score": sess["score"],
        "rank": get_rank(sess["score"]),
        "wrong_accusations": sess["wrong_accusations"],
        "collected_evidence": list(sess["collected_evidence"]),
        "discovered_links": list(sess["discovered_links"]),
        "elapsed_seconds": get_elapsed_seconds(sess),
        "total_evidence_count": len(data["evidence"]),
        "total_connections_count": len(data["connections"]),
        "hints_used_count": len(sess["used_hints"]),
        "verified_evidence_count": len(sess.get("verified_evidence", {})),
    }
    if not username:
        write_log("FINISH", f"Guest finished '{title}' | solved={solved} | score={sess['score']}")
        return finish_data, []

    user_path = get_user_file(username)
    player_data = load_json_file(user_path, {"unfinished_games": {}, "completed_cases": [], "total_score": 0, "achievements": []})
    if "completed_cases" not in player_data or not isinstance(player_data["completed_cases"], list):
        player_data["completed_cases"] = []
    player_data["completed_cases"].append(finish_data)
    player_data["total_score"] = player_data.get("total_score", 0) + finish_data["score"]
    unfinished = player_data.get("unfinished_games", {})
    if isinstance(unfinished, dict) and title in unfinished:
        del unfinished[title]
    newly_unlocked = award_achievements(player_data, finish_data)
    save_json_file(user_path, player_data)

    profiles = load_json_file(PROFILES_PATH, [])
    if isinstance(profiles, list):
        for p in profiles:
            if p.get("username") == username:
                p["total_score"] = p.get("total_score", 0) + finish_data["score"]
        save_json_file(PROFILES_PATH, profiles)

    write_log("FINISH", f"Saved completed case '{title}' for {username} | solved={solved} | score={sess['score']} | rank={finish_data['rank']}")
    return finish_data, newly_unlocked


def format_metrics(sess):
    if not sess.get("case_data"):
        return None
    return {
        "case_title": sess["case_title"],
        "difficulty": sess["case_data"]["difficulty"],
        "score": sess["score"],
        "evidence": len(sess["collected_evidence"]),
        "total_evidence": len(sess["case_data"]["evidence"]),
        "attempts": max(0, 3 - sess["wrong_accusations"]),
        "links": len(sess["discovered_links"]),
    }


def make_response(sid, sess, scene_bg, badge, title, subtitle, text_lines, options, multi_select=None, status_line="", nav_options=None):
    msg = sess.get("last_message", "")
    msg_type = sess.get("last_message_type", "info")
    sess["last_message"] = ""
    sess["last_message_type"] = "info"
    return {
        "session_id": sid,
        "screen": sess["screen"],
        "scene_bg": scene_bg,
        "badge": badge,
        "title": title,
        "subtitle": subtitle,
        "text": text_lines,
        "message": msg,
        "message_type": msg_type,
        "options": options,
        "nav_options": nav_options or [],
        "multi_select": multi_select,
        "metrics": format_metrics(sess),
        "status_line": status_line or (sess.get("username") or "Guest"),
    }


def render_screen(sid, sess):
    scr = sess["screen"]
    username = sess.get("username")

    if scr == "main_menu":
        if username == ADMIN_USERNAME:
            return make_response(
                sid, sess, "menu",
                "ADMINISTRATOR MODE",
                "THE LAST WITNESS",
                "System administration panel.",
                [],
                [
                    {"id": "goto_admin_panel", "label": "ADMIN PANEL", "icon": "board", "primary": True},
                    {"id": "goto_profile", "label": "PROFILE", "icon": "user"},
                    {"id": "goto_leaderboards", "label": "LEADERBOARDS", "icon": "star"},
                ],
                status_line=ADMIN_USERNAME,
            )
        return make_response(
            sid, sess, "menu",
            "A MYSTERY AWAITS YOU",
            "THE LAST WITNESS",
            "Every room keeps a secret. Every suspect keeps a lie.",
            [],
            [
                {"id": "goto_difficulty", "label": "PLAY GAME", "icon": "play", "primary": True},
                {"id": "goto_continue", "label": "CONTINUE GAME", "icon": "refresh"},
                {"id": "goto_leaderboards", "label": "LEADERBOARDS", "icon": "star"},
                {"id": "goto_archives", "label": "CASE ARCHIVES", "icon": "folder"},
                {"id": "goto_profile", "label": "PROFILE & ACHIEVEMENTS", "icon": "user"},
                {"id": "goto_help", "label": "HELP & RULES", "icon": "help"},
            ],
            status_line=username or "Guest",
        )

    if scr == "admin_panel":
        if username != ADMIN_USERNAME:
            sess["screen"] = "main_menu"
            return render_screen(sid, sess)
        return make_response(
            sid, sess, "menu",
            "RESTRICTED ACCESS",
            "ADMIN PANEL",
            "Account directory and system overview.",
            [],
            [
                {"id": "goto_admin_accounts", "label": "VIEW ALL ACCOUNTS (WITH HASHES)", "icon": "user", "primary": True},
                {"id": "goto_admin_stats", "label": "SYSTEM STATISTICS", "icon": "board"},
            ],
            nav_options=[
                {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
            ],
        )

    if scr == "admin_accounts":
        if username != ADMIN_USERNAME:
            sess["screen"] = "main_menu"
            return render_screen(sid, sess)
        profiles = load_json_file(PROFILES_PATH, [])
        lines = []
        idx = 1
        for p in profiles if isinstance(profiles, list) else []:
            role = p.get("role", "player").upper()
            lines.append(f"{idx}. {p.get('username', '')} [{role}] — Score: {p.get('total_score', 0)}")
            lines.append(f"   Email: {p.get('email', '')}")
            lines.append(f"   Hash : {p.get('password_hashed', '')}")
            lines.append("")
            idx += 1
        return make_response(
            sid, sess, "menu",
            "ADMIN PANEL",
            "ALL ACCOUNTS",
            f"Total accounts: {idx - 1}",
            lines,
            [],
            nav_options=[
                {"id": "goto_admin_panel", "label": "BACK", "icon": "back"},
                {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
            ],
        )

    if scr == "admin_stats":
        if username != ADMIN_USERNAME:
            sess["screen"] = "main_menu"
            return render_screen(sid, sess)
        profiles = load_json_file(PROFILES_PATH, [])
        total_accounts = len(profiles) if isinstance(profiles, list) else 0
        total_players = 0
        total_completed = 0
        total_solved = 0
        total_unfinished = 0
        top_name = "None"
        top_score = -1
        for p in profiles if isinstance(profiles, list) else []:
            uname = p.get("username", "")
            if uname == ADMIN_USERNAME:
                continue
            total_players += 1
            sc = p.get("total_score", 0)
            if sc > top_score:
                top_score = sc
                top_name = uname
            pdata = load_json_file(get_user_file(uname), {})
            comp = pdata.get("completed_cases", [])
            if isinstance(comp, list):
                total_completed += len(comp)
                total_solved += sum(1 for c in comp if c.get("solved"))
            unf = pdata.get("unfinished_games", {})
            if isinstance(unf, dict):
                total_unfinished += len(unf)
        lines = [
            f"Total Accounts       : {total_accounts}",
            f"Total Players        : {total_players}",
            f"Total Cases Finished : {total_completed}",
            f"Total Cases Solved   : {total_solved}",
            f"Active Saved Games   : {total_unfinished}",
        ]
        if top_score >= 0:
            lines.append(f"Top Detective        : {top_name} ({top_score} pts)")
        return make_response(
            sid, sess, "menu",
            "ADMIN PANEL",
            "SYSTEM STATISTICS",
            "Overall activity across all profiles.",
            lines,
            [],
            nav_options=[
                {"id": "goto_admin_panel", "label": "BACK", "icon": "back"},
                {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
            ],
        )

    if scr == "profile_menu":
        if not username:
            return make_response(
                sid, sess, "menu",
                "DETECTIVE PROFILE",
                "LOGIN REQUIRED",
                "Sign in to view your profile and achievements.",
                ["Please login to use Save game feature."],
                [{"id": "goto_main", "label": "MAIN MENU", "icon": "back"}],
            )
        profiles = load_json_file(PROFILES_PATH, [])
        prof = next((p for p in profiles if p.get("username") == username), None) if isinstance(profiles, list) else None
        pdata = load_json_file(get_user_file(username), {})
        completed = pdata.get("completed_cases", []) if isinstance(pdata.get("completed_cases"), list) else []
        unfinished = pdata.get("unfinished_games", {}) if isinstance(pdata.get("unfinished_games"), dict) else {}
        unlocked = pdata.get("achievements", []) if isinstance(pdata.get("achievements"), list) else []
        best_score = max((c.get("score", 0) for c in completed), default=0)
        lines = [
            f"Username       : {username}",
            f"Email          : {prof.get('email', '') if prof else ''}",
            f"Total Score    : {pdata.get('total_score', 0)}",
            f"Best Rank      : {get_rank(best_score)}",
            f"Cases Played   : {len(completed)}",
            f"Cases Solved   : {sum(1 for c in completed if c.get('solved'))}",
            f"Saved Games    : {len(unfinished)}",
            "",
            f"ACHIEVEMENTS ({len(unlocked)} / {len(ACHIEVEMENTS)}):",
        ]
        for title, desc in ACHIEVEMENTS:
            mark = "[✓]" if title in unlocked else "[ ]"
            lines.append(f"  {mark} {title} — {desc}")
        return make_response(
            sid, sess, "menu",
            "DETECTIVE DOSSIER",
            "PROFILE & ACHIEVEMENTS",
            "Admin credentials are locked." if username == ADMIN_USERNAME else "Your standing and unlocked badges.",
            lines,
            [],
            nav_options=[
                {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
            ],
        )

    if scr == "difficulty_menu":
        easy_n = sum(1 for c in CASE_ORDER if c["difficulty"] == "Easy")
        med_n = sum(1 for c in CASE_ORDER if c["difficulty"] == "Medium")
        hard_n = sum(1 for c in CASE_ORDER if c["difficulty"] == "Hard")
        return make_response(
            sid, sess, "menu",
            "SELECT CLEARANCE LEVEL",
            "CHOOSE DIFFICULTY",
            "Pick your file tier from the archive.",
            ["Pick your file tier from the archive."],
            [
                {"id": "pick_difficulty", "value": "Easy", "idx": "01", "label": f"EASY  ({easy_n} CASE)", "icon": "dot"},
                {"id": "pick_difficulty", "value": "Medium", "idx": "02", "label": f"MEDIUM  ({med_n} CASES)", "icon": "dot"},
                {"id": "pick_difficulty", "value": "Hard", "idx": "03", "label": f"HARD  ({hard_n} CASES)", "icon": "dot"},
                {"id": "goto_main", "idx": "00", "label": "BACK TO MAIN MENU", "icon": "back"},
            ],
        )

    if scr == "case_list_menu":
        diff = sess.get("difficulty") or "Medium"
        filtered = [c for c in CASE_ORDER if c["difficulty"] == diff]
        options = []
        for i, c in enumerate(filtered, start=1):
            meta = f"{c['suspect_count']} suspects · {c['evidence_count']} clues"
            options.append({
                "id": "start_case",
                "value": c["title"],
                "idx": f"{i:02d}",
                "label": c["title"].upper(),
                "meta": meta,
                "icon": "file",
            })
        options.append({"id": "goto_difficulty", "idx": "00", "label": "BACK TO DIFFICULTY", "icon": "back"})
        return make_response(
            sid, sess, "menu",
            f"ARCHIVE TIER // {diff.upper()}",
            f"{diff.upper()} CASE FILES",
            "Select a dossier to open on your desk.",
            ["Select a dossier to begin."],
            options,
        )

    if scr == "continue_menu":
        if not username:
            return make_response(
                sid, sess, "menu",
                "SAVED INVESTIGATIONS",
                "LOGIN REQUIRED",
                "Sign in to continue saved investigations.",
                ["Please login to use Save game feature."],
                [{"id": "goto_main", "idx": "00", "label": "BACK TO MAIN MENU", "icon": "back"}],
            )
        pdata = load_json_file(get_user_file(username), {})
        unfinished = pdata.get("unfinished_games", {})
        options = []
        lines = []
        if not isinstance(unfinished, dict) or not unfinished:
            lines.append("No unfinished investigations found in your dossier file.")
        else:
            lines.append("Select a case to resume where you left off.")
            idx = 1
            for name, state in unfinished.items():
                if name in CASES_BY_TITLE:
                    sc = state.get("score", 0)
                    ev = len(state.get("collected_evidence", []))
                    options.append({
                        "id": "resume_case",
                        "value": name,
                        "idx": f"{idx:02d}",
                        "label": name.upper(),
                        "meta": f"Score {sc}/100 · {ev} clues",
                        "icon": "refresh",
                    })
                    idx += 1
        options.append({"id": "goto_main", "idx": "00", "label": "BACK TO MAIN MENU", "icon": "back"})
        return make_response(
            sid, sess, "menu",
            "OPEN DOSSIERS",
            "CONTINUE GAME",
            "Resume an unfinished investigation.",
            lines,
            options,
        )

    if scr == "leaderboards_menu":
        profiles = load_json_file(PROFILES_PATH, [])
        players_only = [p for p in (profiles if isinstance(profiles, list) else []) if p.get("username") != ADMIN_USERNAME]
        ranked_global = sort_by_key_desc(players_only, "total_score")
        lines = ["GLOBAL LEADERBOARD — ALL DETECTIVES"]
        if not ranked_global:
            lines.append("No registered detectives yet.")
        else:
            idx = 1
            for p in ranked_global[:10]:
                lines.append(f"#{idx:02d}  {p.get('username', 'Unknown'):<24}  {p.get('total_score', 0)} pts")
                idx += 1

        if username:
            pdata = load_json_file(get_user_file(username), {})
            completed = pdata.get("completed_cases", [])
            ranked_local = sort_by_key_desc(completed if isinstance(completed, list) else [], "score")
            lines.append("")
            lines.append(f"LOCAL LEADERBOARD — {username}")
            if not ranked_local:
                lines.append("No completed cases yet.")
            else:
                idx = 1
                for c in ranked_local[:10]:
                    st = "SOLVED" if c.get("solved") else "FAILED"
                    lines.append(f"#{idx:02d}  {c.get('case_name', 'Unknown'):<24}  {c.get('score', 0)}/100  [{st}]  {c.get('rank', '')}")
                    idx += 1

        return make_response(
            sid, sess, "menu",
            "BUREAU STANDINGS",
            "LEADERBOARDS",
            "Top detectives and closed cases.",
            lines,
            [{"id": "goto_main", "idx": "00", "label": "BACK TO MAIN MENU", "icon": "back"}],
        )

    if scr == "archives_menu":
        lines = []
        if not username:
            lines.append("Sign in to inspect your completed case archives.")
        else:
            pdata = load_json_file(get_user_file(username), {})
            completed = pdata.get("completed_cases", [])
            lines.append(f"Detective: {username}   |   Total Score: {pdata.get('total_score', 0)}")
            lines.append("")
            if not completed:
                lines.append("No closed case files yet. Solve your first case to populate this archive.")
            else:
                idx = 1
                for c in completed:
                    st = "SOLVED" if c.get("solved") else "FAILED"
                    lines.append(f"{idx:02d}. {c.get('case_name', 'Unknown')} — {st} ({c.get('score', 0)}/100, {c.get('rank', 'N/A')})")
                    idx += 1
        return make_response(
            sid, sess, "menu",
            "CLOSED FILES",
            "CASE ARCHIVES",
            "Permanent record of completed investigations.",
            lines,
            [{"id": "goto_main", "idx": "00", "label": "BACK TO MAIN MENU", "icon": "back"}],
        )

    if scr == "help_menu":
        return make_response(
            sid, sess, "menu",
            "FIELD MANUAL",
            "HOW TO PLAY",
            "How the investigation works.",
            [
                "01. Open a case from Easy, Medium, or Hard — or resume an unfinished file.",
                "02. Investigate locations and inspect objects to collect Evidence IDs (+5 pts each).",
                "03. Interrogate suspects and present evidence face to face to unlock hidden clues.",
                "04. Connect matching Evidence IDs on your board to reveal contradictions (+10 pts).",
                "05. Request hints when stuck (-5 pts once per unique hint).",
                "06. Make a Final Accusation with the culprit, motive, and supporting proof (3 attempts).",
            ],
            [{"id": "goto_main", "idx": "00", "label": "BACK TO MAIN MENU", "icon": "back"}],
        )

    data = sess["case_data"]

    if scr == "case_intro":
        lines = [data["story"], "", f"OBJECTIVE: {data['objective']}", "", "SUSPECTS ON FILE:"]
        for key, s in data["suspects"].items():
            lines.append(f"  {key}. {s['name']} — {s['relation']}")
        return make_response(
            sid, sess, "crime-scene",
            f"CASE BRIEFING // {data['difficulty'].upper()}",
            data["title"].upper(),
            "Read the briefing carefully before stepping inside.",
            lines,
            [
                {"id": "goto_case_menu", "idx": "01", "label": "BEGIN INVESTIGATION", "icon": "play", "primary": True},
                {"id": "goto_main", "idx": "00", "label": "EXIT TO MAIN MENU", "icon": "back"},
            ],
        )

    if scr == "case_menu":
        return make_response(
            sid, sess, "crime-scene",
            f"ACTIVE CASE // {data['difficulty'].upper()}",
            data["title"].upper(),
            "Select your next action.",
            [],
            [
                {"id": "goto_locations", "label": "INVESTIGATE LOCATIONS", "icon": "search"},
                {"id": "goto_suspects", "label": "INTERROGATE SUSPECTS", "icon": "user"},
                {"id": "goto_board", "label": "EVIDENCE BOARD", "icon": "board"},
                {"id": "goto_connect", "label": "CONNECT EVIDENCE", "icon": "link"},
                {"id": "goto_accusation", "label": "FINAL ACCUSATION", "icon": "gavel"},
                {"id": "goto_hints", "label": "REQUEST HINT  (-5 PTS)", "icon": "help"},
            ],
            nav_options=[
                {"id": "save_and_exit", "label": "SAVE & EXIT", "icon": "save"},
                {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
            ],
        )

    if scr == "locations_menu":
        all_loc_ev = []
        for loc in data["locations"].values():
            for o in loc["objects"].values():
                if o["evidence"]:
                    all_loc_ev.append(o["evidence"])
        nav = [
            {"id": "goto_case_menu", "label": "BACK", "icon": "back"},
            {"id": "goto_board", "label": "EVIDENCE BOARD", "icon": "board"},
            {"id": "save_and_exit", "label": "SAVE & EXIT", "icon": "save"},
            {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
        ]
        if all_loc_ev and all(ev in sess["collected_evidence"] for ev in all_loc_ev):
            return make_response(
                sid, sess, "crime-scene",
                "CRIME SCENE",
                "LOCATIONS CLEARED",
                "",
                ["All evidence has already been collected. Please visit the Evidence Board."],
                [],
                nav_options=nav,
            )
        options = []
        for key, loc in data["locations"].items():
            total_obj = len(loc["objects"])
            found_obj = sum(1 for o in loc["objects"].values() if o["evidence"] in sess["collected_evidence"])
            loc_ev = [o["evidence"] for o in loc["objects"].values() if o["evidence"]]
            cleared = bool(loc_ev) and all(ev in sess["collected_evidence"] for ev in loc_ev)
            options.append({
                "id": "open_location",
                "value": key,
                "label": loc["name"].upper(),
                "meta": "✓ Cleared" if cleared else f"{found_obj}/{total_obj} inspected",
                "icon": "check" if cleared else "pin",
            })
        return make_response(
            sid, sess, "crime-scene",
            "CRIME SCENE",
            "INVESTIGATE LOCATIONS",
            "Choose a room to inspect.",
            [],
            options,
            nav_options=nav,
        )

    if scr == "objects_menu":
        loc_key = sess["active_location"]
        loc = data["locations"][loc_key]
        nav = [
            {"id": "goto_locations", "label": "BACK", "icon": "back"},
            {"id": "goto_board", "label": "EVIDENCE BOARD", "icon": "board"},
            {"id": "save_and_exit", "label": "SAVE & EXIT", "icon": "save"},
            {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
        ]
        loc_ev = [o["evidence"] for o in loc["objects"].values() if o["evidence"]]
        if loc_ev and all(ev in sess["collected_evidence"] for ev in loc_ev):
            return make_response(
                sid, sess, "crime-scene",
                "LOCATION INSPECTION",
                loc["name"].upper(),
                "",
                ["All evidence has already been collected. Please visit the Evidence Board."],
                [],
                nav_options=nav,
            )
        options = []
        for ok, obj in loc["objects"].items():
            ev_id = obj["evidence"]
            inspected = ev_id in sess["collected_evidence"]
            options.append({
                "id": "inspect_object",
                "value": ok,
                "label": obj["name"],
                "meta": f"✓ [{ev_id}] Collected" if (ev_id and inspected) else ("Inspect" if ev_id else "Examine"),
                "icon": "check" if inspected else "search",
            })
        return make_response(
            sid, sess, "crime-scene",
            "LOCATION INSPECTION",
            loc["name"].upper(),
            "Select an object to inspect.",
            [],
            options,
            nav_options=nav,
        )

    if scr == "suspects_menu":
        options = []
        for key, s in data["suspects"].items():
            st = sess["suspect_stats"][key]
            done = key in sess["interrogated"]
            options.append({
                "id": "open_suspect",
                "value": key,
                "label": s["name"].upper(),
                "meta": f"{'✓ Questioned · ' if done else ''}{s['relation']} · Trust {st['trust']} · Susp {st['suspicion']}",
                "icon": "check" if done else "user",
            })
        return make_response(
            sid, sess, "interrogation",
            "SUSPECT ROSTER",
            "INTERROGATE SUSPECTS",
            "Select a suspect to question.",
            [],
            options,
            nav_options=[
                {"id": "goto_case_menu", "label": "BACK", "icon": "back"},
                {"id": "save_and_exit", "label": "SAVE & EXIT", "icon": "save"},
                {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
            ],
        )

    if scr == "interrogate_menu":
        sk = sess["active_suspect"]
        s = data["suspects"][sk]
        st = sess["suspect_stats"][sk]
        hist_lines = []
        history = sess["interrogation_history"].get(sk, [])
        if history:
            hist_lines.append("RECENT RECORD:")
            for q, a in history[-3:]:
                hist_lines.append(f"  Q: {q}")
                hist_lines.append(f"  A: {a}")
        else:
            hist_lines.append(f"No questions asked to {s['name']} yet.")
        return make_response(
            sid, sess, "interrogation",
            f"INTERROGATION // {s['relation'].upper()}",
            s["name"].upper(),
            f"Trust: {st['trust']}/100  ·  Suspicion: {st['suspicion']}/100",
            hist_lines,
            [
                {"id": "ask_alibi", "label": "ASK ABOUT ALIBI", "icon": "chat"},
                {"id": "ask_statement", "label": "ASK ABOUT STATEMENT", "icon": "chat"},
                {"id": "goto_present", "label": "PRESENT EVIDENCE", "icon": "file"},
            ],
            nav_options=[
                {"id": "goto_suspects", "label": "BACK", "icon": "back"},
                {"id": "save_and_exit", "label": "SAVE & EXIT", "icon": "save"},
                {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
            ],
        )

    if scr == "present_evidence_menu":
        sk = sess["active_suspect"]
        s = data["suspects"][sk]
        options = []
        lines = []
        if not sess["collected_evidence"]:
            lines.append("You have no collected evidence to present yet.")
        else:
            lines.append(f"Choose a clue to confront {s['name']} with:")
            for ev_id in sess["collected_evidence"]:
                options.append({
                    "id": "present_evidence",
                    "value": ev_id,
                    "idx": ev_id,
                    "label": data["evidence"][ev_id]["description"],
                    "icon": "file",
                })
        options.append({"id": "back_to_suspect", "idx": "00", "label": "CANCEL", "icon": "back"})
        return make_response(
            sid, sess, "interrogation",
            "CONFRONTATION",
            f"PRESENT TO {s['name'].upper()}",
            "Contradict their alibi or expose a lie.",
            lines,
            options,
        )

    if scr == "board_menu":
        lines = ["COLLECTED EVIDENCE:"]
        if not sess["collected_evidence"]:
            lines.append("  None collected yet.")
        else:
            verified = sess.get("verified_evidence", {})
            for ev_id in sess["collected_evidence"]:
                item = data["evidence"][ev_id]
                tag = f" [{verified[ev_id]}]" if ev_id in verified else ""
                lines.append(f"  {ev_id}{tag} — {item['description']} ({item['location']} · {item['object']})")

        lines.append("")
        lines.append("DISCOVERED CONNECTIONS:")
        if not sess["discovered_links"]:
            lines.append("  No connections discovered yet.")
        else:
            for link in sess["discovered_links"]:
                lines.append(f"  • {link}")

        lines.append("")
        lines.append("SUSPECT PROFILES:")
        for key, s in data["suspects"].items():
            st = sess["suspect_stats"][key]
            lines.append(f"  {s['name']} ({s['relation']}) — Trust: {st['trust']} | Suspicion: {st['suspicion']}")

        return make_response(
            sid, sess, "menu",
            "CASE FILE SUMMARY",
            "EVIDENCE BOARD",
            f"Score: {sess['score']}/100  ·  Links Found: {len(sess['discovered_links'])}",
            lines,
            [{"id": "goto_case_menu", "idx": "00", "label": "BACK TO CASE MENU", "icon": "back"}],
        )

    if scr == "connect_menu":
        if len(sess["collected_evidence"]) < 2:
            return make_response(
                sid, sess, "menu",
                "DEDUCTION BOARD",
                "CONNECT EVIDENCE",
                "Need at least two clues to draw a line.",
                ["Collect at least 2 pieces of evidence before connecting them."],
                [{"id": "goto_case_menu", "idx": "00", "label": "BACK TO CASE MENU", "icon": "back"}],
            )
        items = [
            {"id": ev_id, "label": f"{ev_id} — {data['evidence'][ev_id]['description']}"}
            for ev_id in sess["collected_evidence"]
        ]
        return make_response(
            sid, sess, "menu",
            "DEDUCTION BOARD",
            "CONNECT EVIDENCE",
            "Select 2 (or 3) related clues to test a link.",
            ["Matching pairs unlock deductions (+10 pts). Unrelated pairs cost -5 pts."],
            [{"id": "goto_case_menu", "idx": "00", "label": "BACK TO CASE MENU", "icon": "back"}],
            multi_select={
                "action": "submit_connection",
                "button_label": "TEST CONNECTION",
                "min": 2,
                "items": items,
            },
        )

    if scr == "hints_menu":
        options = []
        for key in data["hints"]:
            used = key in sess["used_hints"]
            options.append({
                "id": "use_hint",
                "value": key,
                "label": f"HINT {key}" + ("  (UNLOCKED)" if used else "  (-5 PTS)"),
                "icon": "help",
            })
        options.append({"id": "goto_verify", "label": "VERIFY EVIDENCE (FREE)", "icon": "check"})
        return make_response(
            sid, sess, "menu",
            "ADVISOR CHANNEL",
            "HINTS & VERIFICATION",
            "Each new hint deducts 5 points once. Verification is free.",
            [],
            options,
            nav_options=[
                {"id": "goto_case_menu", "label": "BACK", "icon": "back"},
                {"id": "save_and_exit", "label": "SAVE & EXIT", "icon": "save"},
                {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
            ],
        )

    if scr == "verify_menu":
        verified = sess.get("verified_evidence", {})
        options = []
        lines = []
        if not sess["collected_evidence"]:
            lines.append("Collect some evidence first before verifying.")
        else:
            for ev_id in sess["collected_evidence"]:
                st = verified.get(ev_id, "UNVERIFIED")
                options.append({
                    "id": "verify_evidence",
                    "value": ev_id,
                    "label": f"{ev_id} [{st}]",
                    "meta": data["evidence"][ev_id]["description"],
                    "icon": "check" if st == "RELIABLE" else "search",
                })
        return make_response(
            sid, sess, "menu",
            "FORENSIC LAB",
            "VERIFY EVIDENCE",
            "Check whether a clue is Reliable or Misleading.",
            lines,
            options,
            nav_options=[
                {"id": "goto_hints", "label": "BACK", "icon": "back"},
                {"id": "goto_board", "label": "EVIDENCE BOARD", "icon": "board"},
                {"id": "goto_main", "label": "MAIN MENU", "icon": "home"},
            ],
        )

    if scr == "accusation_target":
        sol = data["solution"]
        min_ev = sol.get("min_evidence", 3)
        if len(sess["collected_evidence"]) < min_ev:
            return make_response(
                sid, sess, "interrogation",
                "CASE VERDICT",
                "FINAL ACCUSATION",
                "Insufficient evidence gathered.",
                [f"Collect at least {min_ev} pieces of evidence before making a final accusation (currently {len(sess['collected_evidence'])})."],
                [{"id": "goto_case_menu", "idx": "00", "label": "BACK TO CASE MENU", "icon": "back"}],
            )
        if sol.get("type") == "departure":
            options = [
                {"id": "pick_finding", "value": k, "idx": f"0{k}", "label": label.upper(), "icon": "gavel"}
                for k, label in sol["finding_options"].items()
            ]
            options.append({"id": "goto_case_menu", "idx": "00", "label": "CANCEL & CONTINUE", "icon": "back"})
            return make_response(
                sid, sess, "interrogation",
                f"ATTEMPTS LEFT: {max(0, 3 - sess['wrong_accusations'])}",
                "STEP 1: MAIN FINDING",
                "What truly happened to Lena?",
                [],
                options,
            )
        options = [
            {"id": "pick_culprit", "value": key, "idx": f"{int(key):02d}", "label": s["name"].upper(), "meta": s["relation"], "icon": "gavel"}
            for key, s in data["suspects"].items()
        ]
        options.append({"id": "goto_case_menu", "idx": "00", "label": "CANCEL & CONTINUE", "icon": "back"})
        return make_response(
            sid, sess, "interrogation",
            f"ATTEMPTS LEFT: {max(0, 3 - sess['wrong_accusations'])}",
            "STEP 1: NAME THE CULPRIT",
            "Choose carefully. Wrong accusations cost -20 pts and 1 attempt.",
            [],
            options,
        )

    if scr == "accusation_helper":
        options = [
            {"id": "pick_culprit", "value": key, "idx": f"{int(key):02d}", "label": s["name"].upper(), "meta": s["relation"], "icon": "user"}
            for key, s in data["suspects"].items()
        ]
        options.append({"id": "goto_case_menu", "idx": "00", "label": "CANCEL & CONTINUE", "icon": "back"})
        return make_response(
            sid, sess, "interrogation",
            f"ATTEMPTS LEFT: {max(0, 3 - sess['wrong_accusations'])}",
            "STEP 2: WHO HELPED?",
            "Select who helped conceal her departure.",
            [],
            options,
        )

    if scr == "accusation_motive":
        sol = data["solution"]
        options = [
            {"id": "pick_motive", "value": k, "idx": f"0{k}", "label": label.upper(), "icon": "file"}
            for k, label in sol["motive_options"].items()
        ]
        options.append({"id": "goto_case_menu", "idx": "00", "label": "CANCEL & CONTINUE", "icon": "back"})
        return make_response(
            sid, sess, "interrogation",
            "FINAL VERDICT",
            "ESTABLISH THE MOTIVE",
            "Select the motive behind the act.",
            [],
            options,
        )

    if scr == "accusation_evidence":
        items = [
            {"id": ev_id, "label": f"{ev_id} — {data['evidence'][ev_id]['description']}"}
            for ev_id in sess["collected_evidence"]
        ]
        return make_response(
            sid, sess, "interrogation",
            "FINAL VERDICT",
            "SUPPORTING PROOF",
            "Select every piece of evidence that proves your case.",
            ["Submit your accusation once all supporting clues are checked."],
            [{"id": "goto_case_menu", "idx": "00", "label": "CANCEL & CONTINUE", "icon": "back"}],
            multi_select={
                "action": "submit_accusation",
                "button_label": "SUBMIT FINAL ACCUSATION",
                "min": 1,
                "items": items,
            },
        )

    if scr == "case_over":
        draft = sess.get("accusation_draft", {})
        solved = bool(draft.get("solved"))
        elapsed = draft.get("elapsed_seconds", get_elapsed_seconds(sess))
        mins, secs = elapsed // 60, elapsed % 60
        lines = [
            draft.get("ending", "The investigation has been closed."),
            "",
            f"FINAL SCORE: {sess['score']} / 100",
            f"RANK: {get_rank(sess['score'])}",
            f"WRONG ACCUSATIONS: {sess['wrong_accusations']}",
            f"TIME TAKEN: {mins:02d}:{secs:02d}",
        ]
        unlocked_now = draft.get("achievements", [])
        if unlocked_now:
            lines.append("")
            lines.append("ACHIEVEMENTS UNLOCKED:")
            for t in unlocked_now:
                lines.append(f"  ★ {t}")
        return make_response(
            sid, sess, "menu",
            "CASE SOLVED" if solved else "CASE CLOSED",
            "VERDICT RECORDED" if solved else "CASE FAILED",
            data["title"],
            lines,
            [
                {"id": "goto_leaderboards", "idx": "01", "label": "VIEW LEADERBOARDS", "icon": "star", "primary": True},
                {"id": "goto_difficulty", "idx": "02", "label": "PLAY ANOTHER CASE", "icon": "play"},
                {"id": "goto_main", "idx": "00", "label": "RETURN TO MAIN MENU", "icon": "back"},
            ],
        )

    sess["screen"] = "main_menu"
    return render_screen(sid, sess)


def handle_game_action(sess, action, value):
    data = sess.get("case_data")

    if action == "init":
        return
    if action == "goto_main":
        sess["screen"] = "main_menu"
    elif action == "goto_difficulty":
        sess["screen"] = "difficulty_menu"
    elif action == "pick_difficulty":
        sess["difficulty"] = value
        sess["screen"] = "case_list_menu"
    elif action == "goto_continue":
        sess["screen"] = "continue_menu"
    elif action == "goto_leaderboards":
        sess["screen"] = "leaderboards_menu"
    elif action == "goto_archives":
        sess["screen"] = "archives_menu"
    elif action == "goto_help":
        sess["screen"] = "help_menu"
    elif action == "goto_profile":
        sess["screen"] = "profile_menu"
    elif action == "goto_admin_panel":
        if sess.get("username") == ADMIN_USERNAME:
            sess["screen"] = "admin_panel"
    elif action == "goto_admin_accounts":
        if sess.get("username") == ADMIN_USERNAME:
            sess["screen"] = "admin_accounts"
    elif action == "goto_admin_stats":
        if sess.get("username") == ADMIN_USERNAME:
            sess["screen"] = "admin_stats"
    elif action == "start_case":
        if sess.get("username") == ADMIN_USERNAME:
            sess["screen"] = "admin_panel"
            return
        if value in CASES_BY_TITLE:
            load_case_into_session(sess, value, None)
            sess["screen"] = "case_intro"
            write_log("CASE", f"Started new case '{value}' for {sess.get('username') or 'Guest'}")
    elif action == "resume_case":
        username = sess.get("username")
        if username and value in CASES_BY_TITLE:
            pdata = load_json_file(get_user_file(username), {})
            saved = pdata.get("unfinished_games", {}).get(value)
            load_case_into_session(sess, value, saved)
            sess["screen"] = "case_menu"
            sess["last_message"] = f"Resumed '{value}'."
            sess["last_message_type"] = "info"
            write_log("CASE", f"Resumed case '{value}' for {username}")
    elif action == "goto_case_menu":
        sess["screen"] = "case_menu"
    elif action == "goto_locations":
        sess["screen"] = "locations_menu"
    elif action == "open_location":
        if data and value in data["locations"]:
            sess["active_location"] = value
            sess["screen"] = "objects_menu"
    elif action == "inspect_object":
        if data and sess.get("active_location"):
            obj = data["locations"][sess["active_location"]]["objects"].get(value)
            if obj:
                ev_id = obj["evidence"]
                if not ev_id:
                    sess["last_message"] = f"{obj['name']}: Nothing unusual found here."
                    sess["last_message_type"] = "info"
                elif ev_id in sess["collected_evidence"]:
                    desc = data["evidence"][ev_id]["description"]
                    sess["last_message"] = f"[ALREADY COLLECTED] {ev_id}: {desc}"
                    sess["last_message_type"] = "info"
                else:
                    sess["collected_evidence"].append(ev_id)
                    desc = data["evidence"][ev_id]["description"]
                    sc_msg = add_score(sess, 5, f"Evidence collected: {ev_id}")
                    sess["last_message"] = f"[EVIDENCE COLLECTED] {ev_id}: {desc}\n{sc_msg}"
                    sess["last_message_type"] = "evidence"
                    write_log("CLUE", f"{sess.get('username') or 'Guest'} collected {ev_id} in '{sess['case_title']}'")
    elif action == "goto_suspects":
        sess["screen"] = "suspects_menu"
    elif action == "open_suspect":
        if data and value in data["suspects"]:
            sess["active_suspect"] = value
            if value not in sess["interrogated"]:
                sess["interrogated"].append(value)
                name = data["suspects"][value]["name"]
                sess["last_message"] = add_score(sess, 5, f"First interview: {name}")
                sess["last_message_type"] = "score"
            sess["screen"] = "interrogate_menu"
    elif action == "back_to_suspect":
        sess["screen"] = "interrogate_menu"
    elif action == "ask_alibi":
        sk = sess["active_suspect"]
        s = data["suspects"][sk]
        record_question(sess, sk, "Alibi", s["alibi"])
        sess["last_message"] = f"{s['name']}: \"{s['alibi']}\""
        sess["last_message_type"] = "dialogue"
    elif action == "ask_statement":
        sk = sess["active_suspect"]
        s = data["suspects"][sk]
        record_question(sess, sk, "Statement", s["statement"])
        sess["last_message"] = f"{s['name']}: \"{s['statement']}\""
        sess["last_message_type"] = "dialogue"
    elif action == "goto_present":
        sess["screen"] = "present_evidence_menu"
    elif action == "present_evidence":
        sk = sess["active_suspect"]
        s = data["suspects"][sk]
        ev_id = str(value).upper()
        triggers = s.get("unlocks", {})
        if ev_id in triggers:
            trig = triggers[ev_id]
            reply, stat, pts = trig[0], trig[1], trig[2]
            req_ev = trig[4] if len(trig) >= 5 else None
            if req_ev and req_ev not in sess["collected_evidence"]:
                reply = trig[5] if len(trig) >= 6 else "That proves nothing about me."
                msg = f"{s['name']}: \"{reply}\""
                mtype = "dialogue"
            else:
                if stat:
                    update_stat(sess, sk, stat, pts)
                msg = f"{s['name']}: \"{reply}\""
                mtype = "evidence"
                if len(trig) >= 4 and trig[3]:
                    grant = trig[3]
                    if grant not in sess["collected_evidence"]:
                        sess["collected_evidence"].append(grant)
                        sc_msg = add_score(sess, 5, f"Unlocked evidence: {grant}")
                        msg += f"\n[NEW CLUE] {grant}: {data['evidence'][grant]['description']}\n{sc_msg}"
        else:
            reply = "I don't see how that proves anything."
            update_stat(sess, sk, "trust", -5)
            msg = f"{s['name']}: \"{reply}\" (Trust -5)"
            mtype = "warning"
        record_question(sess, sk, f"Presented {ev_id}", reply)
        sess["last_message"] = msg
        sess["last_message_type"] = mtype
        sess["screen"] = "interrogate_menu"
    elif action == "goto_board":
        sess["screen"] = "board_menu"
    elif action == "goto_connect":
        sess["screen"] = "connect_menu"
    elif action == "submit_connection":
        chosen = set(str(x).upper() for x in (value or []))
        if len(chosen) < 2:
            sess["last_message"] = "Select at least two different evidence items."
            sess["last_message_type"] = "warning"
            return
        for pair, text, target, pts in data["connections"]:
            if chosen == set(pair):
                if text not in sess["discovered_links"]:
                    sess["discovered_links"].append(text)
                    if target:
                        update_stat(sess, target, "suspicion", pts)
                    sc_msg = add_score(sess, 10, f"Connection: {text}")
                    sess["last_message"] = f"[DEDUCTION UNLOCKED] {text}\n{sc_msg}"
                    sess["last_message_type"] = "evidence"
                else:
                    sess["last_message"] = f"Already discovered: {text}"
                    sess["last_message_type"] = "info"
                return
        sc_msg = add_score(sess, -5, "Incorrect clue connection")
        sess["last_message"] = f"No meaningful connection found.\n{sc_msg}"
        sess["last_message_type"] = "warning"
    elif action == "goto_hints":
        sess["screen"] = "hints_menu"
    elif action == "goto_verify":
        sess["screen"] = "verify_menu"
    elif action == "verify_evidence":
        if value in sess["collected_evidence"]:
            verdict = verify_one_evidence(data, value)
            if "verified_evidence" not in sess:
                sess["verified_evidence"] = {}
            sess["verified_evidence"][value] = verdict
            if verdict == "RELIABLE":
                sess["last_message"] = f"[VERDICT: RELIABLE] {value} directly supports a deduction or final proof."
                sess["last_message_type"] = "evidence"
            else:
                sess["last_message"] = f"[VERDICT: MISLEADING] {value} does not connect to the core proof (possible red herring)."
                sess["last_message_type"] = "warning"
    elif action == "use_hint":
        if value in data["hints"]:
            text = data["hints"][value]
            if value not in sess["used_hints"]:
                sess["used_hints"].append(value)
                sc_msg = add_score(sess, -5, "Hint requested")
                sess["last_message"] = f"[HINT {value}] {text}\n{sc_msg}"
            else:
                sess["last_message"] = f"[HINT {value}] {text}"
            sess["last_message_type"] = "info"
    elif action == "goto_accusation":
        sess["accusation_draft"] = {}
        sess["screen"] = "accusation_target"
    elif action == "pick_finding":
        sess["accusation_draft"]["finding"] = value
        sess["screen"] = "accusation_helper"
    elif action == "pick_culprit":
        sess["accusation_draft"]["target"] = value
        sess["screen"] = "accusation_motive"
    elif action == "pick_motive":
        sess["accusation_draft"]["motive"] = value
        sess["screen"] = "accusation_evidence"
    elif action == "submit_accusation":
        sol = data["solution"]
        draft = sess["accusation_draft"]
        selected = set(str(x).upper() for x in (value or []))
        if sol.get("type") == "departure":
            correct_target = draft.get("finding") == sol["finding"] and draft.get("target") == sol["helper"]
        else:
            correct_target = draft.get("target") == sol["culprit"]

        if not correct_target:
            sess["wrong_accusations"] += 1
            sc_msg = add_score(sess, -20, "Incorrect accusation")
            sess["last_message"] = f"[WRONG ACCUSATION] That does not match the facts.\n{sc_msg}"
            sess["last_message_type"] = "error"
        else:
            req_all = sol.get("required_all", [])
            req_pool = sol.get("required_pool", [])
            pool_min = sol.get("pool_min", 0)
            valid = draft.get("motive") == sol["motive"]
            for ev_id in req_all:
                if ev_id not in sess["collected_evidence"] or ev_id not in selected:
                    valid = False
            if req_pool:
                count = sum(1 for ev_id in req_pool if ev_id in sess["collected_evidence"] and ev_id in selected)
                if count < pool_min:
                    valid = False
            if valid:
                sc_msg = add_score(sess, 15, "Supported final accusation")
                sess["last_message"] = f"[CASE SOLVED]\n{sc_msg}"
                sess["last_message_type"] = "evidence"
                fin_data, new_ach = save_finished_game(sess, True)
                sess["accusation_draft"] = {
                    "solved": True,
                    "ending": sol["ending"],
                    "elapsed_seconds": fin_data["elapsed_seconds"],
                    "achievements": new_ach,
                }
                sess["screen"] = "case_over"
                return
            sess["wrong_accusations"] += 1
            sc_msg = add_score(sess, -10, "Unsupported accusation")
            sess["last_message"] = f"[INSUFFICIENT EVIDENCE] Missing required proof or motive.\n{sc_msg}"
            sess["last_message_type"] = "warning"

        if sess["wrong_accusations"] >= 3:
            fin_data, new_ach = save_finished_game(sess, False)
            sess["accusation_draft"] = {
                "solved": False,
                "ending": "You exhausted all 3 accusation attempts. The case file has been sealed.",
                "elapsed_seconds": fin_data["elapsed_seconds"],
                "achievements": new_ach,
            }
            sess["screen"] = "case_over"
        else:
            sess["screen"] = "case_menu"
    elif action == "save_and_exit":
        if save_unfinished_game(sess):
            sess["last_message"] = "Game progress saved."
            sess["last_message_type"] = "evidence"
        else:
            sess["last_message"] = "Please login to use Save game feature."
            sess["last_message_type"] = "info"
        sess["screen"] = "main_menu"


@app.route("/api/status", methods=["GET"])
def api_status():
    write_log("CONNECT", f"GET /api/status from {request.remote_addr} -> ONLINE ({len(CASE_ORDER)} cases)")
    return jsonify({"online": True, "cases": len(CASE_ORDER), "server": "The Last Witness"})


@app.route("/api/cases", methods=["GET"])
def api_cases():
    write_log("SEND", f"GET /api/cases -> {len(CASE_ORDER)} case files")
    return jsonify({"cases": CASE_ORDER})


@app.route("/api/register", methods=["POST"])
def api_register():
    body = request.get_json(silent=True) or {}
    username = str(body.get("username", "")).strip()
    email = str(body.get("email", "")).strip()
    password = str(body.get("password", ""))

    profiles = load_json_file(PROFILES_PATH, [])
    if not isinstance(profiles, list):
        profiles = []

    ok_user, msg_user = check_username_valid(username, profiles)
    if not ok_user:
        write_log("AUTH", f"REGISTER rejected user='{username}' -> {msg_user}")
        return jsonify({"ok": False, "error": msg_user}), 400
    if not email or "@" not in email:
        return jsonify({"ok": False, "error": "Please enter a valid email address."}), 400
    if not check_password_rules(password):
        return jsonify({"ok": False, "error": "Password must meet all four security rules."}), 400

    pw_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    new_user = {
        "username": username,
        "email": email,
        "password_hashed": pw_hash,
        "total_score": 0,
    }
    profiles.append(new_user)
    save_json_file(PROFILES_PATH, profiles)
    save_json_file(get_user_file(username), {"unfinished_games": {}, "completed_cases": [], "total_score": 0, "achievements": []})
    write_log("AUTH", f"REGISTER success user='{username}' -> saved to user_profiles.json & {username}.json")
    return jsonify({"ok": True, "user": {"username": username, "email": email, "totalScore": 0}})


@app.route("/api/login", methods=["POST"])
def api_login():
    body = request.get_json(silent=True) or {}
    username = str(body.get("username", "")).strip()
    password = str(body.get("password", ""))

    profiles = load_json_file(PROFILES_PATH, [])
    for p in profiles if isinstance(profiles, list) else []:
        if p.get("username", "").lower() == username.lower():
            stored = p.get("password_hashed", "")
            try:
                matched = bcrypt.checkpw(password.encode("utf-8"), stored.encode("utf-8"))
            except ValueError:
                matched = False
            if matched:
                write_log("AUTH", f"LOGIN success user='{p['username']}' from {request.remote_addr}")
                return jsonify({
                    "ok": True,
                    "user": {
                        "username": p["username"],
                        "email": p.get("email", ""),
                        "totalScore": p.get("total_score", 0),
                    },
                })
            break

    write_log("AUTH", f"LOGIN failed user='{username}' from {request.remote_addr}")
    return jsonify({"ok": False, "error": "Invalid username or password."}), 401


@app.route("/api/leaderboard", methods=["GET"])
def api_leaderboard():
    profiles = load_json_file(PROFILES_PATH, [])
    players_only = [p for p in (profiles if isinstance(profiles, list) else []) if p.get("username") != ADMIN_USERNAME]
    ranked = sort_by_key_desc(players_only, "total_score")
    out = [{"username": p.get("username", "Unknown"), "total_score": p.get("total_score", 0)} for p in ranked]
    write_log("SEND", f"GET /api/leaderboard -> {len(out)} detectives")
    return jsonify({"global": out})


@app.route("/api/game/action", methods=["POST"])
def api_game_action():
    body = request.get_json(silent=True) or {}
    session_id = body.get("session_id")
    username = body.get("username")
    action = body.get("action", "init")
    value = body.get("value")

    sid, sess = get_session(session_id, username)
    write_log("RECV", f"POST /api/game/action | sid={sid[:8]} | user={sess.get('username') or 'Guest'} | action={action} | value={value}")
    handle_game_action(sess, action, value)
    payload = render_screen(sid, sess)
    write_log("SEND", f"screen={payload['screen']} | title='{payload['title']}' | options={len(payload['options'])}")
    return jsonify(payload)


@app.route("/api/logs", methods=["GET"])
def api_logs():
    try:
        with open(LOG_PATH, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()[-40:]
    except FileNotFoundError:
        lines = []
    return jsonify({"lines": lines})


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    target = os.path.join(DIST_DIR, path)
    if path and os.path.isfile(target):
        return send_from_directory(DIST_DIR, path)
    return send_from_directory(DIST_DIR, "index.html")


ensure_admin_account()

if __name__ == "__main__":
    write_log("SERVER", f"Flask bridge started on http://127.0.0.1:5000 ({len(CASE_ORDER)} cases loaded from Python modules)")
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=True)
