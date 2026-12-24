from case_engine import run_case

def play_the_stolen_answers(saved_state=None, header_func=None):
    case_data = {
        "title": "The Stolen Answers",
        "difficulty": "Easy",
        "story": "One night before the university's final examination, a confidential question paper is leaked to students. The professor's office was locked, and the original printed paper is still inside the drawer.",
        "objective": "Discover how the examination was leaked and identify who received money for it.",
        "suspects": {
            "1": {
                "name": "High-achieving student",
                "relation": "Top student in class",
                "alibi": "I was studying at home all evening.",
                "statement": "I had no reason to buy or leak an exam paper.",
                "trust": 55,
                "suspicion": 15,
                "unlocks": {},
            },
            "2": {
                "name": "Previously failed student",
                "relation": "Student who distributed the paper",
                "alibi": "I got the paper from someone on campus.",
                "statement": "I shared it, yes, but I did not steal it from the office.",
                "trust": 35,
                "suspicion": 40,
                "unlocks": {
                    "E06": ("I paid for it! The teaching assistant sent me the digital copy.", "trust", 10),
                },
            },
            "3": {
                "name": "Teaching assistant",
                "relation": "Professor's assistant",
                "alibi": "I formatted the paper earlier and left on time.",
                "statement": "I never touched the exam file after hours.",
                "trust": 50,
                "suspicion": 25,
                "unlocks": {
                    "E03": ("Someone must have logged in with my credentials.", "suspicion", 25),
                    "E04": ("Wait... I only printed a draft earlier!", "suspicion", 25),
                },
            },
            "4": {
                "name": "Office administrator",
                "relation": "Department administrator",
                "alibi": "I locked up the department offices at 6 PM.",
                "statement": "Check the computer lab login logs if you want proof.",
                "trust": 55,
                "suspicion": 15,
                "unlocks": {},
            },
        },
        "locations": {
            "1": {"name": "L01 - Professor's Office", "objects": {"1": {"name": "Desk drawer - Original examination paper", "evidence": "E01"}, "2": {"name": "Computer - Deleted email", "evidence": "E02"}}},
            "2": {"name": "L02 - Computer Laboratory", "objects": {"1": {"name": "Administrator's computer - Login record", "evidence": "E03"}}},
            "3": {"name": "L03 - Printing Room", "objects": {"1": {"name": "Printer screen - Printing history", "evidence": "E04"}}},
            "4": {"name": "L04 - University Corridor", "objects": {"1": {"name": "Faculty entrance - Office access register", "evidence": "E05"}, "2": {"name": "Student's phone - Messages", "evidence": "E06"}}},
        },
        "evidence": {
            "E01": {"description": "Original paper is still inside the professor's drawer; physical paper was never stolen.", "location": "L01 - Professor's Office", "object": "Desk drawer"},
            "E02": {"description": "Deleted email shows the exam file was forwarded to the teaching assistant for formatting.", "location": "L01 - Professor's Office", "object": "Computer"},
            "E03": {"description": "Computer login record shows the teaching assistant accessed the exam file after university hours.", "location": "L02 - Computer Laboratory", "object": "Administrator's computer"},
            "E04": {"description": "Printing history shows an extra copy of the exam paper was printed using the teaching assistant's account.", "location": "L03 - Printing Room", "object": "Printer screen"},
            "E05": {"description": "Office access register confirms the teaching assistant was present after regular hours.", "location": "L04 - University Corridor", "object": "Register"},
            "E06": {"description": "Messages from the previously failed student discuss payment in exchange for the exam paper.", "location": "L04 - University Corridor", "object": "Student's phone"},
        },
        "connections": [
            (["E01", "E02"], "The physical paper stayed safe; a digital copy sent to the teaching assistant was leaked.", "3", 15),
            (["E03", "E04"], "The teaching assistant accessed and printed an extra copy of the exam after hours.", "3", 25),
            (["E04", "E05"], "The printing history matches the office access register after hours.", "3", 20),
            (["E03", "E06"], "The teaching assistant leaked the digital copy in exchange for payment.", "3", 20),
        ],
        "hints": {
            "1": "The original paper is still inside the office. Consider whether a digital copy was stolen.",
            "2": "Check who had access to the examination file in the computer lab.",
            "3": "Compare the printing history with the office access register.",
        },
        "solution": {
            "culprit": "3",
            "motive": "2",
            "motive_options": {"1": "Academic rivalry", "2": "Financial payment for the leaked paper", "3": "Personal grudge", "4": "Accident"},
            "min_evidence": 3,
            "required_all": ["E03", "E04", "E06"],
            "ending": "The student who distributed the paper was not the original thief. The teaching assistant leaked the digital copy in exchange for money.",
        },
    }
    return run_case(case_data, saved_state, header_func)
