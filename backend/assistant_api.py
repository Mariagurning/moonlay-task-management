import os
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from pydantic import BaseModel, Field
from models import Task, User

class Question(BaseModel):
    question: str = Field(min_length=1,max_length=400)

def classify(text):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise HTTPException(503,"API key missing")

    model = "gemini-3.1-flash-lite"
    url = "https://generativelanguage.googleapis.com/v1beta/models/"
    url += model + ":generateContent"

    prompt = """Classify this task question.
    Return JSON with intent and title.
    Allowed intents:
    open: unfinished tasks
    count_done: number of completed tasks
    today: tasks due today
    owner: assignee by task title
    unknown: unrelated question
    Extract title for owner, otherwise empty.
    Question: """ + json.dumps(text)

    body = {
        "contents":[{"parts":[{"text":prompt}]}],
        "generationConfig":{
            "responseMimeType":"application/json"
        }
    }
    req = Request(url,
        data=json.dumps(body).encode(),
        headers={
            "Content-Type":"application/json",
            "x-goog-api-key":key
        })
    try:
        with urlopen(req,timeout=15) as res:
            data=json.load(res)
        parts=data["candidates"][0]["content"]["parts"]
        return json.loads(parts[-1]["text"])
    except HTTPError as e:
        raise HTTPException(503,f"Gemini HTTP {e.code}")
    except Exception:
        raise HTTPException(503,"Gemini unavailable")

def answer(db, question, workspace_id):
    result = classify(question)
    intent = result.get("intent")
    title = str(result.get("title","")).strip()

    if intent == "count_done":
        total = db.query(Task).filter(Task.workspace_id == workspace_id).filter(
            Task.status == "Done"
        ).count()
        if total == 0:
            return "Belum ada tugas yang selesai. Yuk, mulai dari satu tugas kecil! 🌱"
        elif total < 5:
            return f"Kerja bagus! Sudah ada {total} tugas yang selesai. ✨"
        else:
            return f"Luar biasa! {total} tugas sudah selesai. Pertahankan semangatnya! 🎉"

    rows = db.query(Task, User.name).filter(Task.workspace_id == workspace_id).join(
        User, Task.assignee_id == User.id
    )

    if intent == "open":
        rows = rows.filter(Task.status != "Done")

    elif intent == "today":
        today = datetime.now(timezone(timedelta(hours=7))).date()
        rows = rows.filter(Task.deadline == today)

    elif intent == "owner" and title:
        rows = rows.filter(
            Task.title.icontains(title, autoescape=True)
        )

    else:
        return "Silakan tanyakan status, deadline, atau assignee tugas."

    data = rows.order_by(Task.deadline).all()

    if not data:
        return "Tidak ada tugas yang sesuai."

    return "\n".join(
        f"• {t.title} | {name} | {t.status} | {t.deadline}"
        for t,name in data
    )
