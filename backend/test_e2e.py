"""
End-to-end verification test for the 2026 TOEFL iBT Simulator backend.
Tests database seeding, Test 1 structure, adaptive routing (Hard & Easy),
section progression Reading -> Listening -> Writing -> Speaking,
audio upload handling, self-rating recalculation, and ETS 1.0-6.0 scoring.
"""

import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def run_unit_checks():
    from backend.test_bank import TEST_1_DATA, strip_answer_keys
    from backend.scoring import (
        calculate_full_report,
        compute_listening_routing,
        compute_reading_routing,
        scaled_to_band,
    )

    stripped = strip_answer_keys(TEST_1_DATA)
    # Ensure no answer keys leaked
    r_words = stripped["reading"]["completeTheWords"][0]["words"]
    assert "answer" not in r_words[0]
    assert r_words[0]["answerLength"] == len(TEST_1_DATA["reading"]["completeTheWords"][0]["words"][0]["answer"])

    # Test Reading Hard routing (>= 60% on M1)
    hard_answers = {}
    for ctw in TEST_1_DATA["reading"]["completeTheWords"]:
        for w in ctw["words"]:
            hard_answers[w["id"]] = w["answer"]
    for dl in TEST_1_DATA["reading"]["dailyLife"]:
        for q in dl["questions"]:
            hard_answers[q["id"]] = next(o["id"] for o in q["options"] if o["correct"])
    for ap in TEST_1_DATA["reading"]["academicPassages"]:
        for q in ap["questions"]:
            hard_answers[q["id"]] = next(o["id"] for o in q["options"] if o["correct"])

    r_route_hard = compute_reading_routing(TEST_1_DATA["reading"], hard_answers)
    assert r_route_hard["routingPath"] == "hard"
    assert r_route_hard["module1Correct"] == 35

    r_route_easy = compute_reading_routing(TEST_1_DATA["reading"], {})
    assert r_route_easy["routingPath"] == "easy"
    assert r_route_easy["module1Correct"] == 0

    # Test Listening routing
    l_answers = {}
    m1 = TEST_1_DATA["listening"]["modules"][0]
    for cr in m1["chooseResponse"]:
        l_answers[cr["id"]] = next(o["id"] for o in cr["options"] if o["correct"])
    l_route_easy = compute_listening_routing(TEST_1_DATA["listening"], l_answers)
    # 12/32 = 37.5% -> easy
    assert l_route_easy["routingPath"] == "easy"

    for grp in ("conversations", "announcements", "academicTalks"):
        for ctx in m1[grp]:
            for q in ctx["questions"]:
                l_answers[q["id"]] = next(o["id"] for o in q["options"] if o["correct"])
    l_route_hard = compute_listening_routing(TEST_1_DATA["listening"], l_answers)
    assert l_route_hard["routingPath"] == "hard"
    assert l_route_hard["module1Correct"] == 32

    # Full score calculation check (perfect R/L + BAS + 5.0 essays + 5.0 speaking)
    for ctw in TEST_1_DATA["reading"]["module2Hard"]["completeTheWords"]:
        for w in ctw["words"]:
            hard_answers[w["id"]] = w["answer"]
    for ap in TEST_1_DATA["reading"]["module2Hard"]["academicPassages"]:
        for q in ap["questions"]:
            hard_answers[q["id"]] = next(o["id"] for o in q["options"] if o["correct"])

    m2h = TEST_1_DATA["listening"]["module2Hard"]
    for cr in m2h["chooseResponse"]:
        l_answers[cr["id"]] = next(o["id"] for o in cr["options"] if o["correct"])
    for grp in ("conversations", "announcements", "academicTalks"):
        for ctx in m2h[grp]:
            for q in ctx["questions"]:
                l_answers[q["id"]] = next(o["id"] for o in q["options"] if o["correct"])

    all_answers = {**hard_answers, **l_answers}
    orders = {b["id"]: b["correctOrder"] for b in TEST_1_DATA["writing"]["buildASentence"]}
    self_ratings = {
        TEST_1_DATA["writing"]["writeAnEmail"]["id"]: 5.0,
        TEST_1_DATA["writing"]["academicDiscussion"]["id"]: 5.0,
    }
    for lr in TEST_1_DATA["speaking"]["listenAndRepeat"]:
        self_ratings[lr["id"]] = 5.0
    for iq in TEST_1_DATA["speaking"]["interview"]["questions"]:
        self_ratings[iq["id"]] = 5.0

    report = calculate_full_report(
        TEST_1_DATA,
        all_answers,
        orders,
        {
            TEST_1_DATA["writing"]["writeAnEmail"]["id"]: "Dear Professor Brooks, " + ("word " * 110),
            TEST_1_DATA["writing"]["academicDiscussion"]["id"]: "I agree with Mikhail. " + ("word " * 110),
        },
        {},
        reading_path="hard",
        listening_path="hard",
        self_ratings=self_ratings,
    )
    assert report["reading"]["band"] == 6.0
    assert report["listening"]["band"] == 6.0
    assert report["writing"]["band"] == 6.0
    assert report["speaking"]["band"] == 6.0
    assert report["overallBand"] == 6.0
    assert report["cefrLevel"] == "C2"
    assert scaled_to_band(18, "reading") == 4.0
    assert scaled_to_band(18, "speaking") == 3.5
    print("Unit & ETS scoring checks PASSED.")


def run_live_api_checks(base="http://127.0.0.1:8000"):
    def req(method, path, body=None):
        data = json.dumps(body).encode("utf-8") if body is not None else None
        headers = {"Content-Type": "application/json"} if body is not None else {}
        r = urllib.request.Request(f"{base}{path}", data=data, headers=headers, method=method)
        with urllib.request.urlopen(r, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))

    health = req("GET", "/health")
    assert health["status"] == "ok"

    bundle = req("GET", "/test/test1")
    assert len(bundle["reading"]["completeTheWords"]) == 2
    assert len(bundle["listening"]["modules"][0]["chooseResponse"]) == 12
    assert len(bundle["writing"]["buildASentence"]) == 10
    assert len(bundle["speaking"]["listenAndRepeat"]) == 7

    sess = req("POST", "/session/start", {"test_id": "test1"})
    sid = sess["id"]

    req("POST", f"/session/{sid}/save-answers", {"answers": {"r1-ctw-1-g1": "cess"}})
    route_r = req("POST", f"/session/{sid}/route/reading", {"answers": {"r1-ctw-1-g1": "cess"}})
    assert route_r["routingPath"] in ("hard", "easy")

    c1 = req("POST", f"/session/{sid}/complete-section", {"section": "reading"})
    assert c1["current_section"] == "listening"
    c2 = req("POST", f"/session/{sid}/complete-section", {"section": "listening"})
    assert c2["current_section"] == "writing"
    c3 = req("POST", f"/session/{sid}/complete-section", {"section": "writing"})
    assert c3["current_section"] == "speaking"
    c4 = req("POST", f"/session/{sid}/complete-section", {"section": "speaking"})
    assert c4["is_completed"] is True

    score = req("GET", f"/session/{sid}/score")
    assert 1.0 <= score["overallBand"] <= 6.0

    # Verify self-rating recalculation
    rated = req("POST", f"/session/{sid}/rate-self", {"ratings": {"w1-email-1": 5.0, "w1-disc-1": 5.0}})
    assert rated["writing"]["band"] >= 3.5

    # Verify multipart speaking audio upload + /uploads retrieval
    boundary = "----ToeflTestBoundary"
    mp_body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="task_id"\r\n\r\ns1-rep-1\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="duration"\r\n\r\n6\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="s1-rep-1.webm"\r\n'
        f"Content-Type: audio/webm\r\n\r\n"
        f"FAKEWEBM\r\n"
        f"--{boundary}--\r\n"
    ).encode("utf-8")
    up_req = urllib.request.Request(
        f"{base}/session/{sid}/upload-audio",
        data=mp_body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(up_req, timeout=5) as resp:
        up_res = json.loads(resp.read().decode("utf-8"))
        assert up_res["task_id"] == "s1-rep-1"
    with urllib.request.urlopen(f"{base}/uploads/{sid}/s1-rep-1.webm", timeout=5) as dl:
        assert dl.read() == b"FAKEWEBM"

    print(f"Live API E2E checks PASSED (session {sid}, overallBand={rated['overallBand']}).")


if __name__ == "__main__":
    run_unit_checks()
    if "--live" in sys.argv:
        run_live_api_checks()
