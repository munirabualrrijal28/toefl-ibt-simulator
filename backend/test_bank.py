"""
TOEFL iBT 2026 Format — Practice Test 1 Content Bank.

Exact 2026 module structure (120 scored items/tasks):
  - Reading   (50 questions): Module 1 Router (35q, 21m) -> Adaptive Module 2 Hard/Easy (15q, 9m)
      * Module 1: 2x Complete the Words (20 blanks) + 4x Read in Daily Life (10q) + 1x Academic Passage (5q)
      * Module 2 (Hard / Easy): 1x Complete the Words (10 blanks) + 1x Academic Passage (5q)
  - Listening (47 questions): Module 1 Router (32q) -> Adaptive Module 2 Hard/Easy (15q)
      * Module 1: 12x Choose a Response + 3x Conversations (6q) + 3x Announcements (6q) + 2x Academic Talks (8q)
      * Module 2 (Hard / Easy): 5x Choose a Response + 2x Conversations (4q) + 1x Announcement (2q) + 1x Academic Talk (4q)
  - Writing   (12 tasks, 3 separately timed modules):
      * Module 1: Build a Sentence (10 items, 6:00 / 360s)
      * Module 2: Write an Email (1 task, 7:00 / 420s)
      * Module 3: Write for an Academic Discussion (1 task, 10:00 / 600s)
  - Speaking  (11 tasks, 2 parts):
      * Part 1: Listen and Repeat (7 items with scene image + region highlight, 8/10/12s)
      * Part 2: Take an Interview (4 questions with scenario + video/avatar prompt, 45s each, 0s prep)

Audio & visual asset paths live under /assets/... in frontend/public/assets/.
Replace any generated .wav or .svg asset with your own .mp3 / .png / .mp4 files
using the same filenames or by updating the paths below.
"""

from typing import Dict, Any, List


def _make_ctw(item_id: str, template_words: List[tuple]) -> Dict[str, Any]:
    """
    Build a Complete-the-Words block from paragraph segments.
    Each tuple in template_words is either (plain_text,) or (stem, answer, accepted_answers_or_none).
    Wait: simpler — pass the raw paragraph string and list of (stem, answer, accepted) tuples,
    where each gap in paragraph is written as `{stem}{underscores}`.
    """
    raise NotImplementedError


def _ctw_from_tokens(item_id: str, tokens: List[Any]) -> Dict[str, Any]:
    """
    Construct a Complete-the-Words item deterministically so gap count,
    underscore length, displayText, and answer can never drift out of sync.
    Each element in `tokens` is either:
      - str: literal text
      - tuple(stem, answer) or tuple(stem, answer, [alt_answers])
    """
    parts: List[str] = []
    words: List[Dict[str, Any]] = []
    pos = 0
    for tok in tokens:
        if isinstance(tok, str):
            parts.append(tok)
        else:
            stem = tok[0]
            ans = tok[1]
            alts = tok[2] if len(tok) > 2 else []
            parts.append(f"{stem}{'_' * len(ans)}")
            entry: Dict[str, Any] = {
                "id": f"{item_id}-g{pos + 1}",
                "position": pos,
                "displayText": stem,
                "answer": ans,
                "fullWord": f"{stem}{ans}",
            }
            if alts:
                entry["acceptedAnswers"] = alts
            words.append(entry)
            pos += 1
    return {
        "id": item_id,
        "type": "complete_the_words",
        "paragraph": "".join(parts),
        "words": words,
        "points": len(words),
    }


def _opts(a: str, b: str, c: str, d: str, correct_id: str) -> List[Dict[str, Any]]:
    return [
        {"id": "a", "text": a, "correct": correct_id == "a"},
        {"id": "b", "text": b, "correct": correct_id == "b"},
        {"id": "c", "text": c, "correct": correct_id == "c"},
        {"id": "d", "text": d, "correct": correct_id == "d"},
    ]


TEST_1_DATA: Dict[str, Any] = {
    "id": "test1",
    "title": "TOEFL iBT Practice Test 1",
    "format": "2026",

    # =========================================================================
    #  READING SECTION (Module 1: 35 questions | Module 2: 15 questions)
    # =========================================================================
    "reading": {
        "id": "reading-test-1",
        "title": "Reading Practice Test 1",
        "format": "2026",
        "moduleTimeLimits": [1260, 540],  # 21 min Module 1, 9 min Module 2

        # ---- MODULE 1 (Router): 20 CTW + 10 Daily Life + 5 Academic = 35 ----
        "completeTheWords": [
            _ctw_from_tokens("r1-ctw-1", [
                "Marine bioluminescence is the chemical ", ("pro", "cess"), " by which ocean ",
                ("org", "anisms"), " produce ", ("vis", "ible"), " light inside their bodies. ",
                "In the deep sea, where ", ("sun", "light"), " never penetrates, this ability ",
                ("ser", "ves"), " several vital ", ("pur", "poses"), ". Many fish use glowing lures to ",
                ("att", "ract"), " prey in complete ", ("dark", "ness"), ", while tiny shrimp release ",
                "luminous clouds to ", ("con", "fuse"), " approaching predators and ",
                ("esc", "ape"), " safely.",
            ]),
            _ctw_from_tokens("r1-ctw-2", [
                "Urban microclimates are localized ", ("cli", "mate"), " patterns created by city ",
                ("str", "uctures"), " and human activity. Dark ", ("asp", "halt"), " roads and concrete ",
                "buildings ", ("abs", "orb"), " solar radiation throughout the day and ",
                ("rel", "ease"), " stored heat slowly at night. As a ", ("res", "ult"), ", dense ",
                "downtown ", ("dis", "tricts"), " often stay several degrees warmer than ",
                ("sur", "rounding"), " rural areas. Planting street trees and ",
                ("ins", "talling"), " reflective roofs can ", ("red", "uce"), " this warming effect.",
            ]),
        ],

        "dailyLife": [
            {
                "id": "r1-dl-email-1",
                "type": "read_daily_life",
                "textType": "email",
                "title": "Course Reserve Textbook Return",
                "to": "All Humanities 210 Students",
                "from": "m.alvarez@ridgewayuniv.edu",
                "date": "03/14/2026",
                "subject": "Course Reserve Textbook Return Reminder",
                "body": (
                    "Dear Students,\n\n"
                    "Please remember that the three-day reserve copies of World Art Since 1800 must be returned "
                    "to the Main Library Circulation Desk no later than 5:00 PM this Friday, March 20. Because "
                    "forty students are preparing for next week's midterm exam, overdue reserve books will incur "
                    "a $5.00 hourly late fee starting at 5:01 PM.\n\n"
                    "If you still need access to the readings over the weekend, scanned PDFs of Chapters 4 and 5 "
                    "are available on the course portal under 'Exam Materials.'\n\n"
                    "Best regards,\n"
                    "Prof. Marta Alvarez\n"
                    "Department of Art History"
                ),
                "questions": [
                    {
                        "id": "r1-dl-email-1-q1",
                        "qtype": "main_idea",
                        "stem": "What is the main purpose of Professor Alvarez's email?",
                        "options": _opts(
                            "To announce that the midterm exam has been postponed",
                            "To remind students of the deadline and fee for returning reserve textbooks",
                            "To explain how to purchase a personal copy of the course textbook",
                            "To inform students that the Main Library will close early on Friday",
                            "b",
                        ),
                        "explanation": "The email reminds students to return three-day reserve books by 5:00 PM Friday and warns of a $5.00 hourly late fee.",
                    },
                    {
                        "id": "r1-dl-email-1-q2",
                        "qtype": "detail",
                        "stem": "Where can students read Chapters 4 and 5 during the weekend?",
                        "options": _opts(
                            "At the Main Library Circulation Desk",
                            "In the Art History department office",
                            "On the course portal under Exam Materials",
                            "At the campus bookstore reserve counter",
                            "c",
                        ),
                        "explanation": "The second paragraph states that scanned PDFs of Chapters 4 and 5 are available on the course portal under 'Exam Materials.'",
                    },
                ],
            },
            {
                "id": "r1-dl-tc-1",
                "type": "read_daily_life",
                "textType": "text_chain",
                "title": "Lab Presentation Coordination",
                "messages": [
                    {"sender": "Nadia", "time": "10:12 AM", "text": "Hey Leo, did you finish checking the soil salinity charts for our biology presentation?"},
                    {"sender": "Leo", "time": "10:15 AM", "text": "Just finished! I noticed our third sample had a typo in the graph label, so I fixed it and uploaded v2 to the shared drive."},
                    {"sender": "Nadia", "time": "10:17 AM", "text": "Awesome, thanks! Are we still meeting in Room 304 at 2:00 to rehearse?"},
                    {"sender": "Leo", "time": "10:19 AM", "text": "Actually, Prof. Kim booked 304 for office hours today. Let's use Study Pod B on the library's second floor instead. I already reserved it from 2:00 to 3:30."},
                    {"sender": "Nadia", "time": "10:21 AM", "text": "Sounds good. I'll bring the printed handouts and my laptop adapter."},
                ],
                "questions": [
                    {
                        "id": "r1-dl-tc-1-q1",
                        "qtype": "detail",
                        "stem": "Why did Leo upload a second version of the file?",
                        "options": _opts(
                            "The original file was deleted from the shared drive.",
                            "He corrected an error in a graph label.",
                            "Professor Kim asked for additional soil samples.",
                            "Nadia needed a smaller file size for printing.",
                            "b",
                        ),
                        "explanation": "Leo says he noticed a typo in the graph label of the third sample, fixed it, and uploaded v2.",
                    },
                    {
                        "id": "r1-dl-tc-1-q2",
                        "qtype": "detail",
                        "stem": "Why are Nadia and Leo NOT meeting in Room 304?",
                        "options": _opts(
                            "Room 304 does not have a projector adapter.",
                            "The library's second floor is quieter.",
                            "Professor Kim is using Room 304 for office hours.",
                            "Another student group already reserved Room 304.",
                            "c",
                        ),
                        "explanation": "Leo explains that Prof. Kim booked Room 304 for office hours today.",
                    },
                    {
                        "id": "r1-dl-tc-1-q3",
                        "qtype": "detail",
                        "stem": "What will Nadia bring to the rehearsal?",
                        "options": _opts(
                            "Printed handouts and a laptop adapter",
                            "Updated soil samples from the lab",
                            "A reservation confirmation slip",
                            "Coffee for the study group",
                            "a",
                        ),
                        "explanation": "Nadia writes, 'I'll bring the printed handouts and my laptop adapter.'",
                    },
                ],
            },
            {
                "id": "r1-dl-notice-1",
                "type": "read_daily_life",
                "textType": "notice",
                "title": "West Campus Shuttle Route Change",
                "text": (
                    "TRANSPORTATION SERVICES NOTICE\n\n"
                    "Due to water-main repairs along Oak Avenue from Monday, April 6 through Thursday, April 9, "
                    "the West Campus Express Shuttle will bypass the Engineering Quad stop. During this four-day period, "
                    "passengers should board at the Science Hall stop located one block east on Pine Street.\n\n"
                    "Shuttle frequency will remain every 12 minutes from 7:00 AM to 10:00 PM. Regular service to "
                    "the Engineering Quad will resume at 7:00 AM on Friday, April 10."
                ),
                "questions": [
                    {
                        "id": "r1-dl-notice-1-q1",
                        "qtype": "detail",
                        "stem": "Why is the shuttle temporarily skipping the Engineering Quad stop?",
                        "options": _opts(
                            "There is a campus graduation rehearsal on Oak Avenue.",
                            "Water-main repairs are taking place on Oak Avenue.",
                            "The shuttle schedule has been reduced for spring break.",
                            "A new bus shelter is being installed at Science Hall.",
                            "b",
                        ),
                        "explanation": "The notice states the bypass is due to water-main repairs along Oak Avenue.",
                    },
                    {
                        "id": "r1-dl-notice-1-q2",
                        "qtype": "detail",
                        "stem": "When will the shuttle return to its normal route?",
                        "options": _opts(
                            "Monday, April 6 at 7:00 AM",
                            "Thursday, April 9 at 10:00 PM",
                            "Friday, April 10 at 7:00 AM",
                            "Monday, April 13 at 7:00 AM",
                            "c",
                        ),
                        "explanation": "Regular service to the Engineering Quad resumes at 7:00 AM on Friday, April 10.",
                    },
                ],
            },
            {
                "id": "r1-dl-email-2",
                "type": "read_daily_life",
                "textType": "email",
                "title": "Summer Internship Workshop Confirmation",
                "to": "Devon Patel",
                "from": "careers@ridgewayuniv.edu",
                "date": "03/18/2026",
                "subject": "Confirmed: Resume & Interview Workshop (March 25)",
                "body": (
                    "Hello Devon,\n\n"
                    "Thank you for registering for the Summer Internship Preparation Workshop on Wednesday, March 25, "
                    "from 3:30 PM to 5:00 PM in Student Union Room 215.\n\n"
                    "To make the most of the peer-review session, please bring two printed copies of your current resume. "
                    "A laptop is not required, though you are welcome to bring one for taking notes. Light refreshments "
                    "will be provided starting at 3:15 PM.\n\n"
                    "If your plans change, please cancel your seat in the Career Portal at least 24 hours in advance "
                    "so a student on the waitlist may attend.\n\n"
                    "Sincerely,\n"
                    "Ridgeway Career Center"
                ),
                "questions": [
                    {
                        "id": "r1-dl-email-2-q1",
                        "qtype": "detail",
                        "stem": "What are attendees asked to bring to the workshop?",
                        "options": _opts(
                            "A laptop for editing slides",
                            "Two printed copies of their resume",
                            "A letter of recommendation from a professor",
                            "Their student union membership card",
                            "b",
                        ),
                        "explanation": "The email instructs attendees to bring two printed copies of their current resume.",
                    },
                    {
                        "id": "r1-dl-email-2-q2",
                        "qtype": "detail",
                        "stem": "What happens at 3:15 PM?",
                        "options": _opts(
                            "The peer-review session officially ends.",
                            "Waitlisted students are assigned seats.",
                            "Light refreshments become available.",
                            "Career counselors begin one-on-one interviews.",
                            "c",
                        ),
                        "explanation": "The email mentions that light refreshments will be provided starting at 3:15 PM.",
                    },
                    {
                        "id": "r1-dl-email-2-q3",
                        "qtype": "inference",
                        "stem": "What does the cancellation policy suggest about the workshop?",
                        "options": _opts(
                            "There is high demand and limited seating.",
                            "Attendance is mandatory for graduating seniors.",
                            "Students will be charged a fee if they cancel early.",
                            "The workshop is held online as well as in person.",
                            "a",
                        ),
                        "explanation": "Asking students to cancel 24 hours ahead 'so a student on the waitlist may attend' indicates limited seating and high demand.",
                    },
                ],
            },
        ],

        "academicPassages": [
            {
                "id": "r1-ap-1",
                "type": "academic_passage",
                "title": "Thermoregulation in Desert Mammals",
                "text": (
                    "Arid deserts present an extreme physiological challenge for mammals: daytime surface temperatures "
                    "routinely exceed 45 degrees Celsius, while drinking water is scarce or entirely absent for months. "
                    "Because mammals are endothermic—meaning they maintain a relatively constant internal body temperature—"
                    "they cannot simply allow their tissues to heat and cool passively to match the air like reptiles do. "
                    "Instead, desert mammals rely on a combination of behavioral avoidance, specialized anatomy, and "
                    "remarkable water-conserving physiology.\n\n"
                    "The most widespread strategy among small desert mammals, such as kangaroo rats and gerbils, is "
                    "nocturnal foraging combined with deep burrowing. During the hottest hours, these animals retreat "
                    "into subterranean tunnels just half a meter below the desert floor. At that depth, sand insulates "
                    "the burrow from solar radiation, keeping temperatures nearly 20 degrees cooler than the surface "
                    "and raising relative humidity. By resting in humid air, a rodent loses far less moisture with each "
                    "breath than it would in dry surface winds.\n\n"
                    "Larger desert mammals, such as the dromedary camel and the Arabian oryx, cannot escape the sun "
                    "in underground burrows. Consequently, they employ an unusual mechanism known as adaptive heterothermy. "
                    "Rather than expending scarce body water on sweating to hold their temperature strictly at 37 degrees "
                    "Celsius, camels permit their core body temperature to rise gradually during the day up to 41 degrees "
                    "Celsius. Storing this excess heat instead of evaporating water saves several liters of moisture daily. "
                    "After sunset, when desert air cools rapidly, the camel radiates that stored heat into the night sky "
                    "without losing a single drop of sweat.\n\n"
                    "In addition, desert species exhibit striking anatomical adaptations in their nasal passages and "
                    "kidneys. When a kangaroo rat exhales, warm air from its lungs passes over cooled nasal membranes, "
                    "causing moisture to condense inside the nose and be reabsorbed rather than lost to the atmosphere. "
                    "Meanwhile, elongated loops in the kidney's filtering tubules concentrate urine to a syrupy consistency, "
                    "allowing these rodents to survive solely on water generated internally from metabolizing dry seeds."
                ),
                "questions": [
                    {
                        "id": "r1-ap-1-q1",
                        "qtype": "factual",
                        "type": "factual",
                        "stem": "According to paragraph 1, why can reptiles tolerate wider body temperature swings than mammals?",
                        "highlightText": "they maintain a relatively constant internal body temperature",
                        "options": _opts(
                            "Reptiles store larger amounts of water under their scales.",
                            "Mammals are endothermic and must keep internal temperatures relatively stable.",
                            "Reptiles forage exclusively during the coolest hours before dawn.",
                            "Mammals possess thinner skin that absorbs more solar radiation.",
                            "b",
                        ),
                        "explanation": "Paragraph 1 explains that mammals are endothermic and maintain a relatively constant internal temperature, unlike reptiles.",
                    },
                    {
                        "id": "r1-ap-1-q2",
                        "qtype": "factual",
                        "type": "factual",
                        "stem": "According to paragraph 2, how do subterranean burrows help kangaroo rats conserve water?",
                        "highlightText": None,
                        "options": _opts(
                            "Underground roots supply moisture during the day.",
                            "Cooler, more humid burrow air reduces moisture lost through breathing.",
                            "Burrows shield the animals from predators that cause stress sweating.",
                            "Damp soil allows rodents to absorb water directly through their fur.",
                            "b",
                        ),
                        "explanation": "Paragraph 2 notes that burrows are cooler and have higher relative humidity, so rodents lose far less moisture with each breath.",
                    },
                    {
                        "id": "r1-ap-1-q3",
                        "qtype": "vocabulary",
                        "type": "vocabulary",
                        "stem": "The word 'expending' in paragraph 3 is closest in meaning to",
                        "highlightText": "expending",
                        "options": _opts(
                            "storing",
                            "replacing",
                            "spending",
                            "contaminating",
                            "c",
                        ),
                        "explanation": "In context, 'expending scarce body water on sweating' means using up or spending water.",
                    },
                    {
                        "id": "r1-ap-1-q4",
                        "qtype": "rhetorical_purpose",
                        "type": "rhetorical_purpose",
                        "stem": "Why does the author mention the Arabian oryx and the dromedary camel in paragraph 3?",
                        "highlightText": None,
                        "options": _opts(
                            "To compare their metabolic rates with those of reptiles",
                            "To illustrate how large mammals conserve water when burrowing is impossible",
                            "To argue that large mammals are poorly suited to extreme desert heat",
                            "To show that night temperatures in deserts are dangerously cold",
                            "b",
                        ),
                        "explanation": "The author introduces large desert mammals to contrast with small burrowing mammals and illustrate adaptive heterothermy.",
                    },
                    {
                        "id": "r1-ap-1-q5",
                        "qtype": "factual",
                        "type": "factual",
                        "stem": "According to paragraph 4, how do kangaroo rats obtain water when no liquid water is available?",
                        "highlightText": None,
                        "options": _opts(
                            "By licking morning condensation off desert rocks",
                            "By consuming succulent cactus stems at night",
                            "Through metabolic water produced when digesting dry seeds",
                            "By storing rainwater inside their cheek pouches",
                            "c",
                        ),
                        "explanation": "The final sentence states they survive solely on water generated internally from metabolizing dry seeds.",
                    },
                ],
            }
        ],

        # ---- MODULE 2 HARD (>=60% on M1): 10 CTW + 5 Academic = 15 ----
        "module2Hard": {
            "completeTheWords": [
                _ctw_from_tokens("r1-ctw-2h", [
                    "Plate subduction occurs when dense oceanic ", ("cru", "st"), " slides beneath a ",
                    "lighter continental ", ("pla", "te"), " into the Earth's mantle. As the descending ",
                    "slab sinks ", ("dee", "per"), ", intense heat and ", ("pre", "ssure"), " drive trapped ",
                    "water out of ", ("min", "erals"), ". This rising fluid ", ("low", "ers"), " the melting ",
                    "temperature of surrounding ", ("roc", "k"), ", generating magma that ", ("asc", "ends"), " ",
                    "toward the surface to ", ("for", "m"), " chains of explosive ", ("vol", "canoes"), ".",
                ]),
            ],
            "academicPassages": [
                {
                    "id": "r1-ap-2h",
                    "type": "academic_passage",
                    "title": "The Engineering of Roman Aqueducts",
                    "text": (
                        "For nearly five centuries, Roman engineers supplied sprawling urban populations with millions "
                        "of liters of fresh water daily through networks of aqueducts. Contrary to popular belief, the "
                        "iconic multi-tiered stone arches seen across Europe represented only a small fraction of a "
                        "typical aqueduct's length. Roughly eighty percent of the Roman water system ran underground "
                        "inside stone-lined channels or rock-cut tunnels, which protected the supply from contamination, "
                        "evaporation, and military sabotage.\n\n"
                        "Because Roman aqueducts operated entirely by gravity without mechanical pumps, maintaining a "
                        "steady downward slope was paramount. Surveyors used a sighting instrument called a chorobates—"
                        "a long wooden beam fitted with plumb lines and a water trough—to measure terrain elevation "
                        "across dozens of kilometers. If the gradient was too steep, rushing water would erode the "
                        "mortar lining; if it was too flat, sediment would settle and choke the flow. Typically, "
                        "engineers engineered an average drop of just 15 to 30 centimeters per kilometer.\n\n"
                        "When an aqueduct encountered a deep river valley, builders faced a costly choice: construct "
                        "tall masonry arcades to carry the channel level across the gap, or build an inverted siphon. "
                        "In an inverted siphon, water entered sealed lead or stone pipes that plunged down one valley "
                        "wall and rose up the opposite slope, driven by hydrostatic pressure. Although siphons saved "
                        "immense stonework on valleys wider than fifty meters, the tremendous water pressure at the "
                        "bottom required thick stone anchor blocks and frequent inspection for leaks.\n\n"
                        "Upon reaching the city, water entered a distribution tank known as a castellum divisorium, "
                        "where settling basins filtered out sand and silt. From there, separate outlet pipes fed "
                        "public fountains first, public bathhouses second, and private paying residences last. During "
                        "summer droughts, the lowest outlets—those serving private homes—automatically ran dry while "
                        "public fountains continued flowing, reflecting a civic priority on shared public access."
                    ),
                    "questions": [
                        {
                            "id": "r1-ap-2h-q1",
                            "qtype": "factual",
                            "type": "factual",
                            "stem": "According to paragraph 1, what was the primary advantage of running most aqueduct channels underground?",
                            "highlightText": None,
                            "options": _opts(
                                "Underground channels required less surveying than surface bridges.",
                                "Subterranean tunnels prevented contamination, evaporation, and sabotage.",
                                "Stone arches could not support the weight of flowing water.",
                                "Underground water flowed faster without needing a downward slope.",
                                "b",
                            ),
                            "explanation": "Paragraph 1 explicitly states underground channels protected the water from contamination, evaporation, and military sabotage.",
                        },
                        {
                            "id": "r1-ap-2h-q2",
                            "qtype": "factual",
                            "type": "factual",
                            "stem": "Why did Roman surveyors carefully avoid making an aqueduct's slope too steep?",
                            "highlightText": "rushing water would erode the mortar lining",
                            "options": _opts(
                                "Fast-flowing water would wear away the channel's mortar lining.",
                                "Steep slopes prevented water from entering the city's distribution tank.",
                                "A steep gradient caused excessive sediment buildup.",
                                "The chorobates could only measure flat terrain.",
                                "a",
                            ),
                            "explanation": "Paragraph 2 notes that if the gradient was too steep, rushing water would erode the mortar lining.",
                        },
                        {
                            "id": "r1-ap-2h-q3",
                            "qtype": "vocabulary",
                            "type": "vocabulary",
                            "stem": "The word 'paramount' in paragraph 2 is closest in meaning to",
                            "highlightText": "paramount",
                            "options": _opts(
                                "optional",
                                "of supreme importance",
                                "financially risky",
                                "nearly impossible",
                                "b",
                            ),
                            "explanation": "Because aqueducts relied solely on gravity, maintaining a steady slope was critical ('of supreme importance').",
                        },
                        {
                            "id": "r1-ap-2h-q4",
                            "qtype": "factual",
                            "type": "factual",
                            "stem": "What challenge did engineers face when using an inverted siphon to cross a deep valley?",
                            "highlightText": None,
                            "options": _opts(
                                "Water could not climb back up the opposite valley wall.",
                                "High water pressure at the valley floor strained the pipes.",
                                "Open channels lost too much water to evaporation.",
                                "Lead pipes polluted the drinking water with silt.",
                                "b",
                            ),
                            "explanation": "Paragraph 3 states that tremendous water pressure at the bottom of a siphon required thick anchor blocks and frequent leak inspections.",
                        },
                        {
                            "id": "r1-ap-2h-q5",
                            "qtype": "inference",
                            "type": "inference",
                            "stem": "How was the castellum divisorium designed to handle summer water shortages?",
                            "highlightText": None,
                            "options": _opts(
                                "Valves were manually locked to cut off public bathhouses.",
                                "Private home pipes were positioned higher so they ran dry first.",
                                "Extra water was pumped up from nearby river valleys.",
                                "Residents paid double rates to keep fountains open.",
                                "b",
                            ),
                            "explanation": "Paragraph 4 notes public fountains were fed first and private homes last, so during droughts private outlets automatically ran dry while public fountains kept flowing.",
                        },
                    ],
                }
            ],
        },

        # ---- MODULE 2 EASY (<60% on M1): 10 CTW + 5 Academic = 15 ----
        "module2Easy": {
            "completeTheWords": [
                _ctw_from_tokens("r1-ctw-2e", [
                    "Community rooftop gardens turn empty ", ("urb", "an"), " roofs into green spaces ",
                    "that ", ("gro", "w"), " fresh vegetables for local ", ("nei", "ghbors"), ". Besides ",
                    ("pro", "viding"), " healthy food, rooftop ", ("gar", "dens"), " help keep buildings ",
                    ("coo", "ler"), " during hot summer ", ("mon", "ths"), ". Volunteers share tools, ",
                    "water plants ", ("tog", "ether"), ", and learn practical ", ("far", "ming"), " skills ",
                    "right in the ", ("cen", "ter"), " of their city.",
                ]),
            ],
            "academicPassages": [
                {
                    "id": "r1-ap-2e",
                    "type": "academic_passage",
                    "title": "How Migratory Birds Find Their Way",
                    "text": (
                        "Every autumn, millions of songbirds leave northern forests and fly thousands of kilometers "
                        "to warmer winter habitats. Many of these birds weigh less than thirty grams and travel "
                        "entirely at night, yet they return to the exact same nesting tree the following spring. "
                        "For decades, biologists wondered how such small creatures navigate across continents and "
                        "open oceans without getting lost.\n\n"
                        "Research reveals that migratory birds do not rely on a single compass; instead, they combine "
                        "several natural cues. During the day, birds track the sun's position across the sky while "
                        "adjusting for the time of day using an internal biological clock. When darkness falls, many "
                        "night-migrating species switch to a star compass, orienting themselves around constellations "
                        "near the North Star that appear to stay fixed in the northern sky.\n\n"
                        "On cloudy nights when neither the sun nor the stars are visible, birds rely on a third "
                        "sense: detecting Earth's magnetic field. Special light-sensitive proteins in a bird's eyes "
                        "and tiny iron-rich sensors near its beak allow it to perceive the angle and strength of "
                        "magnetic lines running from the poles toward the equator. In laboratory experiments, "
                        "changing the magnetic field inside a dark cage causes caged songbirds to hop in the new "
                        "magnetic direction.\n\n"
                        "As birds approach familiar territory near the end of their journey, visual landmarks and "
                        "even odors help guide the final kilometers. Rivers, mountain ridges, and coastlines act as "
                        "leading lines, while coastal seabirds can recognize scents carried on ocean winds. Together, "
                        "these overlapping navigation systems make seasonal bird migration remarkably reliable."
                    ),
                    "questions": [
                        {
                            "id": "r1-ap-2e-q1",
                            "qtype": "factual",
                            "type": "factual",
                            "stem": "According to paragraph 1, when do many small songbirds do most of their migratory flying?",
                            "highlightText": None,
                            "options": _opts(
                                "Only in the early morning",
                                "Entirely during the night",
                                "During midday heat waves",
                                "Right after spring storms",
                                "b",
                            ),
                            "explanation": "Paragraph 1 states that many of these birds 'travel entirely at night.'",
                        },
                        {
                            "id": "r1-ap-2e-q2",
                            "qtype": "factual",
                            "type": "factual",
                            "stem": "What helps birds adjust for the sun's movement across the sky during the day?",
                            "highlightText": None,
                            "options": _opts(
                                "Wind speed sensors in their wings",
                                "An internal biological clock",
                                "Reflections off ocean waves",
                                "Calls from older flock leaders",
                                "b",
                            ),
                            "explanation": "Paragraph 2 says birds track the sun's position while adjusting for time of day using an internal biological clock.",
                        },
                        {
                            "id": "r1-ap-2e-q3",
                            "qtype": "factual",
                            "type": "factual",
                            "stem": "Why did scientists change the magnetic field inside dark laboratory cages?",
                            "highlightText": None,
                            "options": _opts(
                                "To test whether birds can navigate using Earth's magnetic field",
                                "To measure how fast songbirds fly in complete darkness",
                                "To help injured birds recover from long ocean flights",
                                "To prove that birds ignore star patterns in the spring",
                                "a",
                            ),
                            "explanation": "Paragraph 3 explains that changing the magnetic field caused caged birds to shift hopping direction, confirming magnetic navigation.",
                        },
                        {
                            "id": "r1-ap-2e-q4",
                            "qtype": "vocabulary",
                            "type": "vocabulary",
                            "stem": "The word 'perceive' in paragraph 3 is closest in meaning to",
                            "highlightText": "perceive",
                            "options": _opts(
                                "ignore",
                                "create",
                                "sense",
                                "block",
                                "c",
                            ),
                            "explanation": "In context, 'perceive the angle and strength' means detect or sense.",
                        },
                        {
                            "id": "r1-ap-2e-q5",
                            "qtype": "factual",
                            "type": "factual",
                            "stem": "Which of the following is mentioned in paragraph 4 as a cue used near the end of migration?",
                            "highlightText": None,
                            "options": _opts(
                                "Visual landmarks such as rivers and mountain ridges",
                                "Changes in ocean water temperature",
                                "The brightness of city streetlights",
                                "Seasonal shifts in moonlight",
                                "a",
                            ),
                            "explanation": "Paragraph 4 lists visual landmarks like rivers, mountain ridges, and coastlines, as well as scents.",
                        },
                    ],
                }
            ],
        },
    },

    # =========================================================================
    #  LISTENING SECTION (Module 1: 32 questions | Module 2: 15 questions)
    # =========================================================================
    "listening": {
        "id": "listening-test-1",
        "title": "Listening Practice Test 1",
        "format": "2026",
        "timeLimit": 1740,
        "modules": [
            # ---------------- MODULE 1 (Router: 32 questions) ----------------
            {
                "id": "module-1",
                "title": "Module 1",
                "chooseResponse": [
                    {
                        "id": "l1-m1-cr01", "type": "choose_response", "speakerGender": "female",
                        "audio": "/assets/audio/listening/test-1/m1-cr01.wav",
                        "image": "/assets/images/avatars/female-1.svg",
                        "stem": "Choose the best response.",
                        "transcript": "Did you get a chance to review the lab safety rules before today's session?",
                        "options": _opts(
                            "Yes, I read through the whole checklist last night.",
                            "The chemistry building is across from the library.",
                            "I think the midterm exam is next Thursday.",
                            "No, I usually take the bus to campus.",
                            "a",
                        ),
                        "explanation": "The speaker asks if the listener reviewed the safety rules; option (a) directly answers that question.",
                    },
                    {
                        "id": "l1-m1-cr02", "type": "choose_response", "speakerGender": "male",
                        "audio": "/assets/audio/listening/test-1/m1-cr02.wav",
                        "image": "/assets/images/avatars/male-1.svg",
                        "stem": "Choose the best response.",
                        "transcript": "Would you mind if I borrowed your calculator for the statistics quiz?",
                        "options": _opts(
                            "The quiz starts at ten o'clock sharp.",
                            "Not at all—just make sure to return it right after class.",
                            "I studied statistics last semester with Dr. Lee.",
                            "There are twenty questions on the assignment.",
                            "b",
                        ),
                        "explanation": "'Would you mind if...' is politely answered with 'Not at all' plus a brief condition.",
                    },
                    {
                        "id": "l1-m1-cr03", "type": "choose_response", "speakerGender": "female",
                        "audio": "/assets/audio/listening/test-1/m1-cr03.wav",
                        "image": "/assets/images/avatars/female-2.svg",
                        "stem": "Choose the best response.",
                        "transcript": "Why wasn't Maya at the study group meeting this afternoon?",
                        "options": _opts(
                            "We met in the second-floor lounge.",
                            "She had to pick up her sister from the airport.",
                            "The study guide covers chapters three and four.",
                            "Yes, Maya already turned in her essay.",
                            "b",
                        ),
                        "explanation": "A 'Why' question about someone's absence is answered by giving a reason.",
                    },
                    {
                        "id": "l1-m1-cr04", "type": "choose_response", "speakerGender": "male",
                        "audio": "/assets/audio/listening/test-1/m1-cr04.wav",
                        "image": "/assets/images/avatars/male-2.svg",
                        "stem": "Choose the best response.",
                        "transcript": "Do you know where I can get my student ID card replaced?",
                        "options": _opts(
                            "Try the Campus Services desk on the first floor of the Student Union.",
                            "My ID card expired last August.",
                            "You need two forms to register for classes.",
                            "No, I haven't eaten lunch at the union yet.",
                            "a",
                        ),
                        "explanation": "Asking 'where' to replace an ID card expects a location on campus.",
                    },
                    {
                        "id": "l1-m1-cr05", "type": "choose_response", "speakerGender": "female",
                        "audio": "/assets/audio/listening/test-1/m1-cr05.wav",
                        "image": "/assets/images/avatars/female-1.svg",
                        "stem": "Choose the best response.",
                        "transcript": "I'm worried I won't finish the research paper before Friday's deadline.",
                        "options": _opts(
                            "The campus bookstore closes at six.",
                            "Have you asked the professor for a brief extension?",
                            "Friday is usually warmer than Thursday.",
                            "I really enjoyed reading your first draft.",
                            "b",
                        ),
                        "explanation": "Offering practical advice ('Have you asked for an extension?') responds naturally to deadline worry.",
                    },
                    {
                        "id": "l1-m1-cr06", "type": "choose_response", "speakerGender": "male",
                        "audio": "/assets/audio/listening/test-1/m1-cr06.wav",
                        "image": "/assets/images/avatars/male-1.svg",
                        "stem": "Choose the best response.",
                        "transcript": "How long does the campus shuttle take to reach the train station?",
                        "options": _opts(
                            "It leaves from the north parking lot.",
                            "Tickets are sold at the station kiosk.",
                            "Usually about fifteen minutes, depending on traffic.",
                            "I took the train home last weekend.",
                            "c",
                        ),
                        "explanation": "'How long' asks for travel duration.",
                    },
                    {
                        "id": "l1-m1-cr07", "type": "choose_response", "speakerGender": "female",
                        "audio": "/assets/audio/listening/test-1/m1-cr07.wav",
                        "image": "/assets/images/avatars/female-2.svg",
                        "stem": "Choose the best response.",
                        "transcript": "Are you planning to sign up for Professor Park's seminar next semester?",
                        "options": _opts(
                            "I'd love to, as long as it doesn't conflict with my morning lab.",
                            "Professor Park teaches in the history department.",
                            "The semester ends in the middle of May.",
                            "Yes, I already bought the textbook yesterday.",
                            "a",
                        ),
                        "explanation": "Expressing conditional interest directly answers whether the listener plans to enroll.",
                    },
                    {
                        "id": "l1-m1-cr08", "type": "choose_response", "speakerGender": "male",
                        "audio": "/assets/audio/listening/test-1/m1-cr08.wav",
                        "image": "/assets/images/avatars/male-2.svg",
                        "stem": "Choose the best response.",
                        "transcript": "Could you tell me if the writing center is open on Saturday mornings?",
                        "options": _opts(
                            "They helped me organize my thesis statement.",
                            "It's closed on Saturdays, but they offer online tutoring on Sundays.",
                            "The writing center is next to the computer lab.",
                            "I usually write my essays in the morning.",
                            "b",
                        ),
                        "explanation": "Option (b) answers the yes/no hours question and gives helpful weekend info.",
                    },
                    {
                        "id": "l1-m1-cr09", "type": "choose_response", "speakerGender": "female",
                        "audio": "/assets/audio/listening/test-1/m1-cr09.wav",
                        "image": "/assets/images/avatars/female-1.svg",
                        "stem": "Choose the best response.",
                        "transcript": "Wait—didn't the dean's office move the career fair to the gymnasium?",
                        "options": _opts(
                            "Right, the student union ballroom is being repainted.",
                            "I went to the gym three times this week.",
                            "You should bring several copies of your resume.",
                            "The dean graduated from this university.",
                            "a",
                        ),
                        "explanation": "Confirming the venue change and giving the reason directly responds to the question.",
                    },
                    {
                        "id": "l1-m1-cr10", "type": "choose_response", "speakerGender": "male",
                        "audio": "/assets/audio/listening/test-1/m1-cr10.wav",
                        "image": "/assets/images/avatars/male-1.svg",
                        "stem": "Choose the best response.",
                        "transcript": "Let's grab some coffee before our afternoon lecture starts.",
                        "options": _opts(
                            "The lecture hall holds two hundred students.",
                            "Sure, there's a cafe right inside the science lobby.",
                            "I already turned in my homework online.",
                            "No, the professor doesn't allow late arrivals.",
                            "b",
                        ),
                        "explanation": "Accepting the suggestion and naming a nearby cafe is the natural reply.",
                    },
                    {
                        "id": "l1-m1-cr11", "type": "choose_response", "speakerGender": "female",
                        "audio": "/assets/audio/listening/test-1/m1-cr11.wav",
                        "image": "/assets/images/avatars/female-2.svg",
                        "stem": "Choose the best response.",
                        "transcript": "Which chapters should we focus on for Monday's review session?",
                        "options": _opts(
                            "Mainly chapters six through eight, since we covered those fastest.",
                            "The review session will be held in Room 110.",
                            "Monday is the first day of April.",
                            "Yes, the textbook has twelve chapters altogether.",
                            "a",
                        ),
                        "explanation": "Asking 'Which chapters' expects specific chapter numbers.",
                    },
                    {
                        "id": "l1-m1-cr12", "type": "choose_response", "speakerGender": "male",
                        "audio": "/assets/audio/listening/test-1/m1-cr12.wav",
                        "image": "/assets/images/avatars/male-2.svg",
                        "stem": "Choose the best response.",
                        "transcript": "I just realized I left my umbrella in the lecture hall.",
                        "options": _opts(
                            "It's supposed to be sunny tomorrow anyway.",
                            "Let's walk back and check lost and found before they lock the doors.",
                            "My umbrella is dark blue with a wooden handle.",
                            "The lecture lasted nearly ninety minutes.",
                            "b",
                        ),
                        "explanation": "Suggesting going back to check lost and found is the logical response.",
                    },
                ],

                "conversations": [
                    {
                        "id": "l1-m1-conv1",
                        "title": "Listen to a conversation between a student and a librarian.",
                        "audio": "/assets/audio/listening/test-1/m1-conv1.wav",
                        "image": "/assets/images/listening/two-people-1.svg",
                        "dialogue": [
                            ("male", "Hi, excuse me. I'm trying to find a journal article on early twentieth-century city planning, and the online catalog says it's only in the library archives."),
                            ("female", "Sure, I can help with that. Is it from a local historical journal, or a national publication?"),
                            ("male", "It's from the 1924 Midwest Municipal Review. My professor said we have bound paper copies in Special Collections."),
                            ("female", "We do! Special Collections is on the fourth floor, though you can't check those volumes out. You'll need to fill out a request slip at the fourth-floor desk and read it in the reading room."),
                            ("male", "Got it. Can I take photos of a couple of pages with my phone so I can cite the exact quotes?"),
                            ("female", "Yes, non-flash photography is totally fine for research. Just leave your backpack in the lockers outside the reading room before you go in."),
                        ],
                        "transcript": (
                            "Man: Hi, excuse me. I'm trying to find a journal article on early twentieth-century city planning, and the online catalog says it's only in the library archives.\n"
                            "Woman: Sure, I can help with that. Is it from a local historical journal, or a national publication?\n"
                            "Man: It's from the 1924 Midwest Municipal Review. My professor said we have bound paper copies in Special Collections.\n"
                            "Woman: We do! Special Collections is on the fourth floor, though you can't check those volumes out. You'll need to fill out a request slip at the fourth-floor desk and read it in the reading room.\n"
                            "Man: Got it. Can I take photos of a couple of pages with my phone so I can cite the exact quotes?\n"
                            "Woman: Yes, non-flash photography is totally fine for research. Just leave your backpack in the lockers outside the reading room before you go in."
                        ),
                        "questions": [
                            {
                                "id": "l1-m1-conv1-q1",
                                "qtype": "main_idea",
                                "stem": "Why is the student speaking with the librarian?",
                                "options": _opts(
                                    "To reserve a private study room on the fourth floor",
                                    "To locate and access an archived journal article",
                                    "To pay a late fee on a borrowed history book",
                                    "To ask how to use the online citation tool",
                                    "b",
                                ),
                                "explanation": "The student wants to access a 1924 journal article held in Special Collections.",
                            },
                            {
                                "id": "l1-m1-conv1-q2",
                                "qtype": "detail",
                                "stem": "What must the student do before entering the Special Collections reading room?",
                                "options": _opts(
                                    "Present a signed letter from his professor",
                                    "Turn off his cell phone completely",
                                    "Store his backpack in an outside locker",
                                    "Purchase a special photocopying pass",
                                    "c",
                                ),
                                "explanation": "The librarian tells him to leave his backpack in the lockers outside the reading room.",
                            },
                        ],
                    },
                    {
                        "id": "l1-m1-conv2",
                        "title": "Listen to a conversation at the campus housing office.",
                        "audio": "/assets/audio/listening/test-1/m1-conv2.wav",
                        "image": "/assets/images/listening/two-people-2.svg",
                        "dialogue": [
                            ("female", "Good morning! I submitted a maintenance request on Tuesday because the radiator in my dorm room keeps making a loud clanking noise at night."),
                            ("male", "Let me pull up your building and room number. Are you in Maple Hall?"),
                            ("female", "Yes, room 412. I haven't heard back yet, and it's making it hard to sleep."),
                            ("male", "Aha, I see your ticket here. The heating technician checked the third floor yesterday and is scheduled for the fourth floor this afternoon between one and three."),
                            ("female", "Oh, great! Do I need to be in the room when the technician arrives?"),
                            ("male", "No, as long as you checked the box allowing entry on your form—and it looks like you did. They'll leave a yellow completion card on your desk once the valve is bled."),
                        ],
                        "transcript": (
                            "Woman: Good morning! I submitted a maintenance request on Tuesday because the radiator in my dorm room keeps making a loud clanking noise at night.\n"
                            "Man: Let me pull up your building and room number. Are you in Maple Hall?\n"
                            "Woman: Yes, room 412. I haven't heard back yet, and it's making it hard to sleep.\n"
                            "Man: Aha, I see your ticket here. The heating technician checked the third floor yesterday and is scheduled for the fourth floor this afternoon between one and three.\n"
                            "Woman: Oh, great! Do I need to be in the room when the technician arrives?\n"
                            "Man: No, as long as you checked the box allowing entry on your form—and it looks like you did. They'll leave a yellow completion card on your desk once the valve is bled."
                        ),
                        "questions": [
                            {
                                "id": "l1-m1-conv2-q1",
                                "qtype": "detail",
                                "stem": "What problem is the student reporting?",
                                "options": _opts(
                                    "Her dorm room window will not close properly.",
                                    "Her radiator makes loud noises at night.",
                                    "Her building has no hot water.",
                                    "Her room key stopped working.",
                                    "b",
                                ),
                                "explanation": "The student says the radiator in her dorm room makes a loud clanking noise at night.",
                            },
                            {
                                "id": "l1-m1-conv2-q2",
                                "qtype": "detail",
                                "stem": "How will the student know the repair has been completed?",
                                "options": _opts(
                                    "The housing office will call her phone.",
                                    "The technician will leave a yellow card on her desk.",
                                    "She will receive a text message from Maple Hall.",
                                    "She must visit the housing office tomorrow morning.",
                                    "b",
                                ),
                                "explanation": "The clerk says the technician will leave a yellow completion card on her desk.",
                            },
                        ],
                    },
                    {
                        "id": "l1-m1-conv3",
                        "title": "Listen to a conversation between a student and an academic advisor.",
                        "audio": "/assets/audio/listening/test-1/m1-conv3.wav",
                        "image": "/assets/images/listening/two-people-1.svg",
                        "dialogue": [
                            ("male", "Thanks for meeting with me, Dr. Morales. I tried to register for Environmental Economics, but the system blocked me saying I'm missing a prerequisite."),
                            ("female", "Let's check your transcript. Usually that course requires Microeconomics 101. Did you take it at another school?"),
                            ("male", "Yes, I completed it over the summer at Oakridge Community College and transferred the credits in January."),
                            ("female", "Ah, transfer credits sometimes show up as general elective credits until the department verifies the syllabus. Send me a PDF of your syllabus from Oakridge, and I'll submit a prerequisite override by tomorrow morning."),
                            ("male", "I have the syllabus on my laptop right now—I can email it as soon as I leave your office."),
                            ("female", "Perfect. Keep an eye on your registration portal tomorrow afternoon so you can grab one of the last three seats."),
                        ],
                        "transcript": (
                            "Man: Thanks for meeting with me, Dr. Morales. I tried to register for Environmental Economics, but the system blocked me saying I'm missing a prerequisite.\n"
                            "Woman: Let's check your transcript. Usually that course requires Microeconomics 101. Did you take it at another school?\n"
                            "Man: Yes, I completed it over the summer at Oakridge Community College and transferred the credits in January.\n"
                            "Woman: Ah, transfer credits sometimes show up as general elective credits until the department verifies the syllabus. Send me a PDF of your syllabus from Oakridge, and I'll submit a prerequisite override by tomorrow morning.\n"
                            "Man: I have the syllabus on my laptop right now—I can email it as soon as I leave your office.\n"
                            "Woman: Perfect. Keep an eye on your registration portal tomorrow afternoon so you can grab one of the last three seats."
                        ),
                        "questions": [
                            {
                                "id": "l1-m1-conv3-q1",
                                "qtype": "detail",
                                "stem": "Why did the registration system block the student from enrolling?",
                                "options": _opts(
                                    "The course was already completely full.",
                                    "He had an unpaid tuition balance.",
                                    "His transferred prerequisite was listed as a general elective.",
                                    "His advisor had not approved his full schedule.",
                                    "c",
                                ),
                                "explanation": "Dr. Morales explains that transfer credits appear as general electives until the syllabus is verified.",
                            },
                            {
                                "id": "l1-m1-conv3-q2",
                                "qtype": "detail",
                                "stem": "What will the student send to Dr. Morales?",
                                "options": _opts(
                                    "An official transcript from Oakridge",
                                    "A PDF copy of his summer course syllabus",
                                    "A signed permission form from the professor",
                                    "A screenshot of the registration error",
                                    "b",
                                ),
                                "explanation": "Dr. Morales asks him to email a PDF of the syllabus from Oakridge Community College.",
                            },
                        ],
                    },
                ],

                "announcements": [
                    {
                        "id": "l1-m1-ann1",
                        "title": "Listen to an announcement from a campus career office.",
                        "audio": "/assets/audio/listening/test-1/m1-ann1.wav",
                        "image": "/assets/images/listening/campus-announcement.svg",
                        "speakerGender": "female",
                        "transcript": (
                            "Attention students: the Spring Career and Internship Fair will take place this Wednesday from "
                            "11:00 AM to 3:00 PM in the Athletic Center main gymnasium. Over sixty employers from engineering, "
                            "healthcare, media, and public policy will be hosting booths. Free professional headshots will "
                            "be offered near the east entrance throughout the afternoon. Please remember to dress in business "
                            "casual attire and bring your student ID for quick check-in."
                        ),
                        "questions": [
                            {
                                "id": "l1-m1-ann1-q1",
                                "qtype": "detail",
                                "stem": "Where will the Spring Career and Internship Fair be held?",
                                "options": _opts(
                                    "In the Student Union ballroom",
                                    "Near the east entrance plaza",
                                    "In the Athletic Center main gymnasium",
                                    "Inside the Engineering Building lobby",
                                    "c",
                                ),
                                "explanation": "The announcement states it will take place in the Athletic Center main gymnasium.",
                            },
                            {
                                "id": "l1-m1-ann1-q2",
                                "qtype": "detail",
                                "stem": "What complimentary service is available near the east entrance?",
                                "options": _opts(
                                    "Resume printing",
                                    "Professional headshots",
                                    "Mock interviews",
                                    "Coffee and snacks",
                                    "b",
                                ),
                                "explanation": "Free professional headshots will be offered near the east entrance.",
                            },
                        ],
                    },
                    {
                        "id": "l1-m1-ann2",
                        "title": "Listen to an announcement from campus recreation.",
                        "audio": "/assets/audio/listening/test-1/m1-ann2.wav",
                        "image": "/assets/images/listening/campus-announcement.svg",
                        "speakerGender": "male",
                        "transcript": (
                            "Good afternoon, Recreation Center members. Please note that the indoor lap pool will be closed "
                            "all day Saturday and Sunday for annual water-filtration maintenance. During this time, the "
                            "weight room, climbing wall, and basketball courts will remain open on normal weekend hours. "
                            "Lap swim will reopen at 6:00 AM sharp on Monday morning. Thank you for your patience."
                        ),
                        "questions": [
                            {
                                "id": "l1-m1-ann2-q1",
                                "qtype": "detail",
                                "stem": "Why is the indoor lap pool closed this weekend?",
                                "options": _opts(
                                    "A regional swim meet is taking place.",
                                    "Lifeguard training is scheduled.",
                                    "Water-filtration maintenance is being performed.",
                                    "The locker rooms are being repainted.",
                                    "c",
                                ),
                                "explanation": "The pool is closed Saturday and Sunday for annual water-filtration maintenance.",
                            },
                            {
                                "id": "l1-m1-ann2-q2",
                                "qtype": "detail",
                                "stem": "Which facility will remain open during the weekend?",
                                "options": _opts(
                                    "Only the climbing wall",
                                    "The weight room, climbing wall, and basketball courts",
                                    "The entire center will be closed",
                                    "Only the outdoor track",
                                    "b",
                                ),
                                "explanation": "The speaker says the weight room, climbing wall, and basketball courts stay open on normal weekend hours.",
                            },
                        ],
                    },
                    {
                        "id": "l1-m1-ann3",
                        "title": "Listen to an announcement about a campus film festival.",
                        "audio": "/assets/audio/listening/test-1/m1-ann3.wav",
                        "image": "/assets/images/listening/campus-announcement.svg",
                        "speakerGender": "female",
                        "transcript": (
                            "Hello filmmakers! Submissions are now open for the Tenth Annual Student Short Film Showcase. "
                            "Any currently enrolled undergraduate or graduate student may submit a narrative, documentary, "
                            "or animated film under twelve minutes in length. Entries must be uploaded to the Media Arts "
                            "portal by midnight on May 1. Finalists will have their work screened in the Campus Theater, "
                            "and audience awards include a five-hundred-dollar equipment grant."
                        ),
                        "questions": [
                            {
                                "id": "l1-m1-ann3-q1",
                                "qtype": "detail",
                                "stem": "What is the maximum length allowed for submitted films?",
                                "options": _opts(
                                    "Five minutes",
                                    "Ten minutes",
                                    "Twelve minutes",
                                    "Twenty minutes",
                                    "c",
                                ),
                                "explanation": "Films must be under twelve minutes in length.",
                            },
                            {
                                "id": "l1-m1-ann3-q2",
                                "qtype": "detail",
                                "stem": "What do audience award winners receive?",
                                "options": _opts(
                                    "A five-hundred-dollar equipment grant",
                                    "Free summer media courses",
                                    "An internship at a local studio",
                                    "A lifetime theater pass",
                                    "a",
                                ),
                                "explanation": "Audience awards include a five-hundred-dollar equipment grant.",
                            },
                        ],
                    },
                ],

                "academicTalks": [
                    {
                        "id": "l1-m1-talk1",
                        "title": "Listen to a talk in an environmental science class.",
                        "audio": "/assets/audio/listening/test-1/m1-talk1.wav",
                        "image": "/assets/images/listening/lecture-hall.svg",
                        "speakerGender": "male",
                        "transcript": (
                            "Today we're going to examine coastal wetland restoration—specifically why marshes and mangrove "
                            "swamps are far more valuable than they used to seem. Historically, planners drained wetlands "
                            "because they viewed them as unproductive mosquito breeding grounds. Yet ecological studies over "
                            "the last forty years revealed two remarkable functions.\n\n"
                            "First, coastal wetlands act as natural storm buffers. When a hurricane drives a wall of seawater "
                            "inland, dense marsh grasses and twisted mangrove roots create friction that slows wave energy "
                            "and absorbs floodwater like a giant sponge. Just one kilometer of healthy marshland can reduce "
                            "storm surge height by nearly half a meter.\n\n"
                            "Second, wetlands are extraordinary carbon sinks, often called 'blue carbon' ecosystems. Unlike "
                            "terrestrial forests where fallen leaves decompose rapidly in open air, dead plant matter in a "
                            "wetland sinks into waterlogged, oxygen-poor mud. Because decomposition slows dramatically without "
                            "oxygen, carbon stays locked in wetland soil for centuries—sometimes millennia.\n\n"
                            "However, simply planting marsh grass on an eroded shoreline often fails. Restoration engineers "
                            "learned they must first restore natural tidal water flow—for instance, by removing old concrete "
                            "levees—so native sediment and seeds can rebuild the wetland naturally."
                        ),
                        "questions": [
                            {
                                "id": "l1-m1-talk1-q1",
                                "qtype": "main_idea",
                                "stem": "What is the main topic of the lecture?",
                                "options": _opts(
                                    "How to prevent hurricanes from forming over warm oceans",
                                    "The ecological functions and restoration of coastal wetlands",
                                    "Why terrestrial forests store more carbon than ocean waters",
                                    "The history of concrete levee construction in coastal cities",
                                    "b",
                                ),
                                "explanation": "The lecture focuses on the vital functions of coastal wetlands and how they are restored.",
                            },
                            {
                                "id": "l1-m1-talk1-q2",
                                "qtype": "detail",
                                "stem": "According to the professor, how do coastal wetlands protect towns during storms?",
                                "options": _opts(
                                    "By blocking wind currents at high altitude",
                                    "By slowing wave energy and absorbing floodwater",
                                    "By freezing surface water along the shoreline",
                                    "By redirecting rainfall into underground aquifers",
                                    "b",
                                ),
                                "explanation": "Marsh grasses and mangrove roots create friction that slows wave energy and absorbs floodwater.",
                            },
                            {
                                "id": "l1-m1-talk1-q3",
                                "qtype": "detail",
                                "stem": "Why does carbon remain stored for centuries in wetland soil?",
                                "options": _opts(
                                    "Saltwater turns dead leaves directly into stone.",
                                    "Oxygen-poor, waterlogged mud slows down decomposition.",
                                    "Wetland plants never shed their leaves.",
                                    "Cold ocean currents prevent bacteria from living near coasts.",
                                    "b",
                                ),
                                "explanation": "Dead plant matter sinks into oxygen-poor mud where lack of oxygen slows decomposition.",
                            },
                            {
                                "id": "l1-m1-talk1-q4",
                                "qtype": "detail",
                                "stem": "What must engineers often do before replanting marsh grasses?",
                                "options": _opts(
                                    "Add chemical fertilizers to the waterlogged soil",
                                    "Drain the wetland completely for one season",
                                    "Restore natural tidal water flow by removing old barriers",
                                    "Build taller concrete walls around the shoreline",
                                    "c",
                                ),
                                "explanation": "The professor explains that engineers must first restore natural tidal flow, such as removing old levees.",
                            },
                        ],
                    },
                    {
                        "id": "l1-m1-talk2",
                        "title": "Listen to a talk in an art history class.",
                        "audio": "/assets/audio/listening/test-1/m1-talk2.wav",
                        "image": "/assets/images/listening/lecture-hall.svg",
                        "speakerGender": "female",
                        "transcript": (
                            "In Renaissance Europe, one technical shift transformed Western painting more than almost "
                            "any other: the transition from egg tempera to oil paint during the fifteenth century. Before "
                            "oil paint became popular, artists primarily mixed powdered pigments with egg yolk—a medium "
                            "called tempera.\n\n"
                            "Tempera had clear strengths: it dried quickly and retained bright, crisp colors for centuries. "
                            "Yet its fast drying time created a major limitation. Within minutes of touching a wooden panel, "
                            "tempera hardened, which meant painters could not smoothly blend two shades together on the "
                            "surface. Shadows had to be built up slowly using tiny hatched brushstrokes.\n\n"
                            "Flemish painters like Jan van Eyck perfected an alternative by suspending pigments in purified "
                            "linseed oil. Because oil dries through oxidation rather than evaporation, it stays workable "
                            "on a panel for days. This allowed artists to blend tones seamlessly and apply ultra-thin, "
                            "translucent layers called glazes.\n\n"
                            "Light passes through those transparent oil glazes, bounces off a bright white ground layer "
                            "underneath, and shines back out—producing a jewel-like depth and realistic rendering of silk, "
                            "glass, and human skin that tempera could never match."
                        ),
                        "questions": [
                            {
                                "id": "l1-m1-talk2-q1",
                                "qtype": "main_idea",
                                "stem": "What is the main focus of the professor's talk?",
                                "options": _opts(
                                    "How wooden panels were prepared for Renaissance sculptures",
                                    "Why oil paint replaced egg tempera and transformed painting techniques",
                                    "Where Flemish artists purchased rare blue pigments",
                                    "Why modern museums struggle to clean tempera paintings",
                                    "b",
                                ),
                                "explanation": "The talk contrasts egg tempera with oil paint and explains why oil revolutionized painting.",
                            },
                            {
                                "id": "l1-m1-talk2-q2",
                                "qtype": "detail",
                                "stem": "What was a major limitation of egg tempera paint?",
                                "options": _opts(
                                    "Its colors faded within a few years.",
                                    "It dried so quickly that colors were hard to blend smoothly.",
                                    "It could only be applied to damp plaster walls.",
                                    "It was far more expensive than linseed oil.",
                                    "b",
                                ),
                                "explanation": "Tempera hardened within minutes, preventing smooth blending on the panel.",
                            },
                            {
                                "id": "l1-m1-talk2-q3",
                                "qtype": "detail",
                                "stem": "Why did oil paint remain workable for much longer than tempera?",
                                "options": _opts(
                                    "Artists added water to keep the surface wet.",
                                    "Oil dries slowly through oxidation instead of rapid evaporation.",
                                    "Flemish workshops were kept cold and humid.",
                                    "Linseed oil never hardens completely.",
                                    "b",
                                ),
                                "explanation": "The professor says oil dries through oxidation rather than evaporation, staying workable for days.",
                            },
                            {
                                "id": "l1-m1-talk2-q4",
                                "qtype": "detail",
                                "stem": "What visual effect did translucent oil glazes create?",
                                "options": _opts(
                                    "A flat matte surface without reflections",
                                    "Thick textured ridges along every outline",
                                    "A glowing depth as light reflected off the white ground beneath",
                                    "Sharp hatched lines similar to charcoal drawing",
                                    "c",
                                ),
                                "explanation": "Light passed through transparent glazes and bounced off the white ground layer, producing jewel-like depth.",
                            },
                        ],
                    },
                ],
            },
        ],

        # ---------------- MODULE 2 HARD (>=60% on M1: 15 questions) ----------------
        "module2Hard": {
            "id": "module-2-hard",
            "title": "Module 2 (Hard)",
            "chooseResponse": [
                {
                    "id": "l1-m2h-cr01", "type": "choose_response", "speakerGender": "female",
                    "audio": "/assets/audio/listening/test-1/m2h-cr01.wav",
                    "image": "/assets/images/avatars/female-1.svg",
                    "stem": "Choose the best response.",
                    "transcript": "I thought the guest economist's argument about inflation was surprisingly convincing.",
                    "options": _opts(
                        "Really? I felt she overlooked how supply chains affect prices.",
                        "The economics department is on the fourth floor.",
                        "Yes, the auditorium seats were quite comfortable.",
                        "She arrived twenty minutes before the lecture.",
                        "a",
                    ),
                    "explanation": "Offering a thoughtful counterpoint directly engages with the speaker's opinion on the lecture.",
                },
                {
                    "id": "l1-m2h-cr02", "type": "choose_response", "speakerGender": "male",
                    "audio": "/assets/audio/listening/test-1/m2h-cr02.wav",
                    "image": "/assets/images/avatars/male-1.svg",
                    "stem": "Choose the best response.",
                    "transcript": "Shouldn't we double-check the calibration before running the spectrometer again?",
                    "options": _opts(
                        "Definitely—last week's baseline drifted by two percent.",
                        "The lab manual is stored in the top drawer.",
                        "I finished my chemistry homework yesterday evening.",
                        "No, the professor cancelled Friday's seminar.",
                        "a",
                    ),
                    "explanation": "Agreeing and referencing last week's drift is the direct, natural response.",
                },
                {
                    "id": "l1-m2h-cr03", "type": "choose_response", "speakerGender": "female",
                    "audio": "/assets/audio/listening/test-1/m2h-cr03.wav",
                    "image": "/assets/images/avatars/female-2.svg",
                    "stem": "Choose the best response.",
                    "transcript": "Do you happen to know whether the archival maps can be scanned for our thesis?",
                    "options": _opts(
                        "The map collection was donated in 1985.",
                        "Only if they aren't fragile—the curator decides case by case.",
                        "I prefer digital textbooks over printed ones.",
                        "Our thesis defense is scheduled for late April.",
                        "b",
                    ),
                    "explanation": "Explaining the condition ('Only if they aren't fragile—the curator decides') directly answers the policy question.",
                },
                {
                    "id": "l1-m2h-cr04", "type": "choose_response", "speakerGender": "male",
                    "audio": "/assets/audio/listening/test-1/m2h-cr04.wav",
                    "image": "/assets/images/avatars/male-2.svg",
                    "stem": "Choose the best response.",
                    "transcript": "I didn't expect the seminar discussion to run twenty minutes over schedule.",
                    "options": _opts(
                        "Me neither—I nearly missed my lab meeting across campus.",
                        "The seminar room was recently renovated.",
                        "There were twelve students enrolled this term.",
                        "Yes, the syllabus lists all required readings.",
                        "a",
                    ),
                    "explanation": "Sharing a reaction to the seminar running late matches the conversational cue.",
                },
                {
                    "id": "l1-m2h-cr05", "type": "choose_response", "speakerGender": "female",
                    "audio": "/assets/audio/listening/test-1/m2h-cr05.wav",
                    "image": "/assets/images/avatars/female-1.svg",
                    "stem": "Choose the best response.",
                    "transcript": "Would it make sense to narrow our survey sample to first-year commuters?",
                    "options": _opts(
                        "The parking permit costs eighty dollars a semester.",
                        "That could work, as long as we note the narrower scope in our methods.",
                        "I took the commuter train into downtown yesterday.",
                        "No, the survey contains fifteen multiple-choice items.",
                        "b",
                    ),
                    "explanation": "Evaluating the research design idea with a methodological note directly answers the question.",
                },
            ],
            "conversations": [
                {
                    "id": "l1-m2h-conv1",
                    "title": "Listen to a conversation between a student and a professor.",
                    "audio": "/assets/audio/listening/test-1/m2h-conv1.wav",
                    "image": "/assets/images/listening/two-people-2.svg",
                    "dialogue": [
                        ("female", "Professor Grant, do you have a minute to look at my research proposal outline?"),
                        ("male", "Of course, Clara. You're focusing on municipal bike-share programs, right?"),
                        ("female", "Yes, I wanted to compare usage across five major cities, including ridership data, weather effects, and station funding."),
                        ("male", "That's ambitious for a fifteen-page seminar paper. Comparing five cities across three variables might spread your analysis too thin."),
                        ("female", "Should I cut it down to two cities instead?"),
                        ("male", "Exactly. Pick two cities with contrasting winter climates and examine how ridership responds to temperature drops. That will give you a crisp, testable comparison."),
                    ],
                    "transcript": (
                        "Woman: Professor Grant, do you have a minute to look at my research proposal outline?\n"
                        "Man: Of course, Clara. You're focusing on municipal bike-share programs, right?\n"
                        "Woman: Yes, I wanted to compare usage across five major cities, including ridership data, weather effects, and station funding.\n"
                        "Man: That's ambitious for a fifteen-page seminar paper. Comparing five cities across three variables might spread your analysis too thin.\n"
                        "Woman: Should I cut it down to two cities instead?\n"
                        "Man: Exactly. Pick two cities with contrasting winter climates and examine how ridership responds to temperature drops. That will give you a crisp, testable comparison."
                    ),
                    "questions": [
                        {
                            "id": "l1-m2h-conv1-q1",
                            "qtype": "detail",
                            "stem": "What concern does Professor Grant raise about Clara's initial proposal?",
                            "options": _opts(
                                "Ridership data is too difficult to obtain.",
                                "Covering five cities and three variables is too broad for the paper's length.",
                                "Bike-share programs were already studied by another student.",
                                "Weather does not significantly affect cycling habits.",
                                "b",
                            ),
                            "explanation": "The professor says comparing five cities across three variables in fifteen pages will spread her analysis too thin.",
                        },
                        {
                            "id": "l1-m2h-conv1-q2",
                            "qtype": "detail",
                            "stem": "What does Professor Grant suggest Clara focus on?",
                            "options": _opts(
                                "Comparing two cities with contrasting winter climates",
                                "Interviewing bike-share station mechanics",
                                "Analyzing only station funding budgets",
                                "Extending her paper to thirty pages",
                                "a",
                            ),
                            "explanation": "He advises choosing two cities with contrasting winter climates and examining ridership vs. temperature drops.",
                        },
                    ],
                },
                {
                    "id": "l1-m2h-conv2",
                    "title": "Listen to a conversation between two graduate students.",
                    "audio": "/assets/audio/listening/test-1/m2h-conv2.wav",
                    "image": "/assets/images/listening/two-people-1.svg",
                    "dialogue": [
                        ("male", "Hey Priya, did the department approve our travel grant for the geology conference in Denver?"),
                        ("female", "Mostly! They covered our airfare and conference registration, though hotel reimbursement is capped at one hundred twenty dollars a night."),
                        ("male", "Hmm, the conference hotel downtown is nearly two hundred a night."),
                        ("female", "I noticed that too. If we stay two stops away along the light-rail line, there's a clean business hotel right under the cap, and it's a ten-minute ride to the convention center."),
                        ("male", "That makes total sense. Let's book that before rooms fill up."),
                    ],
                    "transcript": (
                        "Man: Hey Priya, did the department approve our travel grant for the geology conference in Denver?\n"
                        "Woman: Mostly! They covered our airfare and conference registration, though hotel reimbursement is capped at one hundred twenty dollars a night.\n"
                        "Man: Hmm, the conference hotel downtown is nearly two hundred a night.\n"
                        "Woman: I noticed that too. If we stay two stops away along the light-rail line, there's a clean business hotel right under the cap, and it's a ten-minute ride to the convention center.\n"
                        "Man: That makes total sense. Let's book that before rooms fill up."
                    ),
                    "questions": [
                        {
                            "id": "l1-m2h-conv2-q1",
                            "qtype": "detail",
                            "stem": "What limitation does the department's travel grant have?",
                            "options": _opts(
                                "It does not pay for conference registration.",
                                "Hotel reimbursement is capped at $120 per night.",
                                "Only one student can receive funding.",
                                "Airfare must be booked through a campus agent.",
                                "b",
                            ),
                            "explanation": "Priya notes that hotel reimbursement is capped at $120 a night.",
                        },
                        {
                            "id": "l1-m2h-conv2-q2",
                            "qtype": "detail",
                            "stem": "How do the students plan to stay within budget?",
                            "options": _opts(
                                "By sharing a rental car from the airport",
                                "By booking a hotel two stops away on the light-rail line",
                                "By attending only the first day of the conference",
                                "By applying for a second grant from another department",
                                "b",
                            ),
                            "explanation": "They decide to book a hotel two stops away along the light-rail line under the $120 cap.",
                        },
                    ],
                },
            ],
            "announcements": [
                {
                    "id": "l1-m2h-ann1",
                    "title": "Listen to an announcement from the university research ethics board.",
                    "audio": "/assets/audio/listening/test-1/m2h-ann1.wav",
                    "image": "/assets/images/listening/campus-announcement.svg",
                    "speakerGender": "male",
                    "transcript": (
                        "Attention student researchers: beginning next semester, all human-subjects study proposals—including "
                        "anonymous online surveys—must pass through our updated Digital Ethics Portal rather than email "
                        "attachments. Because faculty reviewers meet every other Tuesday, please submit protocols at least "
                        "three weeks before your planned data-collection start date. Drop-in compliance workshops will be "
                        "held every Thursday at 2:00 PM in Research Hall Room 108."
                    ),
                    "questions": [
                        {
                            "id": "l1-m2h-ann1-q1",
                            "qtype": "detail",
                            "stem": "What is changing next semester for human-subjects study proposals?",
                            "options": _opts(
                                "Anonymous online surveys no longer require review.",
                                "Proposals must be submitted via the Digital Ethics Portal.",
                                "Reviewers will meet only once per semester.",
                                "Undergraduate students cannot lead surveys.",
                                "b",
                            ),
                            "explanation": "All proposals must now be submitted through the updated Digital Ethics Portal instead of email.",
                        },
                        {
                            "id": "l1-m2h-ann1-q2",
                            "qtype": "detail",
                            "stem": "How far in advance should researchers submit their protocols?",
                            "options": _opts(
                                "At least three days",
                                "At least one week",
                                "At least three weeks",
                                "At least two months",
                                "c",
                            ),
                            "explanation": "Protocols should be submitted at least three weeks before data collection starts.",
                        },
                    ],
                }
            ],
            "academicTalks": [
                {
                    "id": "l1-m2h-talk1",
                    "title": "Listen to a talk in an astrophysics class.",
                    "audio": "/assets/audio/listening/test-1/m2h-talk1.wav",
                    "image": "/assets/images/listening/lecture-hall.svg",
                    "speakerGender": "female",
                    "transcript": (
                        "Detecting planets outside our solar system—exoplanets—is extraordinarily tricky because stars are "
                        "billions of times brighter than any planet orbiting them. Trying to photograph an exoplanet directly "
                        "is like spotting a firefly hovering beside a searchlight from across an ocean. So astronomers rely "
                        "primarily on two indirect methods.\n\n"
                        "The first is the radial velocity method, sometimes called the wobble method. We tend to imagine "
                        "planets orbiting a motionless star, yet gravity pulls both ways: a planet's pull makes its host "
                        "star trace a tiny circle. As the star wobbles toward us, its light waves compress slightly toward "
                        "blue; as it wobbles away, they stretch slightly toward red—a Doppler shift astronomers can measure.\n\n"
                        "The second, even more prolific technique is the transit method, used by the Kepler and TESS space "
                        "telescopes. If a planet's orbit happens to align edge-on from Earth's viewpoint, the planet passes "
                        "directly across its star's face once per orbit, blocking a tiny fraction of starlight—often less "
                        "than one percent. By timing those repeated dips in brightness, we learn the planet's orbital period "
                        "and physical radius.\n\n"
                        "Combining both methods is especially powerful: transit depth reveals a planet's size, while radial "
                        "velocity reveals its mass. Divide mass by volume, and astronomers determine density—telling us whether "
                        "a distant world is rocky like Earth or gaseous like Neptune."
                    ),
                    "questions": [
                        {
                            "id": "l1-m2h-talk1-q1",
                            "qtype": "main_idea",
                            "stem": "Why do astronomers primarily use indirect methods to find exoplanets?",
                            "options": _opts(
                                "Exoplanets emit no heat or infrared light.",
                                "Host stars are vastly brighter than orbiting planets.",
                                "Space telescopes cannot point beyond our galaxy.",
                                "Planets move too rapidly for cameras to track.",
                                "b",
                            ),
                            "explanation": "Stars are billions of times brighter than orbiting planets, making direct imaging nearly impossible.",
                        },
                        {
                            "id": "l1-m2h-talk1-q2",
                            "qtype": "detail",
                            "stem": "What does the radial velocity method measure?",
                            "options": _opts(
                                "Sudden explosions on a star's surface",
                                "Color shifts in starlight caused by the star's gravitational wobble",
                                "Shadows cast by comets passing near Earth",
                                "Radio signals emitted by planetary atmospheres",
                                "b",
                            ),
                            "explanation": "It measures Doppler shifts (toward blue or red) in starlight as the star wobbles due to a planet's gravity.",
                        },
                        {
                            "id": "l1-m2h-talk1-q3",
                            "qtype": "detail",
                            "stem": "What requirement must be met for the transit method to detect a planet?",
                            "options": _opts(
                                "The planet must be larger than Jupiter.",
                                "The planet's orbit must align edge-on with Earth's line of sight.",
                                "The host star must have at least two companion stars.",
                                "The planet must reflect blue light strongly.",
                                "b",
                            ),
                            "explanation": "A transit occurs only if the planet's orbit aligns edge-on from Earth's viewpoint so it crosses in front of the star.",
                        },
                        {
                            "id": "l1-m2h-talk1-q4",
                            "qtype": "detail",
                            "stem": "What can astronomers calculate by combining transit data with radial velocity data?",
                            "options": _opts(
                                "The exact age of the star",
                                "Whether the planet has liquid oceans",
                                "The planet's density, indicating if it is rocky or gaseous",
                                "How fast the galaxy is expanding",
                                "c",
                            ),
                            "explanation": "Size (from transits) plus mass (from radial velocity) yields density, distinguishing rocky worlds from gas giants.",
                        },
                    ],
                }
            ],
        },

        # ---------------- MODULE 2 EASY (<60% on M1: 15 questions) ----------------
        "module2Easy": {
            "id": "module-2-easy",
            "title": "Module 2 (Easy)",
            "chooseResponse": [
                {
                    "id": "l1-m2e-cr01", "type": "choose_response", "speakerGender": "female",
                    "audio": "/assets/audio/listening/test-1/m2e-cr01.wav",
                    "image": "/assets/images/avatars/female-1.svg",
                    "stem": "Choose the best response.",
                    "transcript": "Do you know what time the campus bookstore closes today?",
                    "options": _opts(
                        "It stays open until seven o'clock on weekdays.",
                        "My biology textbook was really heavy.",
                        "Yes, it is next to the cafeteria.",
                        "I bought two notebooks there yesterday.",
                        "a",
                    ),
                    "explanation": "Option (a) directly answers the question about closing time.",
                },
                {
                    "id": "l1-m2e-cr02", "type": "choose_response", "speakerGender": "male",
                    "audio": "/assets/audio/listening/test-1/m2e-cr02.wav",
                    "image": "/assets/images/avatars/male-1.svg",
                    "stem": "Choose the best response.",
                    "transcript": "Can you help me carry these lab boxes to the second floor?",
                    "options": _opts(
                        "The elevator is down the hall on your left.",
                        "Sure, let me grab my jacket first.",
                        "I have an exam on Friday afternoon.",
                        "No, the lab is painted white.",
                        "b",
                    ),
                    "explanation": "'Sure, let me grab my jacket first' politely accepts the request for help.",
                },
                {
                    "id": "l1-m2e-cr03", "type": "choose_response", "speakerGender": "female",
                    "audio": "/assets/audio/listening/test-1/m2e-cr03.wav",
                    "image": "/assets/images/avatars/female-2.svg",
                    "stem": "Choose the best response.",
                    "transcript": "Have you decided which topic to write about for history class?",
                    "options": _opts(
                        "History class meets every Tuesday and Thursday.",
                        "Not yet—I'm choosing between two topics tonight.",
                        "The paper needs to be five pages long.",
                        "Yes, I turned in my lab report early.",
                        "b",
                    ),
                    "explanation": "Saying 'Not yet—I'm choosing between two topics tonight' directly answers whether a topic was chosen.",
                },
                {
                    "id": "l1-m2e-cr04", "type": "choose_response", "speakerGender": "male",
                    "audio": "/assets/audio/listening/test-1/m2e-cr04.wav",
                    "image": "/assets/images/avatars/male-2.svg",
                    "stem": "Choose the best response.",
                    "transcript": "Is there a printer we can use in this dormitory?",
                    "options": _opts(
                        "Yes, there's one in the study lounge near the lobby.",
                        "I usually print in black and white.",
                        "My roommate lives on the third floor.",
                        "Paper costs five cents per page.",
                        "a",
                    ),
                    "explanation": "Confirming there is a printer and telling where it is answers the yes/no location question.",
                },
                {
                    "id": "l1-m2e-cr05", "type": "choose_response", "speakerGender": "female",
                    "audio": "/assets/audio/listening/test-1/m2e-cr05.wav",
                    "image": "/assets/images/avatars/female-1.svg",
                    "stem": "Choose the best response.",
                    "transcript": "Why don't we study together in the library after lunch?",
                    "options": _opts(
                        "I had a sandwich and soup for lunch.",
                        "That sounds great—let's meet by the front desk at one.",
                        "The library has four floors.",
                        "No, I finished eating at noon.",
                        "b",
                    ),
                    "explanation": "Accepting the study invitation and suggesting a meeting time/place is natural.",
                },
            ],
            "conversations": [
                {
                    "id": "l1-m2e-conv1",
                    "title": "Listen to a conversation between two classmates.",
                    "audio": "/assets/audio/listening/test-1/m2e-conv1.wav",
                    "image": "/assets/images/listening/two-people-1.svg",
                    "dialogue": [
                        ("male", "Hi Elena, are you ready for our psychology presentation tomorrow?"),
                        ("female", "Almost! I finished my slides, but I still need to print our outline for the professor."),
                        ("male", "I can print the outline for both of us—I'm heading to the computer lab right now anyway."),
                        ("female", "Oh, thank you! That saves me a trip across campus."),
                    ],
                    "transcript": (
                        "Man: Hi Elena, are you ready for our psychology presentation tomorrow?\n"
                        "Woman: Almost! I finished my slides, but I still need to print our outline for the professor.\n"
                        "Man: I can print the outline for both of us—I'm heading to the computer lab right now anyway.\n"
                        "Woman: Oh, thank you! That saves me a trip across campus."
                    ),
                    "questions": [
                        {
                            "id": "l1-m2e-conv1-q1",
                            "qtype": "detail",
                            "stem": "What does Elena still need to do for the presentation?",
                            "options": _opts(
                                "Create the title slides",
                                "Print the outline for the professor",
                                "Reserve a projector",
                                "Rewrite the introduction",
                                "b",
                            ),
                            "explanation": "Elena says she still needs to print the outline for the professor.",
                        },
                        {
                            "id": "l1-m2e-conv1-q2",
                            "qtype": "detail",
                            "stem": "How does the man help Elena?",
                            "options": _opts(
                                "He offers to print the outline at the computer lab.",
                                "He checks her slides for spelling errors.",
                                "He emails the professor to ask for more time.",
                                "He lends her his laptop.",
                                "a",
                            ),
                            "explanation": "He offers to print the outline while heading to the computer lab.",
                        },
                    ],
                },
                {
                    "id": "l1-m2e-conv2",
                    "title": "Listen to a conversation at the campus health clinic.",
                    "audio": "/assets/audio/listening/test-1/m2e-conv2.wav",
                    "image": "/assets/images/listening/two-people-2.svg",
                    "dialogue": [
                        ("female", "Hello, I'd like to get a seasonal flu shot today if possible."),
                        ("male", "Certainly! You don't need an appointment for flu shots—just show your student ID and fill out this short blue form."),
                        ("female", "Great. Is there any charge for students?"),
                        ("male", "No, it's completely free for all enrolled students. Have a seat in the waiting area and a nurse will call you in about ten minutes."),
                    ],
                    "transcript": (
                        "Woman: Hello, I'd like to get a seasonal flu shot today if possible.\n"
                        "Man: Certainly! You don't need an appointment for flu shots—just show your student ID and fill out this short blue form.\n"
                        "Woman: Great. Is there any charge for students?\n"
                        "Man: No, it's completely free for all enrolled students. Have a seat in the waiting area and a nurse will call you in about ten minutes."
                    ),
                    "questions": [
                        {
                            "id": "l1-m2e-conv2-q1",
                            "qtype": "detail",
                            "stem": "What does the student need to do to receive a flu shot?",
                            "options": _opts(
                                "Book an appointment online for next week",
                                "Show her student ID and complete a short form",
                                "Pay a ten-dollar clinic fee",
                                "Bring a note from her doctor",
                                "b",
                            ),
                            "explanation": "The receptionist asks her to show her student ID and fill out a short blue form.",
                        },
                        {
                            "id": "l1-m2e-conv2-q2",
                            "qtype": "detail",
                            "stem": "How much does the flu shot cost for enrolled students?",
                            "options": _opts(
                                "It is free of charge.",
                                "Five dollars.",
                                "Ten dollars.",
                                "Twenty dollars.",
                                "a",
                            ),
                            "explanation": "The receptionist confirms it is completely free for all enrolled students.",
                        },
                    ],
                },
            ],
            "announcements": [
                {
                    "id": "l1-m2e-ann1",
                    "title": "Listen to an announcement from the dining hall manager.",
                    "audio": "/assets/audio/listening/test-1/m2e-ann1.wav",
                    "image": "/assets/images/listening/campus-announcement.svg",
                    "speakerGender": "female",
                    "transcript": (
                        "Hello everyone! Starting Monday, the Central Dining Hall will stay open until 10:00 PM on "
                        "weeknights instead of closing at 8:30 PM. We've also added a new hot soup and salad bar near "
                        "the north windows. Weekend hours will remain 8:00 AM to 8:00 PM."
                    ),
                    "questions": [
                        {
                            "id": "l1-m2e-ann1-q1",
                            "qtype": "detail",
                            "stem": "What will the new weeknight closing time be?",
                            "options": _opts(
                                "8:00 PM",
                                "8:30 PM",
                                "9:30 PM",
                                "10:00 PM",
                                "d",
                            ),
                            "explanation": "The dining hall will stay open until 10:00 PM on weeknights.",
                        },
                        {
                            "id": "l1-m2e-ann1-q2",
                            "qtype": "detail",
                            "stem": "What new feature was added near the north windows?",
                            "options": _opts(
                                "A coffee bar",
                                "A hot soup and salad bar",
                                "Self-checkout kiosks",
                                "Quiet study booths",
                                "b",
                            ),
                            "explanation": "They added a new hot soup and salad bar near the north windows.",
                        },
                    ],
                }
            ],
            "academicTalks": [
                {
                    "id": "l1-m2e-talk1",
                    "title": "Listen to a talk in a botany class.",
                    "audio": "/assets/audio/listening/test-1/m2e-talk1.wav",
                    "image": "/assets/images/listening/lecture-hall.svg",
                    "speakerGender": "male",
                    "transcript": (
                        "Today let's look at how plants spread their seeds to new locations—a process called seed "
                        "dispersal. Because adult plants are rooted in one place, spreading seeds far away prevents "
                        "young seedlings from competing with the parent plant for sunlight and soil nutrients.\n\n"
                        "Many trees use wind dispersal. Think of maple seeds, which grow thin, wing-shaped blades. When "
                        "they drop from a branch, they spin like tiny helicopter propellers, catching gusts of wind "
                        "that carry them far across a field.\n\n"
                        "Other plants rely on water or animals. Coconuts have thick, fibrous husks filled with air "
                        "pockets so they can float across ocean currents to distant beaches. Meanwhile, berries attract "
                        "birds with bright colors and sweet fruit; the hard seeds pass unharmed through the bird's "
                        "digestive tract and land miles away with natural fertilizer."
                    ),
                    "questions": [
                        {
                            "id": "l1-m2e-talk1-q1",
                            "qtype": "main_idea",
                            "stem": "Why is it important for plants to spread their seeds away from the parent plant?",
                            "options": _opts(
                                "So the seeds receive warmer rain",
                                "To avoid competition for sunlight and soil nutrients",
                                "To protect seeds from winter snow",
                                "To change the color of the flowers",
                                "b",
                            ),
                            "explanation": "Spreading seeds prevents young seedlings from competing with the parent plant for light and nutrients.",
                        },
                        {
                            "id": "l1-m2e-talk1-q2",
                            "qtype": "detail",
                            "stem": "How do maple seeds travel on the wind?",
                            "options": _opts(
                                "They attach to the feathers of birds.",
                                "They spin using thin, wing-shaped blades.",
                                "They bounce along frozen ground.",
                                "They float inside tiny water bubbles.",
                                "b",
                            ),
                            "explanation": "Maple seeds have thin wing-shaped blades that spin like propellers in the wind.",
                        },
                        {
                            "id": "l1-m2e-talk1-q3",
                            "qtype": "detail",
                            "stem": "What allows coconuts to float across ocean currents?",
                            "options": _opts(
                                "Their thick, fibrous husks contain air pockets.",
                                "Their shells are lighter than paper.",
                                "They grow flat wings after falling.",
                                "Saltwater pushes them upward.",
                                "a",
                            ),
                            "explanation": "Coconuts have thick, fibrous husks filled with air pockets.",
                        },
                        {
                            "id": "l1-m2e-talk1-q4",
                            "qtype": "detail",
                            "stem": "How do birds help disperse berry seeds?",
                            "options": _opts(
                                "Birds bury berries underground for winter.",
                                "Hard seeds pass unharmed through the bird and drop elsewhere.",
                                "Birds carry branches in their beaks.",
                                "Birds wash seeds in coastal rivers.",
                                "b",
                            ),
                            "explanation": "Hard seeds pass unharmed through the bird's digestive tract and land miles away.",
                        },
                    ],
                }
            ],
        },
    },

    # =========================================================================
    #  WRITING SECTION (3 Modules: 10 BAS + 1 Email + 1 Discussion = 12 tasks)
    # =========================================================================
    "writing": {
        "id": "writing-test-1",
        "title": "TOEFL Writing Practice Test 1",
        "format": "2026",
        "moduleDurations": [360, 420, 600],  # 6:00 BAS, 7:00 Email, 10:00 Discussion
        "buildASentence": [
            {
                "id": "w1-bas-01", "type": "build_a_sentence",
                "prompt": "Make an appropriate sentence.",
                "context": "Two classmates talking after a lecture.",
                "speakerName": "Maya", "speakerImage": "/assets/images/avatars/female-1.svg",
                "speakerLine": "Where did you learn that coding shortcut?",
                "respondentName": "Sam", "respondentImage": "/assets/images/avatars/male-1.svg",
                "answerPrefix": "", "answerSuffix": ".", "numBlanks": 7,
                "wordChunks": ["I watched", "I", "it", "tutorial", "from a", "that", "learned"],
                "correctOrder": ["I", "learned", "it", "from a", "tutorial", "that", "I watched"],
                "extraWord": None,
                "correctSentence": "I learned it from a tutorial that I watched.",
                "explanation": "Relative clause structure: 'I learned it from a tutorial that I watched.'",
            },
            {
                "id": "w1-bas-02", "type": "build_a_sentence",
                "prompt": "Make an appropriate sentence.",
                "context": "Checking on an advisor meeting.",
                "speakerName": "Sam", "speakerImage": "/assets/images/avatars/male-1.svg",
                "speakerLine": "Did Maya speak with her advisor yet?",
                "respondentName": "Maya", "respondentImage": "/assets/images/avatars/female-2.svg",
                "answerPrefix": "Did she", "answerSuffix": "?", "numBlanks": 6,
                "wordChunks": ["explain", "she's", "you", "planning", "tell", "next", "what"],
                "correctOrder": ["tell", "you", "what", "she's", "planning", "next"],
                "extraWord": "explain",
                "correctSentence": "Did she tell you what she's planning next?",
                "explanation": "'tell you what she's planning next' ('explain' is the extra distractor chunk).",
            },
            {
                "id": "w1-bas-03", "type": "build_a_sentence",
                "prompt": "Make an appropriate sentence.",
                "context": "Discussing campus library hours.",
                "speakerName": "Claire", "speakerImage": "/assets/images/avatars/female-1.svg",
                "speakerLine": "Do you know why the library is so crowded today?",
                "respondentName": "Noah", "respondentImage": "/assets/images/avatars/male-2.svg",
                "answerPrefix": "Many students", "answerSuffix": ".", "numBlanks": 5,
                "wordChunks": ["for", "studying", "next week's", "are", "midterms", "preparing"],
                "correctOrder": ["are", "studying", "for", "next week's", "midterms"],
                "extraWord": "preparing",
                "correctSentence": "Many students are studying for next week's midterms.",
                "explanation": "'are studying for next week's midterms' ('preparing' is extra).",
            },
            {
                "id": "w1-bas-04", "type": "build_a_sentence",
                "prompt": "Make an appropriate sentence.",
                "context": "Talking about a lost notebook.",
                "speakerName": "Noah", "speakerImage": "/assets/images/avatars/male-2.svg",
                "speakerLine": "Have you seen my green chemistry notebook?",
                "respondentName": "Claire", "respondentImage": "/assets/images/avatars/female-2.svg",
                "answerPrefix": "I think", "answerSuffix": ".", "numBlanks": 6,
                "wordChunks": ["left", "in", "it", "you", "the lab", "yesterday"],
                "correctOrder": ["you", "left", "it", "in", "the lab", "yesterday"],
                "extraWord": None,
                "correctSentence": "I think you left it in the lab yesterday.",
                "explanation": "Standard SVO + place + time order: 'you left it in the lab yesterday.'",
            },
            {
                "id": "w1-bas-05", "type": "build_a_sentence",
                "prompt": "Make an appropriate sentence.",
                "context": "Choosing an elective course.",
                "speakerName": "Elena", "speakerImage": "/assets/images/avatars/female-1.svg",
                "speakerLine": "Why did you choose the astronomy seminar?",
                "respondentName": "Leo", "respondentImage": "/assets/images/avatars/male-1.svg",
                "answerPrefix": "", "answerSuffix": ".", "numBlanks": 6,
                "wordChunks": ["heard", "interesting", "I", "it was", "really", "that", "thought"],
                "correctOrder": ["I", "heard", "that", "it was", "really", "interesting"],
                "extraWord": "thought",
                "correctSentence": "I heard that it was really interesting.",
                "explanation": "'I heard that it was really interesting.'",
            },
            {
                "id": "w1-bas-06", "type": "build_a_sentence",
                "prompt": "Make an appropriate sentence.",
                "context": "Coordinating a group meeting.",
                "speakerName": "Leo", "speakerImage": "/assets/images/avatars/male-1.svg",
                "speakerLine": "When would be best for our group to rehearse?",
                "respondentName": "Elena", "respondentImage": "/assets/images/avatars/female-2.svg",
                "answerPrefix": "Can we", "answerSuffix": "?", "numBlanks": 5,
                "wordChunks": ["before", "meet", "Thursday's", "at noon", "class", "arrive"],
                "correctOrder": ["meet", "at noon", "before", "Thursday's", "class"],
                "acceptedOrders": [["meet", "before", "Thursday's", "class", "at noon"]],
                "extraWord": "arrive",
                "correctSentence": "Can we meet at noon before Thursday's class?",
                "explanation": "'Can we meet at noon before Thursday's class?'",
            },
            {
                "id": "w1-bas-07", "type": "build_a_sentence",
                "prompt": "Make an appropriate sentence.",
                "context": "Asking about a weekend trip.",
                "speakerName": "Maya", "speakerImage": "/assets/images/avatars/female-1.svg",
                "speakerLine": "How was the museum exhibit downtown?",
                "respondentName": "Sam", "respondentImage": "/assets/images/avatars/male-1.svg",
                "answerPrefix": "", "answerSuffix": ".", "numBlanks": 6,
                "wordChunks": ["were", "the ancient", "so", "sculptures", "detailed", "quite"],
                "correctOrder": ["the ancient", "sculptures", "were", "so", "detailed"],
                "extraWord": "quite",
                "correctSentence": "The ancient sculptures were so detailed.",
                "explanation": "Wait — numBlanks is 5 for that sentence! Let's check exact count.",
            },
            {
                "id": "w1-bas-08", "type": "build_a_sentence",
                "prompt": "Make an appropriate sentence.",
                "context": "Discussing weather on campus.",
                "speakerName": "Noah", "speakerImage": "/assets/images/avatars/male-2.svg",
                "speakerLine": "Should I bring an umbrella to the afternoon game?",
                "respondentName": "Claire", "respondentImage": "/assets/images/avatars/female-2.svg",
                "answerPrefix": "The forecast", "answerSuffix": ".", "numBlanks": 5,
                "wordChunks": ["might", "rain", "says", "it", "later", "snow"],
                "correctOrder": ["says", "it", "might", "rain", "later"],
                "extraWord": "snow",
                "correctSentence": "The forecast says it might rain later.",
                "explanation": "'The forecast says it might rain later.'",
            },
            {
                "id": "w1-bas-09", "type": "build_a_sentence",
                "prompt": "Make an appropriate sentence.",
                "context": "Preparing for a guest talk.",
                "speakerName": "Elena", "speakerImage": "/assets/images/avatars/female-1.svg",
                "speakerLine": "Who is introducing tonight's guest speaker?",
                "respondentName": "Leo", "respondentImage": "/assets/images/avatars/male-1.svg",
                "answerPrefix": "", "answerSuffix": ".", "numBlanks": 6,
                "wordChunks": ["our", "asked", "professor", "me", "to", "do it"],
                "correctOrder": ["our", "professor", "asked", "me", "to", "do it"],
                "extraWord": None,
                "correctSentence": "Our professor asked me to do it.",
                "explanation": "'Our professor asked me to do it.'",
            },
            {
                "id": "w1-bas-10", "type": "build_a_sentence",
                "prompt": "Make an appropriate sentence.",
                "context": "Talking about summer plans.",
                "speakerName": "Sam", "speakerImage": "/assets/images/avatars/male-1.svg",
                "speakerLine": "Are you staying on campus this summer?",
                "respondentName": "Maya", "respondentImage": "/assets/images/avatars/female-2.svg",
                "answerPrefix": "I'm hoping", "answerSuffix": ".", "numBlanks": 6,
                "wordChunks": ["to", "an", "find", "in", "internship", "Chicago", "move"],
                "correctOrder": ["to", "find", "an", "internship", "in", "Chicago"],
                "extraWord": "move",
                "correctSentence": "I'm hoping to find an internship in Chicago.",
                "explanation": "'I'm hoping to find an internship in Chicago.'",
            },
        ],

        "writeAnEmail": {
            "id": "w1-email-1",
            "type": "write_email",
            "directions": "You have seven minutes to read the situation and write your email.",
            "situation": (
                "You are enrolled in an undergraduate Environmental Policy seminar taught by Professor Hannah Brooks. "
                "Your team is scheduled to present its final research project next Tuesday morning, but you just "
                "learned that you have been selected for an off-campus academic conference on that same morning. "
                "You have already completed your slides and speaking notes, and your two teammates agree to cover "
                "your slides if the professor approves, or alternatively you could request moving your group's "
                "presentation to Thursday's class."
            ),
            "taskInstructions": "Write an email to Professor Brooks. In your email, do each of the following:",
            "requiredPoints": [
                "Explain why you will be absent from Tuesday's class and confirm the details of the conference.",
                "Describe the preparations you and your teammates have made so the project stays on track.",
                "Ask whether she prefers your group to present on Tuesday without you or reschedule for Thursday.",
            ],
            "recipient": "h.brooks@ridgewayuniv.edu",
            "subject": "Tuesday Group Presentation — Conference Conflict",
            "writeTime": 420,
            "targetWords": {"min": 100, "max": 160},
            "scoringRubric": {
                "0": "Off-topic, blank, or copied verbatim from the prompt.",
                "1": "Minimally addresses the situation; serious grammar/vocabulary errors obscure meaning.",
                "2": "Partially addresses the prompt with notable gaps in completeness or register.",
                "3": "Addresses most points with mostly appropriate tone; one point may be underdeveloped.",
                "4": "Addresses all three points clearly with appropriate academic tone and minor errors.",
                "5": "Fully addresses all three required points with clear organization, natural polite tone, and accurate language.",
            },
        },

        "academicDiscussion": {
            "id": "w1-disc-1",
            "type": "academic_discussion",
            "topicIntro": "Your professor is teaching a class on urban studies and public policy. Write a post responding to the professor's question.",
            "directions": "In your response, you should express and support your opinion and make a contribution to the discussion in your own words.",
            "professorPrompt": {
                "name": "Professor Alvarez",
                "image": "/assets/images/avatars/prof-male.svg",
                "text": (
                    "This week we are examining how major cities reduce downtown traffic congestion and air pollution. "
                    "Some cities have introduced congestion pricing—charging drivers a daily fee to enter busy central "
                    "districts—and invested that revenue in buses and commuter rail. Critics worry that such fees "
                    "burden lower-income workers who lack convenient transit options. Do you think congestion pricing "
                    "is an effective and fair policy for large cities? Why or why not?"
                ),
            },
            "studentResponses": [
                {
                    "name": "Mikhail",
                    "image": "/assets/images/avatars/male-2.svg",
                    "text": (
                        "I support congestion pricing, provided the city expands public transit first. In cities like "
                        "London and Stockholm, bus speeds improved almost immediately once fewer private cars crowded "
                        "downtown streets, which actually helped working-class commuters who rely on buses."
                    ),
                },
                {
                    "name": "Sofia",
                    "image": "/assets/images/avatars/female-2.svg",
                    "text": (
                        "I see Mikhail's point, but I worry about people working night shifts or living in outer suburbs "
                        "where trains stop running late. Without exemptions or rebates for essential workers, a flat "
                        "driving fee can feel like a penalty rather than an incentive."
                    ),
                },
            ],
            "writeTime": 600,
            "targetWords": {"min": 100},
            "scoringRubric": {
                "0": "Blank, off-topic, or copied directly from the prompt.",
                "1": "Unsuccessful response; largely irrelevant or incoherent.",
                "2": "Mostly unsuccessful; limited development or weak connection to the discussion.",
                "3": "Partially successful; relevant opinion with basic support but limited elaboration.",
                "4": "Generally successful; clear opinion with relevant reasons and engagement with classmates.",
                "5": "Fully successful; well-elaborated contribution advancing the discussion with precise, varied language.",
            },
        },
    },

    # =========================================================================
    #  SPEAKING SECTION (7 Listen & Repeat + 4 Take an Interview = 11 tasks)
    # =========================================================================
    "speaking": {
        "id": "speaking-test-1",
        "title": "Speaking Practice Test 1",
        "format": "2026",
        "sceneImage": "/assets/images/speaking/library-scene.svg",
        "sceneTheme": "University Library",
        "sceneParts": [
            {"index": 0, "label": "Circulation Desk", "box": {"x": 38, "y": 248, "w": 195, "h": 115}},
            {"index": 1, "label": "Book Stacks", "box": {"x": 265, "y": 55, "w": 245, "h": 175}},
            {"index": 2, "label": "Study Carrels", "box": {"x": 545, "y": 80, "w": 215, "h": 145}},
            {"index": 3, "label": "Self-Checkout Kiosk", "box": {"x": 60, "y": 95, "w": 150, "h": 125}},
            {"index": 4, "label": "Student at Laptop", "box": {"x": 310, "y": 268, "w": 195, "h": 155}},
            {"index": 5, "label": "Reserved Books Cart", "box": {"x": 555, "y": 270, "w": 190, "h": 135}},
            {"index": 6, "label": "Quiet Zone Sign", "box": {"x": 315, "y": 14, "w": 175, "h": 36}},
        ],
        "listenAndRepeat": [
            {
                "id": "s1-rep-1", "taskNumber": 1, "type": "listen_and_repeat", "partIndex": 0,
                "sentence": "Welcome to the university library circulation desk.",
                "audioSrc": "/assets/audio/speaking/test-1/s1.wav",
                "recordingTime": 8,
            },
            {
                "id": "s1-rep-2", "taskNumber": 2, "type": "listen_and_repeat", "partIndex": 1,
                "sentence": "Academic journals are shelved in the main book stacks.",
                "audioSrc": "/assets/audio/speaking/test-1/s2.wav",
                "recordingTime": 8,
            },
            {
                "id": "s1-rep-3", "taskNumber": 3, "type": "listen_and_repeat", "partIndex": 2,
                "sentence": "Students can reserve private study carrels for quiet exam preparation.",
                "audioSrc": "/assets/audio/speaking/test-1/s3.wav",
                "recordingTime": 10,
            },
            {
                "id": "s1-rep-4", "taskNumber": 4, "type": "listen_and_repeat", "partIndex": 3,
                "sentence": "Please scan your student ID card at the self-checkout kiosk.",
                "audioSrc": "/assets/audio/speaking/test-1/s4.wav",
                "recordingTime": 10,
            },
            {
                "id": "s1-rep-5", "taskNumber": 5, "type": "listen_and_repeat", "partIndex": 4,
                "sentence": "Power outlets are built into every table for students using laptops.",
                "audioSrc": "/assets/audio/speaking/test-1/s5.wav",
                "recordingTime": 10,
            },
            {
                "id": "s1-rep-6", "taskNumber": 6, "type": "listen_and_repeat", "partIndex": 5,
                "sentence": "Course reserve textbooks on this cart may be borrowed for three hours at a time.",
                "audioSrc": "/assets/audio/speaking/test-1/s6.wav",
                "recordingTime": 12,
            },
            {
                "id": "s1-rep-7", "taskNumber": 7, "type": "listen_and_repeat", "partIndex": 6,
                "sentence": "Remember to silence your mobile phone before entering the quiet study zone.",
                "audioSrc": "/assets/audio/speaking/test-1/s7.wav",
                "recordingTime": 12,
            },
        ],
        "interview": {
            "topic": "Teamwork & Collaboration",
            "interviewerName": "Dr. Sarah Chen",
            "interviewerImage": "/assets/images/avatars/interviewer.svg",
            "scenario": (
                "You have agreed to participate in a university research interview about teamwork and collaboration. "
                "Dr. Sarah Chen will ask you four questions. You will have 45 seconds to answer each question, "
                "with no preparation time."
            ),
            "scenarioAudio": "/assets/audio/speaking/test-1/int-scenario.wav",
            "questions": [
                {
                    "id": "s1-int-1", "taskNumber": 8, "type": "interview_video",
                    "questionType": "personal_recall",
                    "audioSrc": "/assets/audio/speaking/test-1/int-q1.wav",
                    "videoSrc": "",  # Optional: drop /assets/video/speaking/test-1/q1.mp4 here
                    "prompt": "Tell me about a time you worked on a group project at school or work. What was your role, and what made the collaboration succeed or struggle?",
                    "responseTime": 45, "prepTime": 0,
                },
                {
                    "id": "s1-int-2", "taskNumber": 9, "type": "interview_video",
                    "questionType": "preference_opinion",
                    "audioSrc": "/assets/audio/speaking/test-1/int-q2.wav",
                    "videoSrc": "",
                    "prompt": "When starting a challenging assignment, do you prefer dividing tasks individually right away, or brainstorming together as a team first? Why?",
                    "responseTime": 45, "prepTime": 0,
                },
                {
                    "id": "s1-int-3", "taskNumber": 10, "type": "interview_video",
                    "questionType": "agree_disagree",
                    "audioSrc": "/assets/audio/speaking/test-1/int-q3.wav",
                    "videoSrc": "",
                    "prompt": "Some educators believe every student in a group project should receive the exact same grade. Do you agree or disagree with this approach?",
                    "responseTime": 45, "prepTime": 0,
                },
                {
                    "id": "s1-int-4", "taskNumber": 11, "type": "interview_video",
                    "questionType": "policy_prediction",
                    "audioSrc": "/assets/audio/speaking/test-1/int-q4.wav",
                    "videoSrc": "",
                    "prompt": "As remote work and online classes become more common, how do you think teamwork habits will change over the next ten years?",
                    "responseTime": 45, "prepTime": 0,
                },
            ],
            "scoringRubric": {
                "0": "No response or completely unintelligible.",
                "1": "Very limited response with minimal relevant content.",
                "2": "Underdeveloped response with vague detail and frequent pauses.",
                "3": "Partially developed response; generally intelligible with noticeable hesitations.",
                "4": "Clear response with adequate supporting detail and minor hesitations.",
                "5": "Clear, well-developed, natural response with specific details and fluid delivery.",
            },
        },
    },
}

# Fix w1-bas-07 numBlanks (5 blanks in correctOrder)
TEST_1_DATA["writing"]["buildASentence"][6]["numBlanks"] = 5


def strip_answer_keys(test_data: Dict[str, Any]) -> Dict[str, Any]:
    """Return a copy of test_data with answer keys and explanations stripped."""
    import copy
    data = copy.deepcopy(test_data)

    def _strip_opts(opts):
        return [{"id": o["id"], "text": o["text"]} for o in (opts or [])]

    r = data.get("reading", {})
    for mod in [r, r.get("module2Hard", {}), r.get("module2Easy", {})]:
        for ctw in mod.get("completeTheWords", []):
            for w in ctw.get("words", []):
                w["answerLength"] = len(w.get("answer", ""))
                w.pop("answer", None)
                w.pop("acceptedAnswers", None)
                w.pop("fullWord", None)
        for dl in mod.get("dailyLife", []):
            for q in dl.get("questions", []):
                q["options"] = _strip_opts(q.get("options"))
                q.pop("explanation", None)
        for ap in mod.get("academicPassages", []):
            for q in ap.get("questions", []):
                q["options"] = _strip_opts(q.get("options"))
                q.pop("explanation", None)

    l = data.get("listening", {})
    for mod in list(l.get("modules", [])) + [l.get("module2Hard", {}), l.get("module2Easy", {})]:
        for cr in mod.get("chooseResponse", []):
            cr["options"] = _strip_opts(cr.get("options"))
            cr.pop("explanation", None)
        for grp in ("conversations", "announcements", "academicTalks"):
            for ctx in mod.get(grp, []):
                ctx.pop("dialogue", None)
                for q in ctx.get("questions", []):
                    q["options"] = _strip_opts(q.get("options"))
                    q.pop("explanation", None)

    w = data.get("writing", {})
    for bas in w.get("buildASentence", []):
        bas.pop("correctOrder", None)
        bas.pop("acceptedOrders", None)
        bas.pop("correctSentence", None)
        bas.pop("explanation", None)

    return data
