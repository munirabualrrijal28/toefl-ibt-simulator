import copy
from pathlib import Path
from typing import Any, Dict
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session

from .database import create_db_and_tables, engine
from .models import (
    CompleteSectionRequest,
    SaveAnswersRequest,
    SelfRatingRequest,
    StartSessionRequest,
    TestSession,
)
from .scoring import (
    calculate_full_report,
    compute_listening_routing,
    compute_reading_routing,
)
from .test_bank import TEST_1_DATA, strip_answer_keys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
UPLOADS_DIR = PROJECT_ROOT / "backend" / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="2026 TOEFL iBT Simulator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


def get_session():
    with Session(engine) as session:
        yield session


@app.get("/health")
def health():
    return {"status": "ok", "format": "2026"}


@app.get("/test/{test_id}")
def get_test_bundle(test_id: str):
    if test_id != "test1":
        raise HTTPException(status_code=404, detail="Test not found")
    return strip_answer_keys(TEST_1_DATA)


@app.post("/session/start")
def start_session(payload: StartSessionRequest = StartSessionRequest(), db: Session = Depends(get_session)):
    initial_section = payload.selected_section or "reading"
    session = TestSession(
        id=uuid4(),
        test_id=payload.test_id,
        selected_section=payload.selected_section,
        current_section=initial_section,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return {
        "id": str(session.id),
        "test_id": session.test_id,
        "selected_section": session.selected_section,
        "current_section": session.current_section,
        "created_at": session.created_at.isoformat(),
    }


@app.get("/session/{session_id}")
def get_session_state(session_id: UUID, db: Session = Depends(get_session)):
    session = db.get(TestSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {
        "id": str(session.id),
        "test_id": session.test_id,
        "selected_section": session.selected_section,
        "current_section": session.current_section,
        "reading_path": session.reading_path,
        "listening_path": session.listening_path,
        "answers": session.answers_json,
        "sentence_orders": session.sentence_orders_json,
        "writing_content": session.writing_content_json,
        "recordings": session.recordings_json,
        "completed_sections": session.completed_sections_json,
        "is_completed": session.is_completed,
    }


@app.post("/session/{session_id}/save-answers")
def save_answers(session_id: UUID, payload: SaveAnswersRequest, db: Session = Depends(get_session)):
    session = db.get(TestSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if payload.answers is not None:
        merged = dict(session.answers_json or {})
        merged.update(payload.answers)
        session.answers_json = merged

    if payload.sentence_orders is not None:
        merged_orders = dict(session.sentence_orders_json or {})
        merged_orders.update(payload.sentence_orders)
        session.sentence_orders_json = merged_orders

    if payload.writing_content is not None:
        merged_writing = dict(session.writing_content_json or {})
        merged_writing.update(payload.writing_content)
        session.writing_content_json = merged_writing

    if payload.current_section is not None:
        session.current_section = payload.current_section

    db.add(session)
    db.commit()
    return {"status": "saved"}


@app.post("/session/{session_id}/route/{section}")
def route_module_2(session_id: UUID, section: str, payload: SaveAnswersRequest = SaveAnswersRequest(), db: Session = Depends(get_session)):
    session = db.get(TestSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if payload.answers:
        merged = dict(session.answers_json or {})
        merged.update(payload.answers)
        session.answers_json = merged

    if section == "reading":
        result = compute_reading_routing(TEST_1_DATA["reading"], session.answers_json or {})
        session.reading_path = result["routingPath"]
    elif section == "listening":
        result = compute_listening_routing(TEST_1_DATA["listening"], session.answers_json or {})
        session.listening_path = result["routingPath"]
    else:
        raise HTTPException(status_code=400, detail="Only reading and listening are adaptive")

    db.add(session)
    db.commit()
    return result


@app.post("/session/{session_id}/complete-section")
def complete_section(session_id: UUID, payload: CompleteSectionRequest, db: Session = Depends(get_session)):
    session = db.get(TestSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    done = list(session.completed_sections_json or [])
    if payload.section not in done:
        done.append(payload.section)
    session.completed_sections_json = done

    order = ["reading", "listening", "writing", "speaking"]
    if session.selected_section:
        session.is_completed = True
    else:
        idx = order.index(payload.section) if payload.section in order else -1
        if 0 <= idx < len(order) - 1:
            session.current_section = order[idx + 1]
        else:
            session.is_completed = True

    db.add(session)
    db.commit()
    return {
        "completed_sections": session.completed_sections_json,
        "current_section": session.current_section,
        "is_completed": session.is_completed,
    }


@app.post("/session/{session_id}/upload-audio")
async def upload_speaking_audio(
    session_id: UUID,
    task_id: str = Form(...),
    duration: float = Form(0.0),
    file: UploadFile = File(...),
    db: Session = Depends(get_session),
):
    session = db.get(TestSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session_dir = UPLOADS_DIR / str(session_id)
    session_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(file.filename or "clip.webm").suffix or ".webm"
    safe_task = "".join(c for c in task_id if c.isalnum() or c in "-_")
    dest = session_dir / f"{safe_task}{ext}"
    content = await file.read()
    dest.write_bytes(content)

    audio_url = f"http://localhost:8000/uploads/{session_id}/{dest.name}"
    recs = dict(session.recordings_json or {})
    recs[task_id] = {"audioUrl": audio_url, "duration": duration}
    session.recordings_json = recs
    db.add(session)
    db.commit()
    return {"task_id": task_id, "audioUrl": audio_url, "duration": duration}


@app.post("/session/{session_id}/rate-self")
def update_self_ratings(session_id: UUID, payload: SelfRatingRequest, db: Session = Depends(get_session)):
    session = db.get(TestSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    merged = dict(session.self_ratings_json or {})
    for k, v in payload.ratings.items():
        merged[k] = max(0.0, min(5.0, float(v)))
    session.self_ratings_json = merged
    db.add(session)
    db.commit()
    return get_final_score(session_id, db)


@app.get("/session/{session_id}/score")
def get_final_score(session_id: UUID, db: Session = Depends(get_session)):
    session = db.get(TestSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    sections_filter = [session.selected_section] if session.selected_section else None
    report = calculate_full_report(
        TEST_1_DATA,
        session.answers_json or {},
        session.sentence_orders_json or {},
        session.writing_content_json or {},
        session.recordings_json or {},
        reading_path=session.reading_path,
        listening_path=session.listening_path,
        self_ratings=session.self_ratings_json or {},
        sections_filter=sections_filter,
    )

    session.overall_score = report["overallBand"]
    session.is_completed = True
    db.add(session)
    db.commit()

    return {
        "session_id": str(session.id),
        "test_id": session.test_id,
        "selected_section": session.selected_section,
        **report,
    }
