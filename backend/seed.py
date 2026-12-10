from sqlmodel import Session, delete
from .database import create_db_and_tables, engine
from .models import QuestionItem, TestSession
from .test_bank import TEST_1_DATA


def seed_data() -> int:
    # Drop & recreate tables cleanly if schema evolved from older prototype
    from sqlmodel import SQLModel
    SQLModel.metadata.drop_all(engine)
    create_db_and_tables()

    items = []
    r = TEST_1_DATA["reading"]
    for mod_name, mod in [("module1", r), ("module2Hard", r["module2Hard"]), ("module2Easy", r["module2Easy"])]:
        for ctw in mod.get("completeTheWords", []):
            items.append(QuestionItem(id=ctw["id"], section="Reading", module=mod_name, task_type="complete_the_words", content_meta=ctw))
        for dl in mod.get("dailyLife", []):
            items.append(QuestionItem(id=dl["id"], section="Reading", module=mod_name, task_type=f"daily_life_{dl['textType']}", content_meta=dl))
        for ap in mod.get("academicPassages", []):
            items.append(QuestionItem(id=ap["id"], section="Reading", module=mod_name, task_type="academic_passage", content_meta=ap))

    l = TEST_1_DATA["listening"]
    for mod_name, mod in [("module1", l["modules"][0]), ("module2Hard", l["module2Hard"]), ("module2Easy", l["module2Easy"])]:
        for cr in mod.get("chooseResponse", []):
            items.append(QuestionItem(id=cr["id"], section="Listening", module=mod_name, task_type="choose_response", content_meta=cr))
        for grp, ttype in [("conversations", "conversation"), ("announcements", "announcement"), ("academicTalks", "academic_talk")]:
            for ctx in mod.get(grp, []):
                items.append(QuestionItem(id=ctx["id"], section="Listening", module=mod_name, task_type=ttype, content_meta=ctx))

    w = TEST_1_DATA["writing"]
    for bas in w["buildASentence"]:
        items.append(QuestionItem(id=bas["id"], section="Writing", module="module1", task_type="build_a_sentence", content_meta=bas))
    items.append(QuestionItem(id=w["writeAnEmail"]["id"], section="Writing", module="module2", task_type="write_email", content_meta=w["writeAnEmail"]))
    items.append(QuestionItem(id=w["academicDiscussion"]["id"], section="Writing", module="module3", task_type="academic_discussion", content_meta=w["academicDiscussion"]))

    s = TEST_1_DATA["speaking"]
    for lr in s["listenAndRepeat"]:
        items.append(QuestionItem(id=lr["id"], section="Speaking", module="part1", task_type="listen_and_repeat", content_meta=lr))
    for iq in s["interview"]["questions"]:
        items.append(QuestionItem(id=iq["id"], section="Speaking", module="part2", task_type="interview_video", content_meta=iq))

    with Session(engine) as session:
        session.exec(delete(QuestionItem))
        session.add_all(items)
        session.commit()
    return len(items)


if __name__ == "__main__":
    count = seed_data()
    print(f"Database seeded with {count} structured TOEFL 2026 blocks.")
