import bcrypt
import time
import msvcrt
import os
import json
from the_perfect_lie import play_the_perfect_lie
from the_last_phone_call import play_the_last_phone_call
from the_missing_bride import play_the_missing_bride
from the_midnight_alibi import play_the_midnight_alibi
from the_man_who_died_twice import play_the_man_who_died_twice
from the_stolen_answers import play_the_stolen_answers
from ashes_of_the_past import play_ashes_of_the_past
from the_vanishing_guest import play_the_vanishing_guest

user_profiles = []
screen = ""
current_user = "Guest"
login_time = "Not logged in"
session_start_time = None
header_start_time = time.time()
SCREEN_WIDTH = 100
LEFT_W = 32
GAP_W = 32
RIGHT_W = 36

if os.name == "nt":
    os.system("")

CASE_FUNCTIONS = {
    "The Stolen Answers": play_the_stolen_answers,
    "The Perfect Lie": play_the_perfect_lie,
    "The Last Phone Call": play_the_last_phone_call,
    "The Missing Bride": play_the_missing_bride,
    "Ashes of the Past": play_ashes_of_the_past,
    "The Midnight Alibi": play_the_midnight_alibi,
    "The Man Who Died Twice": play_the_man_who_died_twice,
    "The Vanishing Guest": play_the_vanishing_guest,
}

def load_json_file(path, default):
    try:
        with open(path, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return default

def save_json_file(path, data):
    try:
        with open(path, "w") as file:
            json.dump(data, file, indent=4)
    except OSError:
        print(f"\nError: could not save {path}.")

def data_importer():
    global user_profiles
    data = load_json_file("user_profiles.json", [])
    user_profiles = data if isinstance(data, list) else []

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[H", end="", flush=True)

def get_session_str():
    if session_start_time is None:
        return "Session: Not logged in"
    total_sec = int(time.time() - session_start_time)
    mins = total_sec // 60
    secs = total_sec % 60
    return f"Session: {mins:02d}:{secs:02d}"

def format_header_line():
    still_dur = 15.0
    out_dur = 2.0
    in_dur = 2.0
    cycle = still_dur + out_dur + in_dur
    t = max(0.0, time.time() - header_start_time)
    state = int(t // cycle) % 2
    next_state = (state + 1) % 2
    in_cycle = t % cycle
    headers = [
        ("The Last Witness", "Software Engineering (B) - Fall 2026"),
        (current_user, get_session_str()),
    ]
    old_left, old_right = headers[state][0][:LEFT_W], headers[state][1][:RIGHT_W]
    new_left, new_right = headers[next_state][0][:LEFT_W], headers[next_state][1][:RIGHT_W]

    if in_cycle < still_dur:
        return f"{old_left:<{LEFT_W}}{' ' * GAP_W}{old_right:>{RIGHT_W}}"
    elif in_cycle < still_dur + out_dur:
        progress = (in_cycle - still_dur) / out_dur
        kl = int(progress * len(old_left))
        kr = int(progress * len(old_right))
        left_part = old_left[:max(0, len(old_left) - kl)].rjust(len(old_left)).ljust(LEFT_W)
        right_part = old_right[min(len(old_right), kr):].ljust(len(old_right)).rjust(RIGHT_W)
        return f"{left_part}{' ' * GAP_W}{right_part}"
    else:
        progress = (in_cycle - still_dur - out_dur) / in_dur
        kl = int(progress * len(new_left))
        kr = int(progress * len(new_right))
        left_part = new_left[:min(len(new_left), kl)].rjust(len(new_left)).ljust(LEFT_W)
        right_part = new_right[max(0, len(new_right) - kr):].ljust(len(new_right)).rjust(RIGHT_W)
        return f"{left_part}{' ' * GAP_W}{right_part}"

def update_header_top():
    print(f"\033[s\033[1;1H{format_header_line()}\033[K\033[u", end="", flush=True)

def print_header():
    clear_screen()
    print(format_header_line())
    print("=" * SCREEN_WIDTH)

def live_input(prompt):
    print(prompt, end="", flush=True)
    buf = ""
    last_draw = 0.0
    while True:
        loop_start_in = time.perf_counter()
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):
                msvcrt.getwch()
            elif ch in ("\r", "\n"):
                print()
                return buf
            elif ch == "\x08":
                if buf:
                    buf = buf[:-1]
                    print("\b \b", end="", flush=True)
            elif ch == "\x03":
                raise KeyboardInterrupt
            elif ch.isprintable():
                buf += ch
                print(ch, end="", flush=True)
        now = time.perf_counter()
        if now - last_draw >= 0.1:
            update_header_top()
            last_draw = now
        elapsed_in = time.perf_counter() - loop_start_in
        if elapsed_in < (1 / 30):
            time.sleep((1 / 30) - elapsed_in)

def get_int_input(prompt):
    raw = live_input(prompt).strip()
    try:
        return int(raw)
    except ValueError:
        return None

def sort_by_key_desc(items, key_name):
    result = list(items)
    for i in range(len(result)):
        for j in range(i + 1, len(result)):
            val_i = result[i].get(key_name, 0)
            val_j = result[j].get(key_name, 0)
            if val_j > val_i:
                temp = result[i]
                result[i] = result[j]
                result[j] = temp
    return result

def launch_case(case_func, saved_state=None):
    player_data = load_json_file(current_user + ".json", {})
    result = case_func(saved_state, print_header)
    result_type = result[0]
    result_data = result[1]

    if result_type == 1:
        if "unfinished_games" not in player_data or not isinstance(player_data["unfinished_games"], dict):
            player_data["unfinished_games"] = {}
        player_data["unfinished_games"][result_data["case_name"]] = result_data
    elif result_type == 2:
        if "completed_cases" not in player_data or not isinstance(player_data["completed_cases"], list):
            player_data["completed_cases"] = []
        player_data["completed_cases"].append(result_data)
        player_data["total_score"] = player_data.get("total_score", 0) + result_data["score"]
        unfinished = player_data.get("unfinished_games", {})
        if result_data["case_name"] in unfinished:
            del unfinished[result_data["case_name"]]
        for profile in user_profiles:
            if profile["username"] == current_user:
                profile["total_score"] = profile.get("total_score", 0) + result_data["score"]
        save_json_file("user_profiles.json", user_profiles)

    save_json_file(current_user + ".json", player_data)

def get_password_live(prompt, enable_toggle, frame_time, show_status=True):
    password = ""
    show_password = False
    needs_redraw = True
    last_hdr = 0.0
    print("\033[s", end="", flush=True)
    while True:
        loop_start_pw = time.perf_counter()
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):
                msvcrt.getwch()
            elif ch in ("\r", "\n"):
                print("\033[u\033[J", end="", flush=True)
                print(prompt + "*" * len(password))
                break
            elif ch == "\x08":
                password = password[:-1]
                needs_redraw = True
            elif ch == "\t" and enable_toggle:
                show_password = not show_password
                needs_redraw = True
            elif ch == "\x03":
                raise KeyboardInterrupt
            elif ch.isprintable():
                password += ch
                needs_redraw = True

        if needs_redraw:
            display = password if show_password else "*" * len(password)
            print("\033[u\033[J", end="")
            print(f"{prompt}{display}")
            if enable_toggle:
                print("(Press Tab to Show/Hide | Enter to submit)")
            else:
                print("(Enter to submit)")
            if show_status:
                live_status = password_check(password)[1]
                for rule, status in live_status.items():
                    print(f"  {rule} {status}")
            print("", end="", flush=True)
            needs_redraw = False

        elapsed_pw = time.perf_counter() - loop_start_pw
        if elapsed_pw < frame_time:
            time.sleep(frame_time - elapsed_pw)
    return password

def check_username(username : str) :
    for i in username:
        if not(i == '@' or i == '_'):
            if i.isalnum() == False:
                return [False,'special chracter']
    for data_ in user_profiles:
        if data_["username"] == username:
            return [False, 'not_unique']
    return [True , "valid"]
 
def password_check(password : str) :
    pass_has_lower = False
    pass_has_upper = False
    pass_has_specail = False
    pass_space = True

    password_status = {
        "Password shall have at least 1 lowwer case :" : pass_has_lower,
        "Password shall have at least 1 uppercase :" : pass_has_upper,
        "Password shall have at least 1 special character : ": pass_has_specail,
        "Password can not contain any spaces :" : pass_space,
    }
    for i in password:
        if i.isalnum() == False :
            password_status["Password shall have at least 1 special character : "] = True
        if not(i.upper() == i) :
            password_status["Password shall have at least 1 lowwer case :"] = True
        if not(i.lower() == i) :
            password_status["Password shall have at least 1 uppercase :"] = True
        if (i == " "):
            password_status["Password can not contain any spaces :"] = False

    password_valid_result = password_status["Password shall have at least 1 uppercase :"] and password_status["Password shall have at least 1 lowwer case :"] and password_status["Password shall have at least 1 special character : "] and password_status["Password can not contain any spaces :"]
    return ([password_valid_result , password_status])

def login_validator(username : str , password : str):
    for data_ in user_profiles:
        if username == data_["username"]:
            hash_password_str = data_["password_hashed"]
            new_password_byte = password.encode("utf-8")
            hash_password_byte = hash_password_str.encode("utf-8")

            if (bcrypt.checkpw(new_password_byte , hash_password_byte)):
                return True
            else:
                return False 


data_importer()

running = True
frame_time = 1 / 30
while running:
    loop_start = time.perf_counter()

    print_header()

    intro_message = """                       WELCOME TO THE LAST WITNESS
Built by : Syed Meesum Abbas
           Meesum Riasat
           Rida Sarfraz
           Farzeen Irfan
           
Summary : The player first registers or logs in. After login, the player opens the detective dashboard and
        chooses a case and difficulty. During the investigation, the player can visit locations, inspect 
        evidence, question suspects, connect clues, verify evidence, read the case journal, and request hints.
        The player then makes a final accusation and receives an ending, score, rank, and achievements. 
        
        Please Login or Register.
        Press 1 for Login 
        Press 2 for Register
        Press 0 for Exit"""

    screen = intro_message

    print(screen)

    type_login = get_int_input("\n\nEnter your choice : ")

    if type_login == 0:
        running = False
        continue
    if type_login not in (1, 2):
        print("\nInvalid choice. Please enter 0, 1, or 2.")
        live_input("\n\nPress Enter to continue...")
        continue

    logged_in = False

    user_data = {
        "username" :"",
        "email" : "",
        "password_hashed" : "",
        "total_score" : 0,
    }

    while(not(logged_in)):
        screen = ""
        print_header()
        if(type_login == 1):
            print("LOGIN")
            username_ = input("\n\nEnter your Username : ")
            print("\n")
            password = get_password_live("Enter your password : ", False, frame_time, show_status=False)
            log_in_valid = login_validator(username_ , password)
            if (log_in_valid):
                current_user = username_
                login_time = time.strftime("%Y-%m-%d %H:%M:%S")
                session_start_time = time.time()
                logged_in = True
            else:
                print("\nInvalid username or password. Please try again.")
                live_input("\n\nPress Enter to continue...")


        elif(type_login == 2):
            username_valid = False
            while(not(username_valid)):
                print_header()
                screen = """
Rules for Usernames :
    1. A username must be unique and will be rejected if it is already taken
    2. No specail characters or space is allowed excpet of '@' and '_'

Rules for passowrd:
    1. It shall have at least 1 special character.
    2. It shall at least have 1 capital letter.
    3. It shall at least have 1 smalll letter.
    4. The password can not contain any spaces.
"""
                print(screen)
                username_ = input("\n\nEnter your Username : ")
                username_result = check_username(username_)
                if(username_result[0]):
                    username_valid = True
                    user_data["username"] = username_
                    enable_toggle = input("\n\nEnable show/hide password toggle? (y/n) : ").strip().lower() == "y"
                    print("\n")
                    password = get_password_live("Enter your password : ", enable_toggle, frame_time)
                    password_check_valid = False
                    while(not(password_check_valid)):
                        password_valid = password_check(password)
                        if(password_valid[0]):

                            salt = bcrypt.gensalt()
                            password_bytes = password.encode("utf-8")
                            password_hashed_bytes = bcrypt.hashpw(password_bytes, salt)
                            password_hashed = password_hashed_bytes.decode('utf-8')
                            user_data["password_hashed"] = password_hashed

                            email  = input("\n\nEnter your email : ")
                            user_data["email"] = email

                            password_check_valid = True
                            current_user = username_
                            login_time = time.strftime("%Y-%m-%d %H:%M:%S")
                            session_start_time = time.time()
                            logged_in = True

                            user_profiles.append(user_data)

                            save_json_file("user_profiles.json", user_profiles)
                            save_json_file(username_ + ".json", {"unfinished_games": {}, "completed_cases": [], "total_score": 0})
                            print(f"Account opened succedfully !! for {username_}")
                            live_input("\n\nPress Enter to continue...")
                        else:
                            print_header()
                            print("""
    Your entered password is not upto the security standards and can cause security breaches in your account ,so re enter the password with considering follwing rules: 
                        
    Rules for passowrd:
        1. It shall have at least 1 special character.
        2. It shall at least have 1 capital letter.
        3. It shall at least have 1 smalll letter.
        4. The password can not contain any spaces.
""")
                            enable_toggle = input("\n\nEnable show/hide password toggle? (y/n) : ").strip().lower() == "y"
                            print("\n")
                            password = get_password_live("Re-enter your password : ", enable_toggle, frame_time)
                else:
                    print(f" Sorry! Your Username is not acceptable because it is {username_result[1]}")
                    input("\n\nPress Enter to continue...")

        else:
            break

    if not logged_in:
        continue

    game_on = True
    while(game_on):
        print_header()

        print(f"""

Welcome {current_user} ! to THE LAST WITNESS.

                Main Menu :
    1. Start New case          : There's a new case on the board get to work
    2. Continue Investiigation : An unfinished investigation is still haunting you.
    3. Case Archives           : Revisit Old Cases.
    4. Detective Statistic     : Chechk your Track Records
    5. How to Play             : New to the game? Get yourself acquainted
    6. Exit Game               : Even detectives need to clock out

""")
        menu_option = get_int_input("\n\nEnter your choice (1-6) : ")

        if(menu_option == 1):
            menu_option_valid = False
            while (menu_option_valid == False):
                print_header()
                print("Welcome to New game ")
                print("""
    Select Level:
    1. Easy
    2. Medium
    3. Hard
    0. Back
""")
                difficulty_level = get_int_input("\n\nEnter your difficulty choice (0-3) : ")
                if difficulty_level == 0:
                    menu_option_valid = True
                elif difficulty_level == 1:
                    menu_option_valid = True
                    print("""
        Select the case you want to solve:
        1. The Stolen Answers
""")
                    case_choice = get_int_input("\n\nEnter your case choice (1) : ")
                    if case_choice == 1:
                        launch_case(play_the_stolen_answers)
                elif difficulty_level == 2:
                    menu_option_valid = True
                    print("""
        Select the case you want to solve:
        1. The Perfect Lie
        2. The Last Phone Call
        3. The Missing Bride
        4. Ashes of the Past
""")
                    case_choice = get_int_input("\n\nEnter your case choice (1-4) : ")
                    if case_choice == 1:
                        launch_case(play_the_perfect_lie)
                    elif case_choice == 2:
                        launch_case(play_the_last_phone_call)
                    elif case_choice == 3:
                        launch_case(play_the_missing_bride)
                    elif case_choice == 4:
                        launch_case(play_ashes_of_the_past)
                elif difficulty_level == 3:
                    menu_option_valid = True
                    print("""
        Select the case you want to solve:
        1. The Midnight Alibi
        2. The Man Who Died Twice
        3. The Vanishing Guest
""")
                    case_choice = get_int_input("\n\nEnter your case choice (1-3) : ")
                    if case_choice == 1:
                        launch_case(play_the_midnight_alibi)
                    elif case_choice == 2:
                        launch_case(play_the_man_who_died_twice)
                    elif case_choice == 3:
                        launch_case(play_the_vanishing_guest)
                else:
                    print("Invalid input please select difficulty level between 0 and 3!!")
                    live_input("\n\nPress Enter to continue...")

        elif(menu_option == 2):
            print_header()
            print("========== CONTINUE INVESTIGATION ==========")
            player_data = load_json_file(current_user + ".json", {})
            unfinished = player_data.get("unfinished_games", {})
            if not isinstance(unfinished, dict) or not unfinished:
                print("\nNo unfinished games found.")
                live_input("\n\nPress Enter to continue...")
            else:
                saved_names = list(unfinished.keys())
                for idx, name in enumerate(saved_names, start=1):
                    state = unfinished[name]
                    ev_count = len(state.get("collected_evidence", []))
                    sc = state.get("score", 0)
                    print(f"{idx}. {name} | Score: {sc}/100 | Evidence: {ev_count}")
                print("0. Back")
                pick = get_int_input("\n\nSelect saved case to resume : ")
                if pick is not None and 1 <= pick <= len(saved_names):
                    chosen_name = saved_names[pick - 1]
                    case_func = CASE_FUNCTIONS.get(chosen_name)
                    if case_func:
                        launch_case(case_func, unfinished[chosen_name])
                    else:
                        print("\nCase module not found.")
                        live_input("\n\nPress Enter to continue...")
                elif pick != 0:
                    print("\nInvalid selection.")
                    live_input("\n\nPress Enter to continue...")

        elif(menu_option == 3):
            print_header()
            print("========== CASE ARCHIVES ==========")
            player_data = load_json_file(current_user + ".json", {})
            completed = player_data.get("completed_cases", [])
            if not completed:
                print("\nNo completed cases yet.")
            else:
                for idx, item in enumerate(completed, start=1):
                    status = "Solved" if item.get("solved") else "Failed"
                    print(f"{idx}. {item.get('case_name', 'Unknown')} | {status} | Score: {item.get('score', 0)}/100 | Rank: {item.get('rank', 'N/A')}")
            live_input("\n\nPress Enter to continue...")

        elif(menu_option == 4):
            while True:
                print_header()
                print("========== STATISTICS & LEADERBOARDS ==========")
                print("1. My Detective Statistics")
                print("2. Local Leaderboard (My Best Cases)")
                print("3. Global Leaderboard (All Players)")
                print("0. Back")
                sub = get_int_input("\n\nEnter your choice (0-3) : ")
                if sub == 0:
                    break
                elif sub == 1:
                    print_header()
                    print("========== MY STATISTICS ==========")
                    player_data = load_json_file(current_user + ".json", {})
                    completed = player_data.get("completed_cases", [])
                    unfinished = player_data.get("unfinished_games", {})
                    solved_count = sum(1 for c in completed if c.get("solved"))
                    print(f"\nDetective: {current_user}")
                    print(f"Total Score: {player_data.get('total_score', 0)}")
                    print(f"Completed Cases: {len(completed)} (Solved: {solved_count})")
                    print(f"Unfinished Cases: {len(unfinished) if isinstance(unfinished, dict) else 0}")
                    live_input("\n\nPress Enter to continue...")
                elif sub == 2:
                    print_header()
                    print("========== LOCAL LEADERBOARD ==========")
                    player_data = load_json_file(current_user + ".json", {})
                    completed = player_data.get("completed_cases", [])
                    if not completed:
                        print("\nNo completed cases yet.")
                    else:
                        ranked = sort_by_key_desc(completed, "score")
                        for idx, c in enumerate(ranked, start=1):
                            status = "Solved" if c.get("solved") else "Failed"
                            print(f"{idx}. {c.get('case_name', 'Unknown')} | Score: {c.get('score', 0)}/100 | {status} | {c.get('rank', 'N/A')}")
                    live_input("\n\nPress Enter to continue...")
                elif sub == 3:
                    print_header()
                    print("========== GLOBAL LEADERBOARD ==========")
                    all_profiles = load_json_file("user_profiles.json", [])
                    if not all_profiles:
                        print("\nNo players registered yet.")
                    else:
                        ranked = sort_by_key_desc(all_profiles, "total_score")
                        for idx, p in enumerate(ranked, start=1):
                            print(f"{idx}. {p.get('username', 'Unknown'):<25} Total Score: {p.get('total_score', 0)}")
                    live_input("\n\nPress Enter to continue...")
                else:
                    print("\nInvalid choice.")
                    live_input("\n\nPress Enter to continue...")

        elif(menu_option == 5):
            print_header()
            print("========== HOW TO PLAY ==========")
            print("\n1. Start a New Case or Continue an unfinished investigation.")
            print("2. Investigate Locations and inspect objects to collect evidence.")
            print("3. Interrogate Suspects and present evidence to unlock new clues.")
            print("4. Use the Evidence Board to review collected clues and history.")
            print("5. Connect Evidence IDs to uncover deductions and earn points.")
            print("6. Make a Final Accusation with the culprit, motive, and proof.")
            live_input("\n\nPress Enter to continue...")

        elif(menu_option == 6):
            game_on = False
            print_header()
            print("                         GOOD BYE!!")
            current_user = "Guest"
            login_time = "Not logged in"
            session_start_time = None
            live_input("\n\nPress Enter to return to Login screen...")

        else:
            print("Invalid option selected. Please enter 1-6.")
            live_input("\n\nPress Enter to continue...")

    elapsed = time.perf_counter() - loop_start
    if elapsed < frame_time:
        time.sleep(frame_time - elapsed)
