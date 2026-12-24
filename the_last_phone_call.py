from case_engine import run_case

def play_the_last_phone_call(saved_state=None, header_func=None):
    case_data = {
        "title": "The Last Phone Call",
        "difficulty": "Medium",
        "story": "At 10:18 PM, architect Adrian Cole is found dead in his locked studio. His phone shows a 46-second call, but the caller ID has been deleted. Four people had reasons to contact him.",
        "objective": "Identify the caller, establish the motive, and prove the caller's timeline conflicts with phone and building records.",
        "suspects": {
            "1": {
                "name": "Maya Cole",
                "relation": "Younger sister",
                "alibi": "I was at home by 9:30 PM.",
                "statement": "I was worried about his estate plans, not his office.",
                "trust": 50,
                "suspicion": 20,
                "unlocks": {},
            },
            "2": {
                "name": "Oliver Grant",
                "relation": "Business partner",
                "alibi": "I left before 9:00 PM and did not call again.",
                "statement": "Our project accounts were completely routine.",
                "trust": 45,
                "suspicion": 30,
                "unlocks": {
                    "E06": ("Wait... invoice 44 was supposed to stay internal. I only spoke to Adrian to settle it.", "suspicion", 25),
                    "E07": ("He shouldn't have written that draft. I returned to talk about the payment.", "suspicion", 25),
                },
            },
            "3": {
                "name": "Nina Patel",
                "relation": "Studio assistant",
                "alibi": "I was organizing drawings in the archive.",
                "statement": "I stayed out of the financial files.",
                "trust": 50,
                "suspicion": 25,
                "unlocks": {},
            },
            "4": {
                "name": "Ethan Ross",
                "relation": "Former client",
                "alibi": "I sent a routine message but made no call.",
                "statement": "My dispute was only about a design revision.",
                "trust": 45,
                "suspicion": 20,
                "unlocks": {},
            },
        },
        "locations": {
            "1": {"name": "L01 - Adrian's Studio", "objects": {"1": {"name": "Desk phone - Call History screen", "evidence": "E01"}, "2": {"name": "Desk drawer - Handwritten note beneath invoice folder", "evidence": "E02"}}},
            "2": {"name": "L02 - Reception Desk", "objects": {"1": {"name": "Visitor sign-out register", "evidence": "E03"}}},
            "3": {"name": "L03 - Building Phone System", "objects": {"1": {"name": "Switchboard monitor - Internal call log", "evidence": "E04"}}},
            "4": {"name": "L04 - Archive Room", "objects": {"1": {"name": "Wall calendar printout", "evidence": "E05"}}},
            "5": {"name": "L05 - Project Accounts", "objects": {"1": {"name": "Invoice cabinet - Invoice 44 folder", "evidence": "E06"}}},
            "6": {"name": "L06 - Adrian's Laptop", "objects": {"1": {"name": "Laptop - Drafts folder - Unsigned email", "evidence": "E07"}}},
        },
        "evidence": {
            "E01": {"description": "A 10:18 PM call entry is present, but the caller field has been manually cleared.", "location": "L01 - Adrian's Studio", "object": "Desk phone"},
            "E02": {"description": "A note reads: 'Ask O.G. about invoice 44 before signing.'", "location": "L01 - Adrian's Studio", "object": "Desk drawer"},
            "E03": {"description": "Oliver's sign-out entry says 9:05 PM, but the ink differs from the surrounding entries.", "location": "L02 - Reception Desk", "object": "Visitor sign-out register"},
            "E04": {"description": "A call was routed from an internal building extension to Adrian's studio at 10:18 PM.", "location": "L03 - Building Phone System", "object": "Switchboard monitor"},
            "E05": {"description": "Nina had booked the archive room until 10:30 PM.", "location": "L04 - Archive Room", "object": "Wall calendar printout"},
            "E06": {"description": "Invoice 44 lists a duplicate consulting payment approved by Oliver.", "location": "L05 - Project Accounts", "object": "Invoice cabinet"},
            "E07": {"description": "A draft to Oliver says the second payment was never authorized and they must speak tonight.", "location": "L06 - Adrian's Laptop", "object": "Drafts folder"},
        },
        "connections": [
            (["E01", "E04"], "The final call came through an internal building extension.", None, 0),
            (["E02", "E06"], "The note and invoice both point to Oliver and invoice 44.", "2", 15),
            (["E03", "E04"], "The sign-out time conflicts with the later internal call record.", "2", 20),
            (["E06", "E07"], "The duplicate payment gives Oliver a motive to stop Adrian exposing the accounts.", "2", 20),
        ],
        "hints": {
            "1": "Check the Building Phone System and Project Accounts.",
            "2": "Compare Oliver's sign-out entry with the internal call log.",
            "3": "Combine invoice 44 with the draft email on Adrian's laptop.",
        },
        "solution": {
            "culprit": "2",
            "motive": "2",
            "motive_options": {"1": "Personal revenge", "2": "Financial fraud", "3": "Family disagreement", "4": "Design dispute"},
            "min_evidence": 4,
            "required_all": ["E04", "E06"],
            "required_pool": ["E01", "E03", "E04", "E06", "E07"],
            "pool_min": 4,
            "ending": "Oliver Grant made the final call from an internal extension after returning to the building. He pressured Adrian over invoice 44, concealed the call, and altered his sign-out entry.",
        },
    }
    return run_case(case_data, saved_state, header_func)
