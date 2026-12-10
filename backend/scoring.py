"""
ETS 2026 TOEFL iBT Scoring Engine.

Reproduces the exact 2026 raw -> scaled (0-30) -> band (1.0-6.0) conversion
tables and adaptive Module 1 -> Module 2 routing threshold (60%).
"""

import math
import re
from typing import Any, Dict, List, Optional, Tuple


# ETS Table 6 & Official Guide raw-to-scaled curves (0..50 Reading, 0..47 Listening)
READING_CONVERSION: List[int] = [
    0, 0, 0, 0, 1, 1, 1, 1, 3, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 14, 15, 16, 16, 17, 18, 18, 19,
    19, 19, 20, 20, 20, 21, 21, 22, 22, 23, 23, 23, 24, 25, 25, 26, 26, 27, 28, 28, 29, 30, 30,
]

LISTENING_CONVERSION: List[int] = [
    0, 0, 0, 0, 1, 1, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6, 8, 9, 10, 10, 11, 11, 12, 12, 13, 14, 14, 15,
    15, 16, 16, 17, 19, 20, 20, 20, 21, 21, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
]

SPEAKING_CONVERSION: Dict[float, int] = {
    0.0: 0, 0.5: 2, 1.0: 7, 1.5: 12, 2.0: 16, 2.5: 19,
    3.0: 21, 3.5: 23, 4.0: 25, 4.5: 27, 5.0: 30,
}

WRITING_CONVERSION: Dict[float, int] = {
    0.0: 0, 0.5: 2, 1.0: 5, 1.5: 8, 2.0: 11, 2.5: 14,
    3.0: 18, 3.5: 21, 4.0: 24, 4.5: 26, 5.0: 30,
}

# Ranges are [minScaled, maxScaled, band]
ETS_BAND_TABLE: Dict[str, List[Tuple[int, int, float]]] = {
    "reading": [
        (29, 30, 6.0), (27, 28, 5.5), (24, 26, 5.0), (22, 23, 4.5), (18, 21, 4.0),
        (12, 17, 3.5), (6, 11, 3.0), (4, 5, 2.5), (3, 3, 2.0), (2, 2, 1.5), (0, 1, 1.0),
    ],
    "listening": [
        (28, 30, 6.0), (26, 27, 5.5), (22, 25, 5.0), (20, 21, 4.5), (17, 19, 4.0),
        (13, 16, 3.5), (9, 12, 3.0), (6, 8, 2.5), (4, 5, 2.0), (2, 3, 1.5), (0, 1, 1.0),
    ],
    "writing": [
        (29, 30, 6.0), (27, 28, 5.5), (24, 26, 5.0), (21, 23, 4.5), (17, 20, 4.0),
        (15, 16, 3.5), (13, 14, 3.0), (11, 12, 2.5), (7, 10, 2.0), (3, 6, 1.5), (0, 2, 1.0),
    ],
    "speaking": [
        (28, 30, 6.0), (27, 27, 5.5), (25, 26, 5.0), (23, 24, 4.5), (20, 22, 4.0),
        (18, 19, 3.5), (16, 17, 3.0), (13, 15, 2.5), (10, 12, 2.0), (5, 9, 1.5), (0, 4, 1.0),
    ],
}


def lookup_conversion(table: List[int], raw_score: int, max_raw: int) -> int:
    if max_raw > 0:
        ratio = max(0.0, min(1.0, raw_score / max_raw))
        idx = round(ratio * (len(table) - 1))
        return table[idx]
    idx = max(0, min(round(raw_score), len(table) - 1))
    return table[idx]


def interpolate_sw(table: Dict[float, int], average: float) -> int:
    keys = sorted(table.keys())
    if not keys:
        return 0
    if not math.isfinite(average):
        return 0
    if average <= keys[0]:
        return table[keys[0]]
    if average >= keys[-1]:
        return table[keys[-1]]
    for i in range(len(keys) - 1):
        lo, hi = keys[i], keys[i + 1]
        if lo <= average < hi:
            t = (average - lo) / (hi - lo)
            return round(table[lo] + t * (table[hi] - table[lo]))
    return table[keys[-1]]


def scaled_to_band(scaled: int, section: str) -> float:
    table = ETS_BAND_TABLE.get(section.lower())
    if not table:
        return 1.0
    n = max(0, min(30, round(scaled)))
    for lo, hi, band in table:
        if lo <= n <= hi:
            return band
    return 1.0


def band_to_cefr(band: float) -> str:
    if band >= 6.0:
        return "C2"
    if band >= 5.0:
        return "C1"
    if band >= 4.0:
        return "B2"
    if band >= 3.0:
        return "B1"
    if band >= 2.0:
        return "A2"
    return "A1"


def _correct_option(options: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    for opt in options or []:
        if opt.get("correct"):
            return opt
    return None


def _is_mcq_correct(options: List[Dict[str, Any]], user_answer: Any) -> bool:
    if not options or not user_answer:
        return False
    return any(str(o.get("id")) == str(user_answer) for o in options if o.get("correct"))


def _is_ctw_correct(word: Dict[str, Any], user_answer: Any) -> bool:
    if not user_answer:
        return False
    typed = str(user_answer).strip().lower()
    accepted = [word.get("answer", "")] + list(word.get("acceptedAnswers", []) or [])
    return any(str(a).strip().lower() == typed for a in accepted if a)


def compute_reading_routing(reading_data: Dict[str, Any], answers: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate Module 1 accuracy and return 'hard' (>=60%) or 'easy' (<60%)."""
    m1_correct = 0
    m1_total = 0

    for ctw in reading_data.get("completeTheWords", []):
        for w in ctw.get("words", []):
            m1_total += 1
            if _is_ctw_correct(w, answers.get(w["id"])):
                m1_correct += 1

    for dl in reading_data.get("dailyLife", []):
        for q in dl.get("questions", []):
            m1_total += 1
            if _is_mcq_correct(q.get("options", []), answers.get(q["id"])):
                m1_correct += 1

    for ap in reading_data.get("academicPassages", []):
        for q in ap.get("questions", []):
            m1_total += 1
            if _is_mcq_correct(q.get("options", []), answers.get(q["id"])):
                m1_correct += 1

    pct = (m1_correct / m1_total) if m1_total > 0 else 0.0
    path = "hard" if pct >= 0.6 else "easy"
    return {
        "module1Correct": m1_correct,
        "module1Total": m1_total,
        "module1Pct": round(pct, 4),
        "routingPath": path,
    }


def compute_listening_routing(listening_data: Dict[str, Any], answers: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate Listening Module 1 accuracy and return 'hard' (>=60%) or 'easy' (<60%)."""
    m1 = (listening_data.get("modules") or [{}])[0]
    m1_correct = 0
    m1_total = 0

    for cr in m1.get("chooseResponse", []):
        m1_total += 1
        if _is_mcq_correct(cr.get("options", []), answers.get(cr["id"])):
            m1_correct += 1

    for group_key in ("conversations", "announcements", "academicTalks"):
        for ctx in m1.get(group_key, []):
            for q in ctx.get("questions", []):
                m1_total += 1
                if _is_mcq_correct(q.get("options", []), answers.get(q["id"])):
                    m1_correct += 1

    pct = (m1_correct / m1_total) if m1_total > 0 else 0.0
    path = "hard" if pct >= 0.6 else "easy"
    return {
        "module1Correct": m1_correct,
        "module1Total": m1_total,
        "module1Pct": round(pct, 4),
        "routingPath": path,
    }


def score_reading(
    reading_data: Dict[str, Any],
    answers: Dict[str, Any],
    routing_path: Optional[str] = None,
) -> Dict[str, Any]:
    route_info = compute_reading_routing(reading_data, answers)
    path = routing_path or route_info["routingPath"]
    m2 = reading_data.get("module2Hard") if path == "hard" else reading_data.get("module2Easy")

    raw = 0
    total = 0
    per_question: List[Dict[str, Any]] = []
    by_type: Dict[str, Dict[str, int]] = {}

    def _bump(kind: str, ok: bool) -> None:
        if kind not in by_type:
            by_type[kind] = {"correct": 0, "total": 0}
        by_type[kind]["total"] += 1
        if ok:
            by_type[kind]["correct"] += 1

    def _score_mod(mod: Dict[str, Any], mod_no: int) -> None:
        nonlocal raw, total
        if not mod:
            return
        for ctw in mod.get("completeTheWords", []):
            for w in ctw.get("words", []):
                total += 1
                ua = (answers.get(w["id"]) or "").strip()
                ok = _is_ctw_correct(w, ua)
                if ok:
                    raw += 1
                _bump("complete_the_words", ok)
                per_question.append({
                    "id": w["id"],
                    "module": mod_no,
                    "taskType": "complete_the_words",
                    "prompt": f"{w['displayText']}{'_' * len(w['answer'])} ({w['fullWord']})",
                    "userAnswer": ua,
                    "correctAnswer": w["answer"],
                    "fullWord": w["fullWord"],
                    "correct": ok,
                    "explanation": f"The full word in context is '{w['fullWord']}' (missing letters: '{w['answer']}').",
                })

        for dl in mod.get("dailyLife", []):
            for q in dl.get("questions", []):
                total += 1
                ua = answers.get(q["id"])
                ok = _is_mcq_correct(q.get("options", []), ua)
                if ok:
                    raw += 1
                _bump("daily_life", ok)
                co = _correct_option(q.get("options", []))
                sel = next((o for o in q.get("options", []) if o["id"] == ua), None)
                per_question.append({
                    "id": q["id"],
                    "module": mod_no,
                    "taskType": f"daily_life_{dl.get('textType', 'text')}",
                    "prompt": q["stem"],
                    "contextTitle": dl.get("title"),
                    "userAnswer": sel["text"] if sel else (ua or ""),
                    "correctAnswer": co["text"] if co else "",
                    "correct": ok,
                    "explanation": q.get("explanation", ""),
                })

        for ap in mod.get("academicPassages", []):
            for q in ap.get("questions", []):
                total += 1
                ua = answers.get(q["id"])
                ok = _is_mcq_correct(q.get("options", []), ua)
                if ok:
                    raw += 1
                _bump(q.get("qtype", "academic_passage"), ok)
                co = _correct_option(q.get("options", []))
                sel = next((o for o in q.get("options", []) if o["id"] == ua), None)
                per_question.append({
                    "id": q["id"],
                    "module": mod_no,
                    "taskType": "academic_passage",
                    "prompt": q["stem"],
                    "contextTitle": ap.get("title"),
                    "userAnswer": sel["text"] if sel else (ua or ""),
                    "correctAnswer": co["text"] if co else "",
                    "correct": ok,
                    "explanation": q.get("explanation", ""),
                })

    _score_mod(reading_data, 1)
    if m2:
        _score_mod(m2, 2)

    scaled = lookup_conversion(READING_CONVERSION, raw, total)
    band = scaled_to_band(scaled, "reading")
    # ETS Easy-branch ceiling (if routed to easy M2, max band is 4.0)
    if path == "easy" and band > 4.0:
        band = 4.0

    return {
        "raw": raw,
        "total": total,
        "scaled": scaled,
        "band": band,
        "cefr": band_to_cefr(band),
        "routingPath": path,
        "module1Correct": route_info["module1Correct"],
        "module1Total": route_info["module1Total"],
        "module1Pct": route_info["module1Pct"],
        "byType": by_type,
        "perQuestion": per_question,
    }


def score_listening(
    listening_data: Dict[str, Any],
    answers: Dict[str, Any],
    routing_path: Optional[str] = None,
) -> Dict[str, Any]:
    route_info = compute_listening_routing(listening_data, answers)
    path = routing_path or route_info["routingPath"]
    m1 = (listening_data.get("modules") or [{}])[0]
    m2 = listening_data.get("module2Hard") if path == "hard" else listening_data.get("module2Easy")

    raw = 0
    total = 0
    per_question: List[Dict[str, Any]] = []
    by_type: Dict[str, Dict[str, int]] = {}

    def _bump(kind: str, ok: bool) -> None:
        if kind not in by_type:
            by_type[kind] = {"correct": 0, "total": 0}
        by_type[kind]["total"] += 1
        if ok:
            by_type[kind]["correct"] += 1

    def _score_mod(mod: Dict[str, Any], mod_no: int) -> None:
        nonlocal raw, total
        if not mod:
            return
        for cr in mod.get("chooseResponse", []):
            total += 1
            ua = answers.get(cr["id"])
            ok = _is_mcq_correct(cr.get("options", []), ua)
            if ok:
                raw += 1
            _bump("choose_response", ok)
            co = _correct_option(cr.get("options", []))
            sel = next((o for o in cr.get("options", []) if o["id"] == ua), None)
            per_question.append({
                "id": cr["id"],
                "module": mod_no,
                "taskType": "choose_response",
                "prompt": cr["stem"],
                "transcript": cr.get("transcript", ""),
                "userAnswer": sel["text"] if sel else (ua or ""),
                "correctAnswer": co["text"] if co else "",
                "correct": ok,
                "explanation": cr.get("explanation", ""),
            })

        for group_key, label in (
            ("conversations", "conversation"),
            ("announcements", "announcement"),
            ("academicTalks", "academic_talk"),
        ):
            for ctx in mod.get(group_key, []):
                for q in ctx.get("questions", []):
                    total += 1
                    ua = answers.get(q["id"])
                    ok = _is_mcq_correct(q.get("options", []), ua)
                    if ok:
                        raw += 1
                    _bump(label, ok)
                    co = _correct_option(q.get("options", []))
                    sel = next((o for o in q.get("options", []) if o["id"] == ua), None)
                    per_question.append({
                        "id": q["id"],
                        "module": mod_no,
                        "taskType": label,
                        "contextTitle": ctx.get("title"),
                        "prompt": q["stem"],
                        "transcript": ctx.get("transcript", ""),
                        "userAnswer": sel["text"] if sel else (ua or ""),
                        "correctAnswer": co["text"] if co else "",
                        "correct": ok,
                        "explanation": q.get("explanation", ""),
                    })

    _score_mod(m1, 1)
    if m2:
        _score_mod(m2, 2)

    scaled = lookup_conversion(LISTENING_CONVERSION, raw, total)
    band = scaled_to_band(scaled, "listening")
    if path == "easy" and band > 4.0:
        band = 4.0

    return {
        "raw": raw,
        "total": total,
        "scaled": scaled,
        "band": band,
        "cefr": band_to_cefr(band),
        "routingPath": path,
        "module1Correct": route_info["module1Correct"],
        "module1Total": route_info["module1Total"],
        "module1Pct": route_info["module1Pct"],
        "byType": by_type,
        "perQuestion": per_question,
    }


def _heuristic_essay_score(text: str, min_words: int = 100) -> float:
    """Estimate a 0..5 score for an ungraded essay when user has not overridden it."""
    words = [w for w in re.split(r"\s+", (text or "").strip()) if w]
    n = len(words)
    if n == 0:
        return 0.0
    if n < 25:
        return 1.0
    if n < 55:
        return 2.0
    sentences = len(re.findall(r"[.!?]+", text))
    unique_ratio = len(set(w.lower().strip(".,!?;:\"'") for w in words)) / max(n, 1)
    score = 3.0
    if n >= min_words:
        score += 1.0
    elif n >= int(min_words * 0.75):
        score += 0.5
    if sentences >= 5 and unique_ratio >= 0.45:
        score += 0.5
    if n >= min_words + 25 and sentences >= 7:
        score += 0.5
    return min(5.0, round(score * 2) / 2)


def score_writing(
    writing_data: Dict[str, Any],
    answers: Dict[str, Any],
    sentence_orders: Dict[str, List[str]],
    writing_content: Dict[str, str],
    self_ratings: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    bas_items = []
    bas_correct = 0
    bas_total = 0

    for item in writing_data.get("buildASentence", []):
        bas_total += 1
        iid = item["id"]
        order = sentence_orders.get(iid) or []
        user_joined = " ".join(order).strip() if order else str(answers.get(iid) or "").replace(" | ", " ").strip()
        accepted = [" ".join(item["correctOrder"]).strip()]
        for alt in item.get("acceptedOrders", []) or []:
            accepted.append(" ".join(alt).strip())
        ok = any(user_joined.lower() == cand.lower() for cand in accepted)
        if ok:
            bas_correct += 1
        bas_items.append({
            "id": iid,
            "speakerLine": item.get("speakerLine", ""),
            "answerPrefix": item.get("answerPrefix", ""),
            "answerSuffix": item.get("answerSuffix", ""),
            "userAnswer": user_joined or "(no answer)",
            "correctAnswer": item.get("correctSentence", ""),
            "correct": ok,
            "explanation": item.get("explanation", ""),
        })

    email_task = writing_data.get("writeAnEmail", {})
    disc_task = writing_data.get("academicDiscussion", {})
    email_id = email_task.get("id", "w1-email-1")
    disc_id = disc_task.get("id", "w1-disc-1")

    email_text = writing_content.get(email_id, "")
    disc_text = writing_content.get(disc_id, "")

    ratings = self_ratings or {}
    email_score = float(ratings.get(email_id)) if email_id in ratings else _heuristic_essay_score(email_text, 100)
    disc_score = float(ratings.get(disc_id)) if disc_id in ratings else _heuristic_essay_score(disc_text, 100)

    all_scores: List[float] = []
    if bas_total > 0:
        all_scores.append((bas_correct / bas_total) * 5.0)
    all_scores.extend([max(0.0, min(5.0, email_score)), max(0.0, min(5.0, disc_score))])

    avg = sum(all_scores) / max(len(all_scores), 1)
    scaled = interpolate_sw(WRITING_CONVERSION, avg)
    band = scaled_to_band(scaled, "writing")

    return {
        "scaled": scaled,
        "band": band,
        "cefr": band_to_cefr(band),
        "averageTaskScore": round(avg, 2),
        "buildSentence": {
            "correct": bas_correct,
            "total": bas_total,
            "items": bas_items,
        },
        "tasks": [
            {
                "id": email_id,
                "type": "write_email",
                "title": "Write an Email",
                "prompt": email_task.get("situation", ""),
                "requiredPoints": email_task.get("requiredPoints", []),
                "response": email_text,
                "wordCount": len([w for w in email_text.strip().split() if w]),
                "score": email_score,
                "isSelfRated": email_id in ratings,
                "rubric": email_task.get("scoringRubric", {}),
            },
            {
                "id": disc_id,
                "type": "academic_discussion",
                "title": "Write for an Academic Discussion",
                "prompt": disc_task.get("professorPrompt", {}).get("text", ""),
                "response": disc_text,
                "wordCount": len([w for w in disc_text.strip().split() if w]),
                "score": disc_score,
                "isSelfRated": disc_id in ratings,
                "rubric": disc_task.get("scoringRubric", {}),
            },
        ],
    }


def score_speaking(
    speaking_data: Dict[str, Any],
    recordings: Dict[str, Dict[str, Any]],
    self_ratings: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    ratings = self_ratings or {}
    tasks: List[Dict[str, Any]] = []
    task_scores: List[float] = []

    for lr in speaking_data.get("listenAndRepeat", []):
        tid = lr["id"]
        rec = recordings.get(tid) or {}
        has_audio = bool(rec.get("audioUrl") or rec.get("duration", 0) > 0)
        if tid in ratings:
            sc = max(0.0, min(5.0, float(ratings[tid])))
        else:
            sc = 3.5 if has_audio else 0.0
        task_scores.append(sc)
        tasks.append({
            "id": tid,
            "taskNumber": lr["taskNumber"],
            "type": "listen_and_repeat",
            "title": f"Listen & Repeat #{lr['taskNumber']}",
            "prompt": lr["sentence"],
            "audioUrl": rec.get("audioUrl"),
            "duration": rec.get("duration", 0),
            "score": sc,
            "isSelfRated": tid in ratings,
        })

    interview = speaking_data.get("interview", {})
    for iq in interview.get("questions", []):
        tid = iq["id"]
        rec = recordings.get(tid) or {}
        dur = rec.get("duration", 0)
        has_audio = bool(rec.get("audioUrl") or dur > 0)
        if tid in ratings:
            sc = max(0.0, min(5.0, float(ratings[tid])))
        elif not has_audio:
            sc = 0.0
        elif dur >= 28:
            sc = 4.0
        elif dur >= 15:
            sc = 3.0
        else:
            sc = 2.0
        task_scores.append(sc)
        tasks.append({
            "id": tid,
            "taskNumber": iq["taskNumber"],
            "type": "interview_video",
            "title": f"Interview Q{iq['taskNumber'] - 7}",
            "prompt": iq["prompt"],
            "audioUrl": rec.get("audioUrl"),
            "duration": dur,
            "score": sc,
            "isSelfRated": tid in ratings,
            "rubric": interview.get("scoringRubric", {}),
        })

    avg = sum(task_scores) / max(len(task_scores), 1)
    scaled = interpolate_sw(SPEAKING_CONVERSION, avg)
    band = scaled_to_band(scaled, "speaking")

    return {
        "scaled": scaled,
        "band": band,
        "cefr": band_to_cefr(band),
        "averageTaskScore": round(avg, 2),
        "tasks": tasks,
    }


def calculate_full_report(
    test_data: Dict[str, Any],
    answers: Dict[str, Any],
    sentence_orders: Dict[str, List[str]],
    writing_content: Dict[str, str],
    recordings: Dict[str, Dict[str, Any]],
    reading_path: Optional[str] = None,
    listening_path: Optional[str] = None,
    self_ratings: Optional[Dict[str, float]] = None,
    sections_filter: Optional[List[str]] = None,
) -> Dict[str, Any]:
    r_res = score_reading(test_data["reading"], answers, reading_path)
    l_res = score_listening(test_data["listening"], answers, listening_path)
    w_res = score_writing(test_data["writing"], answers, sentence_orders, writing_content, self_ratings)
    s_res = score_speaking(test_data["speaking"], recordings, self_ratings)

    active = sections_filter or ["reading", "listening", "writing", "speaking"]
    bands = []
    if "reading" in active:
        bands.append(r_res["band"])
    if "listening" in active:
        bands.append(l_res["band"])
    if "writing" in active:
        bands.append(w_res["band"])
    if "speaking" in active:
        bands.append(s_res["band"])

    overall_band = round((sum(bands) / max(len(bands), 1)) * 2) / 2
    total_scaled = r_res["scaled"] + l_res["scaled"] + w_res["scaled"] + s_res["scaled"]

    return {
        "overallBand": overall_band,
        "cefrLevel": band_to_cefr(overall_band),
        "totalScaled": total_scaled,
        "reading": r_res,
        "listening": l_res,
        "writing": w_res,
        "speaking": s_res,
    }
