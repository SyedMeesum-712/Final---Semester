from case_engine import run_case

def play_the_perfect_lie(saved_state=None, header_func=None):
    case_data = {
        "title": "The Perfect Lie",
        "difficulty": "Medium",
        "story": "A businessman has been found dead inside his private office. Five suspects. Multiple hidden motives. Someone is lying.",
        "objective": "Uncover the truth, connect the evidence, and identify the culprit and motive.",
        "suspects": {
            "1": {
                "name": "Evelyn",
                "relation": "Victim's business partner",
                "alibi": "I was attending a business dinner.",
                "statement": "I had no reason to visit the office.",
                "trust": 50,
                "suspicion": 20,
                "unlocks": {
                    "E1": ("He suspected someone was stealing company money. His financial advisor was handling the accounts.", "trust", 15),
                },
            },
            "2": {
                "name": "Marcus",
                "relation": "Victim's employee",
                "alibi": "I left the building at 9:00 PM.",
                "statement": "I did not return after leaving.",
                "trust": 35,
                "suspicion": 45,
                "unlocks": {
                    "E2": ("Fine! I stayed longer than I told you. I was afraid you would blame me.", "suspicion", 15, "E7"),
                },
            },
            "3": {
                "name": "Sophia",
                "relation": "Victim's former partner",
                "alibi": "I was at home during the evening.",
                "statement": "I have not spoken to him recently.",
                "trust": 45,
                "suspicion": 35,
                "unlocks": {
                    "E4": ("Yes, I knew he was worried about something. He mentioned problems with the company accounts.", "trust", 10),
                },
            },
            "4": {
                "name": "Daniel Cross",
                "relation": "Victim's financial advisor",
                "alibi": "I was at home all evening.",
                "statement": "I knew nothing about his financial investigation.",
                "trust": 60,
                "suspicion": 15,
                "unlocks": {
                    "E5": ("Those documents are confidential. You don't understand the financial records.", "suspicion", 25, "E8"),
                    "E6": ("Alright. I used another name to enter. But I only wanted to discuss the accounts.", "suspicion", 30, "E9", "E5", "That entry proves nothing about me."),
                },
            },
            "5": {
                "name": "Nathan",
                "relation": "Victim's younger brother",
                "alibi": "I was visiting a friend.",
                "statement": "I have nothing to hide.",
                "trust": 40,
                "suspicion": 30,
                "unlocks": {},
            },
        },
        "locations": {
            "1": {"name": "L01 - Victim's Desk", "objects": {"1": {"name": "Unfinished letter beneath a file", "evidence": "E1"}}},
            "2": {"name": "L02 - Security Camera", "objects": {"1": {"name": "Camera recording", "evidence": "E2"}}},
            "3": {"name": "L03 - Broken Watch", "objects": {"1": {"name": "Broken watch stopped at 9:20 PM", "evidence": "E3"}}},
            "4": {"name": "L04 - Victim's Phone", "objects": {"1": {"name": "Deleted message", "evidence": "E4"}}},
            "5": {"name": "L05 - Office Window", "objects": {"1": {"name": "Locked window", "evidence": ""}}},
            "6": {"name": "L06 - Financial Cabinet", "objects": {"1": {"name": "Suspicious financial documents", "evidence": "E5"}}},
            "7": {"name": "L07 - Visitor Register", "objects": {"1": {"name": "False sign-in entry", "evidence": "E6"}}},
        },
        "evidence": {
            "E1": {"description": "Unfinished letter threatening to expose financial fraud.", "location": "L01 - Victim's Desk", "object": "Unfinished letter"},
            "E2": {"description": "CCTV shows Marcus leaving at 9:35 PM.", "location": "L02 - Security Camera", "object": "Camera recording"},
            "E3": {"description": "Broken watch stopped at 9:20 PM.", "location": "L03 - Broken Watch", "object": "Broken watch"},
            "E4": {"description": "Message: Meet me privately. We need to discuss the accounts.", "location": "L04 - Victim's Phone", "object": "Deleted message"},
            "E5": {"description": "Financial records linking Daniel Cross to missing company funds.", "location": "L06 - Financial Cabinet", "object": "Financial documents"},
            "E6": {"description": "Visitor register contains a false entry made at 9:10 PM.", "location": "L07 - Visitor Register", "object": "Sign-in entry"},
            "E7": {"description": "Marcus admits hiding his late departure.", "location": "Interrogation", "object": "Marcus"},
            "E8": {"description": "Daniel's fingerprints are linked to the financial documents.", "location": "Interrogation", "object": "Daniel Cross"},
            "E9": {"description": "Daniel admits using a false name to enter the building.", "location": "Interrogation", "object": "Daniel Cross"},
        },
        "connections": [
            (["E2", "E7"], "Marcus lied about his departure time.", None, 0),
            (["E1", "E5"], "Daniel had a financial motive.", "4", 20),
            (["E6", "E9"], "Daniel lied about his presence in the building.", "4", 25),
            (["E5", "E8"], "Daniel is directly linked to the financial fraud.", None, 0),
        ],
        "hints": {
            "1": "Investigate the financial cabinet and visitor register.",
            "2": "Compare Daniel's alibi with the visitor register.",
            "3": "Connect the unfinished letter with the financial records.",
        },
        "solution": {
            "culprit": "4",
            "motive": "2",
            "motive_options": {"1": "Personal revenge", "2": "Financial fraud", "3": "Family disagreement", "4": "Business competition"},
            "min_evidence": 3,
            "required_all": ["E1", "E5", "E9"],
            "ending": "Daniel Cross was hiding financial fraud. The victim was preparing to expose him. Daniel entered using a false name and his alibi was disproved by the evidence.",
        },
    }
    return run_case(case_data, saved_state, header_func)
