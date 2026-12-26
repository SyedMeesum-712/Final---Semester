import time

def run_case(case_data, saved_state=None, header_func=None):
    def my_len(seq):
        count = 0
        for _ in seq:
            count += 1
        return count

    def clamp(val, low, high):
        if val < low:
            return low
        if val > high:
            return high
        return val

    def all_in(items, container):
        for item in items:
            if item not in container:
                return False
        return True

    def has_duplicates(items):
        seen = []
        for item in items:
            if item in seen:
                return True
            seen.append(item)
        return False

    locations = case_data["locations"]
    evidence = case_data["evidence"]
    suspects = {}
    for key, s in case_data["suspects"].items():
        suspects[key] = dict(s)
    connections = case_data["connections"]
    hints = case_data["hints"]
    solution = case_data["solution"]

    score = 0
    wrong_accusations = 0
    collected_evidence = []
    interrogated = []
    discovered_links = []
    used_hints = []
    interrogation_history = {}
    verified_evidence = {}
    prior_elapsed = 0.0
    case_start_time = time.time()

    if saved_state:
        score = saved_state.get("score", 0)
        wrong_accusations = saved_state.get("wrong_accusations", 0)
        collected_evidence = list(saved_state.get("collected_evidence", []))
        interrogated = list(saved_state.get("interrogated", []))
        discovered_links = list(saved_state.get("discovered_links", []))
        used_hints = list(saved_state.get("used_hints", []))
        interrogation_history = dict(saved_state.get("interrogation_history", {}))
        verified_evidence = dict(saved_state.get("verified_evidence", {}))
        prior_elapsed = saved_state.get("elapsed_seconds", 0.0)
        saved_suspects = saved_state.get("suspect_stats", {})
        for key in suspects:
            if key in saved_suspects:
                suspects[key]["trust"] = saved_suspects[key]["trust"]
                suspects[key]["suspicion"] = saved_suspects[key]["suspicion"]

    def get_elapsed_seconds():
        return int(prior_elapsed + (time.time() - case_start_time))

    def show_header():
        if header_func:
            header_func()

    def pause():
        input("\n\nPress Enter to continue...")

    def add_score(points, reason):
        nonlocal score
        prev = score
        score = clamp(score + points, 0, 100)
        diff = score - prev
        if diff > 0:
            print(f"\n[SCORE] +{diff} points: {reason}")
        elif diff < 0:
            print(f"\n[SCORE] {diff} points: {reason}")
        else:
            print(f"\n[SCORE] No change: {reason}")
        print(f"Score: {score} / 100")

    def update_stat(suspect_id, stat, points):
        suspects[suspect_id][stat] = clamp(suspects[suspect_id][stat] + points, 0, 100)

    def record_question(suspect_id, question, answer):
        if suspect_id not in interrogation_history:
            interrogation_history[suspect_id] = []
        entry = [question, answer]
        if entry not in interrogation_history[suspect_id]:
            interrogation_history[suspect_id].append(entry)

    def get_rank():
        if score >= 90:
            return "Master Detective"
        elif score >= 75:
            return "Elite Investigator"
        elif score >= 60:
            return "Senior Detective"
        elif score >= 40:
            return "Detective"
        return "Rookie Investigator"

    def collect_evidence(ev_id):
        if ev_id == "":
            return
        item = evidence[ev_id]
        if ev_id in collected_evidence:
            print(f"\n[ALREADY COLLECTED] {ev_id}: {item['description']}")
            return
        collected_evidence.append(ev_id)
        print(f"\n[EVIDENCE COLLECTED] {ev_id}: {item['description']}")
        add_score(5, "Evidence collected: " + ev_id)

    def verify_one_evidence(ev_id):
        req_all = solution.get("required_all", [])
        req_pool = solution.get("required_pool", [])
        if ev_id in req_all or ev_id in req_pool:
            return "RELIABLE"
        for pair, text, target, pts in connections:
            if ev_id in pair:
                return "RELIABLE"
        return "MISLEADING"

    def build_save_data():
        stats = {}
        for key in suspects:
            stats[key] = {"trust": suspects[key]["trust"], "suspicion": suspects[key]["suspicion"]}
        return {
            "case_name": case_data["title"],
            "score": score,
            "wrong_accusations": wrong_accusations,
            "collected_evidence": collected_evidence,
            "interrogated": interrogated,
            "discovered_links": discovered_links,
            "used_hints": used_hints,
            "interrogation_history": interrogation_history,
            "verified_evidence": verified_evidence,
            "elapsed_seconds": get_elapsed_seconds(),
            "suspect_stats": stats,
        }

    def build_finish_data(solved):
        return {
            "case_name": case_data["title"],
            "solved": solved,
            "score": score,
            "rank": get_rank(),
            "wrong_accusations": wrong_accusations,
            "collected_evidence": collected_evidence,
            "discovered_links": discovered_links,
            "elapsed_seconds": get_elapsed_seconds(),
            "total_evidence_count": my_len(evidence),
            "total_connections_count": my_len(connections),
            "hints_used_count": my_len(used_hints),
            "verified_evidence_count": my_len(verified_evidence),
        }

    def detective_board():
        show_header()
        print("========== EVIDENCE & DETECTIVE BOARD ==========")
        print("\nCOLLECTED EVIDENCE:")
        if not collected_evidence:
            print("No evidence collected.")
        else:
            for ev_id in collected_evidence:
                item = evidence[ev_id]
                tag = ""
                if ev_id in verified_evidence:
                    tag = f" [{verified_evidence[ev_id]}]"
                print(f"{ev_id}{tag} | {item['description']} ({item['location']} - {item['object']})")

        print("\nDISCOVERED CONNECTIONS:")
        if not discovered_links:
            print("No connections discovered.")
        else:
            for link in discovered_links:
                print("-", link)

        print("\nSUSPECTS:")
        for key, person in suspects.items():
            mark = " [✓]" if key in interrogated else ""
            print(f"{person['name']}{mark} ({person['relation']}) | Trust: {person['trust']} | Suspicion: {person['suspicion']}")

        print("\nINTERROGATION HISTORY:")
        if not interrogation_history:
            print("No questions asked yet.")
        else:
            for key in interrogated:
                print(f"\n{suspects[key]['name']}:")
                for q, a in interrogation_history.get(key, []):
                    print("Q:", q)
                    print("A:", a)
        print(f"\nCurrent Score: {score} / 100")
        pause()

    def investigate_scene():
        while True:
            show_header()
            print("========== LOCATIONS ==========")
            all_loc_ev = []
            for loc in locations.values():
                for obj in loc["objects"].values():
                    if obj["evidence"]:
                        all_loc_ev.append(obj["evidence"])
            if all_loc_ev and all_in(all_loc_ev, collected_evidence):
                print("\nAll evidence has already been collected. Please visit the Evidence Board.")
                print("0. Return")
                input("\n\nPress Enter to return : ")
                break
            for key, loc in locations.items():
                loc_ev = []
                for o in loc["objects"].values():
                    if o["evidence"]:
                        loc_ev.append(o["evidence"])
                cleared = loc_ev and all_in(loc_ev, collected_evidence)
                mark = " [✓]" if cleared else ""
                print(f"{key}. {loc['name']}{mark}")
            print("0. Return")
            loc_choice = input("\n\nSelect location : ")
            if loc_choice == "0":
                break
            if loc_choice not in locations:
                print("Invalid location.")
                pause()
                continue
            loc = locations[loc_choice]
            while True:
                show_header()
                print(f"========== {loc['name']} ==========")
                loc_ev = []
                for o in loc["objects"].values():
                    if o["evidence"]:
                        loc_ev.append(o["evidence"])
                if loc_ev and all_in(loc_ev, collected_evidence):
                    print("\nAll evidence here has already been collected. Please visit the Evidence Board.")
                    print("0. Back to Locations")
                    input("\n\nPress Enter to go back : ")
                    break
                for obj_key, obj in loc["objects"].items():
                    mark = " [✓]" if obj["evidence"] in collected_evidence else ""
                    print(f"{obj_key}. {obj['name']}{mark}")
                print("0. Back to Locations")
                obj_choice = input("\n\nSelect object to inspect : ")
                if obj_choice == "0":
                    break
                if obj_choice not in loc["objects"]:
                    print("Invalid object.")
                    pause()
                    continue
                obj = loc["objects"][obj_choice]
                print(f"\n--- {obj['name']} ---")
                collect_evidence(obj["evidence"])
                pause()

    def present_evidence(suspect_id):
        if not collected_evidence:
            print("\nYou have no evidence to present.")
            pause()
            return
        person = suspects[suspect_id]
        show_header()
        print("--- PRESENT EVIDENCE ---")
        for ev_id in collected_evidence:
            print(f"{ev_id} - {evidence[ev_id]['description']}")
        print("0. Cancel")
        ev_choice = input("\n\nSelect evidence ID : ").upper()
        if ev_choice == "0":
            return
        if ev_choice not in collected_evidence:
            print("Invalid evidence.")
            pause()
            return

        triggers = person.get("unlocks", {})
        if ev_choice in triggers:
            trigger = triggers[ev_choice]
            t_len = my_len(trigger)
            reply = trigger[0]
            stat = trigger[1]
            pts = trigger[2]
            req_ev = trigger[4] if t_len >= 5 else None
            if req_ev and req_ev not in collected_evidence:
                reply = trigger[5] if t_len >= 6 else "That proves nothing about me."
                print(f"\n{person['name']}: {reply}")
            else:
                print(f"\n{person['name']}: {reply}")
                if stat:
                    update_stat(suspect_id, stat, pts)
                if t_len >= 4 and trigger[3]:
                    collect_evidence(trigger[3])
        else:
            reply = "I don't see how that proves anything."
            print(f"\n{person['name']}: {reply}")
            update_stat(suspect_id, "trust", -5)
        record_question(suspect_id, f"Presented {ev_choice}", reply)
        pause()

    def interrogate_menu():
        while True:
            show_header()
            print("========== SUSPECTS ==========")
            for key, person in suspects.items():
                mark = " [✓]" if key in interrogated else ""
                print(f"{key}. {person['name']} - {person['relation']}{mark}")
            print("0. Return")
            s_choice = input("\n\nSelect suspect : ")
            if s_choice == "0":
                break
            if s_choice not in suspects:
                print("Invalid suspect.")
                pause()
                continue
            person = suspects[s_choice]
            if s_choice not in interrogated:
                interrogated.append(s_choice)
                add_score(5, "First interview: " + person["name"])
                pause()
            while True:
                show_header()
                print(f"========== {person['name']} ==========")
                print(f"Trust: {person['trust']} | Suspicion: {person['suspicion']}")
                print("\n1. Ask about alibi")
                print("2. Ask about statement")
                print("3. Present evidence")
                print("0. Back to Suspects")
                q_choice = input("\n\nSelect option : ")
                if q_choice == "1":
                    print(f"\n{person['name']}: {person['alibi']}")
                    record_question(s_choice, "Alibi", person["alibi"])
                    pause()
                elif q_choice == "2":
                    print(f"\n{person['name']}: {person['statement']}")
                    record_question(s_choice, "Statement", person["statement"])
                    pause()
                elif q_choice == "3":
                    present_evidence(s_choice)
                elif q_choice == "0":
                    break
                else:
                    print("Invalid option.")
                    pause()

    def connect_evidence():
        if my_len(collected_evidence) < 2:
            print("\nCollect at least two pieces of evidence first.")
            pause()
            return
        show_header()
        print("========== CONNECT EVIDENCE ==========")
        for ev_id in collected_evidence:
            print(f"{ev_id} - {evidence[ev_id]['description']}")
        raw = input("\n\nEnter evidence IDs separated by space (e.g. E01 E04) : ").upper().split()
        if my_len(raw) < 2 or has_duplicates(raw):
            print("Enter at least two different evidence IDs.")
            pause()
            return
        for ev_id in raw:
            if ev_id not in collected_evidence:
                print(f"{ev_id} is not collected.")
                pause()
                return
        for pair, text, target, pts in connections:
            if my_len(raw) == my_len(pair) and all_in(raw, pair):
                if text not in discovered_links:
                    discovered_links.append(text)
                    print(f"\n[DEDUCTION UNLOCKED]\n{text}")
                    if target:
                        update_stat(target, "suspicion", pts)
                    add_score(10, "Connection: " + text)
                else:
                    print("\nConnection already discovered.")
                pause()
                return
        print("\nNo meaningful connection found.")
        add_score(-5, "Incorrect clue connection")
        pause()

    def verify_evidence_menu():
        show_header()
        print("========== EVIDENCE VERIFICATION ==========")
        if not collected_evidence:
            print("\nCollect some evidence first before verifying.")
            pause()
            return
        for ev_id in collected_evidence:
            status = verified_evidence.get(ev_id, "UNVERIFIED")
            print(f"{ev_id} [{status}] - {evidence[ev_id]['description']}")
        print("0. Back")
        ev_choice = input("\n\nEnter evidence ID to verify : ").upper().strip()
        if ev_choice == "0":
            return
        if ev_choice not in collected_evidence:
            print("Evidence not found in your collected list.")
            pause()
            return
        verdict = verify_one_evidence(ev_choice)
        verified_evidence[ev_choice] = verdict
        if verdict == "RELIABLE":
            print(f"\n[VERDICT: RELIABLE] {ev_choice} directly supports a deduction or final proof.")
        else:
            print(f"\n[VERDICT: MISLEADING] {ev_choice} does not connect to the core proof (possible red herring).")
        pause()

    def give_hint():
        while True:
            show_header()
            print("========== HINTS & VERIFICATION ==========")
            print("Each new hint costs 5 points. Evidence verification is free.")
            print("")
            for key in hints:
                mark = " [UNLOCKED]" if key in used_hints else ""
                print(f"{key}. Hint {key}{mark}")
            print("V. Verify Evidence (Reliable / Misleading)")
            print("0. Return")
            h_choice = input("\n\nSelect option : ").strip()
            if h_choice == "0":
                return
            if h_choice.upper() == "V":
                verify_evidence_menu()
            elif h_choice in hints:
                print(f"\nHINT: {hints[h_choice]}")
                if h_choice not in used_hints:
                    used_hints.append(h_choice)
                    add_score(-5, "Hint requested")
                pause()
            else:
                print("Invalid choice.")
                pause()

    def final_accusation():
        nonlocal wrong_accusations
        min_ev = solution.get("min_evidence", 3)
        if my_len(collected_evidence) < min_ev:
            print(f"\nCollect at least {min_ev} pieces of evidence first.")
            pause()
            return [False, False]

        show_header()
        print("========== FINAL ACCUSATION ==========")
        print(f"Attempts remaining: {3 - wrong_accusations}")
        special_mode = solution.get("type") == "departure"

        if special_mode:
            print("\nSelect main finding:")
            for k, label in solution["finding_options"].items():
                print(f"{k}. {label}")
            print("0. Continue investigation")
            finding = input("\n\nEnter finding : ")
            if finding == "0":
                return [False, False]
            print("\nWho helped conceal her departure?")
            for key, person in suspects.items():
                print(f"{key}. {person['name']}")
            target_choice = input("\n\nEnter helper : ")
            correct_target = finding == solution["finding"] and target_choice == solution["helper"]
        else:
            for key, person in suspects.items():
                print(f"{key}. {person['name']}")
            print("0. Continue investigation")
            target_choice = input("\n\nWho is the culprit? : ")
            if target_choice == "0":
                return [False, False]
            if target_choice not in suspects:
                print("Invalid suspect.")
                pause()
                return [False, False]
            correct_target = target_choice == solution["culprit"]

        print("\nSelect the motive:")
        for k, label in solution["motive_options"].items():
            print(f"{k}. {label}")
        motive = input("\n\nEnter motive : ")

        print("\nCollected evidence:")
        for ev_id in collected_evidence:
            print(f"{ev_id} - {evidence[ev_id]['description']}")
        selected = input("\n\nEnter supporting evidence IDs separated by space : ").upper().split()

        if not correct_target:
            print("\n[WRONG ACCUSATION]")
            wrong_accusations += 1
            add_score(-20, "Incorrect accusation")
        else:
            req_all = solution.get("required_all", [])
            req_pool = solution.get("required_pool", [])
            pool_min = solution.get("pool_min", 0)
            valid = motive == solution["motive"]
            for ev_id in req_all:
                if ev_id not in collected_evidence or ev_id not in selected:
                    valid = False
            if req_pool:
                pool_count = 0
                for ev_id in req_pool:
                    if ev_id in collected_evidence and ev_id in selected:
                        pool_count += 1
                if pool_count < pool_min:
                    valid = False
            if valid:
                print("\n================================\n        CASE SOLVED!\n================================")
                print(solution["ending"])
                add_score(15, "Supported final accusation")
                return [True, True]
            else:
                print("\n[INSUFFICIENT EVIDENCE]\nYour conclusion is missing required proof or motive.")
                wrong_accusations += 1
                add_score(-10, "Unsupported accusation")

        if wrong_accusations >= 3:
            print("\n================================\n          CASE FAILED\n================================")
            return [True, False]
        print(f"\nAttempts remaining: {3 - wrong_accusations}")
        pause()
        return [False, False]

    show_header()
    print(f"========== {case_data['title'].upper()} ==========")
    print(f"Difficulty: {case_data['difficulty']}")
    print(f"\n{case_data['story']}")
    print(f"\nObjective: {case_data['objective']}")
    pause()

    while True:
        show_header()
        print(f"========== {case_data['title'].upper()} ==========")
        print("1. Investigate Locations")
        print("2. Interrogate Suspects")
        print("3. Evidence Board")
        print("4. Connect Evidence")
        print("5. Final Accusation")
        print("6. Hints & Verify Evidence")
        print("0. Save and Exit Case")
        print(f"\nCurrent Score: {score} / 100")
        choice = input("\n\nChoose action : ")

        if choice == "1":
            investigate_scene()
        elif choice == "2":
            interrogate_menu()
        elif choice == "3":
            detective_board()
        elif choice == "4":
            connect_evidence()
        elif choice == "5":
            finished, solved = final_accusation()
            if finished:
                elapsed = get_elapsed_seconds()
                mins = elapsed // 60
                secs = elapsed % 60
                print(f"\n========== FINAL REPORT ==========\nFinal Score: {score} / 100\nRank: {get_rank()}\nWrong Accusations: {wrong_accusations}\nTime Taken: {mins:02d}:{secs:02d}")
                pause()
                return [2, build_finish_data(solved)]
        elif choice == "6":
            give_hint()
        elif choice == "0":
            print("\nCase progress saved.")
            pause()
            return [1, build_save_data()]
        else:
            print("Invalid choice.")
            pause()
