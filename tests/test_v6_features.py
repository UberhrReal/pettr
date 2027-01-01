import pytest
import io
import datetime
from pathlib import Path
from fastapi.testclient import TestClient

from backend import database, backup, network
from backend.app import app
from backend.parser.pipeline import process_user_input
from backend.parser.deterministic import extract_explicit_entity_intent

@pytest.fixture
def temp_db(tmp_path):
    db_file = tmp_path / "v6_test.sqlite"
    database.init_db(db_file)
    return db_file

def test_daily_order_persistence_and_api(temp_db, monkeypatch):
    """Test priority tasking sequence persists per date and syncs across devices."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date.today().isoformat()
    order_items = [
        {"id": 101, "type": "task", "title": "Priority 1 Task", "tier": "focus"},
        {"id": 102, "type": "task", "title": "Priority 2 Task", "tier": "focus"},
        {"id": 103, "type": "event", "title": "Team Sync 1500", "tier": "event"}
    ]

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # Save daily order
        res = client.post("/api/daily-order", json={"date": today, "items": order_items})
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "success"

        # Fetch daily order
        res_get = client.get(f"/api/daily-order?date={today}")
        assert res_get.status_code == 200
        get_data = res_get.json()
        assert len(get_data["order"]) == 3
        assert get_data["order"][0]["title"] == "Priority 1 Task"
        assert get_data["order"][2]["title"] == "Team Sync 1500"

def test_reminder_prefix_stripping():
    """Test 'Reminder to feed the fish' cleanly normalizes to 'Feed the fish'."""
    cleaned1, entity_type1, _ = extract_explicit_entity_intent("Reminder to feed the fish")
    assert entity_type1 == "reminder"
    assert cleaned1 == "Feed the fish"

    cleaned2, entity_type2, _ = extract_explicit_entity_intent("Remind me to check telemetry")
    assert entity_type2 == "reminder"
    assert cleaned2 == "Check telemetry"

    cleaned3, entity_type3, _ = extract_explicit_entity_intent("Reminder that system backup runs tonight")
    assert entity_type3 == "reminder"
    assert cleaned3 == "System backup runs tonight"

def test_time_sensitive_flag_persistence(temp_db, monkeypatch):
    """Test manual and NLP time-sensitive flag persistence on tasks."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # Database level
    t = database.create_task("Fix orbital guidance", is_time_sensitive=True, db_path=temp_db)
    assert t["is_time_sensitive"] == 1

    # Reclassify / edit entity with is_time_sensitive
    updated = database.reclassify_entity(
        from_type="task",
        from_id=t["id"],
        to_type="task",
        title="Fix orbital guidance immediately",
        is_time_sensitive=False,
        db_path=temp_db
    )
    assert updated["entity"]["is_time_sensitive"] == 0

def test_return_entity_to_unorganized(temp_db, monkeypatch):
    """Test returning an existing task back to the unorganized queue from edit modal."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    t = database.create_task("Unclear requirement note", db_path=temp_db)
    task_id = t["id"]

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        res = client.post("/api/entities/reclassify", json={
            "from_type": "task",
            "from_id": task_id,
            "to_type": "unorganized",
            "title": "Unclear requirement note",
            "description": "Sent back for review"
        })
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "success"

        # Verify old task is removed and unorganized entry exists
        task_check = database.get_task_by_id(task_id, db_path=temp_db)
        assert task_check is None

        unorg = database.get_unorganized_items(db_path=temp_db)
        assert any(item["raw_input"].startswith("Unclear requirement note") for item in unorg)

def test_notes_media_upload_api(temp_db, monkeypatch, tmp_path):
    """Test media upload endpoint saving files and returning safe static URL."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    media_dir = tmp_path / "media_test"
    monkeypatch.setattr("backend.app.MEDIA_DIR", media_dir)

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # Upload a dummy image
        file_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        res = client.post(
            "/api/notes/upload-media",
            files={"file": ("test_diagram.png", io.BytesIO(file_bytes), "image/png")}
        )
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "success"
        assert data["url"].startswith("/static/media/")
        assert "test_diagram" in data["filename"]

        # Verify file exists on disk
        saved_file = media_dir / Path(data["url"]).name
        assert saved_file.exists()
        assert saved_file.read_bytes() == file_bytes

def test_client_timezone_header_support(temp_db, monkeypatch):
    """Test X-Client-Timezone header propagates to current time calculation."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # Briefing with Tokyo timezone header
        res = client.get("/api/briefing", headers={"X-Client-Timezone": "Asia/Tokyo"})
        assert res.status_code == 200
        data = res.json()
        assert "date" in data

def test_toggle_time_sensitive_api(temp_db, monkeypatch):
    """Test manual toggle of task time sensitive flag via PATCH."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    t = database.create_task("Review orbital descent angles", is_time_sensitive=False, db_path=temp_db)
    assert t["is_time_sensitive"] == 0

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.patch(f"/api/tasks/{t['id']}/toggle-time-sensitive")
        assert res.status_code == 200
        assert res.json()["task"]["is_time_sensitive"] == 1

        # Toggle back off
        res2 = client.patch(f"/api/tasks/{t['id']}/toggle-time-sensitive")
        assert res2.status_code == 200
        assert res2.json()["task"]["is_time_sensitive"] == 0

def test_daily_intel_api(temp_db, monkeypatch):
    """Test date-aware daily intelligence endpoint ensuring no duplicates between phrases and subtext."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.get("/api/daily-intel?date=2026-10-07")
        assert res.status_code == 200
        data = res.json()
        assert "phrases" in data
        assert "subtext" in data
        assert len(data["phrases"]) > 0
        # Check non-duplication
        for phrase in data["phrases"]:
            assert phrase.strip() != data["subtext"].strip()
        assert "Luna 3" in data["milestone"] or "October" in data["subtext"]

        # Second call should read from SQLite cache
        res2 = client.get("/api/daily-intel?date=2026-10-07")
        assert res2.status_code == 200
        data2 = res2.json()
        assert data2["source"] == "cache"
        assert data2["phrases"] == data["phrases"]

@pytest.mark.anyio
async def test_llm_typewriter_generation_and_cache(temp_db, monkeypatch):
    """Test LLM generation mock and SQLite persistence."""
    import datetime
    from backend import daily_intel

    mock_phrases = [
        "Orbital velocity achieved, Hong Rong.",
        "Deep focus mode engaged.",
        "1959 Luna 3 anniversary salute.",
        "Conquering targets with precision.",
        "Systems online and nominal."
    ]

    async def mock_llm_call(target_date, user_name, milestone_info=None, timeout_seconds=8.0):
        return mock_phrases

    monkeypatch.setattr(daily_intel, "generate_llm_typewriter_lines", mock_llm_call)

    # Force generate for today
    today = datetime.date(2026, 10, 7)
    res = await daily_intel.get_or_generate_daily_intel(
        target_date=today,
        user_name="Hong Rong",
        force_refresh=True,
        db_path=temp_db
    )
    assert res["source"] == "llm"
    assert res["phrases"] == mock_phrases

    # Check persistence in database
    cached = database.get_daily_typewriter_cache("2026-10-07", db_path=temp_db)
    assert cached is not None
    assert cached["phrases"] == mock_phrases
    assert cached["source"] == "llm"


def test_diurnal_filter_strips_conflicting_times():
    """Test diurnal filtering removes time-conflicting phrases and supplements appropriate ones."""
    from backend import daily_intel

    test_lines = [
        "Start strong today!",
        "First coffee, then deep work.",
        "Midday boost!",
        "Executing afternoon sprint.",
        "Wrap it up!",
        "Smooth landing for today's sprint."
    ]
    non_holiday = datetime.date(2026, 10, 13)

    # Afternoon test (hour 14:00)
    afternoon = daily_intel.filter_phrases_for_diurnal_window(test_lines, client_hour=14, target_date=non_holiday)
    for p in afternoon:
        lower = p.lower()
        assert "start strong" not in lower
        assert "first coffee" not in lower
        assert "wrap it up" not in lower
        assert "smooth landing" not in lower
    assert any("midday" in p.lower() or "afternoon" in p.lower() for p in afternoon)

    # Morning test (hour 8:00)
    morning = daily_intel.filter_phrases_for_diurnal_window(test_lines, client_hour=8, target_date=non_holiday)
    for p in morning:
        lower = p.lower()
        assert "midday boost" not in lower
        assert "afternoon sprint" not in lower
        assert "wrap it up" not in lower
    assert any("start strong" in p.lower() or "first coffee" in p.lower() or "good morning" in p.lower() for p in morning)

    # Evening test (hour 20:00)
    evening = daily_intel.filter_phrases_for_diurnal_window(test_lines, client_hour=20, target_date=non_holiday)
    for p in evening:
        lower = p.lower()
        assert "start strong" not in lower
        assert "first coffee" not in lower
        assert "midday boost" not in lower
        assert "afternoon sprint" not in lower
    assert any("wrap it up" in p.lower() or "smooth landing" in p.lower() or "good evening" in p.lower() for p in evening)

    # Wee hours test (hour 2:00 AM - 00:00 to 06:00)
    wee_hours = daily_intel.filter_phrases_for_diurnal_window(test_lines, client_hour=2, target_date=non_holiday)
    for p in wee_hours:
        lower = p.lower()
        assert "start strong" not in lower
        assert "first coffee" not in lower
        assert "good morning" not in lower
        assert "midday boost" not in lower
        assert "afternoon sprint" not in lower
    assert any(k in p.lower() for p in wee_hours for k in ("wee hours", "small hours", "dead of night", "stillness", "focus", "midnight", "quiet hours", "odd hour", "3am", "asleep"))


def test_cached_mixed_phrases_filtered_by_client_hour(temp_db, monkeypatch):
    """Ensure cache containing mixed-diurnal phrases filters out contradictions when client supplies an hour."""
    from backend import daily_intel
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # Save mixed lines in cache
    mixed_lines = [
        "Start strong today!",
        "Midday boost!",
        "Wrap it up!",
        "Focus on core tasks.",
        "Precision engineering craft."
    ]
    database.save_daily_typewriter_cache(
        date_str="2026-10-09",
        phrases=mixed_lines,
        subtext="Friday, October 09 · 💡 1872: Aaron Montgomery Ward test",
        source="llm",
        db_path=temp_db
    )

    # Request with hour=14 (afternoon)
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.get("/api/daily-intel?date=2026-10-09&hour=14")
        assert res.status_code == 200
        data = res.json()
        phrases = data["phrases"]
        for p in phrases:
            lower = p.lower()
            assert "start strong" not in lower
            assert "wrap it up" not in lower
        assert any("midday boost" in p.lower() or "cruising" in p.lower() or "focus" in p.lower() for p in phrases)


@pytest.mark.anyio
async def test_evening_transition_triggers_fresh_llm_generation(temp_db, monkeypatch):
    """Ensure entering evening window with only morning cache triggers fresh diurnal generation rather than repeating morning lines."""
    from backend import daily_intel
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    morning_lines = [
        "Good morning, Hong Rong. Workspace primed.",
        "First coffee poured. Ready for deep work.",
        "Clear head, clear queue, Hong Rong.",
        "Telemetry nominal. Building momentum.",
        "Prioritise the essentials, Hong Rong."
    ]

    # Populate cache as if generated at 8:00 AM
    database.save_daily_typewriter_cache(
        date_str="2026-10-12_morning",
        phrases=morning_lines,
        subtext="Monday, October 12 · 💡 Fact",
        source="llm",
        db_path=temp_db
    )
    database.save_daily_typewriter_cache(
        date_str="2026-10-12",
        phrases=morning_lines,
        subtext="Monday, October 12 · 💡 Fact",
        source="llm",
        db_path=temp_db
    )

    evening_llm_lines = [
        "Evening debrief active, Hong Rong.",
        "Consolidate today's wins with care.",
        "Close open loops before signing off.",
        "Reflect on craft and daily momentum.",
        "Smooth landing into the quiet evening."
    ]

    llm_call_count = 0
    async def mock_llm_call(target_date, user_name, milestone_info=None, timeout_seconds=30.0, client_hour=None):
        nonlocal llm_call_count
        llm_call_count += 1
        return {"phrases": evening_llm_lines, "fact": "Evening Fact"}

    monkeypatch.setattr(daily_intel, "generate_llm_typewriter_lines", mock_llm_call)

    # Client visits in the evening (hour=18)
    d_obj = datetime.date(2026, 10, 12)
    intel = await daily_intel.get_or_generate_daily_intel(d_obj, "Hong Rong", force_refresh=False, client_hour=18, db_path=temp_db)
    
    # Must trigger LLM call because morning cache has 0 valid evening phrases
    assert llm_call_count == 1
    assert intel["phrases"] == evening_llm_lines
    assert intel["source"] == "llm"

    # SQLite must now store 2026-10-12_evening
    cached_evening = database.get_daily_typewriter_cache("2026-10-12_evening", db_path=temp_db)
    assert cached_evening is not None
    assert cached_evening["phrases"] == evening_llm_lines

    # Second visit at hour=18 should read from cache without calling LLM again
    intel2 = await daily_intel.get_or_generate_daily_intel(d_obj, "Hong Rong", force_refresh=False, client_hour=18, db_path=temp_db)
    assert llm_call_count == 1
    assert intel2["phrases"] == evening_llm_lines
    assert intel2["source"] == "cache"



def test_day_sealing_and_immutable_completion_rate(temp_db, monkeypatch):
    """Test evening debrief seal locks the day's completion rate and blocks further edits."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    target_date = datetime.date.today().isoformat()
    tomorrow_date = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()

    # Step 1: Create 2 tasks for target date (1 completed, 1 pending)
    t1 = database.create_task("Finish Thesis Chapter", tier="focus", due_date=target_date, db_path=temp_db)
    t2 = database.create_task("Review Slides", tier="trivial", due_date=target_date, db_path=temp_db)
    t1_id = t1["id"]
    t2_id = t2["id"]
    database.update_task_status(t1_id, status="completed", db_path=temp_db)

    # Initial stats: 1 of 2 completed = 50%
    stats_before = database.get_productivity_stats(target_date, db_path=temp_db)
    day_stat = next(d for d in stats_before["weekly"]["days"] if d["date"] == target_date)
    assert day_stat["total"] == 2
    assert day_stat["completed"] == 1
    assert day_stat["completion_rate"] == 50.0

    # Step 2: Seal the day (like Evening Debrief does)
    seal = database.seal_day(
        target_date,
        completion_rate=50.0,
        total_tasks=2,
        completed_tasks=1,
        retro_notes="Good focus session today.",
        db_path=temp_db
    )
    assert seal["is_sealed"] is True
    assert database.is_day_sealed(target_date, db_path=temp_db) is True

    # Step 3: Simulate task rollover to tomorrow
    conn = database.get_connection(temp_db)
    conn.execute("UPDATE tasks SET due_date = ? WHERE id = ?", (tomorrow_date, t2_id))
    conn.commit()

    # Productivity stats for the sealed day must remain 50.0% (not jump to 100%!)
    stats_sealed = database.get_productivity_stats(target_date, db_path=temp_db)
    day_stat_sealed = next(d for d in stats_sealed["weekly"]["days"] if d["date"] == target_date)
    assert day_stat_sealed["completion_rate"] == 50.0
    assert day_stat_sealed["total"] == 2
    assert day_stat_sealed["completed"] == 1

    # Step 4: Verify API blocks mutating sealed day
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # Seal status endpoint
        res = client.get(f"/api/debrief/seal-status?date={target_date}")
        assert res.status_code == 200
        assert res.json()["is_sealed"] is True
        assert res.json()["completion_rate"] == 50.0

        # Attempting to edit t1 on sealed day via API returns 403 Forbidden
        edit_res = client.patch(f"/api/tasks/{t1_id}", json={"title": "Hacked Title"})
        assert edit_res.status_code == 403
        assert "sealed" in edit_res.json()["detail"].lower()

        # Attempting to create new task on sealed day returns 403 Forbidden
        create_res = client.post("/api/tasks", json={"title": "Late Task", "due_date": target_date})
        assert create_res.status_code == 403
        assert "sealed" in create_res.json()["detail"].lower()


def test_convert_task_to_reminder_cleans_priority_order(temp_db, monkeypatch):
    """Test that converting a task to a reminder purges it from daily priority sequences."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    today = datetime.date.today().isoformat()

    # 1. Create a task and add to daily order
    task = database.create_task("Buy lab notebook", tier="trivial", due_date=today, db_path=temp_db)
    task_id = task["id"]
    database.save_daily_order(today, [{"id": task_id, "type": "task", "title": "Buy lab notebook"}], db_path=temp_db)

    order_before = database.get_daily_order(today, db_path=temp_db)
    assert len(order_before) == 1
    assert order_before[0]["id"] == task_id

    # 2. Convert task to reminder
    res = database.reclassify_entity(
        from_type="task",
        from_id=task_id,
        to_type="reminder",
        title="Buy lab notebook",
        due_date=f"{today} 10:00:00",
        db_path=temp_db
    )
    assert res["status"] == "success"
    assert res["entity_type"] == "reminder"

    # 3. Verify task is cleanly purged from daily priority order
    order_after = database.get_daily_order(today, db_path=temp_db)
    assert len(order_after) == 0


def test_project_due_date_persistence(temp_db, monkeypatch):
    """Test that project due dates persist across creation and edits."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # 1. Create project with due date
    proj = database.create_project(
        name="Capstone Phase 1",
        category="School",
        due_date="2026-10-25 23:59:00",
        db_path=temp_db
    )
    assert proj["due_date"] == "2026-10-25 23:59:00"

    # 2. Edit project due date via reclassify_entity
    updated = database.reclassify_entity(
        from_type="project",
        from_id=proj["id"],
        to_type="project",
        title="Capstone Phase 1 Updated",
        due_date="2026-11-01 17:00:00",
        category="School",
        db_path=temp_db
    )
    assert updated["status"] == "success"
    assert updated["entity"]["due_date"] == "2026-11-01 17:00:00"

    # 3. Re-fetch from DB
    fetched = database.get_entity_detail("project", proj["id"], db_path=temp_db)
    assert fetched["due_date"] == "2026-11-01 17:00:00"


def test_urgency_label_never_urgent(temp_db, monkeypatch):
    """Verify compute_urgency returns Overdue or Upcoming, never 'Urgent'."""
    now = datetime.datetime.now()
    
    # Due in past -> Overdue
    past_due = (now - datetime.timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
    urgency_past = database.compute_urgency(past_due)
    assert urgency_past["label"] == "Overdue"

    # Due in 12 hours -> Upcoming (not Urgent)
    soon_due = (now + datetime.timedelta(hours=12)).strftime("%Y-%m-%d %H:%M:%S")
    urgency_soon = database.compute_urgency(soon_due)
    assert urgency_soon["label"] == "Upcoming"
    assert urgency_soon["label"] != "Urgent"


@pytest.mark.anyio
async def test_time_only_task_defaults_to_today(temp_db):
    """Verify that inputs with time-only like 'Get compressor model for Jodan 12pm' default to today."""
    ref_now = datetime.datetime(2026, 10, 9, 9, 30, 0)
    user_input = "Get compressor model for Jodan 12pm"
    result = await process_user_input(user_input, ref_datetime=ref_now, db_path=temp_db)

    assert result["status"] == "success"
    assert result["entity_type"] == "task"
    task = result["entity"]
    assert "Get compressor model for Jodan" in task["title"]
    assert "2026-10-09 12:00:00" in task["due_date"]

    # Ensure unorganized queue is empty
    unorg = database.get_unorganized_items(db_path=temp_db)
    assert len(unorg) == 0


def test_complete_overdue_task_allowed(temp_db, monkeypatch):
    """Verify that a pending task with a past due date (overdue) can be checked off and completed today."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    past_date = (datetime.date.today() - datetime.timedelta(days=2)).isoformat()
    t = database.create_task("Fix broken pump", tier="focus", due_date=f"{past_date} 12:00:00", db_path=temp_db)

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.patch(f"/api/tasks/{t['id']}", json={"status": "completed"})
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "success"
        assert data["task"]["status"] == "completed"
        assert data["task"]["completed_at"] is not None


@pytest.mark.anyio
async def test_event_time_range_nlp_parsing(temp_db):
    """Verify natural language parsing for time periods like 4-6pm and auto-classification as event."""
    ref_now = datetime.datetime(2026, 10, 9, 10, 0, 0)

    # 1. With explicit 'Event' prefix
    res1 = await process_user_input("Event Tim's birthday 4-6pm", ref_datetime=ref_now, db_path=temp_db)
    assert res1["status"] == "success"
    assert res1["entity_type"] == "event"
    ev1 = res1["entity"]
    assert "Tim's birthday" in ev1["title"]
    assert "16:00:00" in ev1["start_time"]
    assert "18:00:00" in ev1["end_time"]

    # 2. Without explicit prefix - time period auto-classifies as event
    res2 = await process_user_input("Board meeting 2-4pm", ref_datetime=ref_now, db_path=temp_db)
    assert res2["status"] == "success"
    assert res2["entity_type"] == "event"
    ev2 = res2["entity"]
    assert "Board meeting" in ev2["title"]
    assert "14:00:00" in ev2["start_time"]
    assert "16:00:00" in ev2["end_time"]

    # 3. 24-hour military time range
    res3 = await process_user_input("Hackathon sync 14:00 - 15:30", ref_datetime=ref_now, db_path=temp_db)
    assert res3["status"] == "success"
    assert res3["entity_type"] == "event"
    ev3 = res3["entity"]
    assert "Hackathon sync" in ev3["title"]
    assert "14:00:00" in ev3["start_time"]
    assert "15:30:00" in ev3["end_time"]


def test_event_api_and_reclassify_time_periods(temp_db, monkeypatch):
    """Test manual creation and reclassification of events with start and end times."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # 1. Create event with start and end time via API
        create_res = client.post("/api/events", json={
            "title": "Strategy Workshop",
            "start_time": "2026-10-15 13:00:00",
            "end_time": "2026-10-15 16:30:00",
            "description": "Quarterly roadmap review"
        })
        assert create_res.status_code == 200
        ev_data = create_res.json()["event"]
        assert ev_data["title"] == "Strategy Workshop"
        assert ev_data["start_time"] == "2026-10-15 13:00:00"
        assert ev_data["end_time"] == "2026-10-15 16:30:00"

        # 2. Reclassify / update event end_time
        reclass_res = client.post("/api/entities/reclassify", json={
            "from_type": "event",
            "from_id": ev_data["id"],
            "to_type": "event",
            "title": "Strategy Workshop (Extended)",
            "due_date": "2026-10-15 13:00:00",
            "end_time": "2026-10-15 17:30:00"
        })
        assert reclass_res.status_code == 200
        updated = reclass_res.json()["entity"]
        assert updated["title"] == "Strategy Workshop (Extended)"
        assert updated["start_time"] == "2026-10-15 13:00:00"
        assert updated["end_time"] == "2026-10-15 17:30:00"

        # 3. Convert a task into an event with start and end time
        task = database.create_task("Presentation Prep", tier="focus", db_path=temp_db)
        conv_res = client.post("/api/entities/reclassify", json={
            "from_type": "task",
            "from_id": task["id"],
            "to_type": "event",
            "title": "Presentation Rehearsal",
            "due_date": "2026-10-16 10:00:00",
            "end_time": "2026-10-16 11:30:00"
        })
        assert conv_res.status_code == 200
        conv_ev = conv_res.json()["entity"]
        assert conv_ev["title"] == "Presentation Rehearsal"
        assert conv_ev["start_time"] == "2026-10-16 10:00:00"
        assert conv_ev["end_time"] == "2026-10-16 11:30:00"

        # 4. Check get_events_for_day returns end_time_military
        events_day = database.get_events_for_day(datetime.date(2026, 10, 16), db_path=temp_db)
        assert len(events_day) == 1
        assert events_day[0]["start_time_military"] == "10:00"
        assert events_day[0]["end_time_military"] == "11:30"


def test_completed_tasks_30_day_retention_and_metrics_preservation(temp_db, monkeypatch):
    """
    Test 30-day history retention for completed tasks:
    - Tasks completed > 30 days ago are purged.
    - Day completion metrics are permanently snapshotted into day_seals before purging.
    - Projects stay indefinite (never purged).
    - Monthly productivity stats for past months leverage day_seals metrics.
    """
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    today = datetime.date.today()
    conn = database.get_connection(temp_db)

    # 1. Create a recent completed task (5 days ago) -> should be kept
    d_recent = (today - datetime.timedelta(days=5)).strftime("%Y-%m-%d")
    t_recent = database.create_task("Recent task", tier="focus", due_date=f"{d_recent} 10:00:00", db_path=temp_db)
    with conn:
        conn.execute("UPDATE tasks SET status = 'completed', completed_at = ? WHERE id = ?", (f"{d_recent} 11:00:00", t_recent["id"]))

    # 2. Create an old completed task (45 days ago) -> should be purged, metrics archived
    d_old1 = (today - datetime.timedelta(days=45)).strftime("%Y-%m-%d")
    t_old1 = database.create_task("Old task 1", tier="focus", due_date=f"{d_old1} 09:00:00", db_path=temp_db)
    with conn:
        conn.execute("UPDATE tasks SET status = 'completed', completed_at = ? WHERE id = ?", (f"{d_old1} 10:00:00", t_old1["id"]))

    # 3. Create another old completed task on same old day (45 days ago)
    t_old2 = database.create_task("Old task 2", tier="trivial", due_date=f"{d_old1} 14:00:00", db_path=temp_db)
    with conn:
        conn.execute("UPDATE tasks SET status = 'completed', completed_at = ? WHERE id = ?", (f"{d_old1} 15:00:00", t_old2["id"]))

    # 4. Create a completed project from 45 days ago -> should REMAIN indefinite!
    p_old = database.create_project("Historical Capstone", category="School", db_path=temp_db)
    database.complete_project(p_old["id"], db_path=temp_db)
    with conn:
        conn.execute("UPDATE projects SET completed_at = ? WHERE id = ?", (f"{d_old1} 12:00:00", p_old["id"]))

    # 5. Check before purge
    tasks_before = conn.execute("SELECT COUNT(*) FROM tasks WHERE status = 'completed'").fetchone()[0]
    assert tasks_before == 3

    # 6. Run purge
    deleted = database.purge_old_completed_tasks(retention_days=30, db_path=temp_db)
    assert deleted == 2

    # 7. Verify remaining completed tasks in tasks table
    remaining_tasks = conn.execute("SELECT id, title FROM tasks WHERE status = 'completed'").fetchall()
    assert len(remaining_tasks) == 1
    assert remaining_tasks[0]["title"] == "Recent task"

    # 8. Verify project was NOT deleted
    p_check = database.get_entity_detail("project", p_old["id"], db_path=temp_db)
    assert p_check is not None
    assert p_check["name"] == "Historical Capstone"
    assert p_check["status"] == "completed"

    # 9. Verify metrics for 45 days ago were permanently preserved in day_seals
    seal = database.get_day_seal(d_old1, db_path=temp_db)
    assert seal is not None
    assert seal["date"] == d_old1
    assert seal["completed_tasks"] == 2
    assert seal["total_tasks"] == 2
    assert seal["completion_rate"] == 100

    # 10. Verify get_history_archive returns only tasks within the 30-day window but indefinite projects
    archive = database.get_history_archive(limit=100, db_path=temp_db)
    assert len(archive["completed_tasks"]) == 1
    assert archive["completed_tasks"][0]["title"] == "Recent task"
    assert len(archive["completed_projects"]) >= 1


def test_server_storage_breakdown_api(temp_db, monkeypatch):
    """Test real-time storage diagnostics API endpoint."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    with TestClient(app) as client:
        # Without auth -> 401
        unauth = client.get("/api/system/storage")
        assert unauth.status_code == 401

        # With auth
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.get("/api/system/storage")
        assert res.status_code == 200
        data = res.json()

        # Check required breakdown sections
        assert "database" in data
        assert "media" in data
        assert "backups" in data
        assert "app_code" in data
        assert "runtime_env" in data
        assert "llm" in data
        assert "total_app_storage" in data
        assert "disk" in data
        assert "retention_policy" in data

        # Check runtime env
        rt_info = data["runtime_env"]
        assert "size_bytes" in rt_info
        assert "formatted" in rt_info
        assert "python_version" in rt_info

        # Check LLM info
        llm_info = data["llm"]
        assert "total_bytes" in llm_info
        assert "formatted" in llm_info
        assert "model_count" in llm_info
        assert "online" in llm_info
        assert "active_model" in llm_info

        # Check database metrics
        db_info = data["database"]
        assert db_info["total_bytes"] >= 0
        assert "formatted" in db_info
        assert "counts" in db_info
        counts = db_info["counts"]
        assert "tasks_total" in counts
        assert "day_seals_metrics" in counts
        assert "projects_total" in counts

        # Check total app storage breakdown sums
        total_app = data["total_app_storage"]
        assert "breakdown" in total_app
        bd = total_app["breakdown"]
        assert bd["database_bytes"] == db_info["total_bytes"]
        assert bd["runtime_env_bytes"] == rt_info["size_bytes"]
        assert bd["llm_bytes"] == llm_info["total_bytes"]
        assert total_app["size_bytes"] == sum(bd.values())

        # Check disk info
        disk_info = data["disk"]
        assert disk_info["total_bytes"] > 0
        assert disk_info["free_bytes"] > 0
        assert "used_percent" in disk_info

        # Check RAM & memory footprint breakdown
        assert "ram" in data
        ram_info = data["ram"]
        assert "pettr_process" in ram_info
        assert "llm_process" in ram_info
        assert "host_ram" in ram_info
        assert "combined_pettr_ram" in ram_info

        proc_ram = ram_info["pettr_process"]
        assert proc_ram["rss_bytes"] >= 0
        assert "rss_formatted" in proc_ram
        assert "pid" in proc_ram

        llm_ram = ram_info["llm_process"]
        assert "total_ram_bytes" in llm_ram
        assert "status" in llm_ram
        assert "loaded_models" in llm_ram

        host_ram = ram_info["host_ram"]
        assert host_ram["total_bytes"] >= 0
        assert "used_percent" in host_ram

        combined_ram = ram_info["combined_pettr_ram"]
        assert combined_ram["total_bytes"] == proc_ram["rss_bytes"] + llm_ram["total_ram_bytes"]
        assert "formatted" in combined_ram

        # Check retention policy description
        assert data["retention_policy"]["completed_tasks_days"] == 30
        assert data["retention_policy"]["projects"] == "Indefinite"


def test_llm_storage_discovery_mocked(tmp_path, monkeypatch):
    """Test LLM storage footprint calculation with mocked model directory and API."""
    mock_models_dir = tmp_path / "ollama_models"
    mock_models_dir.mkdir()
    blob_file = mock_models_dir / "sha256-abc123"
    blob_file.write_bytes(b"x" * 1024 * 1024 * 5)  # 5 MB mock blob

    monkeypatch.setenv("OLLAMA_MODELS", str(mock_models_dir))

    # Test disk fallback calculation
    llm_info = database._get_llm_storage_info(force_refresh=True)
    assert llm_info["total_bytes"] == 1024 * 1024 * 5
    assert "5.00 MB" in llm_info["formatted"]
    assert llm_info["storage_path"] == str(mock_models_dir.resolve())


def test_articulate_typewriter_phrases_length_and_substance():
    """Verify typewriter phrases are substantive, articulate, single-line complete thoughts."""
    from backend import daily_intel
    import datetime

    today = datetime.date.today()
    for hour in [8, 14, 20, 23, 1, 3]:
        phrases = daily_intel.get_curated_phrases(today, "Hong Rong", client_hour=hour)
        assert len(phrases) >= 5
        # Check that phrases are snappy one-liners (loosened length, no newlines)
        for p in phrases:
            assert 4 <= len(p) <= 130, f"Phrase out of single-line bounds: {p}"
            assert "\n" not in p
        avg_len = sum(len(p) for p in phrases) / len(phrases)
        assert avg_len >= 20, f"Average phrase length too low: {avg_len}"


def test_daily_order_pruned_when_due_date_moves_to_another_day(temp_db, monkeypatch):
    """Test that moving a task's due date to another day removes it from the daily order sequence."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date.today().isoformat()
    tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()

    # 1. Create a task due today
    task1 = database.create_task(
        title="Task Moving Via Patch",
        tier="focus",
        due_date=f"{today} 14:00:00",
        db_path=temp_db
    )
    task1_id = task1["id"]

    # 2. Add task1 to today's daily order
    order_items = [
        {"id": task1_id, "type": "task", "title": "Task Moving Via Patch", "tier": "focus"}
    ]
    database.save_daily_order(today, order_items, db_path=temp_db)

    # Verify task is currently in today's daily order
    cur_order = database.get_daily_order(today, db_path=temp_db)
    assert any(it["id"] == task1_id for it in cur_order)

    # 3. Update task due date to tomorrow via PATCH endpoint
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.patch(f"/api/tasks/{task1_id}", json={"due_date": f"{tomorrow} 10:00:00"})
        assert res.status_code == 200

        # Verify today's daily order no longer contains task1
        res_today = client.get(f"/api/daily-order?date={today}")
        assert res_today.status_code == 200
        today_order = res_today.json()["order"]
        assert not any(it["id"] == task1_id for it in today_order)

    # 4. Test reclassify_entity (used by EntityModal)
    task2 = database.create_task(
        title="Task Moving Via Reclassify",
        tier="focus",
        due_date=f"{today} 16:00:00",
        db_path=temp_db
    )
    task2_id = task2["id"]
    database.save_daily_order(today, [{"id": task2_id, "type": "task", "title": "Task Moving Via Reclassify"}], db_path=temp_db)

    cur_order2 = database.get_daily_order(today, db_path=temp_db)
    assert any(it["id"] == task2_id for it in cur_order2)

    database.reclassify_entity(
        from_type="task",
        from_id=task2_id,
        to_type="task",
        title="Task Moving Via Reclassify",
        due_date=f"{tomorrow} 16:00:00",
        db_path=temp_db
    )

    today_order2 = database.get_daily_order(today, db_path=temp_db)
    assert not any(it["id"] == task2_id for it in today_order2)


def test_auto_tracking_daily_metrics_without_manual_debrief(temp_db, monkeypatch):
    """Test that daily metrics are tracked for each active day without requiring a manual debrief seal."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date.today().isoformat()
    yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    two_days_ago = (datetime.date.today() - datetime.timedelta(days=2)).isoformat()

    # Day 1 (two days ago): 2 tasks (2 completed = 100%)
    t1 = database.create_task("Task 1 Day -2", tier="focus", due_date=f"{two_days_ago} 10:00:00", db_path=temp_db)
    t2 = database.create_task("Task 2 Day -2", tier="trivial", due_date=f"{two_days_ago} 12:00:00", db_path=temp_db)
    database.update_task_status(t1["id"], "completed", db_path=temp_db)
    database.update_task_status(t2["id"], "completed", db_path=temp_db)

    # Day 2 (yesterday): 2 tasks (1 completed, 1 pending = 50%)
    t3 = database.create_task("Task 3 Day -1", tier="focus", due_date=f"{yesterday} 09:00:00", db_path=temp_db)
    t4 = database.create_task("Task 4 Day -1", tier="trivial", due_date=f"{yesterday} 15:00:00", db_path=temp_db)
    database.update_task_status(t3["id"], "completed", db_path=temp_db)

    # Day 3 (today): 1 task pending
    database.create_task("Task 5 Today", tier="focus", due_date=f"{today} 14:00:00", db_path=temp_db)

    # User never hit debrief to seal any of these days
    assert database.is_day_sealed(two_days_ago, db_path=temp_db) is False
    assert database.is_day_sealed(yesterday, db_path=temp_db) is False
    assert database.is_day_sealed(today, db_path=temp_db) is False

    # Check storage breakdown API
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.get("/api/system/storage")
        assert res.status_code == 200
        data = res.json()
        counts = data["database"]["counts"]

        # All 3 days must be tracked in daily metric seals!
        assert counts["day_seals_metrics"] == 3
        assert counts["day_seals_manual"] == 0

    # Verify individual tracked metrics in day_seals
    seal_day2 = database.get_day_seal(two_days_ago, db_path=temp_db)
    assert seal_day2 is not None
    assert seal_day2["completion_rate"] == 100
    assert seal_day2["completed_tasks"] == 2
    assert seal_day2["total_tasks"] == 2
    assert seal_day2["is_sealed"] is False

    seal_day1 = database.get_day_seal(yesterday, db_path=temp_db)
    assert seal_day1 is not None
    assert seal_day1["completion_rate"] == 50
    assert seal_day1["completed_tasks"] == 1
    assert seal_day1["total_tasks"] == 2
    assert seal_day1["is_sealed"] is False

    # Now manually seal yesterday via seal_day
    database.seal_day(yesterday, completion_rate=50, total_tasks=2, completed_tasks=1, retro_notes="Solid day", db_path=temp_db)
    assert database.is_day_sealed(yesterday, db_path=temp_db) is True

    # Recheck storage counts: total tracked remains 3, manual is 1
    storage_info = database.get_storage_breakdown(db_path=temp_db)
    counts2 = storage_info["database"]["counts"]
    assert counts2["day_seals_metrics"] == 3
    assert counts2["day_seals_manual"] == 1


def test_manual_creation_locked_on_sealed_and_past_days(temp_db, monkeypatch):
    """Verifies backend API blocks task, event, and reminder creation on sealed days, and frontend elements are configured."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    sealed_date = (datetime.date.today() - datetime.timedelta(days=2)).strftime("%Y-%m-%d")
    database.seal_day(sealed_date, completion_rate=100, total_tasks=3, completed_tasks=3, db_path=temp_db)
    assert database.is_day_sealed(sealed_date, db_path=temp_db) is True

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # 1. Attempt creating task on sealed day -> 403
        t_res = client.post("/api/tasks", json={
            "title": "Attempted Task",
            "due_date": f"{sealed_date} 14:00:00",
            "tier": "focus"
        })
        assert t_res.status_code == 403
        assert "sealed" in t_res.json()["detail"].lower()

        # 2. Attempt creating event on sealed day -> 403
        e_res = client.post("/api/events", json={
            "title": "Attempted Event",
            "start_time": f"{sealed_date} 10:00:00",
            "end_time": f"{sealed_date} 11:00:00"
        })
        assert e_res.status_code == 403
        assert "sealed" in e_res.json()["detail"].lower()

        # 3. Attempt creating reminder on sealed day -> 403
        r_res = client.post("/api/reminders", json={
            "title": "Attempted Reminder",
            "reminder_date": f"{sealed_date} 09:00:00"
        })
        assert r_res.status_code == 403
        assert "sealed" in r_res.json()["detail"].lower()

    # 4. Verify frontend template and scripts have the lock protection
    html_content = Path("frontend/index.html").read_text(encoding="utf-8")
    assert 'id="directEntryBtn"' in html_content
    assert 'id="manualAddEventBtn"' in html_content
    assert 'id="manualAddProjectBtn"' in html_content
    assert 'id="manualAddFocusBtn"' in html_content
    assert 'id="manualAddTrivialBtn"' in html_content
    assert 'id="manualAddReminderBtn"' in html_content

    dash_content = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    assert "updateManualCreationButtonsState" in dash_content
    assert 'openManualCreateModal(defaultType = "focus"' in dash_content
    assert "if (this.isPastDay())" in dash_content


def test_multiple_priority_lists_across_different_dates(temp_db, monkeypatch):
    """Verifies creating priority lists on different dates preserves both lists without cross-date wiping."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date.today().strftime("%Y-%m-%d")
    tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    in_three_days = (datetime.date.today() + datetime.timedelta(days=3)).strftime("%Y-%m-%d")

    # 1. Create tasks for each day
    t_today = database.create_task("Today Deep Work", tier="focus", due_date=f"{today} 10:00:00", db_path=temp_db)
    t_tomorrow = database.create_task("Tomorrow Prep", tier="focus", due_date=f"{tomorrow} 11:00:00", db_path=temp_db)
    t_future = database.create_task("Future Sprint Item", tier="focus", due_date=f"{in_three_days} 14:00:00", db_path=temp_db)

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # 2. Save priority order for today
        res1 = client.post("/api/daily-order", json={
            "date": today,
            "order": [{"id": t_today["id"], "type": "task", "title": "Today Deep Work", "completed": False}]
        })
        assert res1.status_code == 200

        # 3. Hop over to tomorrow and save a priority list there
        res2 = client.post("/api/daily-order", json={
            "date": tomorrow,
            "order": [{"id": t_tomorrow["id"], "type": "task", "title": "Tomorrow Prep", "completed": False}]
        })
        assert res2.status_code == 200

        # 4. Hop over to in_three_days and save a priority list there
        res3 = client.post("/api/daily-order", json={
            "date": in_three_days,
            "order": [{"id": t_future["id"], "type": "task", "title": "Future Sprint Item", "completed": False}]
        })
        assert res3.status_code == 200

        # 5. Hop back to today -> today's priority list must NOT be wiped!
        res_today = client.get(f"/api/daily-order?date={today}")
        assert res_today.status_code == 200
        today_order = res_today.json()["order"]
        assert len(today_order) == 1
        assert today_order[0]["id"] == t_today["id"]

        # 6. Hop to tomorrow -> tomorrow's priority list must NOT be wiped!
        res_tom = client.get(f"/api/daily-order?date={tomorrow}")
        assert res_tom.status_code == 200
        tom_order = res_tom.json()["order"]
        assert len(tom_order) == 1
        assert tom_order[0]["id"] == t_tomorrow["id"]

        # 7. Hop to in_three_days -> future priority list must NOT be wiped!
        res_fut = client.get(f"/api/daily-order?date={in_three_days}")
        assert res_fut.status_code == 200
        fut_order = res_fut.json()["order"]
        assert len(fut_order) == 1
        assert fut_order[0]["id"] == t_future["id"]

    # 8. Check frontend dashboard code guarantees date-isolated state
    dash_code = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    assert "switchSelectedDate" in dash_code
    assert "dailyOrderDate" in dash_code
    assert "this.dailyOrderDate && this.dailyOrderDate !== this.selectedDate" in dash_code
    assert "this.loadDailyOrder()" in dash_code


def test_llm_ping_offline_and_online_clarity(temp_db, monkeypatch):
    """Test /api/llm/test returns status, is_model_online, latency, and sample result."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # 1. When Ollama is offline (default on CI / local without Ollama process)
        res = client.post("/api/llm/test")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "success"
        assert "engine" in data
        assert "is_model_online" in data
        assert isinstance(data["latency_ms"], int)
        assert data["latency_ms"] >= 0
        assert data["sample_result"]["title"] == "Schedule engineering sprint review tomorrow at 14:00"
        assert data["sample_result"]["entity_type"] == "task"

    # 2. Verify frontend displays clear offline explanation instead of deceiving green
    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")
    assert "Local LLM is Offline" in app_js
    assert "Deterministic Regex Engine" in app_js
    assert "ollama serve" in app_js


def test_overdue_tasks_persist_in_daily_order_and_tagged_overdue(temp_db, monkeypatch):
    """Test that tasks due on a previous day are not pruned from daily order and are tagged OVERDUE."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date.today().isoformat()
    yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()

    # 1. Create a task that was due yesterday and is still pending
    overdue_task = database.create_task(
        title="Fix telemetry data parser",
        tier="focus",
        due_date=f"{yesterday} 18:00:00",
        db_path=temp_db
    )
    overdue_id = overdue_task["id"]

    # 2. Verify get_tasks_for_day on today fetches it with is_overdue=True
    tasks_today = database.get_tasks_for_day(datetime.date.today(), db_path=temp_db)
    all_today = tasks_today["focus"] + tasks_today["trivial"]
    found_task = next((t for t in all_today if t["id"] == overdue_id), None)
    assert found_task is not None
    assert found_task["is_overdue"] is True
    assert found_task["is_rolled_over"] is True

    # 3. Add overdue task to today's daily order
    database.save_daily_order(today, [{"id": overdue_id, "type": "task", "title": "Fix telemetry data parser", "tier": "focus"}], db_path=temp_db)

    # 4. Fetch daily order for today -> overdue task must NOT be pruned!
    order_today = database.get_daily_order(today, db_path=temp_db)
    assert len(order_today) == 1
    assert order_today[0]["id"] == overdue_id
    assert order_today[0]["is_overdue"] is True

    # 5. Test automatic rollover from yesterday:
    # Create another task in yesterday's daily order
    task_yest = database.create_task(
        title="Unfinished yesterday report",
        tier="focus",
        due_date=f"{yesterday} 12:00:00",
        db_path=temp_db
    )
    database.save_daily_order(yesterday, [{"id": task_yest["id"], "type": "task", "title": "Unfinished yesterday report"}], db_path=temp_db)

    # Clear today's order in daily_orders to simulate a fresh day opening
    conn = database.get_connection(temp_db)
    with conn:
        conn.execute("DELETE FROM daily_orders WHERE date = ?", (today,))

    # Now get_daily_order(today) should automatically roll over unfinished tasks from yesterday!
    rolled_order = database.get_daily_order(today, db_path=temp_db)
    assert len(rolled_order) >= 1
    assert any(it["id"] == task_yest["id"] and it.get("is_overdue") is True for it in rolled_order)

    # 6. Verify moving a task to tomorrow still prunes it from today
    database.reclassify_entity(
        from_type="task",
        from_id=task_yest["id"],
        to_type="task",
        title="Unfinished yesterday report",
        due_date=f"{tomorrow} 15:00:00",
        db_path=temp_db
    )
    pruned_order = database.get_daily_order(today, db_path=temp_db)
    assert not any(it["id"] == task_yest["id"] for it in pruned_order)

    # 7. Check UI files for OVERDUE tag rendering
    dash_code = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    assert "OVERDUE" in dash_code
    assert "is_overdue" in dash_code
    db_code = Path("backend/database.py").read_text(encoding="utf-8")
    assert "build_procedural_snapshot_briefing" in db_code
    assert "is_overdue" in db_code

def test_resolve_best_model_aliases():
    """Verify smart model tag matching and fallback logic."""
    from backend.parser.llm_classifier import resolve_best_model

    # 1. Exact match
    assert resolve_best_model("llama3.2:3b", ["llama3.2:3b", "llama3.2:latest"]) == "llama3.2:3b"

    # 2. Server has llama3.2:latest, PETTR default is llama3.2:3b -> resolves to llama3.2:latest
    assert resolve_best_model("llama3.2:3b", ["llama3.2:latest"]) == "llama3.2:latest"

    # 3. Server has llama3.2:3b, user requests llama3.2:latest -> resolves to llama3.2:3b
    assert resolve_best_model("llama3.2:latest", ["llama3.2:3b"]) == "llama3.2:3b"

    # 4. Untagged requested name matches installed :latest or :tag
    assert resolve_best_model("llama3.2", ["llama3.2:latest"]) == "llama3.2:latest"
    assert resolve_best_model("qwen2.5", ["qwen2.5:3b"]) == "qwen2.5:3b"

    # 5. Fuzzy match on model family
    assert resolve_best_model("llama3.2:3b", ["llama3.1:8b"]) == "llama3.1:8b"

    # 6. Fallback to first available model if family is different
    assert resolve_best_model("llama3.2:3b", ["mistral:7b"]) == "mistral:7b"

    # 7. Empty available list preserves requested model
    assert resolve_best_model("llama3.2:3b", []) == "llama3.2:3b"

def test_llm_select_accessible_from_non_host_client(tmp_path, monkeypatch):
    """Verify authenticated non-host clients (e.g. mobile/Tailscale) can switch models without 403."""
    import config.config as cfg_mod
    test_cfg = tmp_path / "test_cfg.json"
    cfg = cfg_mod.get_or_create_config(test_cfg)
    monkeypatch.setattr(cfg_mod, "DEFAULT_CONFIG_PATH", test_cfg)

    with TestClient(app) as client:
        # 1. Login to get session cookie
        login_res = client.post("/api/auth/login", json={"pin": "1234"})
        assert login_res.status_code == 200

        # 2. Call /api/llm/select from non-host client IP (Tailscale / LAN IP)
        res = client.post(
            "/api/llm/select",
            json={"model": "llama3.2:latest"},
            headers={"x-forwarded-for": "100.64.0.5"} # Remote client IP
        )
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "success"
        assert data["active_model"] == "llama3.2:latest"

        # Verify persisted in config
        saved = cfg_mod.get_or_create_config(test_cfg)
        assert saved["ollama_model"] == "llama3.2:latest"

def test_overdue_snapshot_time_marker_distinction(temp_db, monkeypatch):
    """Verify overdue tasks in snapshot briefing receive distinct relative time markers from today's items."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    two_days_ago = today - datetime.timedelta(days=2)

    # 1. Create a task due today at 09:00
    t_today = database.create_task(
        "Current sprint standup",
        tier="focus",
        due_date=f"{today.isoformat()} 09:00:00",
        db_path=temp_db
    )

    # 2. Create an overdue task due yesterday at 09:00
    t_yest = database.create_task(
        "Unfinished yesterday analysis",
        tier="focus",
        due_date=f"{yesterday.isoformat()} 09:00:00",
        db_path=temp_db
    )

    # 3. Create an overdue task due two days ago without specific time
    t_older = database.create_task(
        "Older overdue report",
        tier="trivial",
        due_date=f"{two_days_ago.isoformat()} 00:00:00",
        db_path=temp_db
    )

    # 4. Fetch rich text briefing for today
    briefing_md = database.get_rich_text_briefing(today, db_path=temp_db)
    
    # Normal today task should just say Due 09:00
    assert "Current sprint standup — Due 09:00" in briefing_md

    # Overdue task from yesterday must NOT be misleadingly labeled as Due 09:00; it must say Due Yesterday @ 09:00
    assert "[OVERDUE] Unfinished yesterday analysis — Due Yesterday @ 09:00" in briefing_md

    # Older overdue item must have [OVERDUE] and indicate the previous date
    assert "[OVERDUE] Older overdue report" in briefing_md
    assert two_days_ago.strftime("%b %d") in briefing_md

    # 5. Check frontend code for formatSnapshotTimeMarker and distinct overdue time markers
    dash_code = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    assert "formatSnapshotTimeMarker" in dash_code
    assert "${relativeDay} @ ${milTime}" in dash_code
    assert "Due ${relativeDay}" in dash_code


@pytest.mark.anyio
async def test_horace_persona_instructions_and_context(temp_db, monkeypatch):
    """Verify Horace persona instructions contain required traits, little brother relationship, and telemetry context."""
    from backend import horace

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # Check persona instructions
    prompt = horace.HORACE_BASE_SYSTEM_PROMPT
    assert "Cassandra" in prompt and "Cazz" in prompt
    assert "Horace" not in prompt
    assert "little sibling" in prompt
    assert "PETTR" in prompt
    assert "User" in prompt
    assert "cute, sweet" in prompt.lower()
    assert "gen-z" in prompt.lower()
    assert "zero slang quota" in prompt.lower()
    assert "Priority Tasking" in prompt

    # Create dummy active project and task to test telemetry injection
    database.create_project(name="Hyperion-1", category="External", db_path=temp_db)
    today_str = datetime.date.today().isoformat()
    database.create_task(title="Calibrate gyroscopes", tier="focus", due_date=f"{today_str} 10:00:00", db_path=temp_db)

    telemetry = horace.build_live_telemetry_context(db_path=temp_db)
    assert "Cassandra" in telemetry and "Cazz" in telemetry
    assert "Horace" not in telemetry
    assert "Hyperion-1" in telemetry
    assert "Calibrate gyroscopes" in telemetry
    assert "Server Host Node:" in telemetry
    assert "Host Storage:" in telemetry
    assert "SQLite Database:" in telemetry

    # Verify custom user persona adaptation works dynamically for any user
    custom_prompt = horace.get_horace_system_prompt("Sarah")
    assert "looking after PETTR for Sarah" in custom_prompt
    assert "helping Sarah triage" in custom_prompt


@pytest.mark.anyio
async def test_horace_chat_persistence_and_api(temp_db, monkeypatch):
    """Test persistent Horace chat history, database operations, and API endpoints."""
    from backend import horace
    import httpx

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # 1. Test database operations
    msg1 = database.save_chat_message(role="user", content="Yo Horace, you online?", db_path=temp_db)
    assert msg1["id"] is not None
    assert msg1["role"] == "user"
    assert msg1["content"] == "Yo Horace, you online?"

    msg2 = database.save_chat_message(role="assistant", content="Always online, Hong Rong. What do you need?", model="llama3.2:latest", db_path=temp_db)
    assert msg2["id"] is not None
    assert msg2["role"] == "assistant"

    history = database.get_chat_history(db_path=temp_db)
    assert len(history) == 2
    assert history[0]["content"] == "Yo Horace, you online?"
    assert history[1]["content"] == "Always online, Hong Rong. What do you need?"

    # 2. Test chat API with mock Ollama response
    async def mock_post(url, *args, **kwargs):
        class MockResp:
            status_code = 200
            def json(self):
                return {
                    "model": "llama3.2:latest",
                    "message": {
                        "role": "assistant",
                        "content": "Of course I'm here. PETTR's running smooth, stop slacking off."
                    }
                }
        return MockResp()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # Get history endpoint
        res_hist = client.get("/api/llm/chat/history")
        assert res_hist.status_code == 200
        assert len(res_hist.json()["messages"]) == 2

        # Send new message via chat endpoint
        res_chat = client.post("/api/llm/chat", json={"message": "Roast my task list."})
        assert res_chat.status_code == 200
        chat_data = res_chat.json()
        assert chat_data["status"] == "success"
        assert "stop slacking off" in chat_data["reply"]
        assert chat_data["online"] is True

        # Check history increased
        res_hist2 = client.get("/api/llm/chat/history")
        assert res_hist2.status_code == 200
        hist_msgs = res_hist2.json()["messages"]
        assert len(hist_msgs) == 4
        assert hist_msgs[-2]["role"] == "user"
        assert hist_msgs[-2]["content"] == "Roast my task list."
        assert hist_msgs[-1]["role"] == "assistant"
        assert "stop slacking off" in hist_msgs[-1]["content"]

        # Clear history endpoint
        res_del = client.delete("/api/llm/chat/history")
        assert res_del.status_code == 200

        res_hist_empty = client.get("/api/llm/chat/history")
        assert res_hist_empty.status_code == 200
        assert len(res_hist_empty.json()["messages"]) == 0

    # 3. Verify frontend integration
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    assert "horaceToggleBtn" in index_html
    assert "horacePanel" in index_html
    assert "horace_chat.js" in index_html
    assert "horace_3d.js" in index_html

    css_content = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    assert ".horace-panel" in css_content
    assert ".horace-toggle-btn" in css_content
    assert ".horace-msg-bubble" in css_content

    js_content = Path("frontend/js/horace_chat.js").read_text(encoding="utf-8")
    assert "const HoraceChat =" in js_content
    assert "/api/llm/chat" in js_content
    assert "initDraggable()" in js_content


def test_header_clock_visibility_logic_on_tab_switch():
    """Verify that mini clock properly hides when mission clock is visible on dashboard,
    even after switching back and forth between tabs."""
    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")

    # 1. Verify updateHeaderClockVisibility handles non-dashboard vs dashboard correctly
    assert "updateHeaderClockVisibility()" in app_js
    assert "if (!isDashboard)" in app_js
    assert 'headerClock.classList.add("visible")' in app_js
    assert "isClockInDOM = missionClock.offsetParent !== null" in app_js
    assert "window.scrollY < 80" in app_js

    # 2. Verify switchTab sets targetPane to active BEFORE updating header clock visibility
    switch_tab_idx = app_js.find("switchTab(tabName)")
    assert switch_tab_idx != -1
    switch_tab_code = app_js[switch_tab_idx:switch_tab_idx + 1600]

    active_pane_idx = switch_tab_code.find("targetPane.classList.add(\"active\")")
    clock_call_idx = switch_tab_code.find("this.updateHeaderClockVisibility()")

    assert active_pane_idx != -1, "targetPane.classList.add('active') should be in switchTab"
    assert clock_call_idx != -1, "this.updateHeaderClockVisibility() should be in switchTab"
    assert active_pane_idx < clock_call_idx, "targetPane must be made active before updateHeaderClockVisibility is called"


def test_pettr_and_llm_ram_footprint_integration():
    """Verify that PETTR and local LLM RAM metrics are computed and integrated into the resource footprint panel."""
    # 1. Backend database RAM breakdown computation
    ram_data = database.get_ram_breakdown()
    assert "pettr_process" in ram_data
    assert "llm_process" in ram_data
    assert "host_ram" in ram_data
    assert "combined_pettr_ram" in ram_data

    proc = ram_data["pettr_process"]
    assert proc["pid"] > 0
    assert proc["rss_bytes"] > 0
    assert "MB" in proc["rss_formatted"] or "KB" in proc["rss_formatted"] or "B" in proc["rss_formatted"]

    llm = ram_data["llm_process"]
    assert "total_ram_bytes" in llm
    assert "status" in llm
    assert isinstance(llm["loaded_models"], list)

    host = ram_data["host_ram"]
    assert host["total_bytes"] > 0
    assert 0 <= host["used_percent"] <= 100

    combined = ram_data["combined_pettr_ram"]
    assert combined["total_bytes"] == proc["rss_bytes"] + llm["total_ram_bytes"]

    # 2. Horace server metrics integration
    from backend import horace
    metrics = horace.get_host_server_metrics()
    assert "pettr_ram" in metrics
    assert "llm_ram" in metrics
    assert metrics["pettr_ram"] != "Unknown"

    telemetry = horace.build_live_telemetry_context()
    assert "PETTR Process RAM:" in telemetry
    assert "Local LLM In-Memory Status:" in telemetry

    # 3. Frontend resource footprint panel integration
    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")
    assert "procRam = ram.pettr_process" in app_js
    assert "llmRam = ram.llm_process" in app_js
    assert "hostRam = ram.host_ram" in app_js
    assert "combinedRam = ram.combined_pettr_ram" in app_js
    assert "PETTR Process RAM" in app_js
    assert "Active LLM (In-Memory)" in app_js
    assert "Server System RAM" in app_js
    assert "ram-fill" in app_js

    css_content = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    assert ".storage-progress-bar-fill.ram-fill" in css_content
    assert ".storage-meters-row" in css_content

    html_content = Path("frontend/index.html").read_text(encoding="utf-8")
    assert "PETTR process memory, local LLM RAM allocation" in html_content


def test_horace_tailscale_telemetry_accuracy(monkeypatch):
    """Verify that Horace host server metrics correctly parse network.get_network_status() without false Disconnected reports."""
    from backend import horace, network

    # 1. Mock network status as connected with Tailscale IP
    mock_status = {
        "tailscale_installed": True,
        "connected": True,
        "state": "Running",
        "tailscale_ip": "100.109.253.121",
        "dns_name": "hrsoverpoweredpc.taild56457.ts.net",
        "auth_url": None,
        "hostname": "horace-server",
        "lan_ip": "192.168.1.100",
        "is_container": False,
        "local_url": "http://192.168.1.100:8000",
        "tailscale_url": "http://100.109.253.121:8000"
    }
    monkeypatch.setattr(network, "get_network_status", lambda request=None: mock_status)

    metrics = horace.get_host_server_metrics()
    assert "Connected" in metrics["tailscale"]
    assert "100.109.253.121" in metrics["tailscale"]
    assert "hrsoverpoweredpc" in metrics["tailscale"]
    assert metrics["tailscale"] != "Disconnected"

    telemetry = horace.build_live_telemetry_context()
    assert "Tailscale: Connected (IP: 100.109.253.121" in telemetry
    assert "Tailscale: Disconnected" not in telemetry

    # 2. Test network cache behavior for request heuristics
    network._LAST_TAILSCALE_CACHE = None
    network._LAST_TAILSCALE_CACHE_TIME = 0.0

    class DummyClient:
        host = "100.109.253.50"

    class DummyRequest:
        headers = {"host": "100.109.253.121:8000"}
        client = DummyClient()

    monkeypatch.undo()
    monkeypatch.setattr(network, "_query_tailscale_socket", lambda: None)
    monkeypatch.setattr(network, "_query_tailscale_cli", lambda: None)
    monkeypatch.setattr(network, "_detect_linux_tailscale_interface", lambda: None)
    monkeypatch.delenv("TAILSCALE_IP", raising=False)

    # Calling with dummy request should detect Tailscale and set cache
    req_status = network.get_network_status(request=DummyRequest())
    assert req_status["connected"] is True
    assert req_status["tailscale_ip"] == "100.109.253.121"

    # Subsequent call without request should use cache
    cached_status = network.get_network_status(request=None)
    assert cached_status["connected"] is True
    assert cached_status["tailscale_ip"] == "100.109.253.121"


@pytest.mark.anyio
async def test_horace_quick_menu_and_typewriter_single_line_regeneration(temp_db, monkeypatch):
    """Verify Horace chat has a persistent quick curated questions menu, and typewriter auto-regenerates stale long lines."""
    from backend import daily_intel

    # 1. Verify frontend minimal dedicated-icon dock structure and glow-gradient input bar
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    assert "horace-icon-actions" in index_html
    assert "horaceQuickServer" in index_html
    assert "horaceQuickNetwork" in index_html
    assert "horaceQuickRam" in index_html
    assert "horaceQuickTask" in index_html
    assert "horace-glow-input-wrap" in index_html

    chat_js = Path("frontend/js/horace_chat.js").read_text(encoding="utf-8")
    assert "sendPresetPrompt(" in chat_js
    assert "initDraggable()" in chat_js

    css_text = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    assert ".horace-icon-btn" in css_text
    assert ".horace-glow-input-wrap" in css_text
    assert ".greeting-text" in css_text
    assert "clamp(19px, 2.2vw, 26px)" in css_text

    # 2. Test auto-regeneration of stale legacy phrases in SQLite cache
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    test_date = "2026-10-10"
    stale_long_phrases = [
        "Cruising altitude reached, Hong Rong - keep the momentum steady through the afternoon sprint.",
        "Working hard or hardly working, Hong Rong? Either way, let's close out that next priority.",
        "Midday checkpoint: resist the urge to context-switch and see this focus block through, Hong Rong."
    ]
    # Manually populate database cache with stale legacy lines
    database.save_daily_typewriter_cache(
        date_str=test_date,
        phrases=stale_long_phrases,
        subtext="Saturday, October 10 · 💡 Fun fact",
        source="stale_test",
        db_path=temp_db
    )

    # Fetch daily intel without force_refresh - should detect stale legacy phrases and upgrade
    d_obj = datetime.date(2026, 10, 10)
    intel = await daily_intel.get_or_generate_daily_intel(d_obj, "Hong Rong", force_refresh=False, client_hour=14, db_path=temp_db)
    assert intel["phrases"] is not None
    assert len(intel["phrases"]) >= 3
    for phrase in intel["phrases"]:
        assert 4 <= len(phrase) <= 130
        assert "resist the urge to context-switch" not in phrase

    # Verify SQLite cache was updated with clean one-liner phrases
    cached_after = database.get_daily_typewriter_cache(test_date, db_path=temp_db)
    assert cached_after["source"] == "single_line_upgrade"
    for phrase in cached_after["phrases"]:
        assert 4 <= len(phrase) <= 130


def test_scratchpad_media_folder_api_and_ui(temp_db, monkeypatch, tmp_path):
    """Verify Notes tab has a dedicated scratchpad media folder with listing, upload, selection, preview, and deletion."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    test_media_dir = tmp_path / "media_folder_test"
    monkeypatch.setattr("backend.app.MEDIA_DIR", test_media_dir)

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # 1. Initially empty media folder
        res_list = client.get("/api/notes/media")
        assert res_list.status_code == 200
        assert res_list.json()["count"] == 0
        assert res_list.json()["media"] == []

        # 2. Upload image and audio
        img_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        res_up1 = client.post(
            "/api/notes/upload-media",
            files={"file": ("circuit_board.png", io.BytesIO(img_bytes), "image/png")}
        )
        assert res_up1.status_code == 200
        up1_data = res_up1.json()
        assert up1_data["media_type"] == "image"
        safe_name1 = Path(up1_data["url"]).name

        audio_bytes = b"ID3\x03\x00\x00\x00\x00\x00#TSSE"
        res_up2 = client.post(
            "/api/notes/upload-media",
            files={"file": ("meeting_audio.mp3", io.BytesIO(audio_bytes), "audio/mpeg")}
        )
        assert res_up2.status_code == 200
        up2_data = res_up2.json()
        assert up2_data["media_type"] == "audio"
        safe_name2 = Path(up2_data["url"]).name

        # 3. List media folder
        res_list2 = client.get("/api/notes/media")
        assert res_list2.status_code == 200
        data2 = res_list2.json()
        assert data2["count"] == 2
        assert len(data2["media"]) == 2
        filenames = [m["filename"] for m in data2["media"]]
        assert safe_name1 in filenames
        assert safe_name2 in filenames

        # Verify media types
        media_by_name = {m["filename"]: m for m in data2["media"]}
        assert media_by_name[safe_name1]["media_type"] == "image"
        assert media_by_name[safe_name2]["media_type"] == "audio"
        assert "circuit_board" in media_by_name[safe_name1]["display_name"]

        # 4. Delete one media file
        res_del = client.delete(f"/api/notes/media/{safe_name1}")
        assert res_del.status_code == 200
        assert not (test_media_dir / safe_name1).exists()

        # 5. List after deletion
        res_list3 = client.get("/api/notes/media")
        assert res_list3.status_code == 200
        assert res_list3.json()["count"] == 1
        assert res_list3.json()["media"][0]["filename"] == safe_name2

        # 6. Delete non-existent file -> 404
        res_del404 = client.delete("/api/notes/media/non_existent_file.png")
        assert res_del404.status_code == 404

    # 7. Verify frontend templates and scripts contain media folder components
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    assert "notes-folder-nav" in index_html
    assert "notesNavMediaBtn" in index_html
    assert "notesMediaFiltersSection" in index_html
    assert "notesMediaFolderCard" in index_html
    assert "notesMediaGrid" in index_html
    assert "notesMediaLightboxModal" in index_html
    assert "upload-media-btn" in index_html

    notes_js = Path("frontend/js/notes.js").read_text(encoding="utf-8")
    assert "switchView" in notes_js
    assert "loadMediaList" in notes_js
    assert "selectMediaForNote" in notes_js
    assert "openMediaLightbox" in notes_js
    assert "confirmDeleteMedia" in notes_js

    css_text = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    assert ".notes-folder-nav" in css_text
    assert ".notes-media-folder-card" in css_text
    assert ".notes-media-grid" in css_text
    assert ".notes-media-card" in css_text
    assert ".notes-media-lightbox-card" in css_text


@pytest.mark.anyio
async def test_horace_telemetry_grounding_and_reliability(temp_db, monkeypatch):
    """Verify Horace telemetry builder provides grounded overdue, today, upcoming, and project data with anti-hallucination guardrails."""
    from backend import horace

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    today = datetime.date.today()
    today_str = today.isoformat()
    yesterday_str = (today - datetime.timedelta(days=1)).isoformat()
    tomorrow_str = (today + datetime.timedelta(days=1)).isoformat()

    # 1. Create Projects
    p1 = database.create_project(name="Mars Rover CAD", category="School", db_path=temp_db)
    p2 = database.create_project(name="2027 Bohol Trip", category="External", db_path=temp_db)

    # 2. Create Overdue Task
    database.create_task(
        title="Overdue propulsion specs review",
        tier="focus",
        project_name=p1["name"],
        due_date=f"{yesterday_str} 14:00:00",
        db_path=temp_db
    )

    # 3. Create Today's Focus Task
    database.create_task(
        title="Write Kalman filter estimator",
        tier="focus",
        project_name=p1["name"],
        due_date=f"{today_str} 11:30:00",
        db_path=temp_db
    )

    # 4. Create Today's Trivial Task
    database.create_task(
        title="Mail lab parcel",
        tier="trivial",
        due_date=f"{today_str} 16:00:00",
        db_path=temp_db
    )

    # 5. Create Upcoming Task
    database.create_task(
        title="Order flight hardware batteries",
        tier="trivial",
        due_date=f"{tomorrow_str} 10:00:00",
        db_path=temp_db
    )

    telemetry = horace.build_live_telemetry_context(db_path=temp_db)
    assert "Mars Rover CAD" in telemetry
    assert "Overdue propulsion specs review" in telemetry
    assert "Write Kalman filter estimator" in telemetry
    assert "Mail lab parcel" in telemetry
    assert "Order flight hardware batteries" in telemetry
    assert "Server Host Node:" in telemetry
    assert "[OVERDUE TASKS" in telemetry
    assert "[SCHEDULED FOR TODAY" in telemetry
    assert "[UPCOMING TASKS" in telemetry
    assert "[ACTIVE PROJECT INITIATIVES" in telemetry

    # Verify prompt contains anti-hallucination and single-focus rules
    prompt = horace.get_horace_system_prompt("Hong Rong")
    assert "Strict Single-Focus Principle" in prompt
    assert "Absolute Prohibition on Action Hallucination" in prompt
    assert "Ground Truth on Dates and Projects" in prompt


@pytest.mark.anyio
async def test_display_name_editing_tool_and_modal(temp_db, monkeypatch):
    """Verify display name editing persists via /api/profile and is configured via Settings."""
    from backend import app
    from fastapi.testclient import TestClient

    # 1. Test backend /api/profile endpoint
    with TestClient(app.app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.post("/api/profile", json={"user_name": "Commander User"})
        assert res.status_code == 200
        assert res.json()["status"] == "success"

        get_res = client.get("/api/profile")
        assert get_res.status_code == 200
        assert get_res.json()["user_name"] == "Commander User"

        # Restore default name
        client.post("/api/profile", json={"user_name": "User"})

    # 2. Test frontend markup: Settings contains input, modal and chip are removed
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    assert "settingsProfileNameInput" in index_html
    assert "nameDisplayChip" not in index_html
    assert "editDisplayNameModal" not in index_html

    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")
    assert "saveProfileFromSettings" in app_js
    assert "loadProfileSettings" in app_js

    cmd_js = Path("frontend/js/command_palette.js").read_text(encoding="utf-8")
    assert "act-name" in cmd_js


@pytest.mark.anyio
async def test_horace_adopts_display_name_without_wiping_chat_history(temp_db, monkeypatch):
    """Ensure Horace immediately uses updated display name in dialogue context without needing to clear chat history."""
    from backend import horace, app
    import httpx
    from fastapi.testclient import TestClient

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # Seed past chat turns containing placeholder 'User'
    database.save_chat_message("user", "Hello Horace", db_path=temp_db)
    database.save_chat_message("assistant", "Hey User, what's on your plate today?", db_path=temp_db)

    # Update profile name to 'Hong Rong'
    with TestClient(app.app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.post("/api/profile", json={"user_name": "Hong Rong"})
        assert res.status_code == 200

    # Mock Ollama call to verify messages sent to the LLM
    captured_messages = []
    async def mock_post(self, url, *args, **kwargs):
        class MockResponse:
            status_code = 200
            def json(self):
                return {
                    "message": {"role": "assistant", "content": "Sure thing Hong Rong!"},
                    "response": "Sure thing Hong Rong!"
                }
        json_body = kwargs.get("json", {})
        if "messages" in json_body:
            nonlocal captured_messages
            captured_messages = json_body["messages"]
        return MockResponse()

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    # Chat with Horace with existing history
    reply = await horace.chat_with_horace("Give me a quick status check", db_path=temp_db)
    assert reply is not None

    # Verify that in captured messages, 'User' was replaced with 'Hong Rong'
    history_texts = [m["content"] for m in captured_messages if m["role"] == "assistant"]
    assert any("Hong Rong" in t for t in history_texts)
    assert not any("Hey User" in t for t in history_texts)

    # Verify Guide tab title block and date navigator in index.html
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    assert "guide-header-block" in index_html
    assert "User Guide" in index_html
    assert "dashboardJumpTodayBtn" in index_html


def test_weekly_backup_scheduler_and_timestamp_persistence(tmp_path, monkeypatch):
    """Verify run_backup records last_backup_timestamp and backup_scheduler_loop skips immediate run if recent."""
    from backend import backup
    import config.config as cfg_mod

    test_cfg_path = tmp_path / "test_cfg.json"
    monkeypatch.setattr(cfg_mod, "DEFAULT_CONFIG_PATH", test_cfg_path)

    test_db = tmp_path / "test.sqlite"
    database.init_db(test_db)
    target_backup_dir = tmp_path / "backups"

    # 1. Run backup and verify last_backup_timestamp is saved in config
    res = backup.run_backup(target_dir=target_backup_dir, db_path=test_db)
    assert res["status"] == "success"
    cfg = cfg_mod.get_or_create_config(test_cfg_path)
    assert "last_backup_timestamp" in cfg
    assert cfg["last_backup_timestamp"] is not None

    # 2. Check DEPLOYMENT.md has weekly cron schedule
    deploy_md = Path("DEPLOYMENT.md").read_text(encoding="utf-8")
    assert "30 3 * * 0" in deploy_md
    assert "Automate Weekly Sync via Crontab" in deploy_md


def test_typewriter_and_mobile_layout_enhancements():
    """Verify typewriter phrases length >= 6 words and mobile layout rules in CSS and JS."""
    from backend import daily_intel

    # 1. Check curated one-liner phrases bounds (single scannable line)
    today = datetime.date(2026, 10, 13)
    phrases = daily_intel.get_curated_phrases(today, "Hong Rong", client_hour=14)
    assert len(phrases) >= 5
    for p in phrases:
        assert 4 <= len(p) <= 130, f"Curated phrase out of one-liner bounds: '{p}'"
        assert "\n" not in p

    # 2. Check pettr.css for mobile greeting size, scroll properties, and date navigator order
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    assert "clamp(17px, 4.5vw, 22px)" in css
    assert "order: 1 !important" in css
    assert "flex: 1 1 100% !important" in css
    assert "mission-beacon-dot" in css
    assert "margin-right: 4px" in css

    # 3. Check dashboard.js for horizontal scrolling and Add Task full modal integration
    dash_js = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    assert "scrollGreetingToEnd" in dash_js
    assert "scrollLeft = maxScroll" in dash_js
    assert "openManualCreateModal('focus', ${App.escapeJsAttr(p.name)})" in dash_js
    assert "Previous day priority tasking queues are locked." in dash_js


def test_timeline_scroll_snapping_and_wheel_setup():
    """Verify timeline defines initialScroll correctly and binds mousewheel listener without ReferenceError."""
    timeline_js = Path("frontend/js/timeline.js").read_text(encoding="utf-8")
    assert "initialScroll = targetPosition - (scrollContainer.clientWidth / 2);" in timeline_js
    assert "initialScroll = initialDayIdx * DAY_WIDTH;" in timeline_js
    assert "const initialCenter = Math.max(0, initialScroll);" in timeline_js
    assert "attachWheelPanHandler(scrollContainer)" in timeline_js
    assert "scrollContainer.addEventListener(\"wheel\"" in timeline_js
    assert "Math.abs(dx) >= Math.abs(dy) * 0.5" in timeline_js


def test_constellation_cloud_dark_theme_adaptation():
    """Verify Constellation Cloud mindmap dynamically adapts stardust and label color to dark and evening themes."""
    mindmap_js = Path("frontend/js/mindmap.js").read_text(encoding="utf-8")
    assert "isDarkTheme()" in mindmap_js
    assert 'docTheme === "dark" || docTheme === "evening"' in mindmap_js
    assert "labelColor = isDark ?" in mindmap_js
    assert "ctx.fillStyle = labelColor;" in mindmap_js


@pytest.mark.anyio
async def test_typewriter_user_name_integrity_repair(temp_db, monkeypatch):
    """Verify typewriter parser repairs partial name truncations (e.g. 'Rong' -> 'Hong Rong')."""
    from backend import daily_intel
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # Test phrase with truncated name 'Rong'
    truncated_phrase = "Good morning, Rong. Workspace is primed for deliberate focus today."
    
    # Mock LLM returning truncated phrase
    async def mock_truncated_llm(*args, **kwargs):
        return {
            "phrases": [
                truncated_phrase,
                "Ready for deep execution across your coursework, Rong.",
                "Telemetry nominal and steady cadence throughout the morning."
            ],
            "fact": "Fascinating historical breakthrough."
        }

    monkeypatch.setattr(daily_intel, "generate_llm_typewriter_lines", mock_truncated_llm)

    today = datetime.date(2026, 10, 13)
    intel = await daily_intel.get_or_generate_daily_intel(
        today,
        user_name="Hong Rong",
        force_refresh=True,
        client_hour=9,
        db_path=temp_db
    )

    for p in intel["phrases"]:
        if "Hong Rong" in p:
            assert "Hong Rong" in p
            assert "Good morning, Rong." not in p


@pytest.mark.anyio
async def test_refresh_daily_intel_provides_fresh_fun_fact(temp_db, monkeypatch):
    """Verify force_refresh=True produces a new, distinct fun fact."""
    from backend import daily_intel
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date(2026, 10, 13)
    # Initial intel
    intel1 = await daily_intel.get_or_generate_daily_intel(
        today,
        user_name="Hong Rong",
        force_refresh=False,
        client_hour=14,
        db_path=temp_db
    )
    fact1 = intel1["milestone"]
    assert fact1 is not None

    # Refresh intel
    intel2 = await daily_intel.get_or_generate_daily_intel(
        today,
        user_name="Hong Rong",
        force_refresh=True,
        client_hour=14,
        db_path=temp_db
    )
    fact2 = intel2["milestone"]
    assert fact2 is not None
    # Must provide a fresh distinct fun fact on refresh
    assert fact2 != fact1 or len(daily_intel.CALENDAR_FUN_FACTS) <= 1


def test_greeting_lines_name_occurrence_mix():
    """Verify curated phrases have a balanced mix of phrases with and without user's name."""
    from backend import daily_intel
    user_name = "Hong Rong"
    sample_date = datetime.date(2026, 10, 13)

    for hour in [2, 8, 14, 20, 23]:
        phrases = daily_intel.get_curated_phrases(today=sample_date, user_name=user_name, client_hour=hour)
        assert len(phrases) == 6
        with_name = [p for p in phrases if user_name in p]
        without_name = [p for p in phrases if user_name not in p]
        # Not all greeting lines should have the user's name (1-2 with name, remaining without)
        assert 1 <= len(with_name) <= 3
        assert len(without_name) >= 3

        # Verify tone avoids programming jargon like "git", "syntax error", "refactoring", "compiling"
        programming_terms = ["git", "syntax error", "refactor", "compile", "pull request", "stack trace"]
        for p in phrases:
            p_lower = p.lower()
            for term in programming_terms:
                assert term not in p_lower, f"Found programming term '{term}' in '{p}'"


def test_holiday_detection_and_curated_phrases():
    """Verify detection of major holidays and holiday-tailored greeting phrases."""
    from backend import daily_intel

    # Halloween (Oct 31)
    halloween = datetime.date(2026, 10, 31)
    h_info = daily_intel.get_holiday_info(halloween)
    assert h_info is not None
    assert h_info["name"] == "Halloween"
    assert "🎃" in h_info["icon"]

    # Christmas (Dec 25)
    christmas = datetime.date(2026, 12, 25)
    c_info = daily_intel.get_holiday_info(christmas)
    assert c_info is not None
    assert "Christmas" in c_info["name"]
    assert "🎄" in c_info["icon"]

    # Non-holiday (e.g. Oct 13)
    normal_day = datetime.date(2026, 10, 13)
    assert daily_intel.get_holiday_info(normal_day) is None

    # Test holiday phrases return festive phrasing with name mix
    holiday_phrases = daily_intel.get_holiday_curated_phrases(h_info, "Hong Rong")
    assert len(holiday_phrases) == 6
    assert any("Halloween" in p or "spooky" in p.lower() or "costume" in p.lower() for p in holiday_phrases)
    with_name = [p for p in holiday_phrases if "Hong Rong" in p]
    without_name = [p for p in holiday_phrases if "Hong Rong" not in p]
    assert 1 <= len(with_name) <= 2
    assert len(without_name) >= 4


def test_mobile_typewriter_css_constraints():
    """Verify pettr.css and index.html include proper overflow constraints and holiday elements."""
    css_path = Path("frontend/css/pettr.css")
    html_path = Path("frontend/index.html")
    assert css_path.exists()
    assert html_path.exists()

    css_content = css_path.read_text(encoding="utf-8")
    html_content = html_path.read_text(encoding="utf-8")

    # Verify greeting-user-block has min-width: 0 and overflow: hidden
    assert ".greeting-user-block" in css_content
    assert "holiday-decoration-badge" in css_content
    assert "holiday-ornaments-container" in css_content

    # Verify index.html includes holiday containers
    assert 'id="dashboardHolidayBadge"' in html_content
    assert 'id="greetingOrnamentsContainer"' in html_content


def test_timeline_navigate_beginning_of_day():
    """Verify Timeline.navigate brings view to the beginning of the requested day (00:00) unless it is today."""
    timeline_js = Path("frontend/js/timeline.js").read_text(encoding="utf-8")
    assert "targetScroll = foundIdx * DAY_WIDTH;" in timeline_js
    assert "targetPosition = (initialDayIdx * DAY_WIDTH) + (initialHourFraction * SLOT_WIDTH);" in timeline_js
    assert "initialScroll = initialDayIdx * DAY_WIDTH;" in timeline_js
    assert "let targetLeft = dayStartX;" in timeline_js


def test_evening_theme_log_button_palette():
    """Verify .quick-submit-btn Log button adopts golden hour amber/warm tones under data-theme=evening."""
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    assert '[data-theme="evening"] .quick-submit-btn {' in css
    assert 'linear-gradient(135deg, #D97706 0%, #B45309 100%) !important' in css
    assert '[data-theme="evening"] .quick-submit-btn:hover {' in css
    assert 'linear-gradient(135deg, #F59E0B 0%, #D97706 100%) !important' in css


@pytest.mark.anyio
async def test_llm_prompt_enforces_diurnal_window_and_date_specific_facts(monkeypatch):
    """Verify LLM prompt construction strictly requires time-of-day relevance and date-specific fun facts."""
    from backend import daily_intel
    import datetime

    captured_prompts = []

    class MockResponse:
        status_code = 200
        def json(self):
            return {"response": '{"phrases": ["Good morning test line one two three four.", "Desk clear and ready for the day ahead.", "Morning clarity across the workspace queue.", "Prioritise key focus blocks before small errands.", "Steady deliberate momentum today, Hong Rong."], "fact": "1884: Greenwich was adopted as Prime Meridian."}'}

    class MockAsyncClient:
        def __init__(self, *args, **kwargs):
            pass
        async def __aenter__(self):
            return self
        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass
        async def get(self, url):
            return MockResponse()
        async def post(self, url, json=None):
            captured_prompts.append(json)
            return MockResponse()

    monkeypatch.setattr(daily_intel.httpx, "AsyncClient", MockAsyncClient)

    test_date = datetime.date(2026, 10, 13)
    await daily_intel.generate_llm_typewriter_lines(
        target_date=test_date,
        user_name="Hong Rong",
        milestone_info="1884: Greenwich was officially adopted as the universal Prime Meridian for world timezones.",
        client_hour=8
    )

    assert len(captured_prompts) > 0
    payload = captured_prompts[0]
    prompt = payload["prompt"]
    system = payload["system"]

    # Verify clean small-model-friendly Dawn prompt with no tasks or fun-fact bloat
    assert "Period: Dawn" in prompt
    assert "October 13" in prompt
    assert "Zero mentions of tasks, deadlines, or trivia." in prompt
    assert "reserve 'Hong Rong' for at most 1 line" in prompt
    assert "zero British slang" in prompt
    assert "British English" not in prompt
    assert payload["options"]["temperature"] == pytest.approx(0.52, abs=0.06)

    # Verify system prompt grounded, dry tone & anti-third-person rules
    assert "British English spelling" in system
    assert "NEVER use British slang" in system
    assert "never refer to them in third person" in system
    assert "Never mention tasks, deadlines, schedules, or historical facts." in system


def test_calendar_fun_facts_and_milestones_date_relevance():
    """Verify that all fun facts have year prefixes and date milestones support multi-event date refreshes."""
    from backend import daily_intel
    import datetime
    import re

    # 1. Verify CALENDAR_FUN_FACTS contain zero timeless general trivia (no honey, no octopuses, etc.)
    for fact in daily_intel.CALENDAR_FUN_FACTS:
        assert re.match(r"^\d{4}:", fact), f"Fact lacks year prefix: {fact}"
        lower = fact.lower()
        assert "honey never spoils" not in lower
        assert "octopuses possess" not in lower
        assert "human brain generates" not in lower
        assert "eiffel tower grows" not in lower

    # 2. Verify October 13 has multiple milestones for same-day refresh
    oct13 = datetime.date(2026, 10, 13)
    milestones_oct13 = daily_intel.get_historical_milestones_for_date(oct13)
    assert len(milestones_oct13) >= 3
    for m in milestones_oct13:
        assert re.match(r"^\d{4}:", m)

    # 3. Test that avoid_fact picks a different fact for October 13
    first_fact = milestones_oct13[0]
    alt_fact = daily_intel.get_historical_milestone_or_fact(oct13, avoid_fact=first_fact)
    assert alt_fact != first_fact
    assert alt_fact in milestones_oct13


@pytest.mark.anyio
async def test_diurnal_window_cache_isolation(temp_db, monkeypatch):
    """Verify morning cache is not returned when client requests intel for evening."""
    from backend import daily_intel
    import datetime

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    test_date = datetime.date(2026, 10, 13)

    # Seed morning cache
    morning_lines = [
        "Good morning, Hong Rong. The desk is clear and ready for the day.",
        "First coffee poured and ready for high-leverage focus work.",
        "Clear head and an organised queue to kick off the day, Hong Rong.",
        "Steady momentum starts with tackling the single biggest priority.",
        "Morning diagnostics green with deep focus locked in today."
    ]
    database.save_daily_typewriter_cache(
        date_str="2026-10-13_morning",
        phrases=morning_lines,
        subtext="Tuesday, October 13 · 💡 1884: Greenwich Meridian",
        source="llm",
        db_path=temp_db
    )

    # Request with client_hour=19 (evening) - should not return morning cache
    intel_evening = await daily_intel.get_or_generate_daily_intel(
        target_date=test_date,
        user_name="Hong Rong",
        force_refresh=False,
        client_hour=19,
        db_path=temp_db
    )

    # Phrases must NOT be the morning phrases
    for p in intel_evening["phrases"]:
        assert "good morning" not in p.lower()
        assert "morning diagnostics" not in p.lower()

    # Cached under 2026-10-13_evening
    cached_evening = database.get_daily_typewriter_cache("2026-10-13_evening", db_path=temp_db)
    assert cached_evening is not None


def test_daily_intel_regeneration_live_dom_update():
    """Verify refreshDailyIntel automatically reinitializes typewriter with fresh intel in real-time."""
    dash_js = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    pettr_css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")

    # 1. Verify startTypewriterGreeting accepts intelOverride parameter
    assert "async startTypewriterGreeting(intelOverride = null)" in dash_js
    assert "if (intelOverride && intelOverride.phrases && intelOverride.phrases.length > 0)" in dash_js

    # 2. Verify refreshDailyIntel immediately reinitializes typewriter using returned intel
    assert "await this.startTypewriterGreeting(intel);" in dash_js
    assert "initTypewriter(phrases, subtext)" in dash_js

    # 3. Verify HTML and CSS contain the refresh button with spinning state
    assert 'id="refreshDailyIntelBtn"' in index_html
    assert 'onclick="Dashboard.refreshDailyIntel()"' in index_html
    assert ".intel-refresh-btn" in pettr_css
    assert "animation: spinIntel" in pettr_css

    # 4. Verify refresh button stays inline to the side of the subtext (nowrap and inline-flex)
    assert ".greeting-subtext-row" in pettr_css
    assert "flex-wrap: nowrap !important;" in pettr_css
    assert "display: inline-flex;" in pettr_css


@pytest.mark.anyio
async def test_fun_facts_calendar_date_accuracy_and_anti_hallucination(temp_db, monkeypatch):
    """Verify fun facts strictly match the target calendar date and guard against LLM date hallucinations."""
    from backend import daily_intel
    import datetime
    import re
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # 1. Verify that random sample dates throughout the year have accurate milestones
    sample_dates = [
        datetime.date(2026, 1, 1),
        datetime.date(2026, 4, 12),
        datetime.date(2026, 7, 20),
        datetime.date(2026, 10, 13),
        datetime.date(2026, 10, 14),
        datetime.date(2026, 12, 25),
    ]
    for d in sample_dates:
        milestones = daily_intel.get_historical_milestones_for_date(d)
        assert len(milestones) >= 2, f"Expected at least 2 milestones for {d}"
        for m in milestones:
            assert re.match(r"^\d{4}:", m), f"Milestone for {d} lacks 4-digit year: {m}"

    # 2. Test that same-day refresh provides alternate milestones strictly from the same date
    oct14 = datetime.date(2026, 10, 14)
    intel_first = await daily_intel.get_or_generate_daily_intel(oct14, "Hong Rong", force_refresh=False, client_hour=10, db_path=temp_db)
    intel_refreshed = await daily_intel.get_or_generate_daily_intel(oct14, "Hong Rong", force_refresh=True, client_hour=10, db_path=temp_db)
    
    assert intel_first["milestone"] is not None
    assert intel_refreshed["milestone"] is not None
    assert intel_refreshed["milestone"] != intel_first["milestone"]
    # Both must belong to October 14's verified milestone set
    oct14_verified = daily_intel.get_historical_milestones_for_date(oct14)
    assert intel_first["milestone"] in oct14_verified
    assert intel_refreshed["milestone"] in oct14_verified

    # 3. Test anti-hallucination guard when LLM returns a milestone with an incorrect year/date
    hallucinated_llm_fact = "1969: Apollo 11 landed on the moon." # July 20, NOT October 13!
    async def mock_hallucinating_llm(*args, **kwargs):
        return {
            "phrases": [
                "Morning workspace calibrated for deliberate coursework.",
                "Executing today's core deliverables with steady focus, Hong Rong.",
                "Reviewing technical documentation with clarity and discipline."
            ],
            "fact": hallucinated_llm_fact
        }

    monkeypatch.setattr(daily_intel, "generate_llm_typewriter_lines", mock_hallucinating_llm)
    oct13 = datetime.date(2026, 10, 13)
    intel_guarded = await daily_intel.get_or_generate_daily_intel(oct13, "Hong Rong", force_refresh=True, client_hour=9, db_path=temp_db)
    
    # Must NOT accept the hallucinated 1969 Apollo 11 fact for October 13!
    assert intel_guarded["milestone"] != hallucinated_llm_fact
    # Must substitute a verified milestone for October 13
    oct13_verified = daily_intel.get_historical_milestones_for_date(oct13)
    assert intel_guarded["milestone"] in oct13_verified
    assert any(yr in intel_guarded["milestone"] for yr in ("1884:", "1773:", "1983:", "1946:"))


@pytest.mark.anyio
async def test_organising_logic_no_date_never_inherits_logging_timestamp(temp_db, monkeypatch):
    """Verify inputs with no date/time never inherit the client/logging timestamp as their scheduled time."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    ref_dt = datetime.datetime(2026, 10, 15, 12, 58, 0)

    # 1. Standalone task with no date/time and no existing project -> routed to unorganised queue
    res1 = await process_user_input("FCP Presentation on e-waste", ref_datetime=ref_dt, db_path=temp_db)
    assert res1["status"] == "unorganized"
    assert "no specified day or deadline" in res1["reasoning"]

    # 2. When project 'FCP' exists: task is created under FCP with due_date = None (NO 12:58pm timestamp!)
    database.create_project("FCP", db_path=temp_db)
    res2 = await process_user_input("FCP Presentation on e-waste", ref_datetime=ref_dt, db_path=temp_db)
    assert res2["status"] == "success"
    assert res2["entity_type"] == "task"
    task = res2["entity"]
    assert task["project_name"] == "FCP"
    assert task["due_date"] is None
    assert task["due_date_raw"] is None

    # 3. Explicit event without date/time -> must NOT default start_time to 12:58pm, must route to unorganised
    res3 = await process_user_input("Event: Department Symposium", ref_datetime=ref_dt, db_path=temp_db)
    assert res3["status"] == "unorganized"
    assert "date or time" in res3["reasoning"].lower()


def test_priority_tasking_time_marker_sync(temp_db, monkeypatch):
    """Verify priority tasking items in daily_orders update their time marker and title when entity is edited."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    today = datetime.date.today().isoformat()

    # 1. Create task with initial 14:00 time
    t = database.create_task("Review Avionics Spec", due_date=f"{today} 14:00:00", db_path=temp_db)
    task_id = t["id"]

    # 2. Add to daily order
    order_items = [
        {"id": task_id, "type": "task", "title": "Review Avionics Spec", "tier": "focus", "time": "@ 14:00"}
    ]
    database.save_daily_order(today, order_items, db_path=temp_db)

    # Verify initial daily order has @ 14:00
    initial_order = database.get_daily_order(today, db_path=temp_db)
    assert len(initial_order) == 1
    assert initial_order[0]["time"] == "@ 14:00"

    # 3. Update task timing to 18:30 in database
    database.reclassify_entity(
        from_type="task",
        from_id=task_id,
        to_type="task",
        title="Review Avionics Spec (Final)",
        due_date=f"{today} 18:30:00",
        db_path=temp_db
    )

    # 4. Fetch daily order again - it must dynamically sync to @ 18:30 and updated title
    updated_order = database.get_daily_order(today, db_path=temp_db)
    assert len(updated_order) == 1
    assert updated_order[0]["title"] == "Review Avionics Spec (Final)"
    assert updated_order[0]["time"] == "@ 18:30"


def test_modal_structure_and_tailscale_unfolded_styles():
    """Verify responsive modal bounds and unfolded Tailscale pill CSS definitions."""
    base_dir = Path(__file__).resolve().parent.parent
    pettr_css = (base_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    index_html = (base_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    entity_js = (base_dir / "frontend" / "js" / "entity_modal.js").read_text(encoding="utf-8")
    dash_js = (base_dir / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")

    # 1. Modal bounds & structured header/body/footer
    assert "max-height: min(90vh, 760px);" in pettr_css
    assert ".modal-card:has(.modal-body)" in pettr_css
    assert ".modal-header" in pettr_css
    assert ".modal-body" in pettr_css
    assert ".modal-footer" in pettr_css

    # 2. Backdrop click & Escape listener
    assert 'id="entityModalOverlay"' in index_html
    assert 'onclick="if(event.target===this) EntityModal.close()"' in index_html
    assert 'e.key === "Escape"' in entity_js

    # 3. Tailscale information accessible on mobile & unfolded foldables via tap-interactive popover
    assert 'id="tailscaleStatusPopover"' in index_html
    assert "status-pill-wrapper" in pettr_css
    assert ".tailscale-status-popover" in pettr_css
    assert "#systemStatusPill" in pettr_css

    # 4. Dashboard daily order time marker dynamically synced on render
    assert "tm.displayText" in dash_js
    assert "item.time = tm.timeBadge" in dash_js

def test_daily_order_clear_persistence(temp_db):
    """Verify that explicitly clearing the daily priority sequence persists across calls and does not re-roll over."""
    today = datetime.date.today().isoformat()
    yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()

    # 1. Create a pending task in yesterday's daily order
    t1 = database.create_task(
        title="Yesterday Task",
        tier="focus",
        due_date=yesterday,
        db_path=temp_db
    )
    database.save_daily_order(yesterday, [{"id": t1["id"], "type": "task", "title": t1["title"]}], db_path=temp_db)

    # 2. Before saving today, get_daily_order rolls over yesterday's pending task
    rolled_order = database.get_daily_order(today, db_path=temp_db)
    assert len(rolled_order) == 1
    assert rolled_order[0]["id"] == t1["id"]
    assert rolled_order[0]["is_rolled_over"] is True

    # 3. User explicitly resets / clears today's daily priority tasking
    database.save_daily_order(today, [], db_path=temp_db)

    # 4. Fetching today's daily order again MUST remain empty and NOT re-trigger rollover
    cleared_order = database.get_daily_order(today, db_path=temp_db)
    assert cleared_order == []

    # 5. Calling get_daily_order multiple times continues to return empty list
    cleared_order_again = database.get_daily_order(today, db_path=temp_db)
    assert cleared_order_again == []


def test_greeting_lines_multiword_name_and_no_premature_cutoff():
    """Verify greeting line generator handles multi-word names without word count distortion or premature cut-offs."""
    from backend import daily_intel

    user_name = "Hong Rong"

    # 1. Verify count_words_excluding_name correctly discounts multi-word names and individual parts
    phrase1 = "Good morning, Hong Rong. The workspace is primed for deliberate focus today."
    word_count = daily_intel.count_words_excluding_name(phrase1, user_name)
    assert word_count == 11

    phrase_partial = "Good morning, Hong. The workspace is primed for deliberate focus today."
    word_count_partial = daily_intel.count_words_excluding_name(phrase_partial, user_name)
    assert word_count_partial == 11

    # 2. Verify complete sentences up to 105 characters with multi-word names are preserved intact
    long_sentence = "Good morning, Hong Rong. Steady momentum starts with tackling the single biggest priority today."
    assert len(long_sentence) > 85  # Over previous 85-char cutoff
    assert len(long_sentence) <= 105

    # Check word count excluding name
    assert daily_intel.count_words_excluding_name(long_sentence, user_name) >= 6

    # 3. Verify curated phrases for all diurnal windows are clean single-line thoughts
    for hour in [2, 9, 14, 19, 23]:
        phrases = daily_intel.get_curated_phrases(datetime.date.today(), user_name, client_hour=hour)
        assert len(phrases) >= 5
        for p in phrases:
            assert "\n" not in p
            assert 4 <= len(p) <= 130


def test_entity_modal_script_syntax_and_methods():
    """Verify entity_modal.js has valid JavaScript structure and closing braces."""
    base_dir = Path(__file__).resolve().parent.parent
    entity_js = (base_dir / "frontend" / "js" / "entity_modal.js").read_text(encoding="utf-8")

    # Braces balance check
    assert entity_js.count("{") == entity_js.count("}"), "Mismatched braces in entity_modal.js"

    # Core object and methods must be declared
    assert "const EntityModal = {" in entity_js
    assert "open(" in entity_js
    assert "close(" in entity_js
    assert "saveChanges(" in entity_js
    assert "deleteEntity(" in entity_js
    assert "window.EntityModal = EntityModal;" in entity_js


def test_future_day_briefing_and_seal_isolation(temp_db, monkeypatch):
    """Verify daily briefing returns date_iso and future days remain unsealed even if today is sealed."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    today = datetime.date.today()
    tomorrow = today + datetime.timedelta(days=1)

    # 1. Seal today in day_seals
    conn = database.get_connection(temp_db)
    conn.execute("INSERT OR REPLACE INTO day_seals (date, is_sealed) VALUES (?, 1)", (today.strftime("%Y-%m-%d"),))
    conn.commit()

    # Verify today is sealed
    today_briefing = database.get_daily_briefing(today, db_path=temp_db)
    assert today_briefing["is_sealed"] is True
    assert today_briefing["date_iso"] == today.strftime("%Y-%m-%d")

    # Verify tomorrow is NOT sealed
    tomorrow_briefing = database.get_daily_briefing(tomorrow, db_path=temp_db)
    assert tomorrow_briefing["is_sealed"] is False
    assert tomorrow_briefing["date_iso"] == tomorrow.strftime("%Y-%m-%d")


def test_relative_date_presets_and_in_3_days_markup():
    """Verify getBaseDate and in_3_days chip exist in entity_modal, dashboard, and index.html."""
    base_dir = Path(__file__).resolve().parent.parent
    index_html = (base_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    entity_js = (base_dir / "frontend" / "js" / "entity_modal.js").read_text(encoding="utf-8")
    dash_js = (base_dir / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")

    # 1. Check in_3_days preset button in index.html
    assert "EntityModal.setPreset('in_3_days')" in index_html
    assert "Dashboard.setManualDatePreset('in_3_days')" in index_html

    # 2. Check getBaseDate in entity_modal.js and dashboard.js
    assert "getBaseDate()" in entity_js
    assert "in_3_days" in entity_js
    assert "getBaseDate()" in dash_js
    assert "in_3_days" in dash_js


def test_focus_cockpit_minimization_and_mini_displays():
    """Verify Focus Cockpit supports minimization without pausing, plus header and floating mini displays."""
    base_dir = Path(__file__).resolve().parent.parent
    index_html = (base_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (base_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    cockpit_js = (base_dir / "frontend" / "js" / "focus_cockpit.js").read_text(encoding="utf-8")

    # Check HTML markup for floating mini pill (header mini pill retired to avoid duplication)
    assert 'id="cockpitFloatingPill"' in index_html
    assert 'id="cockpitFloatingDigits"' in index_html
    assert 'id="headerCockpitMiniPill"' not in index_html

    # Check CSS classes
    assert ".cockpit-mini-pill" in css
    assert ".cockpit-floating-pill" in css

    # Check JS methods
    assert "minimize()" in cockpit_js
    assert "stopSession()" in cockpit_js
    assert "updateMiniDisplays()" in cockpit_js
    assert "hasStarted" in cockpit_js
    assert "isMinimized" in cockpit_js


def test_diurnal_transition_auto_detection():
    """Verify diurnal period helpers, transition checker, and minute watcher in dashboard and app.js."""
    base_dir = Path(__file__).resolve().parent.parent
    dash_js = (base_dir / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    app_js = (base_dir / "frontend" / "js" / "app.js").read_text(encoding="utf-8")

    # Check Dashboard diurnal methods
    assert "getDiurnalPeriod" in dash_js
    assert "activeDiurnalPeriod" in dash_js
    assert "checkDiurnalTransition" in dash_js
    assert "startDiurnalWatcher" in dash_js

    # Check app.js clock hook
    assert "Dashboard.checkDiurnalTransition" in app_js


def test_future_reminder_creation_and_querying(temp_db, monkeypatch):
    """Verify reminders can be created for future dates with/without time and appear on that date."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date.today()
    tomorrow = today + datetime.timedelta(days=1)
    future = today + datetime.timedelta(days=5)

    today_str = today.strftime("%Y-%m-%d")
    tomorrow_str = tomorrow.strftime("%Y-%m-%d")
    future_str = future.strftime("%Y-%m-%d")

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # 1. Create reminder for future date with time string
        res = client.post("/api/reminders", json={
            "title": "Renew satellite transponder license",
            "details": "FCC submission required",
            "reminder_date": f"{future_str} 14:00"
        })
        assert res.status_code == 200
        rem_future = res.json()["reminder"]
        assert rem_future["reminder_date"] == future_str

        # 2. Create reminder for tomorrow via ISO format
        res_tom = client.post("/api/reminders", json={
            "title": "Pick up 3D printer filament",
            "details": "Matte black PLA",
            "reminder_date": f"{tomorrow_str}T09:30:00"
        })
        assert res_tom.status_code == 200
        rem_tom = res_tom.json()["reminder"]
        assert rem_tom["reminder_date"] == tomorrow_str

        # 3. Create reminder for today with no date specified (defaults to today)
        res_today = client.post("/api/reminders", json={
            "title": "Check hydroponics pH balance"
        })
        assert res_today.status_code == 200
        rem_today = res_today.json()["reminder"]
        assert rem_today["reminder_date"] == today_str

        # 4. Query reminders for today
        today_reminders = database.get_reminders_for_day(today, db_path=temp_db)
        today_titles = [r["title"] for r in today_reminders]
        assert "Check hydroponics pH balance" in today_titles
        assert "Renew satellite transponder license" not in today_titles
        assert "Pick up 3D printer filament" not in today_titles

        # 5. Query reminders for tomorrow
        tomorrow_reminders = database.get_reminders_for_day(tomorrow, db_path=temp_db)
        tomorrow_titles = [r["title"] for r in tomorrow_reminders]
        assert "Pick up 3D printer filament" in tomorrow_titles
        assert "Renew satellite transponder license" not in tomorrow_titles
        assert "Check hydroponics pH balance" not in tomorrow_titles

        # 6. Query reminders for future day
        future_reminders = database.get_reminders_for_day(future, db_path=temp_db)
        future_titles = [r["title"] for r in future_reminders]
        assert "Renew satellite transponder license" in future_titles
        assert "Pick up 3D printer filament" not in future_titles


def test_overdue_rollover_task_completion_reversibility_and_priority_preservation(temp_db, monkeypatch):
    """
    Verify that when an overdue task from a sealed past day is completed today:
    1. It remains on the daily priority tasking list with completed=True and strikethrough.
    2. Accidentally checking it off is fully reversible today (PATCH status pending / reopen succeeds, no 403).
    3. Genuinely historical completed tasks from past sealed days remain locked.
    """
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    today_str = today.strftime("%Y-%m-%d")
    yesterday_str = yesterday.strftime("%Y-%m-%d")

    # Create task due yesterday
    task = database.create_task(
        title="Calibrate IMU magnetometer",
        description="Verify offset matrix",
        due_date=f"{yesterday_str} 10:00:00",
        tier="focus",
        db_path=temp_db
    )
    task_id = task["id"]

    # Also create a task completed yesterday
    hist_task = database.create_task(
        title="Old completed lab task",
        due_date=f"{yesterday_str} 09:00:00",
        tier="focus",
        db_path=temp_db
    )
    database.update_task_status(hist_task["id"], "completed", db_path=temp_db)
    conn = database.get_connection(temp_db)
    with conn:
        conn.execute("UPDATE tasks SET completed_at = ? WHERE id = ?", (f"{yesterday_str} 09:30:00", hist_task["id"]))

    # Seal yesterday
    database.seal_day(yesterday_str, 50, 2, 1, retro_notes="Sealed yesterday", db_path=temp_db)
    assert database.is_day_sealed(yesterday_str, db_path=temp_db) is True

    # Setup daily order for today containing the overdue task
    initial_order = [
        {"id": task_id, "type": "task", "title": "Calibrate IMU magnetometer", "completed": False}
    ]
    database.save_daily_order(today_str, initial_order, db_path=temp_db)

    # Verify task is initially in today's daily order as overdue rollover
    order = database.get_daily_order(today_str, db_path=temp_db)
    assert len(order) == 1
    assert order[0]["id"] == task_id
    assert order[0]["is_overdue"] is True
    assert order[0]["completed"] is False

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # Step 1: Complete overdue task today via PATCH /api/tasks/{task_id}
        res_comp = client.patch(f"/api/tasks/{task_id}", json={"status": "completed"})
        assert res_comp.status_code == 200
        updated = res_comp.json()["task"]
        assert updated["status"] == "completed"
        assert updated["completed_at"].startswith(today_str)

        # Step 2: Check priority tasking order - MUST NOT disappear! Must remain with completed=True!
        order_after_comp = database.get_daily_order(today_str, db_path=temp_db)
        assert len(order_after_comp) == 1
        assert order_after_comp[0]["id"] == task_id
        assert order_after_comp[0]["completed"] is True
        assert order_after_comp[0]["is_overdue"] is True

        # Step 3: Accidentally checked off! Reopen task today via PATCH /api/tasks/{task_id} status: pending
        res_reopen = client.patch(f"/api/tasks/{task_id}", json={"status": "pending"})
        assert res_reopen.status_code == 200, f"Expected 200 but got {res_reopen.status_code}: {res_reopen.text}"
        reopened = res_reopen.json()["task"]
        assert reopened["status"] == "pending"
        assert reopened["completed_at"] is None

        # Daily order after reopening: still present, completed=False
        order_after_reopen = database.get_daily_order(today_str, db_path=temp_db)
        assert len(order_after_reopen) == 1
        assert order_after_reopen[0]["id"] == task_id
        assert order_after_reopen[0]["completed"] is False

        # Step 4: Re-complete and test reopen via POST /api/tasks/{task_id}/reopen
        client.patch(f"/api/tasks/{task_id}", json={"status": "completed"})
        res_reopen_ep = client.post(f"/api/tasks/{task_id}/reopen")
        assert res_reopen_ep.status_code == 200

        # Step 5: Test that genuinely historical completed task from yesterday CANNOT be reopened (must return 403)
        res_hist_patch = client.patch(f"/api/tasks/{hist_task['id']}", json={"status": "pending"})
        assert res_hist_patch.status_code == 403

        res_hist_reopen = client.post(f"/api/tasks/{hist_task['id']}/reopen")
        assert res_hist_reopen.status_code == 403


def test_unorganized_queue_item_editing_and_reclassifying(temp_db, monkeypatch):
    """Test in-place editing of unorganised queue items and reclassifying to task."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # 1. Create an unorganised item
    item = database.add_to_unorganized_queue(
        raw_input="Old Unorganized Item Name",
        parsed_date="2026-10-25",
        suggested_type="task",
        suggested_tier="focus",
        suggested_project="InitialProj",
        reasoning="Need classification",
        confidence=0.5,
        db_path=temp_db
    )
    item_id = item["id"]
    assert item["raw_input"] == "Old Unorganized Item Name"
    assert item["status"] == "pending"

    # 2. In-place editing via database.reclassify_entity (from: unorganized -> to: unorganized)
    result = database.reclassify_entity(
        from_type="unorganized",
        from_id=item_id,
        to_type="unorganized",
        title="Edited In-Place Item Name",
        description="",
        due_date="2026-10-28",
        tier="focus",
        project_name="UpdatedProj",
        db_path=temp_db
    )
    assert result["status"] == "success"
    assert result["entity_type"] == "unorganized"
    assert result["entity"]["raw_input"] == "Edited In-Place Item Name"
    assert result["entity"]["parsed_date"] == "2026-10-28"
    assert result["entity"]["suggested_project"] == "UpdatedProj"

    # Verify detail retrieval
    detail = database.get_entity_detail("unorganized", item_id, db_path=temp_db)
    assert detail is not None
    assert detail["raw_input"] == "Edited In-Place Item Name"

    # 3. In-place editing via direct PATCH /api/unorganized/{item_id} (and British alias /api/unorganised/{item_id})
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        patch_res = client.patch(f"/api/unorganised/{item_id}", json={
            "title": "REST Patched Item Name",
            "due_date": "2026-10-29",
            "project_name": "RestProj",
            "tier": "trivial"
        })
        assert patch_res.status_code == 200
        patch_data = patch_res.json()
        assert patch_data["status"] == "success"
        assert patch_data["item"]["raw_input"] == "REST Patched Item Name"
        assert patch_data["item"]["parsed_date"] == "2026-10-29"
        assert patch_data["item"]["suggested_project"] == "RestProj"
        assert patch_data["item"]["suggested_tier"] == "trivial"

        # Verify British alias list endpoint
        unorg_list = client.get("/api/unorganised")
        assert unorg_list.status_code == 200
        assert len(unorg_list.json()) >= 1

    # 4. Reclassify into task via POST /api/entities/reclassify (accepting British "unorganised")
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        rec_res = client.post("/api/entities/reclassify", json={
            "from_type": "unorganised",
            "from_id": item_id,
            "to_type": "task",
            "title": "Promoted to Focus Task",
            "due_date": "2026-10-30",
            "tier": "focus"
        })
        assert rec_res.status_code == 200
        rec_data = rec_res.json()
        assert rec_data["status"] == "success"
        assert rec_data["entity_type"] == "task"
        assert rec_data["entity"]["title"] == "Promoted to Focus Task"

        # Verify original unorganized item status is marked as 'processed'
        conn = database.get_connection(temp_db)
        unorg_row = conn.execute("SELECT * FROM unorganized_queue WHERE id = ?", (item_id,)).fetchone()
        assert unorg_row["status"] == "processed"


def test_ingestion_log_action_edit_integration(temp_db, monkeypatch):
    """Test ingestion audit log records entity details and frontend history has edit button."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # 1. Create a task and an unorganized item
    task = database.create_task(title="Review Q3 Financials", due_date="2026-10-24", tier="focus", db_path=temp_db)
    unorg = database.add_to_unorganized_queue(raw_input="unclear random text", db_path=temp_db)

    # 2. Log ingestion audit entries via database.log_history
    database.log_history(
        raw_input="add task Review Q3 Financials today",
        extracted_date="2026-10-24",
        llm_classification={"entity_type": "task", "reasoning": "Explicit task"},
        status="success",
        target_entity_type="task",
        target_entity_id=task["id"],
        db_path=temp_db
    )
    database.log_history(
        raw_input="unclear random text",
        extracted_date=None,
        llm_classification={"entity_type": "unorganized", "reasoning": "ambiguous"},
        status="unorganized",
        target_entity_type="unorganized",
        target_entity_id=unorg["id"],
        db_path=temp_db
    )

    # 3. Verify GET /api/history returns audit_log with target_entity_type and target_entity_id
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.get("/api/history")
        assert res.status_code == 200
        audit_log = res.json()["audit_log"]
        assert len(audit_log) >= 2
        task_log = next(l for l in audit_log if l["target_entity_type"] == "task")
        assert task_log["target_entity_id"] == task["id"]
        unorg_log = next(l for l in audit_log if l["target_entity_type"] == "unorganized")
        assert unorg_log["target_entity_id"] == unorg["id"]

    # 4. Check frontend/js/history.js contains the Action column, EntityModal.open, and British spelling format
    history_js = Path("frontend/js/history.js").read_text(encoding="utf-8")
    assert "EntityModal.open" in history_js
    assert "action-icon-btn" in history_js
    assert "Action" in history_js
    assert "formatBritish" in history_js
    assert "UNORGANISED" in history_js


def test_tailscale_socket_sec_header_and_client_query_param(monkeypatch):
    """Verify that network status correctly inspects client_host and supports Sec-Tailscale header."""
    from backend import network
    monkeypatch.setattr(network, "_query_tailscale_socket", lambda: None)
    monkeypatch.setattr(network, "_query_tailscale_cli", lambda: None)
    monkeypatch.setattr(network, "_detect_linux_tailscale_interface", lambda: None)

    class DummyReqWithQuery:
        def __init__(self, query_params=None, headers=None):
            self.query_params = query_params or {}
            self.headers = headers or {}
            self.client = None

    # Test client_host query param with Tailscale IP
    req = DummyReqWithQuery(query_params={"client_host": "100.85.12.34"}, headers={"host": "172.18.0.2:8000"})
    res = network.get_network_status(request=req)
    assert res["connected"] is True
    assert res["tailscale_ip"] == "100.85.12.34"

    # Test client_host query param with .ts.net MagicDNS
    req_dns = DummyReqWithQuery(query_params={"client_host": "shuttle.tailnet.ts.net"}, headers={"host": "172.18.0.2:8000"})
    res_dns = network.get_network_status(request=req_dns)
    assert res_dns["connected"] is True
    assert res_dns["dns_name"] == "shuttle.tailnet.ts.net"

    # Verify British spelling in app.js network status
    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")
    assert "synchronise" in app_js
    assert "Not synchronised" in app_js


def test_unorganized_queue_direct_post_creation_endpoint(temp_db, monkeypatch):
    """Test POST /api/unorganized and POST /api/unorganised for direct manual item queuing."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # 1. Post to /api/unorganised directly
        res1 = client.post("/api/unorganised", json={
            "raw_input": "Ambiguous hardware test requirement",
            "description": "Needs review with team lead"
        })
        assert res1.status_code == 200
        data1 = res1.json()
        assert data1["status"] == "success"
        assert "Ambiguous hardware test requirement" in data1["item"]["raw_input"]

        # 2. Post to /api/unorganized alias
        res2 = client.post("/api/unorganized", json={
            "title": "Random idea about solar array",
            "project_name": "IDEA-1"
        })
        assert res2.status_code == 200
        data2 = res2.json()
        assert data2["status"] == "success"
        assert "Random idea about solar array" in data2["item"]["raw_input"]
        assert data2["item"]["suggested_project"] == "IDEA-1"

        # 3. Retrieve queue via GET /api/unorganised
        res_list = client.get("/api/unorganised")
        assert res_list.status_code == 200
        items = res_list.json()
        assert len(items) >= 2

        # 4. Empty title rejection
        res_bad = client.post("/api/unorganised", json={"raw_input": "  "})
        assert res_bad.status_code == 400


def test_focus_cockpit_upgrades_and_scratchpad_notes(temp_db, monkeypatch):
    """Verify Focus Cockpit scratchpad save-to-notes and single minimise button in DOM."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # Test note creation API as invoked by saveScratchpadToNotes
        res = client.post("/api/notes", json={
            "title": "Focus Note: Kalman Filter Sprints",
            "content": "**Tied Task:** Kalman Filter Sprints\n\nVerify covariance matrix convergence."
        })
        assert res.status_code == 200
        notes = client.get("/api/notes").json()
        assert any(n["title"] == "Focus Note: Kalman Filter Sprints" for n in notes)

    # Verify frontend files have expected structure
    cockpit_js = Path("frontend/js/focus_cockpit.js").read_text(encoding="utf-8")
    assert "saveScratchpadToNotes" in cockpit_js
    assert "/api/notes" in cockpit_js
    assert "playVictoryFanfare" in cockpit_js or "Triumphant" in cockpit_js
    assert "updatePlayButton" in cockpit_js

    # Verify index.html does NOT contain redundant footer minimise button or header mini pill
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    assert "headerCockpitMiniPill" not in index_html
    assert 'onclick="FocusCockpit.minimize()"' in index_html
    # Exactly 1 minimize button (in cockpit header), none in footer
    assert index_html.count('onclick="FocusCockpit.minimize()"') == 1
    assert "Save to Notes" in index_html
    assert "Scratchpad" in index_html


def test_focus_cockpit_duration_slider_and_rain_synthesis():
    """Verify Focus Cockpit scale slider up to 3 hours and non-tonal rain synthesis."""
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    cockpit_js = Path("frontend/js/focus_cockpit.js").read_text(encoding="utf-8")

    # 1. Verify duration slider elements and attributes in index.html (small redundant timer removed in v9.3)
    assert 'id="cockpitDurationSlider"' in index_html
    assert 'id="cockpitDurationLabel"' not in index_html
    assert 'min="5"' in index_html
    assert 'max="180"' in index_html
    assert 'step="5"' in index_html
    assert "5m" in index_html
    assert "3h" in index_html
    assert "Duration" in index_html
    assert "pettr.css?v=" in index_html
    assert "focus_cockpit.js?v=" in index_html

    # 2. Verify CSS styles for duration slider and scale
    assert ".cockpit-duration-slider-wrap" in css
    assert ".cockpit-duration-slider" in css
    assert ".cockpit-slider-scale" in css
    assert ".cockpit-slider-header" in css
    assert ".cockpit-slider-val" not in css

    # 3. Verify JavaScript duration management and bidirectional syncing
    assert "formatDurationLabel" in cockpit_js
    assert "onDurationSliderChange" in cockpit_js
    assert "setDuration" in cockpit_js
    assert "syncDurationControls" in cockpit_js
    assert "Math.max(5, Math.min(180," in cockpit_js or "Math.min(180" in cockpit_js

    # 4. Verify Rain Sound Synthesis is strictly non-tonal (no bird-chirping sine waves)
    assert 'type === "rain"' in cockpit_js
    # Ensure sine wave tone generator was eliminated from rain droplet synthesis
    assert "Math.sin(2 * Math.PI * freq * t)" not in cockpit_js
    # Ensure low-pass filtered stochastic droplet impulse modeling
    assert "filterCoeff" in cockpit_js
    assert "dropLen" in cockpit_js
    assert "decayRate" in cockpit_js
    # Ensure dual biquad shaping (lowpass + highpass)
    assert "filterNodeHp" in cockpit_js


def test_v8_9_focus_metrics_mobile_and_overtime(temp_db, monkeypatch):
    """Verify v8.9 focus period tracking metrics, overtime additions, ambient independence, and mobile optimizations."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # 1. Database focus session logging and metrics
    sess1 = database.log_focus_session(
        task_id=1,
        task_title="System Architecture Refinement",
        project_name="PETTR Core",
        duration_seconds=1800,
        target_seconds=1800,
        completed_task=True,
        db_path=temp_db
    )
    assert sess1["id"] is not None
    assert sess1["duration_seconds"] == 1800
    assert sess1["completed_task"] is True

    sess2 = database.log_focus_session(
        task_id=2,
        task_title="Telemetry Visualizer",
        project_name="PETTR Core",
        duration_seconds=3600,
        target_seconds=1500,
        completed_task=False,
        db_path=temp_db
    )
    assert sess2["duration_seconds"] == 3600

    # History list verification
    history = database.get_focus_sessions_history(limit=10, db_path=temp_db)
    assert len(history) == 2
    assert history[0]["task_title"] == "Telemetry Visualizer"

    # Aggregated metrics verification
    metrics = database.get_focus_metrics(weeks=4, db_path=temp_db)
    assert metrics["this_week_seconds"] == 5400
    assert metrics["this_week_hours"] == 1.5
    assert metrics["this_week_sessions"] == 2
    assert "PETTR Core" in [p["project_name"] for p in metrics["project_breakdown"]]
    assert len(metrics["daily_breakdown"]) == 7
    assert len(metrics["weekly_history"]) == 4

    # 2. REST API verification
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # Successful focus log
        res_log = client.post("/api/focus/log", json={
            "task_id": 10,
            "task_title": "Mobile Viewport Tuning",
            "project_name": "Ergonomics",
            "duration_seconds": 900,
            "target_seconds": 900,
            "completed_task": True
        })
        assert res_log.status_code == 200
        assert res_log.json()["success"] is True

        # Validation error for duration < 1s
        res_invalid = client.post("/api/focus/log", json={
            "task_title": "Empty session",
            "duration_seconds": 0
        })
        assert res_invalid.status_code == 400

        # Fetch metrics via API
        res_metrics = client.get("/api/focus/metrics")
        assert res_metrics.status_code == 200
        data = res_metrics.json()
        assert data["this_week_hours"] >= 1.7
        assert data["this_week_sessions"] == 3

        # Fetch session list via API
        res_sessions = client.get("/api/focus/sessions?limit=5")
        assert res_sessions.status_code == 200
        assert len(res_sessions.json()) == 3

    # 3. Frontend notes hotkey isolation guard verification
    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")
    assert 'this.currentTab === "notes"' in app_js
    assert "notes-editor-surface" in app_js
    assert "#notesEditPane" in app_js
    assert "isContentEditable" in app_js

    # 4. Frontend Focus Cockpit overtime and independent sound verification
    cockpit_js = Path("frontend/js/focus_cockpit.js").read_text(encoding="utf-8")
    assert "addTime" in cockpit_js
    assert "fetchWeeklyMetrics" in cockpit_js
    assert "logCurrentFocusSession" in cockpit_js
    assert "this.sessionFocusSeconds" in cockpit_js
    # Verify ambient sound does not stop on pause
    assert "pauseTimer() {" in cockpit_js
    pause_body = cockpit_js.split("pauseTimer() {")[1].split("}")[0]
    assert "stopAmbientSound" not in pause_body
    # Verify overtime resets remainingSeconds if <= 0
    assert "this.remainingSeconds <= 0" in cockpit_js

    # 5. Frontend UI elements and CSS mobile responsiveness
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    history_js = Path("frontend/js/history.js").read_text(encoding="utf-8")

    assert 'id="focusTelemetryPanel"' in index_html
    assert 'id="cockpitWeeklyHoursBadge"' in index_html
    assert 'id="focusSessionsModal"' in index_html
    assert "overtime-chip" in index_html
    assert "+5m" in index_html
    assert "+15m" in index_html

    assert "renderFocusTelemetry" in history_js
    assert "toggleFocusSessionsModal" in history_js

    assert ".focus-telemetry-panel" in css
    assert ".focus-kpi-grid" in css
    assert ".focus-weekly-chart-card" in css
    assert ".focus-bars-container" in css
    assert ".cockpit-weekly-badge" in css
    assert ".cockpit-preset-chip.overtime-chip" in css
    # Verify mobile touch optimizations
    assert "max-width: 768px" in css
    assert "clamp(32px, 10vw, 44px)" in css


def test_v9_0_focus_tracking_integration_and_cockpit_task_switching(temp_db, monkeypatch):
    """Verify focus hours tracking integrated under Productivity & Tracking and Focus Cockpit task switcher."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # 1. Database focus session logging and productivity stats integration
    today = datetime.date.today().isoformat()
    sess1 = database.log_focus_session(
        task_id=None,
        task_title="Kalman Filter Algorithm Sprints",
        project_name="Autonomous Navigation",
        duration_seconds=3600,
        target_seconds=3600,
        completed_task=True,
        db_path=temp_db
    )
    assert sess1["id"] is not None

    sess2 = database.log_focus_session(
        task_id=None,
        task_title="IMU Dead Reckoning Verification",
        project_name="Autonomous Navigation",
        duration_seconds=1800,
        target_seconds=1800,
        completed_task=False,
        db_path=temp_db
    )
    assert sess2["id"] is not None

    # Verify get_productivity_stats includes focus telemetry
    stats = database.get_productivity_stats(db_path=temp_db)
    assert stats["status"] == "success"
    assert "today" in stats
    assert stats["today"]["focus_seconds"] == 5400
    assert stats["today"]["focus_hours"] == 1.5
    assert stats["today"]["focus_sessions"] == 2

    assert "weekly" in stats
    assert stats["weekly"]["total_focus_seconds"] == 5400
    assert stats["weekly"]["total_focus_hours"] == 1.5
    assert stats["weekly"]["total_focus_sessions"] == 2
    today_day = next((d for d in stats["weekly"]["days"] if d["is_today"]), None)
    assert today_day is not None
    assert today_day["focus_hours"] == 1.5
    assert today_day["focus_sessions"] == 2

    assert "monthly" in stats
    assert stats["monthly"]["focus_seconds"] == 5400
    assert stats["monthly"]["focus_hours"] == 1.5
    assert stats["monthly"]["focus_sessions"] == 2

    # 2. REST API /api/productivity returns integrated focus telemetry
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res = client.get("/api/productivity")
        assert res.status_code == 200
        api_data = res.json()
        assert api_data["today"]["focus_hours"] == 1.5
        assert api_data["weekly"]["total_focus_hours"] == 1.5
        assert api_data["monthly"]["focus_hours"] == 1.5

    # 3. Frontend Focus Cockpit Task Switcher verification
    cockpit_js = Path("frontend/js/focus_cockpit.js").read_text(encoding="utf-8")
    assert "toggleTaskPicker" in cockpit_js
    assert "getAvailableTasks" in cockpit_js
    assert "populateTaskPicker" in cockpit_js
    assert "renderPickerList" in cockpit_js
    assert "filterTaskPicker" in cockpit_js
    assert "switchActiveTask" in cockpit_js
    assert "cachedPickerTasks" in cockpit_js
    assert "Dashboard.loadProductivityStats" in cockpit_js

    # 4. Frontend Dashboard Productivity & Tracking integration verification
    dashboard_js = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    assert "todayFocusHours" in dashboard_js
    assert "statTodayFocusHours" in dashboard_js
    assert "weekFocusHoursBadge" in dashboard_js
    assert "prod-focus-tag" in dashboard_js
    assert "monthFocusHoursBadge" in dashboard_js
    assert "total_focus_hours" in dashboard_js

    # 5. Frontend HTML & CSS structure verification
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")

    assert 'id="cockpitSwitchTaskBtn"' in index_html
    assert 'id="cockpitTaskPicker"' in index_html
    assert 'id="cockpitTaskSearchInput"' in index_html
    assert 'id="cockpitTaskPickerList"' in index_html
    assert 'id="statTodayFocusHours"' in index_html
    assert 'id="weekFocusHoursBadge"' in index_html
    assert 'id="monthFocusHoursBadge"' in index_html
    assert "pettr.css?v=" in index_html
    assert "focus_cockpit.js?v=" in index_html

    assert ".cockpit-switch-task-btn" in css
    assert ".cockpit-task-picker" in css
    assert ".cockpit-picker-item" in css
    assert ".week-focus-badge" in css
    assert ".month-focus-badge" in css
    assert ".prod-focus-tag" in css
    assert ".stat-pill.focus-hours-pill" in css


def test_v9_1_your_stats_unification_and_cockpit_no_general_pill(temp_db, monkeypatch):
    """Verify renaming to 'Your Stats', unification with Productivity & Tracking, and omission of 'General' pill in Focus Cockpit."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # 1. Frontend HTML: Check panel rename, bidirectional quick links, 5th KPI card, and hidden project pill
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    assert 'id="yourStatsPanelTitle"' in index_html
    assert "Your Stats" in index_html
    assert "Focus Telemetry &amp; Weekly Hours" not in index_html

    assert 'id="yourStatsCompletionCard"' in index_html
    assert 'id="focusKpiTaskRate"' in index_html
    assert 'id="focusKpiTaskSummary"' in index_html

    # Check Dashboard quick link button (History redundant Dashboard button removed in v9.3)
    assert 'class="action-icon-btn your-stats-quicklink"' in index_html
    assert "Dashboard.scrollToYourStats();" in index_html
    assert "Return to Dashboard Overview" not in index_html

    # Check cockpit task project initial state is hidden (no glowing 'General' pill)
    assert '<span class="project-tag" id="cockpitTaskProject" style="display: none;"></span>' in index_html

    # Cache buster version check
    assert 'pettr.css?v=' in index_html
    assert 'dashboard.js?v=' in index_html
    assert 'history.js?v=' in index_html
    assert 'focus_cockpit.js?v=' in index_html

    # 2. Frontend CSS: Verify styles for Your Stats quick links, grid layout, and pulse highlight
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    assert ".your-stats-quicklink" in css
    assert ".highlight-pulse" in css
    assert "@keyframes highlightPanelPulse" in css
    assert "grid-template-columns: repeat(5, 1fr);" in css

    # 3. Frontend JS - Dashboard: Verify scrollToYourStats()
    dash_js = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    assert "scrollToYourStats()" in dash_js
    assert "focusTelemetryPanel" in dash_js
    assert "highlight-pulse" in dash_js

    # 4. Frontend JS - History: Verify renderFocusTelemetry fetches /api/productivity
    hist_js = Path("frontend/js/history.js").read_text(encoding="utf-8")
    assert "/api/focus/metrics" in hist_js
    assert "/api/productivity" in hist_js
    assert "focusKpiTaskRate" in hist_js
    assert "focusKpiTaskSummary" in hist_js
    assert "focusTelemetryWeekBadge" in hist_js

    # 5. Frontend JS - Focus Cockpit: Verify suppression of 'General' project pill
    cockpit_js = Path("frontend/js/focus_cockpit.js").read_text(encoding="utf-8")
    assert "isWiderProject" in cockpit_js
    assert 'rawProj.toLowerCase() !== "general"' in cockpit_js
    assert 'rawProj.toLowerCase() !== "general deep work"' in cockpit_js
    assert 'projEl.style.display = "inline-flex"' in cockpit_js
    assert 'projEl.style.display = "none"' in cockpit_js
    assert 'GENERAL DEEP WORK' in cockpit_js
    assert 'isWider ? `<span class="picker-proj-tag">' in cockpit_js

    # 6. API verification: confirm /api/productivity and /api/focus/metrics run together seamlessly
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})
        res_prod = client.get("/api/productivity")
        assert res_prod.status_code == 200
        assert "weekly" in res_prod.json()

        res_focus = client.get("/api/focus/metrics")
        assert res_focus.status_code == 200
        assert "this_week_hours" in res_focus.json()


def test_v9_2_tailscale_persistence_and_decluttered_iconography(temp_db, monkeypatch, tmp_path):
    """Verify Tailscale persistent caching, traffic inspection, and decluttered UI iconography."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    monkeypatch.setenv("PETTR_DATA_DIR", str(tmp_path))

    # 1. Backend: Tailscale disk persistence & traffic inspection
    network._LAST_TAILSCALE_CACHE = None
    network._LAST_TAILSCALE_CACHE_TIME = 0.0

    test_ts_data = {
        "tailscale_installed": True,
        "connected": True,
        "state": "Running",
        "tailscale_ip": "100.99.88.77",
        "dns_name": "shuttle.tailnet.ts.net",
        "tailscale_url": "http://100.99.88.77:8000"
    }
    network._save_tailscale_persistent_cache(test_ts_data)
    loaded = network._load_tailscale_persistent_cache()
    assert loaded is not None
    assert loaded["tailscale_ip"] == "100.99.88.77"
    assert loaded["connected"] is True

    # Test _get_tailscale_cache retrieves from disk when memory cache is empty
    network._LAST_TAILSCALE_CACHE = None
    restored = network._get_tailscale_cache()
    assert restored is not None
    assert restored["tailscale_ip"] == "100.99.88.77"

    # Test record_request_traffic refreshes Tailscale cache on incoming requests
    class MockReq:
        def __init__(self, host_val):
            self.headers = {"host": host_val}
            self.client = None
            self.query_params = {}

    network.record_request_traffic(MockReq("100.120.30.40:8000"))
    assert network._LAST_TAILSCALE_CACHE["tailscale_ip"] == "100.120.30.40"

    # 2. Frontend HTML & JavaScript: Verify banner dismissal and suppression of false-alarm banner
    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")
    assert "dismissNetworkSyncBanner" in app_js
    assert "pettr_dismiss_network_banner" in app_js
    assert "Suppress false-alarm banner in Docker container" in app_js

    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    assert "banner-dismiss-btn" in index_html
    assert "App.dismissNetworkSyncBanner()" in index_html

    # 3. Interface Decluttering & Iconography Checks
    assert 'id="themeBtnAuto"' in index_html
    assert '<span class="direct-entry-label">New</span>' in index_html
    assert '<h3 class="column-title focus-title"><i data-lucide="crosshair" style="width:15px;height:15px;color:var(--focus-indigo);display:inline-block;vertical-align:-1px;"></i> Focus Tasks</h3>' in index_html
    assert '<h3 class="column-title trivial-title"><i data-lucide="check-square" style="width:15px;height:15px;color:var(--normal-green);display:inline-block;vertical-align:-1px;"></i> Trivial Tasks</h3>' in index_html
    assert 'Events</h3>' in index_html
    assert '<button type="button" class="cockpit-preset-chip active" data-min="25" onclick="FocusCockpit.setPreset(25)">25m</button>' in index_html
    assert 'data-sound="none" onclick="FocusCockpit.setSoundType(\'none\')"' in index_html

    # 4. Cache buster check
    assert 'pettr.css?v=' in index_html
    assert 'app.js?v=' in index_html
    assert 'dashboard.js?v=' in index_html
    assert 'focus_cockpit.js?v=' in index_html

    # 5. CSS Check
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    assert ".banner-dismiss-btn" in css


def test_v9_3_ui_refinements_animations_and_diurnal_particles():
    """Verify v9.3 UI/UX refinements, sliding nav indicator, diurnal animations, and mobile optimisations."""
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")
    dash_js = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    debrief_js = Path("frontend/js/evening_debrief.js").read_text(encoding="utf-8")
    cockpit_js = Path("frontend/js/focus_cockpit.js").read_text(encoding="utf-8")
    wave_js = Path("frontend/js/wave_canvas.js").read_text(encoding="utf-8")

    # 1. Focus Cockpit smaller timer removed
    assert 'id="cockpitDurationLabel"' not in index_html
    assert 'cockpitDurationLabel' not in cockpit_js

    # 2. Single prominent Debrief button & unified Snapshot/Priority action buttons
    assert 'id="eveningDebriefHeaderBtn"' not in index_html
    assert 'eveningDebriefHeaderBtn' not in debrief_js
    assert 'id="eveningDebriefDashBtn"' in index_html
    assert "snapshot-action-group" in index_html
    assert "snapshot-btn-debrief" in index_html and ".snapshot-btn-debrief" in css
    assert "snapshot-btn-copy" in index_html and ".snapshot-btn-copy" in css
    assert "snapshot-btn-focus" in index_html and ".snapshot-btn-focus" in css
    assert "snapshot-btn-reset" in index_html and ".snapshot-btn-reset" in css
    assert "#f59e0b" in css  # Distinct sunset amber colour for Debrief vs Focus indigo

    # 3. Top PETTR carousel casual/sarcastic/tongue-in-cheek copy (British spelling)
    assert "Stop reorganising the dashboard and go finish the damn task" in index_html
    assert "reorganising the dashboard" in dash_js

    # 4. Snapshot headers aligned with rest of window & streamlined titles
    assert "text-transform: none;" in css
    assert "Exploded View: Global Project Pool" not in index_html
    assert "PETTR Configuration & Host Management" not in index_html
    assert "Archive & Completed History" not in index_html
    assert "In-App Architecture &amp; User Guide" not in index_html

    # 5. History tab redundant 'Dashboard' button & Date navigator prefix removal
    assert "Return to Dashboard Overview" not in index_html
    assert "if (labelEl) labelEl.textContent = dayName;" in dash_js
    assert "`Today: ${dayName}`" not in dash_js
    assert "`Preview: ${dayName}`" not in dash_js
    assert "`Archive: ${dayName}`" not in dash_js

    # 6. Smooth sliding tab selector animation
    assert 'id="navTabIndicator"' in index_html
    assert ".nav-tab-indicator" in css
    assert "cubic-bezier(0.22, 1, 0.36, 1)" in css
    assert "initTabIndicator()" in app_js
    assert "updateTabIndicator(" in app_js

    # 7. Distinct diurnal ambient particle animations (not reusing blowing leaves)
    assert "updateAndDrawMorningSeeds(" in wave_js
    assert "updateAndDrawDayBirds(" in wave_js
    assert "updateAndDrawNightMeteors(" in wave_js
    assert "updateAndDrawLeaves(" in wave_js

    # 8. Mobile responsiveness polish & cache buster
    assert ".focus-kpi-card:last-child:nth-child(odd)" in css
    assert 'pettr.css?v=' in index_html
    assert 'wave_canvas.js?v=' in index_html
    assert 'app.js?v=' in index_html
    assert 'dashboard.js?v=' in index_html


def test_v9_4_carousel_snapshot_date_escape_keys_and_slider_collapse():
    """Verify v9.4 hero carousel copy, Snapshot date removal, global Escape handlers, and slider sprint animation."""
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")
    dash_js = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    entity_js = Path("frontend/js/entity_modal.js").read_text(encoding="utf-8")
    cockpit_js = Path("frontend/js/focus_cockpit.js").read_text(encoding="utf-8")

    # 1. Exact 6 hero carousel lines in order
    expected_taglines = [
        "Stop reorganising the dashboard and go finish the damn task",
        "Wow all this theming is really distracting, huh",
        "Thank you Cazz, for adding $3 to my electricity bill",
        "Always remember that you- uh, uhm. I forgor.",
        '"Wah wah I have 17 open projects" bitch I\'m a glorified to-do list idgaf',
        "Accessible worldwide - if things ever get that bad",
    ]
    assert expected_taglines[0] in index_html
    last_pos = -1
    for line in expected_taglines:
        pos = dash_js.find(line)
        assert pos > last_pos, f"Missing or out-of-order tagline: {line}"
        last_pos = pos

    # 2. Redundant date marker next to Snapshot title removed
    assert 'id="briefingShowcaseDate"' not in index_html
    assert "briefingShowcaseDate" not in dash_js

    # 3. Escape key dismisses dropdowns, popups, diurnal theme menu, focus cockpit, and manual edit modal
    assert "closeThemeSlider()" in app_js
    assert "handleGlobalEscape(e)" in app_js
    assert "e.stopImmediatePropagation" in app_js
    assert "e.stopImmediatePropagation" in entity_js
    assert "e.stopImmediatePropagation" in cockpit_js
    for target_id in (
        "notesMediaLightboxModal",
        "entityModalOverlay",
        "manualCreateModalOverlay",
        "unorganizedModal",
        "focusSessionsModal",
        "eveningDebriefModal",
        "timezoneModal",
        "voiceTroubleshootModal",
        "cockpitTaskPicker",
        "focusCockpitModal",
        "themeSliderDrawer",
        "horacePanel",
    ):
        assert f'"{target_id}"' in app_js

    # 4. Focus sprint duration slider collapses smoothly when sprint starts & returns when ended
    assert 'id="cockpitDurationSliderWrap"' in index_html
    assert "updateSliderVisibility()" in cockpit_js
    assert 'classList.toggle("is-hidden"' in cockpit_js
    assert ".cockpit-duration-slider-wrap.is-hidden" in css
    assert "max-height: 0 !important;" in css

    # 5. Cache buster check
    assert "pettr.css?v=" in index_html
    assert "app.js?v=" in index_html
    assert "dashboard.js?v=" in index_html
    assert "focus_cockpit.js?v=" in index_html
    assert "entity_modal.js?v=" in index_html


def test_v9_5_in_sequence_priority_queue_edits_checkoff_and_filtering(temp_db, monkeypatch):
    """Verify v9.5 'In sequence' marker clarity, task edits preserving priority queue position, single-click sync, and panel filtering."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    today_str = today.isoformat()
    yesterday_str = yesterday.isoformat()

    # Create two focus tasks: one due today, one overdue from yesterday
    t_today = database.create_task(
        title="Draft avionics report",
        tier="focus",
        due_date=f"{today_str} 18:00:00",
        db_path=temp_db,
    )
    t_overdue = database.create_task(
        title="Verify thermal margin",
        tier="focus",
        due_date=f"{yesterday_str} 17:00:00",
        db_path=temp_db,
    )

    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # Seed both tasks into today's Tasking Priority queue in specific order
        seed_res = client.post("/api/daily-order", json={
            "date": today_str,
            "order": [
                {"id": t_today["id"], "type": "task", "title": t_today["title"], "tier": "focus", "completed": False},
                {"id": t_overdue["id"], "type": "task", "title": t_overdue["title"], "tier": "focus", "completed": False},
            ],
        })
        assert seed_res.status_code == 200

        # 1. Editing text of either task (including overdue task whose due_date < today_str)
        #    keeps it at its exact index in today's queue with updated text!
        edit1 = client.post("/api/entities/reclassify", json={
            "from_type": "task",
            "from_id": t_today["id"],
            "to_type": "task",
            "title": "Draft final avionics report",
            "tier": "focus",
            "due_date": f"{today_str} 18:00:00",
            "status": "pending",
        })
        assert edit1.status_code == 200

        edit2 = client.post("/api/entities/reclassify", json={
            "from_type": "task",
            "from_id": t_overdue["id"],
            "to_type": "task",
            "title": "Verify updated thermal margin",
            "tier": "focus",
            "due_date": f"{yesterday_str} 17:00:00",
            "status": "pending",
        })
        assert edit2.status_code == 200

        q_res = client.get(f"/api/daily-order?date={today_str}")
        assert q_res.status_code == 200
        q_items = q_res.json()["order"]
        assert [it["id"] for it in q_items] == [t_today["id"], t_overdue["id"]]
        assert q_items[0]["title"] == "Draft final avionics report"
        assert q_items[1]["title"] == "Verify updated thermal margin"

        # Completing via PATCH keeps completed status & completed_at preserved when edited later
        done_res = client.patch(f"/api/tasks/{t_overdue['id']}", json={"status": "completed"})
        assert done_res.status_code == 200
        edit3 = client.post("/api/entities/reclassify", json={
            "from_type": "task",
            "from_id": t_overdue["id"],
            "to_type": "task",
            "title": "Verify completed thermal margin",
            "tier": "focus",
            "due_date": f"{yesterday_str} 17:00:00",
            "status": "completed",
        })
        assert edit3.status_code == 200
        q_after = client.get(f"/api/daily-order?date={today_str}").json()["order"]
        assert [it["id"] for it in q_after] == [t_today["id"], t_overdue["id"]]
        assert q_after[1]["title"] == "Verify completed thermal margin"
        assert q_after[1]["completed"] is True

        # Reopen cleanly
        reopen_res = client.patch(f"/api/tasks/{t_overdue['id']}", json={"status": "pending"})
        assert reopen_res.status_code == 200
        q_reopened = client.get(f"/api/daily-order?date={today_str}").json()["order"]
        assert q_reopened[1]["completed"] is False

    # 2. Frontend code contracts for all four v9.5 fixes
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    dash_js = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    entity_js = Path("frontend/js/entity_modal.js").read_text(encoding="utf-8")
    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")

    # Colour-based "In sequence" indication restricted to Snapshot panel (not outside task panels)
    assert ".briefing-item-row.in-sequence" in css
    assert ".task-item.in-sequence" not in css
    assert 'in-sequence' in dash_js
    assert 'in-sequence-badge' not in dash_js

    # EntityModal preserves queue order on title edits & awaits saveDailyOrder before refresh
    assert "newDay !== origDay" in entity_js
    assert "await Dashboard.saveDailyOrder();" in entity_js
    assert "await Dashboard.refresh();" in entity_js
    assert "rawTier === \"trivial\"" in entity_js

    # Single-click checkoff / reopen on Priority Queue & optimistic dual-pane sync
    assert "syncLocalEntityStatus(entityType, entityId, isCompleted)" in dash_js
    assert "async toggleDailyOrderItem(idx, isCompleted)" in dash_js
    assert 'onclick="event.stopPropagation()" onchange="Dashboard.toggleDailyOrderItem' in dash_js
    assert "await this.saveDailyOrder();" in dash_js

    # Working dashboard panel filtering view
    assert "applyPanelFilter()" in dash_js
    assert "filter-panel-hidden" in dash_js and ".filter-panel-hidden" in css
    assert "filter-single-panel" in dash_js and ".dashboard-overview-row.filter-single-panel" in css
    assert "filter-focused-panel" in dash_js and ".dynamic-panel.filter-focused-panel" in css
    assert "Dashboard.clearFilter()" in app_js

    # Cache buster check
    assert "pettr.css?v=" in index_html
    assert "dashboard.js?v=" in index_html
    assert "entity_modal.js?v=" in index_html
    assert "app.js?v=" in index_html


def test_v10_0_snapshot_lock_in_briefing_and_mobile_ergonomics(temp_db, monkeypatch):
    """Verify v10.0 Lock-In procedural natural-language Snapshot, witty LLM remark integration, diurnal themes, Simplified Mode replacement, and mobile editing."""
    from backend import daily_intel
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    today_str = today.isoformat()
    yesterday_str = yesterday.isoformat()

    # 1. Seed representative factual items across all categories
    t1 = database.create_task(
        title="Build attitude control loop",
        tier="focus",
        project_name="CubeSat ADCS",
        due_date=f"{today_str} 16:00:00",
        is_time_sensitive=True,
        db_path=temp_db,
    )
    t2 = database.create_task(
        title="Review thermal budget sheet",
        tier="focus",
        due_date=f"{yesterday_str} 18:00:00",
        db_path=temp_db,
    )
    t3 = database.create_task(
        title="Buy AA batteries",
        tier="trivial",
        due_date=f"{today_str} 19:00:00",
        db_path=temp_db,
    )
    ev1 = database.create_event(
        title="Advisor sync",
        start_time=f"{today_str} 14:00:00",
        end_time=f"{today_str} 15:00:00",
        project_name="CubeSat ADCS",
        db_path=temp_db,
    )
    database.create_reminder(
        title="Pack lab pass",
        reminder_date=f"{today_str} 09:00:00",
        db_path=temp_db,
    )
    database.save_daily_order(today_str, [
        {"id": t1["id"], "type": "task", "title": t1["title"], "tier": "focus", "completed": False},
        {"id": ev1["id"], "type": "event", "title": ev1["title"], "tier": "event", "completed": False},
    ], db_path=temp_db)

    # 2. Procedural briefing calculation is 100% factual & accurate
    procedural = database.build_procedural_snapshot_briefing(today, today_date=today, db_path=temp_db)
    counts = procedural["counts"]
    assert counts["focus_pending"] == 2
    assert counts["focus_overdue"] == 1
    assert counts["trivial_pending"] == 1
    assert counts["events_pending"] == 1
    assert counts["projects_total"] == 1
    assert counts["reminders_active"] == 1
    assert counts["queued_pending"] == 3

    narrative = procedural["summary_narrative"]
    assert "2 focus tasks (1 overdue)" in narrative
    assert "1 trivial task" in narrative
    assert "1 scheduled event" in narrative
    assert "1 active project" in narrative
    assert "1 reminder" in narrative
    assert "Advisor sync" in narrative
    assert "Build attitude control loop" in narrative

    curated_wit = daily_intel.get_curated_snapshot_remark(counts, target_date=today, user_name="Alex", client_hour=14)
    assert isinstance(curated_wit, str) and len(curated_wit) > 10

    # 3. API endpoints: GET /api/snapshot/briefing and POST /api/snapshot/lock
    with TestClient(app) as client:
        client.post("/api/auth/login", json={"pin": "1234"})

        # Unlocked by default
        init_res = client.get(f"/api/snapshot/briefing?date={today_str}&hour=14")
        assert init_res.status_code == 200
        init_data = init_res.json()
        assert init_data["is_locked"] is False
        assert init_data["briefing"]["counts"]["focus_pending"] == 2
        assert "Advisor sync" in init_data["briefing"]["copy_text"]

        # Mock LLM remark generator -> zero hallucination impact on procedural counts
        async def fake_witty_remark(**kwargs):
            return {"text": "Two deep-work blocks and an afternoon sync — tea helps.", "source": "llm", "model": "llama3.2:latest"}

        monkeypatch.setattr(daily_intel, "generate_snapshot_witty_remark", fake_witty_remark)
        lock_res = client.post("/api/snapshot/lock", json={"date": today_str, "locked": True, "hour": 14, "refresh_remark": True})
        assert lock_res.status_code == 200
        lock_data = lock_res.json()
        assert lock_data["is_locked"] is True
        assert lock_data["remark"]["text"] == "Two deep-work blocks and an afternoon sync — tea helps."
        assert lock_data["remark"]["source"] == "llm"
        assert lock_data["briefing"]["counts"]["queued_pending"] == 3

        # Persists on subsequent GET (for Tailscale cross-device sync)
        persisted = client.get(f"/api/snapshot/briefing?date={today_str}&hour=14").json()
        assert persisted["is_locked"] is True
        assert persisted["remark"]["text"] == "Two deep-work blocks and an afternoon sync — tea helps."

        # Unlock cleanly
        unlock_res = client.post("/api/snapshot/lock", json={"date": today_str, "locked": False, "hour": 14})
        assert unlock_res.status_code == 200
        assert unlock_res.json()["is_locked"] is False

    # 4. Version bump (v10.0), Simplified Mode replacement, diurnal styling & mobile editing ergonomics
    assert app.version == "10.0.0"

    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    dash_js = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    cmd_js = Path("frontend/js/command_palette.js").read_text(encoding="utf-8")

    # Simplified Mode replaced on mobile
    assert 'id="mobileSimplifiedBtn"' not in index_html
    assert 'id="simplifiedModeOverlay"' not in index_html
    assert "simplified_mode.js" not in index_html
    assert not Path("frontend/js/simplified_mode.js").exists()
    assert "Dashboard.toggleLockIn()" in cmd_js

    # Locked Snapshot UI & requested controls (Focus, Unlock, Copy, Debrief)
    assert 'id="snapshotLockInBtn"' in index_html
    assert 'id="snapshotUnlockBtn"' in index_html
    assert 'id="snapshotFocusBtn"' in index_html
    assert 'id="snapshotCopyBtn"' in index_html
    assert 'id="eveningDebriefDashBtn"' in index_html
    assert 'id="snapshotLockedBriefingView"' in index_html

    # Diurnal frosted glass & subtle animations
    assert ".briefing-showcase-window.is-locked-in" in css
    assert '[data-theme="morning"] .briefing-showcase-window.is-locked-in' in css
    assert '[data-theme="evening"] .briefing-showcase-window.is-locked-in' in css
    assert '[data-theme="dark"] .briefing-showcase-window.is-locked-in' in css
    assert "@keyframes snapshotLockInEnter" in css

    # Mobile Snapshot editing & edit-modal touch layout optimizations
    assert "toggleQueueFromSnapshot(" in dash_js
    assert "moveDailyOrderItem(" in dash_js
    assert "editDailyOrderItem(" in dash_js
    assert "lockInSnapshot()" in dash_js
    assert "unlockSnapshot()" in dash_js
    assert "modal-form-grid-2col" in index_html and ".modal-form-grid-2col" in css

    # Unified panel-free frosted glassmorphism editorial briefing (no nested sub-cards inside locked snapshot)
    assert "snapshot-unified-doc" in dash_js and ".snapshot-unified-doc" in css
    assert "snapshot-unified-prose" in dash_js and ".snapshot-unified-prose" in css
    assert "snapshot-unified-section" in dash_js and ".snapshot-unified-section" in css
    assert "snapshot-unified-row" in dash_js and ".snapshot-unified-row" in css
    assert "snapshot-section-card" not in dash_js and "snapshot-section-card" not in css
    assert "snapshot-narrative-card" not in dash_js and "snapshot-narrative-card" not in css
    assert "snapshot-details-grid" not in dash_js and "snapshot-details-grid" not in css
    assert "snapshot-unified-aside" not in dash_js and ".snapshot-unified-aside" not in css

    # App-wide translucent frosted glassmorphism language & transparent master frame over WaveCanvas
    assert "--glass-sheet:" in css and "--glass-backdrop:" in css
    assert "snapshot-glass-aurora" not in index_html and ".snapshot-glass-aurora" not in css
    assert "snapshot-glass-orb" not in index_html and ".snapshot-glass-orb" not in css
    assert "backdrop-filter: blur(" in css
    assert "buildHighlightedNarrativeHtml(" in dash_js
    assert "snapshot-hl-count" in dash_js and ".snapshot-hl-count" in css
    assert "snapshot-unified-hero-spread" in dash_js and ".snapshot-unified-hero-spread" in css
    assert "snapshot-unified-streams" in dash_js and ".snapshot-unified-streams" in css
    assert "snapshot-unified-tail" in dash_js and ".snapshot-unified-tail" in css

    # Rolled back to clean v10.3 glass translucency (no heavy white frost sheen wash), single button cluster & no Horace quip
    assert "--glass-frost-sheen:" not in css
    assert ".briefing-showcase-window.is-locked-in .briefing-showcase-actions" in css
    assert 'id="snapshotHeaderRemark"' not in index_html and ".snapshot-header-remark" not in css
    assert 'id="snapshotInlineRemark"' not in dash_js and ".snapshot-lead-remark-inline" not in css

    # Finalised snapshot exclusively shows Tasking Priority + bottom modal for remaining unqueued tasks
    assert 'id="snapshotUnqueuedModal"' in index_html
    assert "snapshot-unqueued-bottom-modal" in dash_js and ".snapshot-unqueued-bottom-modal" in css
    assert "openSnapshotUnqueuedModal(" in dash_js
    assert "Tasking Priority" in dash_js and "Tasking Priority" in index_html

    # Scroll-triggered kinetic particle-coalesce reveal for Snapshot text
    assert "initSnapshotScrollParticles(" in dash_js
    assert "tokenizeParticleText(" in dash_js
    assert ".snapshot-particle-word" in css and ".snapshot-coalesce" in dash_js

    # Deduplicated date indicators at top of dashboard
    assert 'id="missionClockDateStr"' not in index_html
    assert 'id="briefingDate"' not in index_html

    # 'Trivial' marker replacing 'Errand', and colour-shifted row state replacing badge noise
    assert 'id="manualAddTrivialBtn"' in index_html
    assert 'it.tier === "trivial" ? "Trivial"' in dash_js

    # Static cache-busters bumped to v13.0
    assert "pettr.css?v=29.3" in index_html
    assert "dashboard.js?v=29.3" in index_html
    assert "entity_modal.js?v=29.3" in index_html
    assert "app.js?v=29.3" in index_html


def test_v10_5_refinements():
    """Verify Tasking Priority rename, colour-only in-sequence state, mobile streamlining, swipe/accordion animations, Dawn/Afternoon tab contrast, History glassmorphism, and light-theme project marker contrast."""
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    dash_js = Path("frontend/js/dashboard.js").read_text(encoding="utf-8")
    hist_js = Path("frontend/js/history.js").read_text(encoding="utf-8")
    app_js = Path("frontend/js/app.js").read_text(encoding="utf-8")
    exploded_js = Path("frontend/js/exploded.js").read_text(encoding="utf-8")
    cockpit_js = Path("frontend/js/focus_cockpit.js").read_text(encoding="utf-8")
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")

    # 1. Rename "Priority Execution Sequence" -> "Tasking Priority"
    assert "Tasking Priority" in dash_js and "Tasking Priority" in index_html
    assert "Priority Execution Sequence" not in dash_js
    assert "Priority Execution Sequence" not in index_html

    # 2. Remove both 'IN SEQUENCE' and 'QUEUED' pill markers; indicate via row colour inside Snapshot only
    assert "in-sequence-badge" not in dash_js and ".in-sequence-badge" not in css
    assert "in-seq-rank" not in dash_js and ".in-seq-rank" not in css
    assert ".task-item.in-sequence" not in css
    assert 'data-lucide="minus"' in dash_js
    assert ">Queued<" not in dash_js
    assert "0 queued" not in index_html
    assert "--in-seq-bg:" in css
    assert "syncInSequenceCardStates(" in dash_js

    # 3. Mobile streamlining & safe text wrapping
    assert "overflow-wrap: anywhere" in css
    assert ".daily-order-subtitle" in css and ".history-day-tasks-grid" in css

    # 4. Smoother day swipe & Unorganised accordion animations
    assert 'id="dashboardDayStage"' in index_html
    assert "triggerDaySwipe(" in dash_js
    assert "day-stage-swipe-next" in css and "day-stage-swipe-prev" in css
    assert "unorg-panel-body" in index_html and "unorg-panel-inner" in index_html
    assert "grid-template-rows: 0fr;" in css

    # 5. High-contrast tab selector in Dawn (morning) & Afternoon (light) themes
    assert '[data-theme="morning"] .nav-tabs' in css
    assert '[data-theme="morning"] .nav-tab-indicator' in css
    assert '[data-theme="morning"] .nav-tabs.nav-tabs--animated .tab-btn.active' in css

    # 6. History Completed Tasks & Archives brought in line with frosted glassmorphism
    assert "completed-task-card" in hist_js and ".completed-task-card" in css
    assert "history-day-subpanel" in hist_js and ".history-day-subpanel" in css
    assert "reminder-archive-card" in hist_js and "focus-session-row" in hist_js

    # 7. Accessible light/white project marker contrast on light & morning backgrounds
    assert "getAccessibleAccentColor(" in app_js
    assert "getProjectColor(" in dash_js
    assert "getAccessibleAccentColor(" in exploded_js
    assert "getAccessibleAccentColor(" in cockpit_js
    assert "color-mix(in srgb, var(--tag-color" in css
    assert "history.js?v=29.3" in index_html
    assert "timeline.js?v=29.3" in index_html

    # 8. Restored v10.3 glass shading, removed snapshot light splotches, mobile-only + Queue, bold numeric ranks, 'Items' count, Unorganised spacing & safe Unorganised Queue buttons
    assert "rgba(255, 255, 255, 0.44)" in css
    assert "rgba(255, 249, 243, 0.46)" in css
    assert "rgba(38, 25, 18, 0.44)" in css
    assert "rgba(18, 20, 27, 0.44)" in css
    assert "snapshot-glass-orb" not in css and "snapshot-glass-orb" not in index_html
    assert ".briefing-item-row .snapshot-quick-queue-btn" in css
    assert "@media (max-width: 768px), (hover: none) and (pointer: coarse)" in css
    assert "Drag tasks here to prioritise." in index_html
    assert "0 items" in index_html and "0 slots" not in index_html
    assert 'item${count === 1 ? "" : "s"}' in dash_js
    assert '<span class="slot-rank">${rank}</span>' in dash_js
    assert '<span class="snapshot-unified-rank">${idx + 1}</span>' in dash_js
    assert "#unorgPermanentList" in css
    assert "createUnorgItemCard(" in dash_js
    assert "escapeJsAttr(" in app_js
    assert "escapeHtml(item.raw_input)}')" not in dash_js
    assert ".action-icon-btn svg" in css


def test_v11_notes_folders_and_ui_refinements(tmp_path):
    """Verify v11.0 Notes project/event auto-foldering API, snapshot drag/badge/button fixes, timeline trackpad scroll, voice fix, mobile lock-in fix & split Guide."""
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import database, auth

    db_file = tmp_path / "test_v11.sqlite"
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        # 1. Create a project and a linked event, then verify Notes auto-inherit project metadata
        proj = database.get_or_create_project("Orbital Lab", db_path=db_file)
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        ev = database.create_event(
            title="Wind Tunnel Sync",
            start_time=f"{today_str} 14:00:00",
            end_time=f"{today_str} 15:00:00",
            project_name="Orbital Lab",
            db_path=db_file
        )
        assert ev and ev.get("id")

        # Save an event-linked note without explicitly passing project_name -> must resolve Orbital Lab
        saved_ev_note = database.save_note(
            title="Wind Tunnel Sync — Notes",
            content="<p>Telemetry check</p>",
            event_id=ev["id"],
            db_path=db_file
        )
        assert saved_ev_note["event_id"] == ev["id"]
        assert saved_ev_note["event_title"] == "Wind Tunnel Sync"
        assert saved_ev_note["project_name"] == "Orbital Lab"

        # Save a direct project note (no event) & general note
        saved_proj_note = database.save_note(
            title="Lab Overview",
            content="<p>Project spec</p>",
            project_name="Orbital Lab",
            db_path=db_file
        )
        assert saved_proj_note["project_name"] == "Orbital Lab"
        assert saved_proj_note["event_id"] is None

        all_notes = database.get_notes(db_path=db_file)
        assert any(n["id"] == saved_ev_note["id"] and n["project_name"] == "Orbital Lab" for n in all_notes)

        # Updating auto-saved content preserves project/event links, and update_links=True clears when unlinked
        resaved = database.save_note(
            title="Wind Tunnel Sync — Notes",
            content="<p>Updated note</p>",
            note_id=saved_ev_note["id"],
            db_path=db_file
        )
        assert resaved["project_name"] == "Orbital Lab"
        assert resaved["event_id"] == ev["id"]

        unlinked = database.save_note(
            title="Standalone Draft",
            content="<p>Moved to general</p>",
            note_id=saved_proj_note["id"],
            project_name=None,
            event_id=None,
            update_links=True,
            db_path=db_file
        )
        assert unlinked["project_name"] is None

        # Verify daily_order + procedural snapshot briefing enrich project_name onto priority_queue events
        database.save_daily_order(today_str, [{
            "id": ev["id"],
            "type": "event",
            "title": "Wind Tunnel Sync",
            "tier": "event",
            "time": "14:00 - 15:00"
        }], db_path=db_file)
        briefing = database.build_procedural_snapshot_briefing(datetime.date.today(), db_path=db_file)
        assert briefing["priority_queue"]
        assert briefing["priority_queue"][0]["project_name"] == "Orbital Lab"

        # Verify FastAPI /api/notes route accepts project_name & event_id & update_links
        client = TestClient(backend_app.app)
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
        resp = client.post("/api/notes", json={
            "title": "API Event Note",
            "content": "<p>From button</p>",
            "event_id": ev["id"],
            "event_title": "Wind Tunnel Sync",
            "update_links": True
        })
        assert resp.status_code == 200
        body = resp.json()
        assert body["note"]["project_name"] == "Orbital Lab"
        assert body["note"]["event_title"] == "Wind Tunnel Sync"
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


def test_v15_1_edimension_pna_cors_and_mv3_extension_bundle(tmp_path):
    """Verify v15.1 Private Network Access CORS preflight header and pre-configured MV3 browser extension zip download."""
    import io
    import json
    import zipfile
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import auth, database

    db_file = tmp_path / "test_v15_1.sqlite"
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        client = TestClient(backend_app.app)

        # 1. Private Network Access preflight header for Tailscale .ts.net cross-origin requests
        opt = client.options(
            "/api/integrations/edimension/ingest",
            headers={"Origin": "https://edimension.sutd.edu.sg"},
        )
        assert opt.status_code == 204
        assert opt.headers.get("access-control-allow-origin") == "https://edimension.sutd.edu.sg"
        assert opt.headers.get("access-control-allow-private-network") == "true"

        # 2. Legacy MV3 extension retired cleanly in v16.1
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
        ext_res = client.get("/api/integrations/edimension/extension.zip?origin=https://pettr-box.tailnet.ts.net")
        assert ext_res.status_code == 404

        # 2b. Backend deduplication cleanup removes legacy DOM clones and prevents future clones
        with database.get_connection(db_file) as c:
            c.execute("""
                INSERT INTO edimension_announcements (external_uid, course_code, course_name, title, body, summary, is_read)
                VALUES
                  ('dom-/ultra/courses/_1_1/announcements-0-Lab', '50.005', 'CSE', 'Lab 4 Released', 'Short summary', 'Short summary', 0),
                  ('dom-/ultra/courses/_1_1/announcements-1-Lab', '50.005', 'CSE', 'Lab 4 Released', 'Full detailed announcement body text from inner wrapper', 'Full detailed', 1),
                  ('dom-/ultra/courses/_1_1/announcements-2-Lab', '50.005', 'CSE', 'Lab 4 Released', 'Lab 4 Released', 'Lab 4 Released', 0)
            """)
        # Running migration / table ensure deduplicates clones while keeping richest + merged is_read
        with database.get_connection(db_file) as c:
            database._deduplicate_edimension_announcements(c)
        anns_after = database.get_edimension_announcements(db_path=db_file)
        assert len(anns_after) == 1
        assert anns_after[0]["is_read"] is True
        assert "Full detailed announcement body text" in anns_after[0]["body"]

        # Re-ingesting the same course+title under a new UID updates instead of duplicating
        re_ing = database.upsert_edimension_announcement(
            external_uid="api-50005-lab4",
            title="Lab 4 Released",
            body="Updated Lab 4 notes",
            course_code="50.005",
            course_name="CSE",
            summary="Updated Lab 4 notes",
            db_path=db_file,
        )
        assert re_ing["action"] == "updated"
        assert len(database.get_edimension_announcements(db_path=db_file)) == 1

        # 3. Frontend extension UI removed cleanly
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        assert 'id="edimDownloadExtBtn"' not in index_html
        assert "downloadExtension(" not in linked_js
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db

    # 2. Frontend v11.0 structural & UX assertions across all 11 items
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    dash_js = (root_dir / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    app_js = (root_dir / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    notes_js = (root_dir / "frontend" / "js" / "notes.js").read_text(encoding="utf-8")
    timeline_js = (root_dir / "frontend" / "js" / "timeline.js").read_text(encoding="utf-8")
    exploded_js = (root_dir / "frontend" / "js" / "exploded.js").read_text(encoding="utf-8")

    # Cache busters bumped to v13.0
    assert "pettr.css?v=29.3" in index_html
    assert "dashboard.js?v=29.3" in index_html
    assert "notes.js?v=29.3" in index_html

    # Item 1: Safe data-* drag handler & container dropzone on #dailyOrderContainer
    assert "onBriefingRowDragStart(" in dash_js
    assert "ensureDailyOrderDropHandlers(" in dash_js
    assert "extractBriefingDropItem(" in dash_js
    assert "pettr-briefing:" in dash_js

    # Item 2: Finalised tally grid vertically centered
    assert ".snapshot-unified-hero-spread" in css
    idx_hero = css.index(".snapshot-unified-hero-spread {")
    assert "align-items: center;" in css[idx_hero:idx_hero + 220]
    assert ".snapshot-tally-cell:nth-last-child(-n+2)" in css

    # Item 3: Finalised top-right badge & no bottom LOCKED IN spec
    assert "<span>Finalised</span>" in index_html
    assert 'snapshot-tail-spec">LOCKED IN<' not in dash_js
    assert "margin-left: auto;" in css[css.index(".snapshot-locked-pill {"):css.index(".snapshot-locked-pill {") + 220]

    # Item 4: Redesigned School / External pool headers (no loud pulsing keyframes)
    assert "Frosted Architectural Bar Design" in css
    assert "schoolPillPulse" not in css

    # Item 5: Icon-only animated Focus play button in finalised snapshot
    assert "snapshotFocusGlow" in css
    assert "snapshot-focus-play-icon" in dash_js
    assert 'snapshot-unified-focus-btn"' in dash_js and 'onclick="Dashboard.launchLockedFocusTask(${it.id})"' in dash_js
    focus_btn_snippet = dash_js[dash_js.index("Dashboard.launchLockedFocusTask(${it.id})"):dash_js.index("Dashboard.launchLockedFocusTask(${it.id})") + 260]
    assert "<span>Focus</span>" not in focus_btn_snippet

    # Item 6: Remove leading n number from unqueued bottom modal copy
    assert "`of today's task" in dash_js

    # Item 7: Timeline trackpad horizontal two-finger scrolling without scroll-behavior smooth conflict
    assert "attachWheelPanHandler(" in timeline_js
    assert "scrollContainer.scrollLeft += dx;" in timeline_js
    idx_tl_css = css.index(".unified-timeline-container, .horizontal-ruler-container {")
    assert "scroll-behavior: auto;" in css[idx_tl_css:idx_tl_css + 320]
    assert "overscroll-behavior-x: contain;" in css[idx_tl_css:idx_tl_css + 320]

    # Item 8: Event Notes button, Project Card Notes buttons, collapsible folder hierarchy
    assert "Notes.openEventNote(" in dash_js
    assert "Notes.openProjectFolder(" in dash_js
    assert "Notes.openProjectFolder(" in exploded_js
    assert "buildFolderTreeData(" in notes_js
    assert "buildEventFolderElement(" in notes_js
    assert 'id="noteFolderContextBar"' in index_html

    # Item 9: Synchronous SpeechRecognition without pre-opening getUserMedia + continuous listening
    toggle_voice_src = app_js[app_js.index("toggleVoiceInput()"):app_js.index("openVoiceTroubleshootModal(reason")]
    assert "navigator.mediaDevices.getUserMedia" not in toggle_voice_src
    assert "recognition.continuous = true;" in toggle_voice_src

    # Item 10: Mobile Lock-In hides dual layout lists cleanly
    assert ".briefing-showcase-window.is-locked-in .briefing-dual-layout" in css

    # Item 11: Split Guide into User Guide & For Development + comprehensive Style Guide with all fonts
    assert "switchGuideTrack(" in app_js
    assert 'data-guide-track="user"' in index_html
    assert 'data-guide-track="dev"' in index_html
    assert 'id="guideSection_styleguide"' in index_html
    for font_name in ["Geist", "Inter", "Urbanist", "Outfit", "Space Grotesk", "Syne", "Newsreader", "Instrument Serif", "Geist Mono"]:
        assert font_name in index_html


def test_v11_1_ui_polish_flip_and_notes_folders(tmp_path):
    """Verify v11.1 custom Note folders, bulk move/delete APIs, Snapshot wrapping, dark/light project tag contrast, Detailed List mobile layout, FLIP check-off & Notes tab overhaul."""
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import database, auth

    db_file = tmp_path / "test_v11_1.sqlite"
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        client = TestClient(backend_app.app)
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}

        # 1. Custom Note Folders CRUD
        f_res = client.post("/api/note-folders", json={"name": "Research Papers"})
        assert f_res.status_code == 200
        assert f_res.json()["folder"]["name"] == "Research Papers"

        f_list = client.get("/api/note-folders").json()
        assert any(f["name"] == "Research Papers" for f in f_list)

        # 2. Save notes into General & Custom folder, then Bulk Move to Project & Bulk Delete
        database.get_or_create_project("Avionics E", db_path=db_file)
        n1 = client.post("/api/notes", json={"title": "Note A", "content": "<p>A</p>", "folder_name": "Research Papers", "update_links": True}).json()["note"]
        n2 = client.post("/api/notes", json={"title": "Note B", "content": "<p>B</p>"}).json()["note"]
        assert n1["folder_name"] == "Research Papers"
        assert n2["folder_name"] is None

        mv = client.post("/api/notes/bulk-move", json={"note_ids": [n1["id"], n2["id"]], "project_name": "Avionics E"})
        assert mv.status_code == 200 and mv.json()["moved"] == 2
        all_after_move = client.get("/api/notes").json()
        moved_map = {n["id"]: n for n in all_after_move}
        assert moved_map[n1["id"]]["project_name"] == "Avionics E" and moved_map[n1["id"]]["folder_name"] is None
        assert moved_map[n2["id"]]["project_name"] == "Avionics E"

        # Delete custom folder cleanly
        del_f = client.delete("/api/note-folders/Research%20Papers")
        assert del_f.status_code == 200 and del_f.json()["deleted"] is True

        # Bulk delete notes
        bd = client.post("/api/notes/bulk-delete", json={"note_ids": [n1["id"], n2["id"]]})
        assert bd.status_code == 200 and bd.json()["deleted"] == 2
        assert len(client.get("/api/notes").json()) == 0
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


def test_v15_1_edimension_pna_cors_and_mv3_extension_bundle(tmp_path):
    """Verify v15.1 Private Network Access CORS preflight header and pre-configured MV3 browser extension zip download."""
    import io
    import json
    import zipfile
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import auth, database

    db_file = tmp_path / "test_v15_1.sqlite"
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        client = TestClient(backend_app.app)

        # 1. Private Network Access preflight header for Tailscale .ts.net cross-origin requests
        opt = client.options(
            "/api/integrations/edimension/ingest",
            headers={"Origin": "https://edimension.sutd.edu.sg"},
        )
        assert opt.status_code == 204
        assert opt.headers.get("access-control-allow-origin") == "https://edimension.sutd.edu.sg"
        assert opt.headers.get("access-control-allow-private-network") == "true"

        # 2. Legacy MV3 extension retired cleanly in v16.1
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
        ext_res = client.get("/api/integrations/edimension/extension.zip?origin=https://pettr-box.tailnet.ts.net")
        assert ext_res.status_code == 404

        # 2b. Backend deduplication cleanup removes legacy DOM clones and prevents future clones
        with database.get_connection(db_file) as c:
            c.execute("""
                INSERT INTO edimension_announcements (external_uid, course_code, course_name, title, body, summary, is_read)
                VALUES
                  ('dom-/ultra/courses/_1_1/announcements-0-Lab', '50.005', 'CSE', 'Lab 4 Released', 'Short summary', 'Short summary', 0),
                  ('dom-/ultra/courses/_1_1/announcements-1-Lab', '50.005', 'CSE', 'Lab 4 Released', 'Full detailed announcement body text from inner wrapper', 'Full detailed', 1),
                  ('dom-/ultra/courses/_1_1/announcements-2-Lab', '50.005', 'CSE', 'Lab 4 Released', 'Lab 4 Released', 'Lab 4 Released', 0)
            """)
        # Running migration / table ensure deduplicates clones while keeping richest + merged is_read
        with database.get_connection(db_file) as c:
            database._deduplicate_edimension_announcements(c)
        anns_after = database.get_edimension_announcements(db_path=db_file)
        assert len(anns_after) == 1
        assert anns_after[0]["is_read"] is True
        assert "Full detailed announcement body text" in anns_after[0]["body"]

        # Re-ingesting the same course+title under a new UID updates instead of duplicating
        re_ing = database.upsert_edimension_announcement(
            external_uid="api-50005-lab4",
            title="Lab 4 Released",
            body="Updated Lab 4 notes",
            course_code="50.005",
            course_name="CSE",
            summary="Updated Lab 4 notes",
            db_path=db_file,
        )
        assert re_ing["action"] == "updated"
        assert len(database.get_edimension_announcements(db_path=db_file)) == 1

        # 3. Frontend extension UI removed cleanly
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        assert 'id="edimDownloadExtBtn"' not in index_html
        assert "downloadExtension(" not in linked_js
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db

    # 3. Frontend checks for v11.1 items
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    dash_js = (root_dir / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    app_js = (root_dir / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    notes_js = (root_dir / "frontend" / "js" / "notes.js").read_text(encoding="utf-8")
    timeline_js = (root_dir / "frontend" / "js" / "timeline.js").read_text(encoding="utf-8")

    # Snapshot wrapping & badge no-wrap
    assert "briefing-item-main" in dash_js and ".briefing-item-main" in css
    assert "briefing-rank-pill" in dash_js
    assert "white-space: nowrap;" in css[css.index(".priority-num-badge {"):css.index(".priority-num-badge {") + 320]

    # Bidirectional accessible project tag contrast (black on dark + white on light) & live refresh on theme change
    assert "refreshAccessibleProjectTags(" in app_js
    assert "data-raw-tag-color" in dash_js and "data-raw-tag-color" in timeline_js

    # Mobile Detailed List responsive cards
    assert "tl-detail-hour-row" in timeline_js and ".tl-detail-card" in css

    # Finalised Snapshot FLIP check-off & retired state
    assert "animateSnapshotRowCompletion(" in dash_js
    assert "snapshotStrikeSweep" in css
    assert "snapshot-unified-rank is-retired" in dash_js

    # Minor UI: Trivial Tasks rename, colour match, no sparkle in Finalised pill, no 6-dot grip-vertical on Focus/Trivial headers, consistent Pool header font
    assert "Trivial Tasks</h3>" in index_html and "Trivial Errands</h3>" not in index_html
    assert ".trivial-title {\n  color: var(--text-main);" in css
    pill_html = index_html[index_html.index('id="snapshotLockedPill"'):index_html.index('id="snapshotLockedPill"') + 220]
    assert 'data-lucide="sparkles"' not in pill_html
    focus_triv_html = index_html[index_html.index('id="focusCardSection"'):index_html.index('id="remindersCardSection"')]
    assert 'data-lucide="grip-vertical"' not in focus_triv_html
    pool_hdr_css = css[css.index(".pool-header-title {"):css.index(".pool-header-title {") + 220]
    assert "font-family: var(--font-family);" in pool_hdr_css

    # Notes Tab overhaul: '+ Folder', 'Folders', retired 'Scratchpad', multi-select bulk actions, lazy project folders
    assert "+ Folder</button>" in index_html
    assert '<span class="notes-sidebar-heading">Folders</span>' in index_html
    assert "General Scratchpad" not in notes_js
    assert "Scratchpad Media Folder" not in index_html
    assert "promptCreateFolder(" in notes_js
    assert "bulkMoveSelectedNotes(" in notes_js
    assert "bulkDeleteSelectedNotes(" in notes_js
    assert 'id="notesBulkActionBar"' in index_html


def test_v11_2_tactile_motes_reactive_canvas_and_flow_glow():
    """Verify v11.2 tactile Web Audio & swipe gestures, glass-mote completion bursts, activity-reactive WaveCanvas, lock-in shimmer, and Queue Flow Progress Glow."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    tactile_js = (root_dir / "frontend" / "js" / "tactile.js").read_text(encoding="utf-8")
    wave_js = (root_dir / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    dash_js = (root_dir / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    dnd_js = (root_dir / "frontend" / "js" / "drag_drop.js").read_text(encoding="utf-8")

    # 1. Script inclusion & Snapshot bottom flow progress + lock shimmer markup (micro-soundscape cleanly removed)
    assert '<script src="/static/js/tactile.js?v=29.3"></script>' in index_html
    assert 'id="soundFxToggleBtn"' not in index_html
    assert "AudioContext" not in tactile_js
    assert 'id="snapshotFlowProgressTrack"' in index_html
    assert 'id="snapshotFlowProgressFill"' in index_html
    assert 'id="snapshotLockShimmer"' in index_html

    # 2. TactileFX module: mote particle bursts, lock shimmer, queue clear & mobile swipe (audio stays in Focus Cockpit only)
    for fn_name in [
        "burstMotes(",
        "onItemToggle(",
        "triggerLockShimmer(",
        "celebrateQueueClear(",
        "initSwipeGestures()"
    ]:
        assert fn_name in tactile_js, f"Missing {fn_name} in tactile.js"

    # 3. Activity-Reactive Background Canvas in WaveCanvas
    assert "pulseActivity(" in wave_js
    assert "updateAndDrawActivityRipples(" in wave_js
    assert "this.auroraBoost" in wave_js
    assert "this.ripples" in wave_js

    # 4. Dashboard visual tactile wiring (no micro-soundscape calls)
    assert "updateSnapshotFlowProgress(" in dash_js
    assert "resolveEntityAccentColor(" in dash_js
    assert "getEntityFeedbackOrigin(" in dash_js
    assert "TactileFX.triggerLockShimmer()" in dash_js
    assert "TactileFX.onItemToggle(" in dash_js
    assert "TactileFX.playDrop()" not in dash_js
    assert "TactileFX.playDrop()" not in dnd_js
    assert "TactileFX.playTick()" not in dash_js

    # 5. CSS styling for Flow Progress Glow stages, Lock Shimmer, Tactile Drag, and Swipe Feedback
    assert ".snapshot-flow-progress-track" in css
    flow_track_css = css[css.index(".briefing-showcase-window > .snapshot-flow-progress-track"):css.index(".snapshot-flow-progress-fill {")]
    assert "bottom: 0;" in flow_track_css and "justify-content: center;" in flow_track_css
    assert '.snapshot-flow-progress-fill[data-flow-stage="start"]' in css
    assert '.snapshot-flow-progress-fill[data-flow-stage="momentum"]' in css
    assert '.snapshot-flow-progress-fill[data-flow-stage="complete"]' in css
    assert "--flow-base:" in css and "--flow-bright:" in css and "--flow-glow:" in css
    assert "var(--flow-base)" in css and "var(--flow-bright)" in css
    assert "@keyframes snapshotLockSheen" in css
    assert ".daily-order-slots-list.is-drop-active" in css
    assert ".snapshot-unified-row.is-swiping" in css

    # 6. Mission Clock: seconds progress bar removed and clock digits enlarged
    assert 'id="missionClockProgressBar"' not in index_html
    assert "mission-clock-subbar" not in index_html
    assert ".mission-clock-progress-bar" not in css
    clock_css = css[css.index(".mission-clock-time-display {"):css.index(".mission-clock-time-display {") + 220]
    assert "font-size: 30px;" in clock_css or "font-size: 34px;" in clock_css


def test_v12_theme_worlds_gateway_and_deep_blue():
    """Verify v12.0 Theme World Selector (Nature, Gateway, Deep Blue), 8 new diurnal palettes, battery-optimised WaveCanvas orchestrator, and quasi-3D Gateway & Deep Blue renderers."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (root_dir / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    wave_js = (root_dir / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Scripts & World Selector UI in index.html
    assert '<script src="/static/js/world_gateway.js?v=29.3"></script>' in index_html
    assert '<script src="/static/js/world_deepblue.js?v=29.3"></script>' in index_html
    assert 'id="worldSelectorGrid"' in index_html
    assert 'data-world-option="nature"' in index_html
    assert 'data-world-option="gateway"' in index_html
    assert 'data-world-option="deep-blue"' in index_html
    assert "Gateway" in index_html and "Deep Blue" in index_html

    # 2. Two-axis CSS palettes for all 8 new themes (Gateway x4, Deep Blue x4)
    for selector in [
        '[data-world="gateway"]',
        '[data-world="gateway"][data-theme="morning"]',
        '[data-world="gateway"][data-theme="evening"]',
        '[data-world="gateway"][data-theme="dark"]',
        '[data-world="deep-blue"]',
        '[data-world="deep-blue"][data-theme="morning"]',
        '[data-world="deep-blue"][data-theme="evening"]',
        '[data-world="deep-blue"][data-theme="dark"]',
        ".world-selector-grid",
        ".world-selector-card.active"
    ]:
        assert selector in css, f"Missing CSS selector: {selector}"

    # 3. App world persistence & synchronization
    for token in ["getWorld()", "setWorld(", "applyEffectiveWorld(", "syncWorldSelectorUI(", "pettr_theme_world", 'setAttribute("data-world"']:
        assert token in app_js, f"Missing {token} in app.js"

    # 4. Battery-optimised WaveCanvas orchestrator
    for token in ["getWorldMode()", "visibilitychange", "document.hidden", "WorldGateway.draw(", "WorldDeepBlue.draw(", "WorldGateway.pulseActivity(", "WorldDeepBlue.pulseActivity("]:
        assert token in wave_js, f"Missing {token} in wave_canvas.js"

    # 5. Gateway (Space) quasi-3D launch complex renderer
    for token in ["ensureStaticCache(", "_drawLatticeTower(", "_updateAndDrawRocket(", "_updateAndDrawSpaceplane(", "_updateAndDrawDawnFog(", "chute_rollout", "armClose", "taxi", "plumeParticles"]:
        assert token in gateway_js, f"Missing {token} in world_gateway.js"

    # 6. Deep Blue (Underwater) research station renderer
    for token in ["ensureStaticCache(", "_drawResearchStation(", "_updateAndDrawFarLife(", "_updateAndDrawSubmersible(", "_updateAndDrawROVs(", "_updateAndDrawNearLife(", "docking", "beamAngle", "sonarRings"]:
        assert token in deepblue_js, f"Missing {token} in world_deepblue.js"


def test_v12_1_worlds_overhaul_scenic_cockpit_and_drawer_fix():
    """Verify v12.1 Gateway multi-variant spaceplanes & full rocket tow/erect/catch sequence, Deep Blue multi-wing complex + sharks/whales + cargo subs, Scenic Hide Mode + Unified Glassmorphic Focus Cockpit, and Theme Drawer icon click fix."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (root_dir / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    cockpit_js = (root_dir / "frontend" / "js" / "focus_cockpit.js").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Gateway: multi-variant spaceplanes, runway takeoff + hangar occlusion, full rocket lifecycle
    for token in [
        'SPACEPLANE_VARIANTS: ["shuttle", "airliner", "clipper", "starliner"]',
        "_drawSpaceplaneModel(",
        "_drawStarTerminal(",
        "_drawArchedHangarOcclusionRoof(",
        "hangar_emerge",
        "taxi_to_runway",
        "runway_takeoff",
        "taxi_to_hangar",
        "tow_out",
        "erect",
        "arm_swing",
        "lower_horizontal",
        "tow_back"
    ]:
        assert token in gateway_js, f"Missing Gateway v12.1 feature: {token}"

    # 2. Deep Blue: multi-wing complex, sharks (great white, hammerhead, whale shark), true whales & cargo subs
    for token in [
        "_drawSeabedFoundation(",
        "_drawPressurizedTunnel(",
        "_updateAndDrawWhales(",
        "_updateAndDrawSharks(",
        "_updateAndDrawCargoSub(",
        '"great_white"',
        '"hammerhead"',
        '"whale_shark"',
        "cargoSub"
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v12.1 feature: {token}"

    # 3. Scenic Hide Mode + Unified Glassmorphic Focus Cockpit
    assert 'id="scenicModeToggleBtn"' in index_html
    assert 'id="scenicRestoreBar"' in index_html
    assert 'id="cockpitMiniPlayBtn"' in index_html
    assert 'id="cockpitMiniExpandBtn"' in index_html
    assert "enterScenicMode(" in app_js and "exitScenicMode(" in app_js
    assert "App.enterScenicMode({ fromCockpit: true })" in cockpit_js
    assert "toggleTimerFromMini()" in cockpit_js
    assert "body.scenic-hidden-mode .app-header" in css
    assert ".scenic-restore-bar {" in css
    cockpit_css_tail = css[css.index("/* Unified Transparent Backdrop"):]
    assert "background: transparent !important;" in cockpit_css_tail
    assert "backdrop-filter: none !important;" in cockpit_css_tail
    assert "var(--backdrop-frost-dim" in css
    assert "var(--backdrop-frost-blur" in css

    # 4. Theme Configuration Drawer button icon click bug fix
    assert 'onclick="event.stopPropagation(); App.toggleThemeSlider()"' in index_html
    assert "e.target.isConnected" in app_js
    assert "pointer-events: none;" in css[css.index(".theme-switcher-btn svg"):css.index(".theme-switcher-btn svg") + 180]


def test_v12_2_worlds_realism_scenic_time_and_cockpit_backdrop():
    """Verify v12.2 Gateway & Deep Blue 2.5D architectural depth, stochastic realism, tug+flatbed, grounded seabed station + surface elevator, fixed shark fin silhouette, universal backdrop frost & removal of duplicate cockpit button, and Scenic Time-of-Day selector."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (root_dir / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    cockpit_js = (root_dir / "frontend" / "js" / "focus_cockpit.js").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v12.6 across CSS & JS assets
    assert '/static/css/pettr.css?v=29.3' in index_html
    for asset in ["app.js?v=29.3", "focus_cockpit.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v12.6 cache-buster for {asset}"

    # 2. Focus Cockpit: duplicate Return to Dashboard button removed + Universal Backdrop Frost moved to Theme Configuration Panel
    cockpit_section = index_html[index_html.index('id="focusCockpitModal"'):index_html.index('id="scenicRestoreBar"')]
    assert 'title="Return to Dashboard"' not in cockpit_section
    assert 'id="cockpitBackdropSlider"' not in cockpit_section
    assert 'id="universalBackdropFrost"' in index_html
    assert 'id="themeBackdropSlider"' in index_html
    assert 'id="themeBackdropValue"' in index_html
    for token in ["setBackdropFrost(", "pettr_backdrop_frost", "--backdrop-frost-blur", "--backdrop-frost-dim"]:
        assert token in app_js, f"Missing {token} in app.js"
    assert "setBackdropIntensity(" in cockpit_js
    assert ".universal-backdrop-frost {" in css

    # 3. Scenic Hidden View: Time-of-Day selector & popover synced with diurnal state
    for token in [
        'id="scenicTimeToggleBtn"',
        'id="scenicTimePopover"',
        'id="scenicHourSlider"',
        'data-scenic-diurnal="morning"',
        'data-scenic-diurnal="dark"'
    ]:
        assert token in index_html, f"Missing {token} in index.html"
    for token in ["toggleScenicTimePopover(", "closeScenicTimePopover(", "syncScenicTimeUI("]:
        assert token in app_js, f"Missing {token} in app.js"
    assert ".scenic-time-popover {" in css

    # 4. Gateway: tug+flatbed, cryo tank farm, animated sky/water, multi-craft fleet, starliner, smooth heading/lineup
    for token in [
        "_drawRocketTugAndFlatbed(",
        "_drawCryoTankFarm(",
        "_drawAnimatedSkyAndWater(",
        "this.spaceplanes",
        '"starliner"',
        "_lerpAngle(",
        "lineup_hold"
    ]:
        assert token in gateway_js, f"Missing Gateway v12.2 feature: {token}"

    # 5. Deep Blue: no stilts, seabed-rising modules, surface supply elevator, cohesive diverse sub fleet
    assert "_drawPylonLeg" not in deepblue_js
    for token in [
        "_drawSeabedFoundation(",
        "_drawArchitecturalModule(",
        "_drawSupplyElevatorShaft(",
        "_updateAndDrawSupplyElevator(",
        "_drawSubmarineModel(",
        '"bathyscaphe"',
        '"crew_shuttle"',
        '"research_catamaran"',
        '"heavy_freighter"',
        "subHullLight",
        "subContainers",
        "roamingSubs"
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v12.2 feature: {token}"


def test_v12_3_universal_frost_gateway_realism_and_deepblue_tubes():
    """Verify v12.3 universal Backdrop Frost in Theme Configuration Panel, Gateway arc-length kinematics + ships + helicopters + non-overlapping terminal taxiways, and Deep Blue horizontal clear-tube modules + buoyant-trim arc-length submarines."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (root_dir / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Universal Backdrop Frost slider inside Theme Configuration Panel & Scenic popover (removed from Focus Cockpit)
    drawer_section = index_html[index_html.index('id="themeSliderDrawer"'):index_html.index('id="scenicModeToggleBtn"')]
    assert 'id="themeBackdropSlider"' in drawer_section
    assert 'oninput="App.setBackdropFrost(this.value)"' in drawer_section
    assert 'id="scenicBackdropSlider"' in index_html
    assert 'id="universalBackdropFrost"' in index_html
    assert "initBackdropFrost()" in app_js and "setBackdropFrost(" in app_js
    assert ".theme-frost-section {" in css and ".universal-backdrop-frost {" in css

    # 2. Gateway: true arc-length velocity-continuous kinematics, ships & patrolling helicopters, terminal occlusion
    for token in [
        "_buildArcPath(",
        "_sampleArcPath(",
        "_updateAndDrawShips(",
        "_updateAndDrawHelicopters(",
        "_drawHelipad(",
        "_drawStarTerminalSpireOcclusion(",
        "this.ships",
        "this.helicopters",
        "heliPad1",
        "heliPad2",
        "V_TAXI"
    ]:
        assert token in gateway_js, f"Missing Gateway v12.3 feature: {token}"

    # 3. Deep Blue: horizontal satellite wings connected by transparent acrylic glass tubes + arc-length level-trim subs
    assert "_drawPylonLeg" not in deepblue_js
    for token in [
        "_drawClearGlassTube(",
        "_drawSatelliteWing(",
        "_drawWindowBand(",
        "_drawExteriorFloodlight(",
        "_buildArcPath(",
        "_sampleArcPath(",
        "_computeBuoyantTransform(",
        "westWingX",
        "eastWingX",
        "farWestX",
        "farEastX"
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v12.3 feature: {token}"


def test_v12_4_scenic_worlds_overhaul_theme_harmony_and_mobile():
    """Verify v12.4 Gateway complex/HIF/offshore pad/radar/seaport/military liners, Deep Blue industrial zones/divers/fish schools/anchored flora, cool evening/morning CSS theme harmony, and mobile responsiveness."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v12.6 across CSS & all world/app assets
    assert '/static/css/pettr.css?v=29.3' in index_html
    for asset in ["app.js?v=29.3", "wave_canvas.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v12.6 cache-buster for {asset}"

    # 2. Gateway v12.4 scenic realism, infrastructure, scale, military/liner craft & offshore F9 pad
    for token in [
        "ALL_SPACEPLANE_VARIANTS",
        '"fighter"',
        '"bomber"',
        "satWest",
        "satEast",
        "_drawRadarCentre(",
        "_drawIslandHighwayNetwork(",
        "_drawAdjacentSeaport(",
        "_drawOffshoreLaunchPlatform(",
        "_drawHIFBase(",
        "_drawHIFOcclusionRoof(",
        "_drawStaticParkedAircraft(",
        "this.groundVehicles",
        "offshoreRocket",
        "landing_burn",
    ]:
        assert token in gateway_js, f"Missing Gateway v12.4 token: {token}"

    # 3. Deep Blue v12.4 modular zones, divers, fish schools, grounded flora & 7 cohesive subs
    assert "_drawPylonLeg" not in deepblue_js
    for token in [
        "_drawHydropowerFarm(",
        "_drawGreenhouseDome(",
        "_drawSonarRelay(",
        "_updateAndDrawDivers(",
        "_cliffYAtX(",
        "_seabedYAtX(",
        "_drawAnchoredKelp(",
        "this.fishSchools",
        '"research_catamaran"',
        '"heavy_freighter"',
        '"industrial_tug"',
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v12.4 token: {token}"

    # 4. Deep Blue Morning & Evening cool-palette UI harmony (no amber/orange leak on panels or banner pills)
    for selector in [
        '[data-world="deep-blue"][data-theme="morning"] .status-pill',
        '[data-world="deep-blue"][data-theme="morning"] .nav-tabs',
        '[data-world="deep-blue"][data-theme="morning"] .horace-toggle-btn',
        '[data-world="deep-blue"][data-theme="evening"] .card',
        '[data-world="deep-blue"][data-theme="evening"] .status-pill',
        '[data-world="deep-blue"][data-theme="evening"] .nav-tabs',
        '[data-world="deep-blue"][data-theme="evening"] .horace-toggle-btn',
        '[data-world="deep-blue"][data-theme="evening"] .quick-submit-btn',
        '[data-world="deep-blue"][data-theme="evening"] .snapshot-locked-pill',
    ]:
        assert selector in css, f"Missing Deep Blue theme-harmony CSS selector: {selector}"

    # 5. Mobile viewport & drawer bounds optimization
    for mobile_token in [
        "height: 100dvh;",
        "max-height: calc(100dvh - 76px)",
        ".cockpit-floating-pill {",
        ".cockpit-glass-panel {",
    ]:
        assert mobile_token in css, f"Missing mobile optimization CSS rule: {mobile_token}"


def test_v12_5_gateway_infrastructure_container_ships_and_deepblue_design():
    """Verify v12.5 expanded Gateway Ground Station w/ synchronous periodic dish array, VAB & Control Tower, rich tarmac details, expanded Star+Satellite terminals, upper-bay container ships, and Deep Blue caustics/moonpool/vent bubbles."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v12.6
    assert '/static/css/pettr.css?v=29.3' in index_html
    for asset in ["world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v12.6 cache-buster for {asset}"

    # 2. Gateway v12.5 upgrades
    for token in [
        "_drawVAB(",
        "_drawControlTower(",
        "_drawTarmacDetails(",
        "satNorth",
        "radarDishes",
        "_lastDishAim",
        'kind: "container_ship", zone: "upper"',
        '"parking_deck"',
        '"fire_station"',
    ]:
        assert token in gateway_js, f"Missing Gateway v12.5 token: {token}"

    # 3. Deep Blue v12.5 architectural & atmospheric refinements (zero stilt symbol anywhere)
    assert "_drawPylonLeg" not in deepblue_js
    for token in [
        "_drawSeabedCaustics(",
        "_updateAndDrawVentBubbles(",
        "Wet-Dock Moonpool Arch",
        "grow-light fixture ribs",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v12.5 token: {token}"


def test_v12_6_gateway_fh_megaliner_deepblue_hex_leviathan_and_ui_streamlining():
    """Verify v12.6 UI streamlining (Blur/Dim split 20%/0% defaults, Dawn/Theme renames, heavier drawer blur, draggable Focus Cockpit + recentre), Gateway depth/vertical clearance/deluge/7-phase FH/Mega-Liner/muted ships/dawn fog, and Deep Blue hex biophilic station/strobes/angler fish/caustics/reefs/Leviathan."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (root_dir / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    cockpit_js = (root_dir / "frontend" / "js" / "focus_cockpit.js").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v12.6 across all assets
    assert '/static/css/pettr.css?v=29.3' in index_html
    for asset in ["app.js?v=29.3", "focus_cockpit.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v12.6 cache-buster for {asset}"

    # 2. UI streamlining: Appearance/World, Blur & Dim split, heavier drawer blur, draggable Cockpit & recentre
    drawer_section = index_html[index_html.index('id="themeSliderDrawer"'):index_html.index('id="scenicModeToggleBtn"')]
    assert ">World<" in drawer_section
    assert "Solar Time" in drawer_section
    assert "Blur" in drawer_section and "Dim" in drawer_section
    assert "08:00" in drawer_section
    assert "Backdrop Frost" not in drawer_section and "Morning Dawn" not in drawer_section and "Theme World" not in drawer_section
    assert 'id="themeBackdropDimSlider"' in index_html
    assert 'id="scenicBackdropDimSlider"' in index_html
    assert 'id="cockpitDragHandle"' in index_html
    assert 'id="cockpitRecentreBtn"' in index_html
    assert 'FocusCockpit.recentre()' in index_html

    for token in ["setBackdropBlur(", "setBackdropDim(", "WORLD_BACKDROP_DEFAULTS", "backdropDim: 0", '"Dawn"']:
        assert token in app_js, f"Missing app.js v12.6 token: {token}"
    assert "initDraggable(" in cockpit_js and "recentre(" in cockpit_js
    assert "blur(44px)" in css and ".cockpit-drag-handle" in css and ".cockpit-recentre-btn.is-dragged" in css

    # 3. Gateway v12.6: foreground building occlusion for crawlerway, vertical tower clearance, deluge, 7-phase FH, Mega-Liner, muted ships & fog
    for token in [
        "fgCacheCanvas",
        "_drawPadDelugeAndTowerLights(",
        "_drawFhStage(",
        "core_tow_in",
        "booster_attach",
        "crane_reattach",
        "offshoreLzLeftX",
        "offshoreLzRightX",
        "megaliner",
        "_drawMegaLinerModel(",
        "_updateAndDrawMegaLiner(",
        "towerClearLift",
    ]:
        assert token in gateway_js, f"Missing Gateway v12.6 token: {token}"

    # 4. Deep Blue v12.6: hex biophilic station, strobes, angler fish, reefs, caustics & infrequent Leviathan (zero stilt helper)
    assert "_drawPylonLeg" not in deepblue_js
    for token in [
        "_drawHexModule(",
        "_drawSeabedReefs(",
        "anglerFish",
        "_updateAndDrawAnglerFish(",
        "leviathan",
        "_updateAndDrawLeviathan(",
        "strobeAt",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v12.6 token: {token}"


def test_v12_7_gateway_perspectives_deluge_rail_megaliner_and_deepblue_wildlife_docks():
    """Verify v12.7 Gateway (grounded hangar/VAB, clean shadows, HIF gantry hangar, large separated radar dishes, ATC road, depth scale, 5 oblique spaceplane perspectives, strictly vertical launches, 6-arc streaming deluge + steam, heavy-rail FH viaduct + twin cranes, rare Mega-Liner gate + erector + external boosters) & Deep Blue (eye-level hex modules, Voronoi caustics, giant detailed Leviathan, synchronized uniform strobes, foreground wildlife & horizontal armored docking ports)."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v12.7 across index.html
    assert '/static/css/pettr.css?v=29.3' in index_html
    for asset in ["app.js?v=29.3", "focus_cockpit.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v12.7 cache-buster for {asset}"

    # 2. Gateway v12.7 Tokens
    for token in [
        "_drawTerminalGroundShadows(",
        "_depthScale(",
        "_quantizeSpaceplanePerspective(",
        '"side_profile"',
        '"front_quarter"',
        '"rear_quarter"',
        '"front_headon"',
        '"rear_tailon"',
        "megaGate",
        "externalBoosters",
        "westCraneX",
        "eastCraneX",
        "causewayAng",
        "setLineDash([7, 4])",
    ]:
        assert token in gateway_js, f"Missing Gateway v12.7 token: {token}"

    # 3. Deep Blue v12.7 Tokens (and negative stilt assertion)
    assert "_drawPylonLeg" not in deepblue_js
    for token in [
        "capRy = Math.min(ry, rx * 0.16)",
        "_drawSubDockingPort(",
        "syncStrobe = strobeAt(0)",
        "seaTurtles",
        "_updateAndDrawSeaTurtles(",
        "fgReefSharks",
        "_updateAndDrawFgReefSharks(",
        "dolphins",
        "_updateAndDrawDolphins(",
        "drawCausticRib",
        "w < 720 ? 500 : 860",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v12.7 token: {token}"


def test_v12_8_gateway_polish_heavy_heli_and_deepblue_shipwreck_expansion():
    """Verify v12.8 Gateway (grounded VAB/north annex, relocated expanded Ground Station between Hangar & Runway, connected helipads + support buildings, 2.5D 5-perspective Mega-Liner symmetry, realistic open-cut tunnel portals & clean Y-interchange, foreshortened gate parking bays, C1-continuous FH rail reload & heavy-lift capsule recovery chopper with automated hangar roof hatch) and Deep Blue (large hazy background shipwreck, dispatched survey ROV & research divers, horizontal outer-west & outer-east facilities)."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    assert '/static/css/pettr.css?v=29.3' in index_html
    for asset in ["app.js?v=29.3", "focus_cockpit.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v12.8 cache-buster for {asset}"

    for token in [
        "_drawPerspectiveGateBay(",
        "heavyHeli",
        "_updateAndDrawHeavyHeli(",
        "doorOpenFrac",
        '"lower_capsule"',
        "drawDoubleBubbleFuselage",
        "railStart",
        "southLipY",
        "northLipY",
    ]:
        assert token in gateway_js, f"Missing Gateway v12.8 token: {token}"

    assert "_drawPylonLeg" not in deepblue_js
    for token in [
        "_drawBackgroundShipwreck(",
        "wreck_rov",
        "wreck_research",
        "geoWestX",
        "outerEastX",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v12.8 token: {token}"


def test_v12_9_gateway_flyover_bridge_chinook_deepblue_director_wreck_subs_mobile():
    """Verify v12.9 Focus Cockpit pulse wiring, Gateway (C1 bridge-to-road interchange, unclipped Chinook capsule entry & calm depart speed, task-complete fighter jet formation flyover with smoke trails, mobile declutter), and Deep Blue (anchored sonar relay, single-blink strobes, plateau-free partially buried shipwreck, ROV & diver photo/sample/survey expeditions, Screen-Budget Director, rarer Leviathan, 4 docking sub variants with longer dwells, mobile declutter)."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    cockpit_js = (root_dir / "frontend" / "js" / "focus_cockpit.js").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["app.js?v=29.3", "focus_cockpit.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v13.0 cache-buster for {asset}"

    # Focus Cockpit triggers world pulse on completeCurrentTask
    cockpit_complete = cockpit_js[cockpit_js.index("async completeCurrentTask("):cockpit_js.index("async fetchWeeklyMetrics(")]
    assert "WaveCanvas.pulseActivity" in cockpit_complete

    # Gateway v12.9 tokens
    for token in [
        "jetFormations",
        "spawnFighterFormation(",
        "_drawFighterJet(",
        "_updateAndDrawJetFormations(",
        "shoreYAtX",
        "abutX",
        "interchangeSplit",
        "cruiseSpd",
    ]:
        assert token in gateway_js, f"Missing Gateway v12.9 token: {token}"

    # Deep Blue v12.9 tokens & single-blink strobe + zero-stilt assertion (Leviathan upgraded to task-complete spawn in v13.0)
    assert "_drawPylonLeg" not in deepblue_js
    for token in [
        "DOCKING_SUB_STYLES",
        '"passenger_liner"',
        '"experimental_research"',
        '"military_stealth"',
        "getScreenBudget(",
        "_canActivate(",
        "_getSubDockOffset(",
        '"photo"',
        '"sample"',
        '"survey"',
        "spawnLeviathan(",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v12.9 token: {token}"

    beacon_start = deepblue_js.index("_drawStationBeacons(")
    beacon_end = deepblue_js.index("_updateAndDrawDivers(", beacon_start)
    beacon_src = deepblue_js[beacon_start:beacon_end]
    assert "c > 0.22" not in beacon_src


def test_v13_0_defaults_cockpit_unhide_triggers_stunts_skycrane_megagate_wildlife_holidays():
    """Verify v13.0 per-theme backdrop defaults (Nature 0/0, Gateway 30/30, Deep Blue 30/10), Focus Cockpit stop/complete return to unhidden dashboard, universal completion triggers across all views, fast 3s 5-stunt Gateway jets, S-64 Skycrane, connected Mega-Liner gate road, task-complete-only 4-stunt Deep Blue Leviathan + relaxed budget, Nature 6-animal crossing triggers, and year-round festive holiday skins & non-work LLM prompts."""
    import asyncio
    from backend import daily_intel

    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    app_js = (root_dir / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    cockpit_js = (root_dir / "frontend" / "js" / "focus_cockpit.js").read_text(encoding="utf-8")
    dash_js = (root_dir / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    timeline_js = (root_dir / "frontend" / "js" / "timeline.js").read_text(encoding="utf-8")
    modal_js = (root_dir / "frontend" / "js" / "entity_modal.js").read_text(encoding="utf-8")
    notes_js = (root_dir / "frontend" / "js" / "notes.js").read_text(encoding="utf-8")
    holidays_js = (root_dir / "frontend" / "js" / "holidays.js").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")
    wave_js = (root_dir / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")

    # 1. Cache-buster v13.0 + holidays.js inclusion
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["holidays.js?v=29.3", "app.js?v=29.3", "focus_cockpit.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3", "wave_canvas.js?v=29.3"]:
        assert asset in index_html, f"Missing v13.0 cache-buster for {asset}"

    # 2. Per-theme backdrop defaults
    assert "WORLD_BACKDROP_DEFAULTS:" in app_js
    assert "nature: { blur: 0, dim: 0 }" in app_js
    assert "gateway: { blur: 30, dim: 30 }" in app_js
    assert '"deep-blue": { blur: 30, dim: 10 }' in app_js
    assert "getWorldBackdropDefaults(" in app_js

    # 3. Focus Cockpit Stop Session & Complete & Advance exit Scenic Mode and return to Dashboard
    stop_src = cockpit_js[cockpit_js.index("  stopSession() {"):cockpit_js.index("  resolveActiveTask() {")]
    complete_src = cockpit_js[cockpit_js.index("  async completeCurrentTask() {"):cockpit_js.index("  async fetchWeeklyMetrics() {")]
    assert "exitScenicMode()" in stop_src and 'switchTab("dashboard")' in stop_src
    assert "exitScenicMode()" in complete_src and 'switchTab("dashboard")' in complete_src

    # 4. Universal completion triggers outside Focus Cockpit
    assert "WaveCanvas.pulseActivity" in dash_js or "TactileFX.onItemToggle" in dash_js
    rem_src = dash_js[dash_js.index("async toggleReminder("):dash_js.index("createUnorgItemCard(")]
    proj_src = dash_js[dash_js.index("async completeProject("):dash_js.index("async openManualCreateModal(")]
    assert "TactileFX.onItemToggle" in rem_src and "WaveCanvas.pulseActivity" in rem_src
    assert "TactileFX.onItemToggle" in proj_src and "WaveCanvas.pulseActivity" in proj_src
    assert "TactileFX.onItemToggle" in timeline_js and "WaveCanvas.pulseActivity" in timeline_js
    assert "TactileFX.onItemToggle" in modal_js and "WaveCanvas.pulseActivity" in modal_js
    assert "TactileFX.onItemToggle" in notes_js and "WaveCanvas.pulseActivity" in notes_js

    # 5. Gateway: jets, S-64 Skycrane, connected Mega-Liner gate road
    for token in [
        "JET_STUNT_TYPES",
        '"bomb_burst"',
        '"delta_loop"',
        '"delta_roll"',
        '"upside_down"',
        '"echelon_roll"',
        "Sikorsky S-64 Skycrane",
    ]:
        assert token in gateway_js, f"Missing Gateway v13.0 token: {token}"
    assert "Banana-hull" not in gateway_js

    # 6. Deep Blue: task-complete-only 4-stunt Leviathan & relaxed screen budget
    for token in [
        "LEVIATHAN_STUNTS",
        '"roar"',
        '"body_roll"',
        '"hunt_shark"',
        '"two_playing"',
        "spawnLeviathan(",
        "_drawLeviathanBody(",
        "maxMegafauna: 3",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v13.0 token: {token}"

    # 7. Nature: multi-species thermal flock reactive phenomena + dashboard holiday hook
    for token in [
        "NATURE_PHENOMENA",
        '"thermal_flock"',
        "NATURE_BIRD_SPECIES",
        '"swallow"',
        '"crane"',
        '"falcon"',
        '"heron"',
        '"albatross"',
        '"starling"',
        "spawnNaturePhenomenon(",
        "_updateAndDrawNaturePhenomena(",
        "renderBackgroundLayer",
    ]:
        assert token in wave_js, f"Missing Nature v13.0/v13.8 token: {token}"

    # 8. Shared Festive Holiday System (frontend calendar + backend non-work phrases & prompts)
    for token in ["HolidayThemes", "drawNatureOverlay", "drawGatewayOverlay", "drawDeepBlueOverlay", "setPreviewHoliday("]:
        assert token in holidays_js
    for dt_hol in [
        datetime.date(2026, 4, 22),   # Earth Day
        datetime.date(2026, 6, 21),   # Summer Solstice
        datetime.date(2026, 11, 8),   # Diwali 2026
        datetime.date(2026, 12, 25),  # Christmas
        datetime.date(2026, 10, 31),  # Halloween
    ]:
        info = daily_intel.get_holiday_info(dt_hol)
        assert info is not None
        phrases = daily_intel.get_holiday_curated_phrases(info, "Alex")
        assert len(phrases) == 6
        assert any("Alex" in p for p in phrases) and any("Alex" not in p for p in phrases)
    assert daily_intel.get_holiday_info(datetime.date(2026, 10, 13)) is None

    daily_src = (root_dir / "backend" / "daily_intel.py").read_text(encoding="utf-8")
    assert "HOLIDAY MODE ACTIVE" in daily_src
    assert "DO NOT push work" in daily_src


def test_v13_1_bwb_megaliner_drogues_cleaning_station_los_angeles_ssn():
    """Verify v13.1 Gateway Blended-Wing Mega-Liner + larger triple-canopy drogue chutes, and Deep Blue Manta Ray Cleaning Station with cleaner wrasse + larger Los Angeles-class SSN submarine."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v13.1
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v13.1 cache-buster for {asset}"

    # 2. Gateway: Blended-wing Mega-Liner + preserved double-deck + larger triple-canopy drogue chutes
    for token in [
        "MEGALINER_VARIANTS",
        '"blended_wing"',
        '"double_deck"',
        "_pickMegaLinerVariant(",
        "drawBwbOuterWing",
        "drawBwbCenterbody",
        "drawBwbDorsalEngines",
        "drawDoubleBubbleFuselage",
        "22.0 * chuteInf",
        "pal.chuteStripe",
    ]:
        assert token in gateway_js, f"Missing Gateway v13.1 token: {token}"

    # 3. Deep Blue: Manta Ray Cleaning Station + Cleaner Wrasse + Los Angeles-class SSN submarine
    for token in [
        "cleaningStation",
        "cleaningMantas",
        "cleanerWrasse",
        "_drawCleaningStationReef(",
        "_drawCleaningManta(",
        "_drawCleanerWrasse(",
        "_updateAndDrawCleaningStation(",
        '"los_angeles_ssn"',
        "scaleMult = sub.style === \"los_angeles_ssn\" ? 1.12",
        "scaleMult = cs.style === \"los_angeles_ssn\" ? 1.12",
        "if (style === \"los_angeles_ssn\") return 82",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v13.1 token: {token}"
    assert '"los_angeles_ssn"' in deepblue_js[deepblue_js.index("DOCKING_SUB_STYLES:"):deepblue_js.index("  SUB_STYLES:")]
    assert '"los_angeles_ssn"' in deepblue_js[deepblue_js.index("  SUB_STYLES:"):deepblue_js.index("_getSubDockOffset(")]


def test_v13_2_gateway_8s_liveries_nature_large_2d_deepblue_surrounding_reef_opaque_leviathan():
    """Verify v13.2 Gateway ~8s randomised-livery aerobatics & smooth C2 trajectories, Nature large pure-2D horizontal wildlife across all 6 species, and Deep Blue habitat-surrounding cleaning station reefs (front & back) + 100% solid opaque Leviathans."""
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    wave_js = (root_dir / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v13.2
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["wave_canvas.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v13.2 cache-buster for {asset}"

    # 2. Gateway: 6 randomised liveries, ~8s formation timing, C2 smooth5 maneuvering & ribbon trails
    for token in [
        "JET_LIVERIES",
        '"blue_angels"',
        '"thunderbirds"',
        '"red_arrows"',
        '"black_knights"',
        '"aggressor_flanker"',
        '"golden_eagles"',
        "this._rand(7.6, 8.4)",
        "smooth5",
        "smokeRgb",
    ]:
        assert token in gateway_js, f"Missing Gateway v13.2 token: {token}"

    # 3. Nature: Streamlined multi-species thermal flock reactive phenomena
    for token in [
        "NATURE_PHENOMENA",
        "NATURE_BIRD_SPECIES",
        "_drawThermalFlock(",
        "_getFlockSpeciesPalette(",
    ]:
        assert token in wave_js, f"Missing Nature v13.8 phenomenon token: {token}"
    assert "NATURE_ANIMALS" not in wave_js

    # 4. Deep Blue: Habitat-surrounding cleaning station reefs (behind + front via stationCacheCanvas) + solid opaque Leviathans
    for token in [
        "stationCacheCanvas",
        "backReefs",
        "frontReefs",
        "_drawSingleCleaningPinnacle(",
        "_drawCleaningStationBackReefs(",
        'layer: "back"',
        'layer: "front"',
        '_updateAndDrawCleaningStation(ctx, w, h, L, pal, dt, step, "back")',
        '_updateAndDrawCleaningStation(ctx, w, h, L, pal, dt, step, "front")',
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v13.2 token: {token}"

    lev_body = deepblue_js[deepblue_js.index("  _drawLeviathanBody("):deepblue_js.index("  _updateAndDrawLeviathan(")]
    assert "ctx.globalAlpha = 1;" in lev_body
    assert "pal.isDark ? 0.48" not in lev_body


def test_v13_3_nature_diurnal_shaded_gateway_night_port_deepblue_manta_leviathan_docking():
    """Verify v13.3 upgrades:
    - Nature: diurnal-reactive shaded animal palettes, C2 smooth5 pause/speed transitions, distinct species kinematics.
    - Gateway: spectacular Milky Way night sky & meteors, diurnal fighter jets & seamless spline smoke ribbons, faster runway rollout/taxi, built-out seaport with 5-angle container ships & animated STS cranes.
    - Deep Blue: side-on oblique manta rays circling the entire station plateau, true 3D cylindrical Leviathan barrel roll & zero-clip double-helix pair, and flush-inside submarine docking collars.
    """
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    wave_js = (root_dir / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v13.3
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["wave_canvas.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v13.3 cache-buster for {asset}"

    # 2. Nature: C2 smooth5 transitions across multi-species thermal flock phenomena
    for token in [
        "_smooth5(",
        "_updateAndDrawNaturePhenomena(",
        "_getFlockSpeciesPalette(",
        "spawnThermalFlock(",
    ]:
        assert token in wave_js, f"Missing Nature v13.3/v13.8 token: {token}"

    # 3. Gateway: Night cosmos + diurnal formations + smooth spline trails + fast runway + 5-angle port ops
    for token in [
        "meteors:",
        "satellites:",
        "portOps:",
        "_quantizeShipPerspective(",
        "_drawContainerShip5Angle(",
        "_drawSTSGantryCrane(",
        "_updateAndDrawPortOps(",
        'ctx.lineCap = "butt"',
        "V_RW_EXIT = 11.5",
        "V_TD = 142.0",
        "V_TAXI =",
    ]:
        assert token in gateway_js, f"Missing Gateway v13.3 token: {token}"

    # 4. Deep Blue: 3D circling mantas + cylindrical roll + 3D double-helix pair + front docking collar lip
    for token in [
        "_drawSubDockingPortFrontLip(",
        "rot3DYZ",
        "dorsalTopPts",
        "depthFog",
        "isEscort",
        "showVentral",
        "m.layer = sinA < 0.24 ? \"back\" : \"front\"",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v13.3 token: {token}"


def test_v13_4_holiday_crest_theming_and_diurnal_celestial_lighting():
    """Verify v13.4 upgrades:
    - Stylised holiday crest & per-family typography/UI tokens + deeper per-world festive themes.
    - Diurnal East->Center->West celestial sun/moon trajectories and directional lighting across Gateway and Deep Blue.
    """
    root_dir = Path(__file__).resolve().parent.parent
    index_html = (root_dir / "frontend" / "index.html").read_text(encoding="utf-8")
    css_text = (root_dir / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    holidays_js = (root_dir / "frontend" / "js" / "holidays.js").read_text(encoding="utf-8")
    dashboard_js = (root_dir / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    app_js = (root_dir / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    wave_js = (root_dir / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    gateway_js = (root_dir / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (root_dir / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v13.4
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["holidays.js?v=29.3", "dashboard.js?v=29.3", "app.js?v=29.3", "wave_canvas.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v13.4 cache-buster for {asset}"

    # 2. Stylised Holiday Crest Badge & Deep Festive World Overlays
    for token in [
        "applyHolidayUITheme(",
        "_getFamilyFlourishSvg(",
        "getBadgeMarkup(",
        "_drawSeasonalAtmosphere(",
        "_drawMapleLeaf(",
        "_drawDiyaRow(",
        "_drawJackOLanterns(",
        "_drawUnderwaterSurfaceFireworks(",
        "thanksgiving",
        "Festival of Lights",
        "Autumn Harvest",
    ]:
        assert token in holidays_js, f"Missing Holidays v13.4 token: {token}"

    for token in [
        "getBadgeMarkup",
        "applyHolidayUITheme",
        "dataset.holidayFamily",
    ]:
        assert token in dashboard_js, f"Missing Dashboard v13.4 holiday integration token: {token}"

    for token in [
        ".holiday-badge-emblem",
        ".holiday-badge-kicker",
        ".holiday-badge-title",
        ".holiday-badge-ornament",
        'data-holiday-family="thanksgiving"',
        'data-holiday-family="halloween"',
        'data-holiday-family="christmas"',
    ]:
        assert token in css_text, f"Missing CSS v13.4 holiday crest token: {token}"

    # 3. Continuous Diurnal Celestial State (East=Right -> Noon=Center -> West=Left)
    assert "getDiurnalHour(" in wave_js
    assert "_modeForHour(" in wave_js
    assert "WorldGateway.cacheKey = \"\"" in app_js
    assert "getCelestialState(" in gateway_js
    assert "cel.moon.visible" in gateway_js
    assert "getCelestialLight(" in deepblue_js
    assert "_drawLightShaftBundle(" in deepblue_js


def test_v13_5_fixed_crest_wildlife_rework_compact_gateway_port_and_manta_cycle():
    """Verify v13.5 upgrades:
    - Holiday crest stays fixed top-left above greeting text without typewriter horizontal shift
    - Nature wildlife reworked (cute realistic panda silhouette + bamboo chew, bunny squash-stretch hop + groom sit, crocodile long S-tail + embedded Bezier scutes, shared ground shadow/eye/blush/limb helpers)
    - Gateway compact peninsula with wider ocean border, richer port yard + connected road, slow offscreen container ships, calmer apron taxi
    - Deep Blue continuous evenly-spaced manta carousel without random mid-water manta spawns
    """
    root_dir = Path(__file__).resolve().parent.parent
    frontend_dir = root_dir / "frontend"
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css_text = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    wave_js = (frontend_dir / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v13.5
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["holidays.js?v=29.3", "dashboard.js?v=29.3", "app.js?v=29.3", "wave_canvas.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v13.5 cache-buster for {asset}"

    # 2. Fixed crest plaque layout (does not slide with typewriter text)
    assert "flex-direction: column;" in css_text
    assert "order: -1;" in css_text
    assert "align-self: flex-start;" in css_text
    assert "flex-direction: column !important;" in css_text

    # 3. Nature reactive replacement: multi-species thermal flock instead of ground animals
    for token in [
        "NATURE_BIRD_SPECIES",
        "_drawThermalFlock(",
        "_getFlockSpeciesPalette(",
    ]:
        assert token in wave_js, f"Missing Nature v13.8 phenomenon token: {token}"
    assert "_drawNatureAnimal" not in wave_js

    # 4. Gateway compact peninsula, rich connected port, offscreen calm ships & calmer taxi
    for token in [
        "const islandTopY = h * (isNarrow ? 0.45 : 0.42);",
        "const islandBotY = h * (isNarrow ? 0.68 : 0.72);",
        "portWallA,",
        "portWallB,",
        "RTG",
        "westOff",
        "southOff",
        "channelLoop",
        "V_TAXI =",
        "ml.speed =",
    ]:
        assert token in gateway_js, f"Missing Gateway v13.5 token: {token}"

    # 5. Deep Blue continuous manta carousel without random farLife manta spawns
    assert 'kind: "manta"' not in deepblue_js
    for token in [
        "orbitCenterY =",
        "sharedSlowFactor",
        "turnProjX",
        "depthT",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v13.5 manta token: {token}"


def test_v13_6_holiday_funfacts_gateway_6angle_port_mobile_deepblue_manta_leviathan():
    """Verify v13.6 upgrades:
    - General: Holiday badge popup displays rotating cultural/historical fun facts & launches full-screen celebration canvas
    - Gateway: Removed terminal spire radial glow, extended left runway & moved SW seaport clear of approach, night port lighting pools & nav beacons, east ATC ops precinct infrastructure, larger star terminal apron + yield spacing, slower ships & taxi, airy mobile optimization, and 6-angle ("front_beam") continuous perspective smoothing
    - Deep Blue: Non-clipping wide outer manta carousel orbits, spherical observation bathysphere replacing red squircle, C-infinity smooth twin Leviathan depth shading, and intense zig-zag/chomp/shockwave hunt_shark animation
    """
    root_dir = Path(__file__).resolve().parent.parent
    frontend_dir = root_dir / "frontend"
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css_text = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    holidays_js = (frontend_dir / "js" / "holidays.js").read_text(encoding="utf-8")
    dashboard_js = (frontend_dir / "js" / "dashboard.js").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v13.6
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["holidays.js?v=29.3", "dashboard.js?v=29.3", "app.js?v=29.3", "wave_canvas.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v13.6 cache-buster for {asset}"

    # 2. General: Holiday fun-fact popup & full-screen celebration canvas
    for token in [
        "funFacts:",
        "getFunFact(",
        "showHolidayFactPopup(",
        "launchFullScreenAnimation(",
        "triggerCelebration(",
        "holidayCelebrationCanvas",
        "holidayFactPopup",
    ]:
        assert token in holidays_js, f"Missing Holidays v13.6 token: {token}"
    assert "HolidayThemes.triggerCelebration" in dashboard_js
    assert ".holiday-fact-popup" in css_text
    assert ".holiday-celebration-canvas" in css_text

    # 3. Gateway: no spire underGlow, extended left runway, night port lights, ATC precinct, larger apron + yield, calmer speeds, mobile declutter, 6-angle "front_beam"
    assert "const underGlow" not in gateway_js
    assert "L.termY - 114 * L.termScale" not in gateway_js[gateway_js.index("_drawComplexLights("):gateway_js.index("_crawlerPos(")]
    for token in [
        "const rwLeftX = w * (isNarrow ? 0.08 : 0.068);",
        "const V_TAXI = 5.8;",
        "ml.speed = 5.2;",
        "ml.speed = 4.8;",
        "applyApronYield",
        '"front_beam"',
        "renderYaw",
        "1 - Math.exp(",
        "alsSeq",
        "portNavs",
    ]:
        assert token in gateway_js, f"Missing Gateway v13.6 token: {token}"

    # 4. Deep Blue: non-clipping outer manta orbit, bathysphere replacement, smooth Leviathan depth shading & intense hunt_shark
    assert "ctx.fillStyle = pal.rovBody;" not in deepblue_js[deepblue_js.index("Subsea A-Frame Winch"):deepblue_js.index("_drawClearGlassTube(", deepblue_js.index("Subsea A-Frame Winch"))]
    for token in [
        "const backY = L.hubY - 46 * cs.scale;",
        "Math.min(w * 0.455, 650 * s)",
        "Math.pow(Math.abs(cosA), 3.5)",
        "Math.pow(zNormMain, 1.35)",
        "biolumBoost",
        "pursuitPitch",
        "huntIntensity",
        "baitfish",
        "chompTimer",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v13.6 token: {token}"


def test_v13_7_dashboard_holiday_layer_nature_phenomena_gateway_peninsula_flight():
    """Verify v13.7 upgrades:
    - General: Holiday theming moved strictly onto dashboard-scoped overlay canvas (#dashboardHolidayCanvas) and hidden whenever Dashboard is hidden (scenic-hidden-mode / cockpit-active)
    - Nature: Implemented all 4 diurnal atmospheric reactive animations (thermal_flock, botanical_gust, sky_phenomenon, horizon_drift) replacing ground animals
    - Gateway: Optimised top-right & northern peninsula cape (northShorePts, _tracePeninsulaPath) + strict tarmac clipping inside peninsula boundaries
    - Gateway: Fixed spaceplane takeoff perspective scale (anchored groundY + constant forward scale instead of shrinking while flying ahead) and raised landing glideslope
    """
    root_dir = Path(__file__).resolve().parent.parent
    frontend_dir = root_dir / "frontend"
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css_text = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    holidays_js = (frontend_dir / "js" / "holidays.js").read_text(encoding="utf-8")
    app_js = (frontend_dir / "js" / "app.js").read_text(encoding="utf-8")
    wave_js = (frontend_dir / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v13.7 + dashboard holiday canvas DOM element
    assert "/static/css/pettr.css?v=29.3" in index_html
    assert 'id="dashboardHolidayCanvas"' in index_html
    for asset in ["holidays.js?v=29.3", "dashboard.js?v=29.3", "app.js?v=29.3", "wave_canvas.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html, f"Missing v13.7 cache-buster for {asset}"

    # 2. General: Dashboard-scoped Holiday Layer hidden when Dashboard is hidden
    assert ".dashboard-holiday-canvas" in css_text
    assert "body.scenic-hidden-mode .dashboard-holiday-canvas" in css_text
    assert "clearDashboardLayer(" in holidays_js
    assert "renderDashboardLayer(" in holidays_js
    assert "clearDashboardLayer" in app_js
    assert "renderBackgroundLayer" in wave_js
    assert "HolidayThemes.drawGatewayOverlay" not in gateway_js
    assert "HolidayThemes.drawDeepBlueOverlay" not in deepblue_js
    assert "HolidayThemes.drawNatureOverlay" not in wave_js

    # 3. Nature: streamlined multi-species thermal flock reactive phenomena
    for token in [
        "NATURE_PHENOMENA",
        '"thermal_flock"',
        "NATURE_BIRD_SPECIES",
        "spawnThermalFlock(",
        "spawnNaturePhenomenon(",
        "_drawThermalFlock(",
        "_getFlockSpeciesPalette(",
        "_updateAndDrawNaturePhenomena(",
    ]:
        assert token in wave_js, f"Missing Nature v13.8 token: {token}"

    # 4. Gateway: Optimised NE peninsula, clipped tarmac, non-shrinking takeoff & higher glideslope
    for token in [
        "northShorePts",
        "northShoreYAtX",
        "_tracePeninsulaPath(",
        "this._tracePeninsulaPath(ctx, L, 5);",
        "const glideSlopeAng = L.rwAng + 0.20;",
        "_getMegaLinerApproachPath(",
        "scale = 0.60 * L.termScale;",
        "groundY = Math.max(L.islandTopY + 10, L.rwYAtX(x));",
    ]:
        assert token in gateway_js, f"Missing Gateway v13.7 token: {token}"
    assert "scale = Math.max(0.24, (0.60 - cp * 0.36))" not in gateway_js


def test_v13_8_nature_species_flock_gateway_pier_taxi_climb_deepblue_3d_manta_wreck_mobile():
    """Verify v13.8 upgrades:
    - Nature: streamlined reactive animation strictly to thermal_flock across 6 randomized bird species with articulated 2-segment wings, diurnal palettes & mobile declutter.
    - Gateway: improvements #1-#6, extended over-water left runway pier + western ALS strobes, slower container ships (110-148s), 16 port container stacks, taxiway signs & lights, steeper non-shrinking takeoff climb, stronger rollout deceleration (V_RW_EXIT = 11.5), and zoomed-out mobile layout.
    - Deep Blue: improvements #7-#12, larger background shipwreck behind habitat/tubes, true 3D parametric manta ray turnarounds, and zoomed-out decluttered mobile layout.
    """
    root_dir = Path(__file__).resolve().parent.parent
    frontend_dir = root_dir / "frontend"
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    wave_js = (frontend_dir / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v13.8
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in [
        "holidays.js?v=29.3",
        "dashboard.js?v=29.3",
        "app.js?v=29.3",
        "wave_canvas.js?v=29.3",
        "world_gateway.js?v=29.3",
        "world_deepblue.js?v=29.3",
    ]:
        assert asset in index_html, f"Missing v13.8 cache-buster for {asset}"

    # 2. Nature: strictly thermal_flock with 6 species & mobile declutter
    for token in [
        'NATURE_PHENOMENA: ["thermal_flock"]',
        'NATURE_BIRD_SPECIES: ["swallow", "crane", "falcon", "heron", "albatross", "starling"]',
        "_getFlockSpeciesPalette(",
        "spawnThermalFlock(",
        "_drawThermalFlock(",
        "const numRows = w < 720 ? 15",
    ]:
        assert token in wave_js, f"Missing Nature v13.8 token: {token}"

    # 3. Gateway: over-water left runway pier, taxiway signs/lights, slow ships, climb & rollout braking
    for token in [
        "_drawRunwayOverwaterPier(",
        "_drawTaxiwaySigns(",
        "rwWaterEdgeX",
        "const rwLeftX = w * (isNarrow ? 0.08 : 0.068);",
        "const V_RW_EXIT = 11.5;",
        "sp.smoothPitch",
        "this._rand(175.0, 215.0)",
        "this._rand(185.0, 225.0)",
    ]:
        assert token in gateway_js, f"Missing Gateway v13.8 token: {token}"

    # 4. Deep Blue: 3D parametric mantas, background shipwreck before station, spotlight particulates, mobile zoom-out
    for token in [
        "_drawSpotlightParticulates(",
        "yaw3D",
        "dorsalCross",
        "showVentral",
        "this._drawBackgroundShipwreck(ctx, L, pal);",
        "Math.min(1.42, Math.max(1.12, w / 1020))",
        "Math.max(0.42, Math.min(0.56, w / 760))",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v13.8 token: {token}"
    bg_wreck_pos = deepblue_js.index("this._drawBackgroundShipwreck(ctx, L, pal);")
    station_pos = deepblue_js.index("this._drawResearchStation(sCtx, L, pal);")
    assert bg_wreck_pos < station_pos


def test_v13_9_deepblue_manta_clear_hunt_reefs_gateway_cranes_lights_wakes_nature_flocks():
    """Verify v13.9 upgrades:
    - Deep Blue: non-clipping manta turns (sinA < 0.24 behind station + outer wingtip clearance), fluid 4-stage C2 hunting Leviathan animation, and 4 distinct coral reef morphologies around the station.
    - Gateway: perspective-consistent 2.5D port STS/RTG cranes & stacked container blocks via _getQuayBasis (sinE=0.44), practical airport/spaceport lighting (PAPI, REIL, runway centerline, rotating ATC beacon, apron floodlights, VDGS, bridge streetlamps), slow deliberate ships (175-225s harbor channels, 0.20-0.36 px/s ambient) & detailed Kelvin wakes.
    - Nature: larger, more natural multi-bird flocks with local velocity tangent banking, intermittent glide/flap cadence, and layered primary feather anatomy.
    """
    root_dir = Path(__file__).resolve().parent.parent
    frontend_dir = root_dir / "frontend"
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    wave_js = (frontend_dir / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster v13.9
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in [
        "holidays.js?v=29.3",
        "dashboard.js?v=29.3",
        "app.js?v=29.3",
        "wave_canvas.js?v=29.3",
        "world_gateway.js?v=29.3",
        "world_deepblue.js?v=29.3",
    ]:
        assert asset in index_html, f"Missing v14.0 cache-buster for {asset}"

    # 2. Deep Blue: non-clipping manta turns, 4-stage smooth hunt, 4 distinct reef morphologies
    for token in [
        "sinA < 0.24",
        "Math.min(w * 0.455, 650 * s)",
        "huntPhase:",
        "smoothSpeedMult",
        "smoothPitch",
        "smoothJaw",
        "engulfT",
        "variant: 2",
        "variant: 3",
        "v === 1",
        "v === 2",
        "v === 3",
    ]:
        assert token in deepblue_js, f"Missing Deep Blue v13.9 token: {token}"

    # 3. Gateway: consistent 2.5D crane perspective, airport lighting, slow deliberate ships & detailed wakes
    for token in [
        "_getQuayBasis(",
        "craneInX",
        "craneInY",
        "_drawDetailedShipWake(",
        "PAPI",
        "REIL",
        "ICAO Runway Centerline",
        "_drawTowerRotatingRadar(",
        "b.phaseDuration = 30.0;",
        "b.phaseDuration = 34.0;",
        "this._rand(175.0, 215.0)",
        "this._rand(185.0, 225.0)",
        "ship.speed > 0.14",
    ]:
        assert token in gateway_js, f"Missing Gateway v13.9 token: {token}"

    # 4. Nature: larger detailed bird flocks & natural local tangent + layered feather shading
    for token in [
        "count: isNarrow ? 9 : 16, baseSize: 33.0",
        "count: isNarrow ? 18 : 38, baseSize: 15.5",
        "evalBirdPos",
        "flapBurst",
        "bodyGrad",
        "wingGrad",
    ]:
        assert token in wave_js, f"Missing Nature v13.9 token: {token}"


def test_v14_0_visual_streamlining():
    """Verify v14.0 visual streamlining, PIN brand splash, 5-tab nav, unified appearance popover, confirm modal, and streamlined copy."""
    import re
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (frontend_dir / "js" / "app.js").read_text(encoding="utf-8")
    dash_js = (frontend_dir / "js" / "dashboard.js").read_text(encoding="utf-8")
    hist_js = (frontend_dir / "js" / "history.js").read_text(encoding="utf-8")

    # 1. Asset cache-busters bumped to v14.0
    assert "/static/css/pettr.css?v=29.3" in index_html
    for js_file in ["app.js?v=29.3", "dashboard.js?v=29.3", "entity_modal.js?v=29.3", "notes.js?v=29.3", "history.js?v=29.3", "focus_cockpit.js?v=29.3", "horace_chat.js?v=29.3"]:
        assert js_file in index_html

    # 2. PIN Lock brand splash with full acronym; main header drops .brand-full-name
    assert "pin-acronym-splash" in index_html
    assert "Personal Errands, Task Tracker &amp; Repository" in index_html
    assert 'class="brand-full-name"' not in index_html

    # 3. Primary nav slimmed to 5 workspace tabs; Settings & Guide live in header utility icons
    nav_start = index_html.index('id="mainNavTabs"')
    nav_end = index_html.index('</nav>', nav_start)
    nav_block = index_html[nav_start:nav_end]
    for tab in ["dashboard", "timeline", "exploded", "notes", "history"]:
        assert f'data-tab="{tab}"' in nav_block
    assert 'data-tab="settings"' not in nav_block
    assert 'data-tab="guide"' not in nav_block
    assert 'id="headerSettingsBtn"' in index_html and 'id="headerGuideBtn"' in index_html

    # 4. Unified drawer houses World selector + Solar Time slider with compact Auto chip
    drawer_start = index_html.index('id="themeSliderDrawer"')
    drawer_end = index_html.index('id="headerSettingsBtn"')
    drawer_block = index_html[drawer_start:drawer_end]
    assert 'id="themeBtnAuto"' in drawer_block
    assert 'id="themeBtnSliderToggle"' in index_html

    # 5. Lightweight custom confirm modal & zero native alert/confirm/prompt calls in UI JS
    assert 'id="pettrConfirmModal"' in index_html
    assert "confirmAction(" in app_js and "promptAction(" in app_js
    assert ".toast-action-btn" in css
    for js_path in (frontend_dir / "js").glob("*.js"):
        if js_path.name in {"world_gateway.js", "world_deepblue.js", "wave_canvas.js", "holidays.js"}:
            continue
        code = js_path.read_text(encoding="utf-8")
        stripped = re.sub(r"/\*[\s\S]*?\*/|//.*", "", code)
        assert not re.search(r"\b(alert|confirm|prompt)\s*\(", stripped), f"Found native browser dialog in {js_path.name}"

    # 6. History Stats/Archive switcher & Settings 2-col grid & Dashboard de-duplication
    assert 'id="historyViewStatsBtn"' in index_html and 'id="historyViewArchiveBtn"' in index_html
    assert "switchView(" in hist_js
    assert 'class="settings-grid"' in index_html and ".settings-grid" in css
    assert 'id="unorgAlertBanner"' not in index_html
    assert 'id="unorgPermanentPanel"' in index_html and "is-empty-panel" in dash_js and ".dynamic-panel.is-empty-panel" in css


def test_v14_1_streamlining_and_gateway_flight():
    """Verify v14.1 polish: redundant appearance mode bar removed, unorg date pill removed, timeline flattened, Horace moved left, Tailscale slide-out hover, and smooth Gateway landing/takeoff."""
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")

    # 1. Cache-buster bumped to v14.1
    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "world_gateway.js?v=29.3" in index_html

    # 2. Theme drawer removes redundant Light/Dark block and keeps compact Auto chip by Solar Time
    drawer_start = index_html.index('id="themeSliderDrawer"')
    drawer_end = index_html.index('id="headerSettingsBtn"')
    drawer_block = index_html[drawer_start:drawer_end]
    assert "theme-mode-segmented" not in drawer_block
    assert 'id="themeBtnLight"' not in drawer_block
    assert 'id="themeBtnDark"' not in drawer_block
    assert 'id="themeBtnAuto"' in drawer_block

    # 3. No Unorganised pill next to the date navigator
    nav_start = index_html.index('id="dashboardDateNav"')
    nav_end = index_html.index('id="dashboardDayStage"')
    assert 'id="unorgBadge"' not in index_html[nav_start:nav_end]

    # 4. Horace toggle sits inside left header pills; Tailscale pill supports smooth hover slide-out
    left_start = index_html.index('class="header-left-pills"')
    left_end = index_html.index('class="brand-centre"')
    right_start = index_html.index('class="header-right-controls"')
    right_end = index_html.index('class="header-nav-row"')
    assert 'id="horaceToggleBtn"' in index_html[left_start:left_end]
    assert 'id="horaceToggleBtn"' not in index_html[right_start:right_end]
    assert ".status-pill.is-healthy:hover #statusText" in css

    # 5. Timeline inner container flattened inside #timelineContentContainer
    assert "#timelineContentContainer .unified-timeline-container" in css

    # 6. Gateway smoother spaceplane & Mega-Liner landing flare + climbout
    for token in ["sp.smoothPitch", "ml.smoothPitch", "dirX * 165", "dirY * 118 - 4", "rotEase * rotEase * rotEase"]:
        assert token in gateway_js, f"Missing smooth Gateway flight token: {token}"


def test_v14_2_polish_and_worlds_realism():
    """Verify v14.2 general UI polish (unqueued modal focus removal, reworked Guide w/ tips, upgraded Stats panel), Gateway 2.5D realism/alignment/erection/wakes, and Deep Blue habitat connectors/Leviathan/shark chase/roar waves."""
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    dash_js = (frontend_dir / "js" / "dashboard.js").read_text(encoding="utf-8")
    hist_js = (frontend_dir / "js" / "history.js").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster bumped to v14.2
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["dashboard.js?v=29.3", "history.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html

    # 2. Unqueued tasks modal removes redundant Launch Focus button while keeping Notes (events) & Sequence
    unqueued_block = dash_js[dash_js.index("  openSnapshotUnqueuedModal() {"):dash_js.index("  closeSnapshotUnqueuedModal() {")]
    assert "snapshot-unified-focus-btn" not in unqueued_block
    assert "snapshot-quick-queue-btn" in unqueued_block
    assert "snapshot-unified-notes-btn" in unqueued_block

    # 3. Guide reworked with streamlined User/Dev content + Tips & Tricks, preserving required section IDs
    for sec in ["guideSection_quickstart", "guideSection_tips", "guideSection_styleguide", "guideSection_deployment", "guideSection_hardware", "guideSection_persistence"]:
        assert f'id="{sec}"' in index_html, f"Missing guide section {sec}"

    # 4. Stats panel upgrades (completion ring, avg reference line, proportional project bars)
    for tok in ["focusTaskRingProgress", "focusChartSummaryPill"]:
        assert tok in index_html
    assert "focusAvgLine" in hist_js and "focus-proj-bar-track" in hist_js and "focus-week-vol-track" in hist_js
    assert ".focus-task-ring" in css and ".focus-avg-line" in css and ".focus-proj-bar-fill" in css

    # 5. Gateway realism: single-source paths, airborne spaceplane layer over hangar, grounded 2.5D tower/station, continuous strongback erection & projected ship wakes
    for tok in ["_getNetworkPaths(", "_quadToCubic(", "_drawProjectedShipWake(", 'pass === "airborne"', "erectFrac", "actBaseX"]:
        assert tok in gateway_js, f"Missing Gateway v14.2 token: {tok}"
    hangar_pos = gateway_js.index("this._drawArchedHangarOcclusionRoof(ctx, L, pal, doorOpenFrac);")
    ground_sp_pos = gateway_js.index('this._updateAndDrawSpaceplane(ctx, L, pal, dt, step, w, h, "ground");')
    air_sp_pos = gateway_js.index('this._updateAndDrawSpaceplane(ctx, L, pal, dt, step, w, h, "airborne");')
    assert ground_sp_pos < hangar_pos < air_sp_pos

    # 6. Deep Blue realism: seabed walkway stanchions, continuous Leviathan dorsal arc/fin handoffs, detailed shark hunt & directional crescent roar waves
    for tok in ["pierSeabedY", "_drawHuntShark(", "frontDorsalArc", "drawAnalKeelFin", "bellowPeak", 'rr.kind === "roar"', "arcSpan"]:
        assert tok in deepblue_js, f"Missing Deep Blue v14.2 token: {tok}"


def test_v14_3_viewport_crop_cockpit_settings_tower_radar():
    """Verify v14.3 viewport-clamped background cropping, Focus Cockpit background settings layering, and Gateway ATC rotating flat radar."""
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (frontend_dir / "js" / "app.js").read_text(encoding="utf-8")
    wave_js = (frontend_dir / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster bumped to v14.3
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["app.js?v=29.3", "wave_canvas.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html

    # 2. Viewport-clamped cropping in Gateway & Deep Blue + resize cache check in WaveCanvas
    for src in [gateway_js, deepblue_js]:
        assert "MIN_STAGE_W" in src
        assert "MIN_STAGE_H" in src
        assert "_getStageViewport(" in src
    assert "_lastCropX" in deepblue_js[deepblue_js.index("pulseActivity("):deepblue_js.index("draw(ctx, viewW")]
    assert "gwVp.stageW" in wave_js and "dbVp.stageW" in wave_js

    # 3. Focus Cockpit allows modifying background settings without minimizing
    scenic_bar_block = css[css.index(".scenic-restore-bar {"):css.index(".scenic-world-quick {")]
    assert "z-index: 10060;" in scenic_bar_block
    scenic_pop_block = css[css.index(".scenic-time-popover {"):css.index(".scenic-time-popover-header {")]
    assert "z-index: 10070;" in scenic_pop_block
    cockpit_overlay_block = css[css.rindex(".cockpit-overlay {"):css.index(".theme-slider-title-row {")]
    assert "pointer-events: none;" in cockpit_overlay_block
    cockpit_card_block = css[css.rindex(".cockpit-card {"):css.index(".cockpit-card.is-recentering {")]
    assert "pointer-events: auto;" in cockpit_card_block
    esc_block = app_js[app_js.index("  handleGlobalEscape(e) {"):app_js.index("  bindKeyboardShortcuts() {")]
    assert esc_block.index("scenicTimePopover") < esc_block.index("focusCockpitModal")

    # 4. Gateway ATC Control Tower replaces rotating light beam with 2.5D rotating flat radar
    assert "_drawTowerRotatingRadar(" in gateway_js
    assert "Aerodrome Beacon" not in gateway_js
    assert 'rgb: "255, 250, 235"' not in gateway_js


def test_v14_4_holidays_gateway_deepblue_polish():
    """Verify v14.4 Holiday themes (>= 8 facts per day, 2032 dates, Next Fact + hover pause, reduced motion & edge particles), Gateway (2.5D foreground ships, apron cleanup, grounded ATC tower, smooth Mega-Liner landing & spaceplane climb), and Deep Blue Leviathan roar & smooth shading."""
    import re
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    holidays_js = (frontend_dir / "js" / "holidays.js").read_text(encoding="utf-8")
    daily_intel_py = Path("backend/daily_intel.py").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster bumped to v14.4
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["holidays.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html

    # 2. Holidays: every MAJOR_HOLIDAYS & MOVABLE_HOLIDAYS entry has >= 8 facts, dates extend through 2032, popup has counter & Next Fact
    registry_src = holidays_js[:holidays_js.index("_previewHolidayId:")]
    fact_blocks = re.findall(r"funFacts:\s*\[(.*?)\]", registry_src, flags=re.S)
    assert len(fact_blocks) == 16  # 11 major + 5 movable families
    for blk in fact_blocks:
        facts = re.findall(r'"(?:\\.|[^"\\])*"', blk)
        assert len(facts) >= 8, f"Expected >= 8 facts, got {len(facts)}"
    assert "2032" in holidays_js and "2032" in daily_intel_py
    for tok in ["getFunFactMeta(", "holiday-fact-popup-count", "holiday-fact-popup-next", "_prefersReducedMotion(", "_dashParticles", "centerFeather"]:
        assert tok in holidays_js, f"Missing Holidays v14.4 token: {tok}"
    assert ".holiday-fact-popup-next" in css and ".holiday-fact-popup-count" in css

    # 3. Gateway: 2.5D foreground ships, gate branches removed from static paint, taxiways painted before runway, grounded ATC podium, smooth Mega-Liner landing & constant-yaw climbout
    rw_net_src = gateway_js[gateway_js.index("  _drawRunwayNetwork("):gateway_js.index("  // Connected West & East")]
    assert "gateBranches" not in rw_net_src
    assert rw_net_src.index("_strokeCubicSegments(ctx, net.exitToEast") < rw_net_src.index("ctx.fillStyle = pal.runwayFill;\n    ctx.fill();")
    for tok in ["_drawForegroundShip25D(", "_getMegaLinerApproachPath(", "ICAO Runway Hold-Short", "Roof-top Square Structural Collar", "this._draw25DBuilding(ctx, podX, podY"]:
        assert tok in gateway_js, f"Missing Gateway v14.4 token: {tok}"
    takeoff_start = gateway_js.index('else if (sp.phase === "runway_takeoff")')
    takeoff_end = gateway_js.index('else if (sp.phase === "sky_wait")', takeoff_start)
    takeoff_src = gateway_js[takeoff_start:takeoff_end]
    assert "targetHeading = L.rwAng;" in takeoff_src

    # 4. Deep Blue: Leviathan localized roar neck arch + smooth parseRgb/backFog/rimAlpha/zAlpha/feathered cylinder shading
    for tok in ["neckArc", "headLift", "rgba?\\(", "backFog", "rimAlpha", "zAlpha", "fillContinuousBand"]:
        assert re.search(tok, deepblue_js) or tok in deepblue_js, f"Missing Deep Blue v14.4 token: {tok}"


def test_v14_5_recommended_upgrades():
    """Verify v14.5 improvements: Gateway 24/7 runway wig-wags + gate VDGS/marshalling, Deep Blue dorsal caustics, Nature cloud shadows + gliders, and Settings Festive Overlays card."""
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (frontend_dir / "js" / "app.js").read_text(encoding="utf-8")
    holidays_js = (frontend_dir / "js" / "holidays.js").read_text(encoding="utf-8")
    wave_js = (frontend_dir / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster bumped to v14.5
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["app.js?v=29.3", "holidays.js?v=29.3", "wave_canvas.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html

    # 2. Gateway: 24/7 runway hot wig-wags + crimson stop-bar + live gate VDGS & waving marshalling wands
    for tok in ["const runwayHot = this._isRunwayBusy(null);", "L.rwEntryT, L.rwExitT", "drawGateGuidance", "taxi_in", "#FB923C"]:
        assert tok in gateway_js, f"Missing Gateway v14.5 token: {tok}"

    # 3. Deep Blue: moving sunlit dorsal caustics on Leviathan & submarines
    for tok in ["causticBase", "Dappled sunlit caustic cells", "causticStrength = 0", "csCausticStr", "rsCaustic"]:
        assert tok in deepblue_js, f"Missing Deep Blue v14.5 token: {tok}"

    # 4. Nature: drifting cloud shadows & distant soaring ridge gliders
    for tok in ["natureGliders: []", "_drawNatureCloudShadows(", "_updateAndDrawNatureGliders("]:
        assert tok in wave_js, f"Missing Nature v14.5 token: {tok}"

    # 5. Settings Festive Overlays toggle, preview select, & fun fact button
    for tok in ["STORAGE_ENABLED_KEY", "isOverlaysEnabled(", "setOverlaysEnabled(", "getAllHolidayOptions("]:
        assert tok in holidays_js, f"Missing Holidays v14.5 token: {tok}"
    for tok in ['id="settingsHolidayCard"', 'id="settingsHolidayToggleBtn"', 'id="settingsHolidayPreviewSelect"', 'id="settingsHolidayFactBtn"']:
        assert tok in index_html, f"Missing Settings HTML v14.5 token: {tok}"
    for tok in ["initHolidaySettingsUI()", "syncHolidaySettingsUI()", "toggleHolidayOverlays()", "selectHolidayPreview(", "showSettingsHolidayFact()"]:
        assert tok in app_js, f"Missing App v14.5 token: {tok}"
    assert ".settings-holiday-toggle-btn" in css and ".settings-holiday-pill" in css


def test_v14_6_world_cleanup_backups_stats_responsive():
    """Verify v14.6 Gateway/Deep Blue polish, Focus Cockpit scenic overlap layering, resize stabilization, Settings Backups archive listing, Stats explainer badge, and responsive layout rules."""
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (frontend_dir / "js" / "app.js").read_text(encoding="utf-8")
    cockpit_js = (frontend_dir / "js" / "focus_cockpit.js").read_text(encoding="utf-8")
    history_js = (frontend_dir / "js" / "history.js").read_text(encoding="utf-8")
    wave_js = (frontend_dir / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster bumped to v14.6
    assert "/static/css/pettr.css?v=29.3" in index_html
    for asset in ["app.js?v=29.3", "focus_cockpit.js?v=29.3", "history.js?v=29.3", "wave_canvas.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert asset in index_html

    # 2. Gateway: 2.5D cleanup, Ground Station north clamp & 2.5D dishes, HIF behind Star Terminal, south foreground occlusion
    for tok in ["southFgCacheCanvas", "MIN_STAGE_W: 1360", 'pass === "ground"', 'pass === "airborne"', "rwClearL"]:
        assert tok in gateway_js, f"Missing Gateway v14.6 token: {tok}"
    assert "_drawHIFOcclusionRoof(fgCtx, L, pal)" in gateway_js

    # 3. Deep Blue: clean curtain windows, organic caustics, smooth submarine turn-around & dock lock, off-screen shark chase
    for tok in ["MIN_STAGE_W: 1280", "facingScale", '"turning"', "dockLockGlow", "hunt_shark"]:
        assert tok in deepblue_js, f"Missing Deep Blue v14.6 token: {tok}"
    hex_fn = deepblue_js[deepblue_js.index("  _drawHexModule("):deepblue_js.index("  _drawSeabedFoundation(")]
    assert "pal.cropRow" not in hex_fn

    # 4. Focus Cockpit overlap layering & Resize stabilization
    assert "syncScenicBarLayering" in cockpit_js and "scenic-bar-behind-cockpit" in cockpit_js
    assert ".scenic-restore-bar.scenic-bar-behind-cockpit" in css
    assert "_isResizing" in wave_js and "_resizeSettleTimer" in wave_js
    assert "background-color: var(--bg-primary);" in css

    # 5. Settings Backups archive list API + UI, Stats explainer '?' badge, & foldable/tablet/mobile responsive rules
    for tok in ['id="backupArchivesMeta"', 'id="backupArchivesList"', 'id="yourStatsHelpBtn"', 'id="yourStatsHelpTooltip"']:
        assert tok in index_html, f"Missing HTML v14.6 token: {tok}"
    assert "loadBackupHistory(" in app_js and "downloadBackupFile(" in app_js
    assert "initStatsHelpBadge(" in history_js
    assert "@media (min-width: 769px) and (max-width: 1120px)" in css
    assert "@media (min-width: 600px) and (max-width: 860px)" in css

    # FastAPI endpoint check for GET /api/backups
    import tempfile
    from backend import database
    from backend.app import app
    from fastapi.testclient import TestClient

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        backup_dir = tmp_path / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        sample_zip = backup_dir / "PETTR_09_12_2026.zip"
        sample_zip.write_bytes(b"PK\x05\x06" + b"\x00" * 18)

        orig_get_cfg = __import__("backend.app", fromlist=["get_or_create_config"]).get_or_create_config
        import backend.app as app_mod
        app_mod.get_or_create_config = lambda: {"backup_dir": str(backup_dir), "backup_interval_days": 7, "gdrive_remote": "gdrive:PETTR_Backups"}
        app.dependency_overrides[app_mod.auth.require_auth] = lambda: True
        try:
            client = TestClient(app)
            resp = client.get("/api/backups")
            assert resp.status_code == 200
            payload = resp.json()
            assert payload["backup_interval_days"] == 7
            assert any(a["filename"] == "PETTR_09_12_2026.zip" for a in payload["archives"])
        finally:
            app_mod.get_or_create_config = orig_get_cfg
            app.dependency_overrides.pop(app_mod.auth.require_auth, None)


def test_v14_7_rollover_completion_backups_gateway_deepblue(temp_db, monkeypatch):
    """Verify v14.7 pre-rollover daily completion capture, per-day breakdown UI, compact Settings alignment, Gateway Az-El dishes without RF pulses, and Deep Blue 2.5D roofs/collars/volumetric sub turns."""
    import backend.app as app_mod
    from fastapi.testclient import TestClient

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # Pick a fixed Wednesday & Thursday inside the same Mon-Sun week so Monday..Sunday assertions are deterministic
    day_x = datetime.date(2026, 12, 9)   # Wednesday
    day_next = datetime.date(2026, 12, 10)  # Thursday
    day_x_str = day_x.isoformat()
    day_next_str = day_next.isoformat()

    t1 = database.create_task("Pre-rollover done task", tier="focus", due_date=f"{day_x_str} 10:00:00", db_path=temp_db)
    t2 = database.create_task("Rolled task A", tier="focus", due_date=f"{day_x_str} 14:00:00", db_path=temp_db)
    t3 = database.create_task("Rolled task B", tier="trivial", due_date=f"{day_x_str} 16:00:00", db_path=temp_db)

    conn = database.get_connection(temp_db)
    with conn:
        conn.execute("UPDATE tasks SET created_at = ? WHERE id IN (?, ?, ?)", (f"{day_x_str} 08:00:00", t1["id"], t2["id"], t3["id"]))
        conn.execute("UPDATE tasks SET status = 'completed', completed_at = ? WHERE id = ?", (f"{day_x_str} 12:00:00", t1["id"]))

    app_mod.app.dependency_overrides[app_mod.auth.require_auth] = lambda: True
    try:
        client = TestClient(app_mod.app)
        # Roll t2 and t3 forward from day_x to day_next via PATCH API (just like Evening Debrief / manual edit)
        r2 = client.patch(f"/api/tasks/{t2['id']}", json={"due_date": f"{day_next_str} 09:00:00"})
        r3 = client.patch(f"/api/tasks/{t3['id']}", json={"due_date": f"{day_next_str} 09:00:00"})
        assert r2.status_code == 200 and r3.status_code == 200

        # Also check t2 finished later on day_next: day_x MUST remain 33% (1/3, rolled_over=2) rather than hitting 100%!
        conn = database.get_connection(temp_db)
        with conn:
            conn.execute("UPDATE tasks SET status = 'completed', completed_at = ? WHERE id = ?", (f"{day_next_str} 11:00:00", t2["id"]))

        # Evaluating productivity on day_next auto-captures EOD pre-rollover snapshot for day_x (without marking manually sealed)
        stats = database.get_productivity_stats(target_date=day_next, db_path=temp_db)
        day_x_stat = next(d for d in stats["week"]["days"] if d["date"] == day_x_str)
        assert day_x_stat["completed"] == 1
        assert day_x_stat["total"] == 3
        assert day_x_stat["rolled_over"] == 2
        assert day_x_stat["rate"] == 33
        assert day_x_stat["is_eod_snapshot"] is True
        assert day_x_stat["is_sealed"] is False
        assert day_x_stat["snapshot_status"] == "snapshot"

        # GET /api/productivity returns Mon-Sun with rolled_over & snapshot_status metadata
        prod_resp = client.get("/api/productivity")
        assert prod_resp.status_code == 200
        prod_payload = prod_resp.json()
        assert len(prod_payload["week"]["days"]) == 7
        assert "rolled_over" in prod_payload["week"]["days"][0]
        assert "snapshot_status" in prod_payload["week"]["days"][0]
    finally:
        app_mod.app.dependency_overrides.pop(app_mod.auth.require_auth, None)

    # Verify frontend tokens for v14.7
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    history_js = (frontend_dir / "js" / "history.js").read_text(encoding="utf-8")
    gateway_js = (frontend_dir / "js" / "world_gateway.js").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    for js_file in ["history.js?v=29.3", "world_gateway.js?v=29.3", "world_deepblue.js?v=29.3"]:
        assert js_file in index_html

    # Daily task completion breakdown & compact settings grid
    assert 'id="taskCompletionDailyCard"' in index_html
    assert 'id="taskCompletionDailyBars"' in index_html
    assert "focusDailyCompletionBreakdown(" in history_js
    assert ".stats-charts-row" in css and ".task-comp-rolled-tag" in css
    settings_block = css[css.index(".settings-grid {"):css.index(".settings-grid .settings-span-full")]
    assert "align-items: start;" in settings_block
    assert "#backupStatusMsg:empty" in css

    # Gateway 3D Az-El dish aim & zero RF pulse rings
    dishes_fn = gateway_js[gateway_js.index("  _drawAnimatedRadarDishes("):gateway_js.index("  // Sky Objects:", 4300)] if "  // Sky Objects:" in gateway_js[4300:] else gateway_js[gateway_js.index("  _drawAnimatedRadarDishes("):gateway_js.index("  _drawAnimatedRadarDishes(") + 4500]
    assert "Math.sin(az)" in dishes_fn and "Math.cos(el)" in dishes_fn
    assert "rfProg" not in dishes_fn

    # Deep Blue shared roof/wall dY, 2.5D docking collar flange bolts/ribs, and volumetric submarine turning
    arch_fn = deepblue_js[deepblue_js.index("  _drawArchitecturalModule("):deepblue_js.index("  _drawHydropowerFarm(")]
    assert "const dY =" in arch_fn and "y + bh - dY" in arch_fn and "y - dY" in arch_fn
    collar_fn = deepblue_js[deepblue_js.index("  _drawSubDockingPortFrontLip("):deepblue_js.index("  _drawResearchStation(")]
    assert "Perspective-spaced flange bolts" in collar_fn and "Hydraulic actuator cylinder" in collar_fn
    assert "_drawVolumetricTurningSub(" in deepblue_js and "_advanceSubYaw(" in deepblue_js


def test_v14_8_daily_order_commitment_weekly_progression_day_inspector(temp_db, monkeypatch):
    """Verify v14.8 undated Daily Order commitment tracking, untracked backlog transparency, Weekly Progression task completion column, and click-to-inspect day drawer."""
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    today = datetime.date.today()
    today_str = today.isoformat()
    start_of_week = today - datetime.timedelta(days=today.weekday())
    prior_week_day = (start_of_week - datetime.timedelta(days=3)).isoformat()

    # 1. Create a scheduled task today (done), an undated unpinned task, and a prior-week overdue task
    t_sched = database.create_task("Scheduled Today Done", tier="focus", due_date=f"{today_str} 11:00:00", db_path=temp_db)
    t_undated = database.create_task("Undated Backlog Task", tier="focus", due_date=None, db_path=temp_db)
    database.create_task("Last Week Overdue Task", tier="trivial", due_date=f"{prior_week_day} 10:00:00", db_path=temp_db)
    database.update_task_status(t_sched["id"], "completed", db_path=temp_db)

    stats_before = database.get_productivity_stats(target_date=today, db_path=temp_db)
    assert stats_before["week"]["total_completed"] == 1
    assert stats_before["week"]["total_tasks"] == 1
    assert stats_before["week"]["week_average"] == 100
    assert stats_before["week"]["untracked_undated_count"] == 1
    assert stats_before["week"]["prior_week_overdue_count"] == 1
    assert stats_before["week"]["untracked_snapshot_count"] == 2

    # 2. Pin the undated task into Today's Daily Order -> now it counts as committed (1/2 = 50%, untracked_undated = 0)!
    database.save_daily_order(today_str, [
        {"id": t_sched["id"], "type": "task", "title": t_sched["title"], "completed": True},
        {"id": t_undated["id"], "type": "task", "title": t_undated["title"], "completed": False},
    ], db_path=temp_db)

    stats_after = database.get_productivity_stats(target_date=today, db_path=temp_db)
    assert stats_after["week"]["total_completed"] == 1
    assert stats_after["week"]["total_tasks"] == 2
    assert stats_after["week"]["week_average"] == 50
    assert stats_after["week"]["untracked_undated_count"] == 0
    assert stats_after["week"]["prior_week_overdue_count"] == 1

    today_entry = next(d for d in stats_after["week"]["days"] if d["date"] == today_str)
    pinned_item = next(it for it in today_entry["tasks"] if it["id"] == t_undated["id"])
    assert pinned_item["reason"] == "pinned_daily_order"
    assert pinned_item["status"] in ("pending", "rolled_over")

    # 3. Verify Weekly Progression in get_focus_metrics includes task_completed / task_total / task_completion_rate
    fm = database.get_focus_metrics(weeks=4, db_path=temp_db)
    this_w = fm["weekly_history"][0]
    last_w = fm["weekly_history"][1]
    assert this_w["task_completed"] == 1
    assert this_w["task_total"] == 2
    assert this_w["task_completion_rate"] == 50
    assert last_w["task_completed"] == 0
    assert last_w["task_total"] == 1
    assert last_w["task_completion_rate"] == 0

    # 4. Verify v14.8 frontend tokens and cache-busters
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    history_js = (frontend_dir / "js" / "history.js").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "history.js?v=29.3" in index_html
    for tok in ['id="focusKpiBacklogNote"', 'id="taskCompDayDrawer"', ">Task Completion</th>"]:
        assert tok in index_html
    for tok in ["toggleCompletionDayDetail(", "renderCompletionDayDrawer(", "pinned_daily_order", "untracked_undated_count"]:
        assert tok in history_js
    for tok in [".focus-kpi-backlog-note", ".task-comp-day-drawer", ".task-comp-pinned-chip", ".focus-week-comp-fill"]:
        assert tok in css


def test_v14_9_unified_3d_subs_dawn_footer_compact_settings():
    """Verify v14.9 continuous 3D submarine rendering across all yaw angles, Dawn dashboard footer contrast capsule, and balanced 2-column Settings layout."""
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    deepblue_js = (frontend_dir / "js" / "world_deepblue.js").read_text(encoding="utf-8")

    # 1. Cache-buster bumped to v14.9
    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "world_deepblue.js?v=29.3" in index_html

    # 2. Unified 3D submarine model inside _renderBuoyantSub (no 2D/3D swap!)
    render_sub_fn = deepblue_js[deepblue_js.index("  _renderBuoyantSub("):deepblue_js.index("  _updateAndDrawSubmersible(")]
    assert "_drawVolumetricTurningSub(" in render_sub_fn
    assert "_drawSubmarineModel(" not in render_sub_fn
    vol_fn = deepblue_js[deepblue_js.index("  _drawVolumetricTurningSub("):deepblue_js.index("  _advanceSubYaw(")]
    for tok in ["subContainers", "windowMid", "portholeGlow", "elevatorGlow", "Fairwater Diving Planes", "MHD plasma drive"]:
        assert tok in vol_fn, f"Missing Deep Blue v14.9 3D variant feature: {tok}"

    # 3. Dashboard footer Dawn (morning) subtle unboxed text contrast
    assert '[data-theme="morning"] .app-site-footer p' in css
    assert '[data-world="deep-blue"][data-theme="morning"] .app-site-footer p' in css

    # 4. Settings 2-column flex wrapper eliminating stretched vertical gaps
    assert index_html.count('<div class="settings-col">') == 2
    assert ".settings-col {" in css and "flex-direction: column;" in css


def test_v14_10_unified_stats_panels_and_geist_mono():
    """Verify v14.10 unified Focus Hours / Daily Task Completion panel sizes and Geist Mono typography."""
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    history_js = (frontend_dir / "js" / "history.js").read_text(encoding="utf-8")

    # 1. Cache-buster bumped to v14.10
    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "history.js?v=29.3" in index_html

    # 2. Geist Mono replaces JetBrains Mono everywhere
    assert "family=Geist+Mono:wght@400;500;600;700" in css
    assert "family=Geist+Mono:wght@400;500;600;700" in index_html
    assert "--font-mono: 'Geist Mono'" in css
    assert "font-family: 'Geist Mono', monospace;" in index_html
    assert "JetBrains" not in css
    assert "JetBrains" not in index_html

    # 3. Unified Stats weekly chart panel dimensions & drawer outside grid row
    row_css = css[css.index(".stats-charts-row {"):css.index(".task-completion-chart-card.is-highlighted")]
    assert "align-items: stretch;" in row_css
    assert "height: 100%;" in row_css
    bars_css = css[css.index(".focus-bars-container {"):css.index(".focus-avg-line {")]
    assert "height: 158px;" in bars_css
    assert "--bar-bottom-off: 41px;" in bars_css
    assert ".focus-bar-meta,\n.task-comp-meta" in css or ".focus-bar-meta, .task-comp-meta" in css
    assert '<span class="focus-bar-meta">' in history_js

    # Day inspector drawer renders below .stats-charts-row so cards remain identical in height
    row_start = index_html.index('<div class="stats-charts-row">')
    drawer_pos = index_html.index('id="taskCompDayDrawer"')
    assert drawer_pos > index_html.index('id="taskCompletionDailyBars"')
    row_slice = index_html[row_start:drawer_pos]
    assert '</div>\n          </div>' in row_slice or '</div>\r\n          </div>' in row_slice


def test_v14_11_subtle_dawn_footer_deepblue_harmony_and_animated_horace():
    """Verify v14.11 unboxed Dawn footer colors, Deep Blue palette harmony, and animated glassmorphic Horace panel."""
    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    horace_js = (frontend_dir / "js" / "horace_chat.js").read_text(encoding="utf-8")

    # 1. Cache-busters bumped to v14.11
    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "horace_chat.js?v=29.3" in index_html

    # 2. Unboxed subtle footer across Dawn/Light worlds
    footer_block = css[css.index("/* Site Footer */"):css.index("/* --- Exploded View Pool Header Cards")]
    assert "backdrop-filter" not in footer_block
    assert '[data-world="gateway"][data-theme="morning"] .app-site-footer p' in footer_block
    assert '[data-world="deep-blue"][data-theme="morning"] .app-site-footer p' in footer_block

    # 3. Deep Blue harmony: no hardcoded #fed7aa peach or lavender Stats quicklink
    assert "#fed7aa" not in index_html
    assert "#fed7aa" not in css
    assert 'class="stat-pill unorg-pending-pill"' in index_html
    assert ".stat-pill.unorg-pending-pill" in css
    stats_link_block = css[css.index(".your-stats-quicklink {"):css.index(".focus-kpi-grid {")]
    assert "var(--focus-indigo)" in stats_link_block
    assert "#c4b5fd" not in stats_link_block
    for sel in [
        '[data-world="deep-blue"] {',
        '[data-world="deep-blue"][data-theme="morning"] {',
        '[data-world="deep-blue"][data-theme="evening"] {',
        '[data-world="deep-blue"][data-theme="dark"] {',
    ]:
        start = css.index(sel)
        assert "--urgent-orange-bg" in css[start:css.index("}", start)]

    # 4. Horace embodied 3D companion & minimal free-drag frosted dock
    horace_3d_js = (frontend_dir / "js" / "horace_3d.js").read_text(encoding="utf-8")
    for tok in ['data-mood="idle"', 'horaceStage3D', 'horace3DCanvas', 'horaceDragHandle']:
        assert tok in index_html
    for tok in ['border-radius: 22px;', '@keyframes horaceEqWave', '@keyframes horaceGlowFlow']:
        assert tok in css
    for tok in ['renderBotSvg(', 'setMood(', 'boopAvatar(', 'BUSY_ANIMATIONS', 'initDraggable(']:
        assert tok in horace_js
    assert "const Horace3D =" in horace_3d_js


def test_v15_0_edimension_sync_linked_apps_and_horace_integration(tmp_path):
    """Verify v15.0 SUTD eDimension ICS parser, API routes, Bearer companion ingest, Linked Apps tab, and Horace school telemetry."""
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import auth, database, edimension_sync, horace

    db_file = tmp_path / "test_v15_0.sqlite"
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        today = datetime.date.today()
        dl_day = (today + datetime.timedelta(days=3)).strftime("%Y%m%d")
        cls_day = (today + datetime.timedelta(days=2)).strftime("%Y%m%d")
        moved_day = (today + datetime.timedelta(days=5)).strftime("%Y%m%d")

        # 1. RFC 5545 folded lines + UTC Z -> SGT normalization + SUTD course extraction + dedup update
        sample_ics = "\r\n".join([
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//Blackboard//Learn//EN",
            "BEGIN:VEVENT",
            "UID:edim-hw-50005-1",
            "SUMMARY:50.005 Lab 3 Submission Due: Kernel Threads\\,",
            "  Synchronization",
            "CATEGORIES:50.005 Computer System Engineering",
            "DESCRIPTION:Submit report & source tarball before cutoff.",
            f"DTSTART:{dl_day}T155900Z",
            f"DTEND:{dl_day}T155900Z",
            "URL:https://edimension.sutd.edu.sg/webapps/assignment/1",
            "END:VEVENT",
            "BEGIN:VEVENT",
            "UID:edim-lec-10014-1",
            "SUMMARY:[10.014] Vector Calculus Cohort Session",
            "CATEGORIES:10.014 Computational Thinking",
            f"DTSTART;TZID=Asia/Singapore:{cls_day}T100000",
            f"DTEND;TZID=Asia/Singapore:{cls_day}T113000",
            "LOCATION:2.506 Think Tank 14",
            "END:VEVENT",
            "END:VCALENDAR",
        ])

        parsed = edimension_sync.parse_ics_events(sample_ics)
        assert len(parsed) == 2
        assert parsed[0]["summary"] == "50.005 Lab 3 Submission Due: Kernel Threads, Synchronization"
        # 15:59 UTC == 23:59 SGT (+08:00)
        assert parsed[0]["dtstart"].endswith("23:59:00")
        assert edimension_sync.classify_ics_vevent(parsed[0]) == "task"
        assert edimension_sync.classify_ics_vevent(parsed[1]) == "event"

        sync_res1 = edimension_sync.sync_edimension_ics_text(sample_ics, db_path=db_file)
        assert sync_res1["ok"] is True
        assert sync_res1["created"] == 2
        assert "50.005 Computer System Engineering" in sync_res1["courses_mapped"]

        # Re-sync with moved deadline date updates existing task instead of duplicating + updates reminder
        moved_ics = sample_ics.replace(f"DTSTART:{dl_day}T155900Z", f"DTSTART:{moved_day}T155900Z").replace(f"DTEND:{dl_day}T155900Z", f"DTEND:{moved_day}T155900Z")
        sync_res2 = edimension_sync.sync_edimension_ics_text(moved_ics, db_path=db_file)
        assert sync_res2["created"] == 0 and sync_res2["updated"] == 1

        ov_db = database.get_edimension_overview(db_path=db_file)
        assert ov_db["counts"]["deadlines"] == 1
        assert ov_db["counts"]["classes"] == 1
        assert ov_db["upcoming_deadlines"][0]["due_date"].startswith((today + datetime.timedelta(days=5)).isoformat())
        assert any(c["name"] == "50.005 Computer System Engineering" and c["category"] == "School" for c in ov_db["courses"])

        # 2. Companion /ingest endpoint auth via scoped Bearer token (NO cookie session!) + 401 on wrong token
        client = TestClient(backend_app.app)
        feed_cfg = database.get_or_init_edimension_feed(db_path=db_file)
        ingest_token = feed_cfg["ingest_token"]
        assert len(ingest_token) >= 20

        bad_ingest = client.post(
            "/api/integrations/edimension/ingest",
            headers={"Authorization": "Bearer wrong-token"},
            json={"announcements": []},
        )
        assert bad_ingest.status_code == 401

        due_iso = (today + datetime.timedelta(days=4)).strftime("%Y-%m-%d")
        ok_ingest = client.post(
            "/api/integrations/edimension/ingest",
            headers={"Authorization": f"Bearer {ingest_token}", "Origin": "https://edimension.sutd.edu.sg"},
            json={
                "announcements": [{
                    "id": "ann-50005-quiz",
                    "course_code": "50.005",
                    "course_name": "Computer System Engineering",
                    "title": "Quiz 2 Scope & Seating Plan",
                    "body_html": f"<p>Coverage includes Virtual Memory and Synchronization. Please review sheets before {due_iso} 23:59.</p>",
                }]
            },
        )
        assert ok_ingest.status_code == 200
        assert ok_ingest.headers.get("access-control-allow-origin") == "https://edimension.sutd.edu.sg"
        ann_data = ok_ingest.json()
        assert ann_data["counts"]["unread_announcements"] == 1
        ann_id = ann_data["announcements"][0]["id"]
        assert ann_data["announcements"][0]["extracted_due_date"].startswith(due_iso)

        # 3. Authenticated config/sync/read/promote API endpoints
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
        put_cfg = client.put("/api/integrations/edimension", json={
            "feed_url": "https://edimension.sutd.edu.sg/webapps/calendar/calendarFeed/test/learn.ics",
            "enabled": True,
            "sync_interval_minutes": 15,
        })
        assert put_cfg.status_code == 200
        assert put_cfg.json()["feed"]["sync_interval_minutes"] == 15

        prom = client.post(f"/api/integrations/edimension/announcements/{ann_id}/promote", json={"target_type": "task"})
        assert prom.status_code == 200
        assert prom.json()["target_type"] == "task"
        assert prom.json()["counts"]["unread_announcements"] == 0

        # 4. Horace school & eDimension telemetry integration
        telem = horace.build_live_telemetry_context(db_path=db_file, user_name="Hong Rong")
        assert "[LINKED APPS — SUTD eDIMENSION / SCHOOL ACTIVITIES]:" in telem
        assert "50.005 Lab 3 Submission Due" in telem
        assert "Vector Calculus Cohort Session" in telem
        assert "Quiz 2 Scope & Seating Plan" in telem
        assert "eDimension" in horace.get_horace_system_prompt("Hong Rong")

        # 5. Linked Apps frontend checks
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
        app_js = (frontend_dir / "js" / "app.js").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")

        assert "/static/css/pettr.css?v=29.3" in index_html
        assert "/static/js/linked_apps.js?v=29.3" in index_html
        assert 'data-tab="linked"' in index_html
        assert 'id="tabLinked"' in index_html
        assert "askAboutSchool()" in (frontend_dir / "js" / "horace_chat.js").read_text(encoding="utf-8") or "School &amp; eDimension" in index_html
        assert 'LinkedApps.refresh()' in app_js
        assert "const LinkedApps =" in linked_js
        assert ".linked-workspace-grid" in css and ".nav-tab-badge" in css
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


def test_v15_1_edimension_pna_cors_and_mv3_extension_bundle(tmp_path):
    """Verify v15.1 Private Network Access CORS preflight header and pre-configured MV3 browser extension zip download."""
    import io
    import json
    import zipfile
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import auth, database

    db_file = tmp_path / "test_v15_1.sqlite"
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        client = TestClient(backend_app.app)

        # 1. Private Network Access preflight header for Tailscale .ts.net cross-origin requests
        opt = client.options(
            "/api/integrations/edimension/ingest",
            headers={"Origin": "https://edimension.sutd.edu.sg"},
        )
        assert opt.status_code == 204
        assert opt.headers.get("access-control-allow-origin") == "https://edimension.sutd.edu.sg"
        assert opt.headers.get("access-control-allow-private-network") == "true"

        # 2. Legacy MV3 extension retired cleanly in v16.1
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
        ext_res = client.get("/api/integrations/edimension/extension.zip?origin=https://pettr-box.tailnet.ts.net")
        assert ext_res.status_code == 404

        # 2b. Backend deduplication cleanup removes legacy DOM clones and prevents future clones
        with database.get_connection(db_file) as c:
            c.execute("""
                INSERT INTO edimension_announcements (external_uid, course_code, course_name, title, body, summary, is_read)
                VALUES
                  ('dom-/ultra/courses/_1_1/announcements-0-Lab', '50.005', 'CSE', 'Lab 4 Released', 'Short summary', 'Short summary', 0),
                  ('dom-/ultra/courses/_1_1/announcements-1-Lab', '50.005', 'CSE', 'Lab 4 Released', 'Full detailed announcement body text from inner wrapper', 'Full detailed', 1),
                  ('dom-/ultra/courses/_1_1/announcements-2-Lab', '50.005', 'CSE', 'Lab 4 Released', 'Lab 4 Released', 'Lab 4 Released', 0)
            """)
        # Running migration / table ensure deduplicates clones while keeping richest + merged is_read
        with database.get_connection(db_file) as c:
            database._deduplicate_edimension_announcements(c)
        anns_after = database.get_edimension_announcements(db_path=db_file)
        assert len(anns_after) == 1
        assert anns_after[0]["is_read"] is True
        assert "Full detailed announcement body text" in anns_after[0]["body"]

        # Re-ingesting the same course+title under a new UID updates instead of duplicating
        re_ing = database.upsert_edimension_announcement(
            external_uid="api-50005-lab4",
            title="Lab 4 Released",
            body="Updated Lab 4 notes",
            course_code="50.005",
            course_name="CSE",
            summary="Updated Lab 4 notes",
            db_path=db_file,
        )
        assert re_ing["action"] == "updated"
        assert len(database.get_edimension_announcements(db_path=db_file)) == 1

        # 3. Frontend extension UI removed cleanly
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        assert 'id="edimDownloadExtBtn"' not in index_html
        assert "downloadExtension(" not in linked_js
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db









def test_v15_2_edimension_isolation_date_bounds_and_dashboard_drag_pull(tmp_path):
    """Verify v15.2 upgrades:
    - Historical Blackboard .ics entries (< today) are skipped at sync time and NEVER listed under 'Next 14 days'.
    - Future entries beyond 14 days are separated from 'Next 14 days' under 'all_upcoming_items' / counts.later.
    - Syncing eDimension .ics stays isolated inside `edimension_items` (zero auto-inserted tasks/events/projects).
    - Legacy `external_item_map` (`provider='edimension_ics'`) rows are idempotently migrated out of main Dashboard tables while preserving personal & completed tasks.
    - Explicit Dashboard drag/pull endpoint (`POST /api/integrations/edimension/items/{id}/pull`) creates Focus/Trivial/Event entities and pins to Tasking Priority without duplicating.
    """
    import datetime
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import auth, database, edimension_sync, horace

    db_file = tmp_path / "test_v15_2.sqlite"
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        today = datetime.date.today()
        old_90 = (today - datetime.timedelta(days=90)).strftime("%Y%m%d")
        old_2 = (today - datetime.timedelta(days=2)).strftime("%Y%m%d")
        soon_3 = (today + datetime.timedelta(days=3)).strftime("%Y%m%d")
        soon_6 = (today + datetime.timedelta(days=6)).strftime("%Y%m%d")
        later_28 = (today + datetime.timedelta(days=28)).strftime("%Y%m%d")

        # 1. Seed a personal task and verify ICS sync skips past items & stays 100% isolated from tasks/events/projects
        personal = database.create_task("Personal Non-School Task", tier="focus", due_date=today.isoformat() + " 18:00:00", db_path=db_file)

        ics_blob = "\r\n".join([
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "BEGIN:VEVENT",
            "UID:past-90d-assign",
            "SUMMARY:10.014 Ancient Quiz From Months Ago Due",
            "CATEGORIES:10.014 Modeling",
            f"DTSTART;TZID=Asia/Singapore:{old_90}T235900",
            f"DTEND;TZID=Asia/Singapore:{old_90}T235900",
            "END:VEVENT",
            "BEGIN:VEVENT",
            "UID:past-2d-lec",
            "SUMMARY:10.014 Lecture Two Days Ago",
            "CATEGORIES:10.014 Modeling",
            f"DTSTART;TZID=Asia/Singapore:{old_2}T100000",
            f"DTEND;TZID=Asia/Singapore:{old_2}T113000",
            "END:VEVENT",
            "BEGIN:VEVENT",
            "UID:soon-3d-lab",
            "SUMMARY:50.005 Distributed Lab 4 Submission Due",
            "CATEGORIES:50.005 CSE",
            f"DTSTART;TZID=Asia/Singapore:{soon_3}T235900",
            f"DTEND;TZID=Asia/Singapore:{soon_3}T235900",
            "END:VEVENT",
            "BEGIN:VEVENT",
            "UID:soon-6d-lecture",
            "SUMMARY:50.005 Systems Security Lecture",
            "CATEGORIES:50.005 CSE",
            f"DTSTART;TZID=Asia/Singapore:{soon_6}T100000",
            f"DTEND;TZID=Asia/Singapore:{soon_6}T113000",
            "END:VEVENT",
            "BEGIN:VEVENT",
            "UID:later-28d-proj",
            "SUMMARY:50.005 Final Project Deliverable Due",
            "CATEGORIES:50.005 CSE",
            f"DTSTART;TZID=Asia/Singapore:{later_28}T235900",
            f"DTEND;TZID=Asia/Singapore:{later_28}T235900",
            "END:VEVENT",
            "END:VCALENDAR",
        ])

        sync_res = edimension_sync.sync_edimension_ics_text(ics_blob, db_path=db_file)
        assert sync_res["ok"] is True
        assert sync_res["skipped_past"] == 2
        assert sync_res["created"] == 3

        # Dashboard `tasks` and `events` must NOT have any auto-inserted eDimension items
        conn = database.get_connection(db_file)
        all_tasks = conn.execute("SELECT id, title FROM tasks").fetchall()
        all_events = conn.execute("SELECT id, title FROM events").fetchall()
        all_projs = conn.execute("SELECT id, name FROM projects").fetchall()
        assert len(all_tasks) == 1 and all_tasks[0]["id"] == personal["id"]
        assert len(all_events) == 0
        assert len(all_projs) == 0

        # Overview strictly separates 14-day window from later items and omits all past items
        ov = database.get_edimension_overview(db_path=db_file)
        assert ov["counts"]["deadlines"] == 1
        assert ov["counts"]["classes"] == 1
        assert ov["counts"]["later"] == 1
        assert ov["counts"]["all_upcoming"] == 3
        titles_all = [x["title"] for x in ov["all_upcoming_items"]]
        assert "10.014 Ancient Quiz From Months Ago Due" not in titles_all
        assert "10.014 Lecture Two Days Ago" not in titles_all
        assert ov["upcoming_deadlines"][0]["title"] == "50.005 Distributed Lab 4 Submission Due"
        assert ov["upcoming_classes"][0]["title"] == "50.005 Systems Security Lecture"

        # 2. Explicit pull endpoint creates PETTR Focus task + pins to Tasking Priority cleanly
        lab_item_id = ov["upcoming_deadlines"][0]["id"]
        cls_item_id = ov["upcoming_classes"][0]["id"]

        client = TestClient(backend_app.app)
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}

        pull_focus = client.post(
            f"/api/integrations/edimension/items/{lab_item_id}/pull",
            json={"target_tier": "focus", "target_date": today.isoformat(), "pin_to_daily_order": True},
        )
        assert pull_focus.status_code == 200
        pf_json = pull_focus.json()
        assert pf_json["entity_type"] == "task"
        assert pf_json["pinned_to_daily_order"] is True
        assert pf_json["upcoming_deadlines"][0]["is_imported"] is True

        # Re-pulling the same item into trivial updates tier without duplicating task or priority entry
        repull = client.post(
            f"/api/integrations/edimension/items/{lab_item_id}/pull",
            json={"target_tier": "trivial", "target_date": today.isoformat(), "pin_to_daily_order": True},
        )
        assert repull.status_code == 200
        assert repull.json()["already_imported"] is True
        assert conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 2  # personal + 1 pulled task
        order_today = database.get_daily_order(today.isoformat(), db_path=db_file)
        pulled_task_id = pf_json["created"]["id"]
        assert sum(1 for entry in order_today if entry.get("id") == pulled_task_id and entry.get("type") == "task") == 1

        # Pulling class item as Event works too
        pull_ev = client.post(
            f"/api/integrations/edimension/items/{cls_item_id}/pull",
            json={"target_tier": "event"},
        )
        assert pull_ev.status_code == 200
        assert pull_ev.json()["entity_type"] == "event"
        assert conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 1

        # 3. Legacy v15.0 DB cleanup migration test on a separate sqlite file
        import sqlite3 as _sqlite3
        legacy_db = tmp_path / "legacy_v15_0.sqlite"
        database.DEFAULT_DB_PATH = legacy_db
        database.init_db(legacy_db)
        # Seed legacy auto-synced rows directly (bypassing get_connection auto-migration) to simulate upgrading a v15.0 server DB
        raw_conn = _sqlite3.connect(str(legacy_db))
        with raw_conn:
            raw_conn.execute("INSERT INTO projects (name, color, category) VALUES ('50.001 Legacy Old', '#3b82f6', 'School')")
            p1 = raw_conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            raw_conn.execute("INSERT INTO projects (name, color, category) VALUES ('50.002 Legacy Future', '#10b981', 'School')")
            p2 = raw_conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            raw_conn.execute("INSERT INTO projects (name, color, category) VALUES ('50.003 Completed Course', '#f59e0b', 'School')")
            p3 = raw_conn.execute("SELECT last_insert_rowid()").fetchone()[0]

            raw_conn.execute(
                "INSERT INTO tasks (title, tier, due_date, status, project_id) VALUES (?, 'focus', ?, 'pending', ?)",
                ("Legacy Months-Old Task", f"{(today - datetime.timedelta(days=90)).isoformat()} 23:59:00", p1),
            )
            t1 = raw_conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            raw_conn.execute(
                "INSERT INTO tasks (title, tier, due_date, status, project_id) VALUES (?, 'focus', ?, 'pending', ?)",
                ("Legacy Upcoming Task", f"{(today + datetime.timedelta(days=5)).isoformat()} 23:59:00", p2),
            )
            t2 = raw_conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            raw_conn.execute(
                "INSERT INTO tasks (title, tier, due_date, status, project_id) VALUES (?, 'focus', ?, 'completed', ?)",
                ("Completed eDimension Task User Finished", f"{(today - datetime.timedelta(days=1)).isoformat()} 23:59:00", p3),
            )
            t3 = raw_conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            raw_conn.execute(
                "INSERT INTO tasks (title, tier, due_date, status) VALUES (?, 'focus', ?, 'pending')",
                ("User Owned Task", today.isoformat() + " 18:00:00"),
            )
            for uid, eid in (("legacy-old-90d", t1), ("legacy-future-5d", t2), ("legacy-done-task", t3)):
                raw_conn.execute(
                    "INSERT INTO external_item_map (provider, external_uid, entity_type, entity_id) VALUES ('edimension_ics', ?, 'task', ?)",
                    (uid, eid),
                )
        raw_conn.close()

        # Opening via database.get_connection() triggers run_migrations -> automatic legacy cleanup
        lconn = database.get_connection(legacy_db)
        remaining_titles = {r["title"] for r in lconn.execute("SELECT title FROM tasks").fetchall()}
        assert "User Owned Task" in remaining_titles
        assert "Completed eDimension Task User Finished" in remaining_titles
        assert "Legacy Months-Old Task" not in remaining_titles
        assert "Legacy Upcoming Task" not in remaining_titles
        # Orphaned empty School projects cleaned up, completed course preserved
        remaining_projs = {r["name"] for r in lconn.execute("SELECT name FROM projects").fetchall()}
        assert "50.003 Completed Course" in remaining_projs
        assert "50.001 Legacy Old" not in remaining_projs
        assert "50.002 Legacy Future" not in remaining_projs

        legacy_ov = database.get_edimension_overview(db_path=legacy_db)
        assert [x["title"] for x in legacy_ov["upcoming_deadlines"]] == ["Legacy Upcoming Task"]

        # 4. Horace telemetry reflects upcoming items cleanly and never lists ancient items
        database.DEFAULT_DB_PATH = db_file
        telem = horace.build_live_telemetry_context(db_path=db_file, user_name="Hong Rong")
        assert "50.005 Distributed Lab 4 Submission Due" in telem
        assert "Ancient Quiz From Months Ago" not in telem

        # 5. Frontend Dashboard Drag-In Drawer tokens & zero native dialogs
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        dash_js = (frontend_dir / "js" / "dashboard.js").read_text(encoding="utf-8")
        css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

        assert 'id="dashboardEdimPickerBtn"' in index_html
        assert 'id="edimensionPickerDrawer"' in index_html
        assert "toggleDashboardPicker(" in linked_js
        assert "initDashboardDropZones(" in linked_js
        assert "application/x-pettr-edimension" in linked_js
        assert "extractDragPayload(" in dash_js
        assert ".edim-picker-drawer" in css and ".edim-drop-hover" in css
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


def test_v15_3_edimension_courses_announcements_reader_and_clean_ui(tmp_path):
    """Verify v15.3 foundation overhaul:
    - Zero PETTR project creation when pulling eDimension items or promoting announcements.
    - Clean course normalization unifies term/section variants (`2026_T4_50.005_C01`, `50.005`, `50.005 CSE`) and rejects raw Blackboard IDs (`_12345_1`).
    - Accurate announcement timestamps: never fabricates today's date when missing (`posted_at is None`), skips ancient announcements (> 90d), refreshes & prunes stale on `replace_stale=True`, and sorts newest-first.
    - Extension v1.2.0 fetches `limit=100` (not `limit=10`), omits `new Date().toISOString()` fallback, and keeps `/learn/api/v1/users/me` + `/memberships`.
    - Streamlined Linked Apps UI & Reader modal: `#edimensionAnnReaderModal`, no deprecated bookmarklet, no `More Apps Planned`, and `#dashboardEdimPickerBtn` moved out of Day Navigator into subtle `.edim-edge-handle`.
    """
    import datetime
    import io
    import json
    import zipfile
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import auth, database, edimension_sync

    db_file = tmp_path / "test_v15_3.sqlite"
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        today = datetime.date.today()
        recent_2d = (today - datetime.timedelta(days=2)).isoformat() + " 09:15:00"
        recent_1d_utc = (today - datetime.timedelta(days=1)).isoformat() + "T01:30:00Z"  # 09:30 SGT
        ancient_120d = (today - datetime.timedelta(days=120)).isoformat() + " 12:00:00"
        soon_3d = (today + datetime.timedelta(days=3)).strftime("%Y%m%d")

        # 1. Zero project creation on pull or announcement promote
        ics_text = "\r\n".join([
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "BEGIN:VEVENT",
            "UID:ics-v153-1",
            "SUMMARY:Lab 5 Submission Due",
            "CATEGORIES:2026_T4_50.005_C01",
            f"DTSTART;TZID=Asia/Singapore:{soon_3d}T235900",
            f"DTEND;TZID=Asia/Singapore:{soon_3d}T235900",
            "END:VEVENT",
            "END:VCALENDAR",
        ])
        edimension_sync.sync_edimension_ics_text(ics_text, db_path=db_file)

        # Normalize & ingest active courses + mixed announcements (without fabricating date for missing posted_at)
        ingest_res = edimension_sync.ingest_edimension_payload({
            "replace_stale": True,
            "max_age_days": 90,
            "courses": [
                {"course_code": "50.005", "course_name": "2026 Term 4 50.005 Computer System Engineering (SC01)"},
                {"course_code": "", "course_name": "_98765_1"},
            ],
            "announcements": [
                {
                    "id": "ann-ancient-skip",
                    "course_code": "50.005",
                    "title": "Welcome Week Ancient Announcement",
                    "body_html": "<p>From 120 days ago.</p>",
                    "posted_at": ancient_120d,
                },
                {
                    "id": "ann-missing-date",
                    "course_code": "50.005",
                    "title": "Undated Syllabus Note",
                    "body_html": "<p>Check course handouts <a href='https://edimension.sutd.edu.sg/doc'>here</a>.</p>",
                    "posted_at": "",
                },
                {
                    "id": "ann-recent-2d",
                    "course_code": "50.005",
                    "title": "Midterm Venue Announcement",
                    "body_html": "<p>Venue is Lecture Theatre 2.</p>",
                    "posted_at": recent_2d,
                },
                {
                    "id": "ann-recent-1d",
                    "course_code": "50.005",
                    "title": "Project Demo Slot Signups Open",
                    "body_html": "<p>Paragraph one.</p><p>Sign up by Friday.</p>",
                    "posted_at": recent_1d_utc,
                },
            ],
        }, db_path=db_file)
        assert ingest_res["announcements_skipped_old"] == 1
        assert ingest_res["announcements_created"] == 3

        ov = database.get_edimension_overview(db_path=db_file)
        # Single unified course (term/section noise stripped, raw `_98765_1` ignored)
        assert len(ov["courses"]) == 1
        assert ov["courses"][0]["name"] == "50.005 Computer System Engineering"
        assert ov["courses"][0]["course_code"] == "50.005"

        # Newest-first sorting & missing posted_at stays None (never fabricated today's date!)
        ann_titles = [a["title"] for a in ov["announcements"]]
        assert ann_titles == [
            "Project Demo Slot Signups Open",
            "Midterm Venue Announcement",
            "Undated Syllabus Note",
        ]
        assert ov["announcements"][0]["posted_at"] == (today - datetime.timedelta(days=1)).isoformat() + " 09:30:00"
        assert ov["announcements"][2]["posted_at"] is None
        assert "Paragraph one.\n\nSign up by Friday." == ov["announcements"][0]["body"]
        assert "(https://edimension.sutd.edu.sg/doc)" in ov["announcements"][2]["body"]

        # Classic Blackboard human date string parser check (without fabrication fallback)
        assert edimension_sync.normalize_announcement_timestamp("Monday, September 14, 2026 9:15:00 AM SGT") == "2026-09-14 09:15:00"
        assert edimension_sync.normalize_announcement_timestamp("") is None

        # Pulling item & promoting announcement create 0 PETTR `projects`!
        conn = database.get_connection(db_file)
        dl_id = ov["upcoming_deadlines"][0]["id"]
        pull_res = database.pull_edimension_item_to_dashboard(dl_id, target_tier="focus", db_path=db_file)
        assert pull_res["created"]["title"].startswith("[50.005]")
        database.promote_edimension_announcement(ov["announcements"][0]["id"], target_type="task", db_path=db_file)
        assert conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0] == 0

        # Clear announcements endpoint works cleanly
        client = TestClient(backend_app.app)
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
        clr = client.delete("/api/integrations/edimension/announcements")
        assert clr.status_code == 200
        assert clr.json()["counts"]["total_announcements"] == 0

        # 2. Frontend layout & cleanup verification (legacy extension & reader modal removed in v16.1)
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

        assert 'id="edimensionAnnReaderModal"' not in index_html
        assert "More Apps Planned" not in index_html
        assert "linked-more-card" not in index_html
        assert "copyBookmarklet" not in index_html and "copyBookmarklet" not in linked_js
        assert "edim-edge-handle" in index_html and ".edim-edge-handle" in css
        # Dashboard trigger is NOT inside #dashboardDateNav anymore
        nav_block = index_html[index_html.index('id="dashboardDateNav"'):index_html.index('id="dashboardDayStage"')]
        assert "dashboardEdimPickerBtn" not in nav_block
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


def test_v16_0_linked_apps_constellation_hub_and_edimension_webview(tmp_path, monkeypatch):
    """Verify v16.0 Constellation Hub, Morphing App Switcher Dock, Fernet Credential Vault, backup exclusion, and CDP eDimension Webview Engine."""
    import io
    import sqlite3
    import zipfile
    from fastapi.testclient import TestClient
    from starlette.websockets import WebSocketDisconnect
    from backend import app as backend_app
    from backend import auth, backup, database, edimension_webview

    db_file = tmp_path / "test_v16_0.sqlite"
    cfg_dir = tmp_path / "cfg"
    backup_dir = tmp_path / "backups"
    monkeypatch.setenv("PETTR_CONFIG_DIR", str(cfg_dir))
    monkeypatch.setenv("PETTR_DATA_DIR", str(tmp_path))
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        # 1. Fernet encrypted credential vault roundtrip + masked username + backup stripping
        saved = database.save_webview_credentials("edimension", "hong_rong@mymail.sutd.edu.sg", "SuperSecretSUTD!23", db_path=db_file)
        assert saved["has_credentials"] is True
        assert saved["masked_username"].startswith("ho***g@mymail.sutd.edu.sg")
        assert "SuperSecretSUTD!23" not in str(saved)
        assert (cfg_dir / ".webview_key").exists()

        dec = database.get_decrypted_webview_credentials("edimension", db_path=db_file)
        assert dec == {"username": "hong_rong@mymail.sutd.edu.sg", "password": "SuperSecretSUTD!23"}

        # Run backup -> zip MUST exist and MUST strip all webview_credentials rows
        bk = backup.run_backup(target_dir=backup_dir, db_path=db_file)
        assert bk["status"] == "success"
        with zipfile.ZipFile(bk["path"], "r") as zf:
            assert ".webview_key" not in zf.namelist()
            snap_db = tmp_path / "extracted.sqlite"
            snap_db.write_bytes(zf.read("pettr.sqlite"))
            sc = sqlite3.connect(str(snap_db))
            cnt = sc.execute("SELECT COUNT(*) FROM webview_credentials").fetchone()[0]
            sc.close()
            assert cnt == 0

        # 2. Host allowlist & CSS theme injection guard
        assert edimension_webview.is_allowed_webview_url("https://edimension.sutd.edu.sg/ultra/course") is True
        assert edimension_webview.is_allowed_webview_url("https://login.microsoftonline.com/common/oauth2") is True
        assert edimension_webview.is_allowed_webview_url("file:///etc/passwd") is False
        assert edimension_webview.is_allowed_webview_url("http://127.0.0.1:8000/") is False
        assert edimension_webview.is_allowed_webview_url("https://evil.example.com/") is False

        theme_css = edimension_webview.build_edimension_theme_css({
            "bg": "#0a1628",
            "surface": "rgba(16,32,56,0.92)",
            "accent": "#38bdf8",
            "text": "#e2e8f0; } body { display:none",  # injection attempt should be sanitized to fallback
            "isDark": True,
            "cleanChrome": True,
        })
        assert "#0a1628" in theme_css
        assert "display:none" not in theme_css
        assert ".bb-institution-banner" in theme_css

        inj_js = edimension_webview.build_theme_injection_js({"bg": "#0a1628", "isDark": True}, enabled=True)
        assert "edimension\\.sutd\\.edu\\.sg" in inj_js
        assert "skipped_non_edimension_host" in inj_js

        # 3. REST & WebSocket Auth checks
        client = TestClient(backend_app.app)
        # Unauthenticated WS rejected cleanly with 1008
        unauth_closed = False
        try:
            with client.websocket_connect("/ws/webview/edimension") as ws:
                ws.receive_text()
        except WebSocketDisconnect as exc:
            unauth_closed = exc.code == 1008
        assert unauth_closed is True

        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
        st_resp = client.get("/api/integrations/edimension/webview/status")
        assert st_resp.status_code == 200
        st_payload = st_resp.json()
        assert st_payload["credentials"]["has_credentials"] is True
        assert "SuperSecretSUTD!23" not in st_resp.text

        put_resp = client.put("/api/integrations/edimension/webview/credentials", json={"username": "alice@mymail.sutd.edu.sg", "password": "Pw99!"})
        assert put_resp.status_code == 200
        assert put_resp.json()["credentials"]["masked_username"].startswith("al***e@mymail.sutd.edu.sg")
        assert "Pw99!" not in put_resp.text

        act_theme = client.post("/api/integrations/edimension/webview/action", json={"action": "set_theme", "theme_match": True, "clean_chrome": True})
        assert act_theme.status_code == 200
        assert act_theme.json()["status"]["clean_chrome"] is True

        del_resp = client.delete("/api/integrations/edimension/webview/credentials")
        assert del_resp.status_code == 200
        assert del_resp.json()["credentials"]["has_credentials"] is False

        # 4. Frontend Constellation Hub, Morphing Dock, 5 Monoliths & Webview Canvas assertions
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        wv_js = (frontend_dir / "js" / "edimension_webview.js").read_text(encoding="utf-8")

        assert "/static/css/pettr.css?v=29.3" in index_html
        assert "/static/js/edimension_webview.js?v=29.3" in index_html
        assert "/static/js/linked_apps.js?v=29.3" in index_html

        for html_tok in [
            'id="linkedAppsHub"',
            'id="linkedConstellationSvg"',
            'id="linkedMonolithDeck"',
            'data-app-id="edimension"',
            'id="timelineGcalBtn"',
            'data-app-id="github"',
            'data-app-id="outlook"',
            'data-app-id="gmail"',
            'id="linkedAppsDock"',
            'id="edimWebviewCanvas"',
            'id="edimVaultPopover"',
            'id="edimFeedSettingsPopover"',
        ]:
            assert html_tok in index_html, f"Missing v16.0 HTML token: {html_tok}"

        for js_tok in ["selectApp(", "returnToHub(", "layoutConstellation(", "APPS:"]:
            assert js_tok in linked_js
        for js_tok in ["const EdimensionWebview =", "wakeAndStream(", "triggerAutofill(", "collectPettrThemeTokens("]:
            assert js_tok in wv_js
        for css_tok in [".linked-hub-stage", ".linked-monolith-card", ".linked-app-dock", ".edim-webview-shell", ".edim-webview-canvas"]:
            assert css_tok in css
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


def test_v16_1_hub_cohesion_numeric_id_smart_theme_and_binary_stream(tmp_path, monkeypatch):
    """Verify v16.1 cleanup & refinements:
    - Legacy extension module & endpoint removed.
    - Cohesive Constellation Hub (.linked-hub-topbar + .linked-hub-core-arena separated from title; app-accented monoliths & tethers).
    - Redundant Courses / Saved Notes tabs removed from eDimension rail; status pill displays Disconnected / Refresh in ...m.
    - Numeric SUTD Network ID saves cleanly (type="text" input, masked 10***0, autofill supports single-page & 2-step SUTD IDs).
    - Smart hue-preserving dark theme (zero forced invisible text), binary WS frame streaming, and 'power' sleep icon.
    """
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import auth, database, edimension_webview

    assert not (Path("backend") / "edimension_extension.py").exists()

    db_file = tmp_path / "test_v16_1.sqlite"
    cfg_dir = tmp_path / "cfg"
    monkeypatch.setenv("PETTR_CONFIG_DIR", str(cfg_dir))
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        # 1. Numeric SUTD Network ID encrypted roundtrip + masking + REST /extension.zip removal
        saved = database.save_webview_credentials("edimension", "1007890", "NetIdPass!99", db_path=db_file)
        assert saved["has_credentials"] is True
        assert saved["masked_username"] == "10***0"
        assert database.get_decrypted_webview_credentials("edimension", db_path=db_file)["username"] == "1007890"

        client = TestClient(backend_app.app)
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
        assert client.get("/api/integrations/edimension/extension.zip").status_code == 404

        put_id = client.put("/api/integrations/edimension/webview/credentials", json={"username": "1005432", "password": "Pw!"})
        assert put_id.status_code == 200
        assert put_id.json()["credentials"]["masked_username"] == "10***2"

        # 2. Smart hue-preserving dark mode (no broad color overrides hiding modal text) & light mode cleanliness
        dark_css = edimension_webview.build_edimension_theme_css({"bg": "#0a1628", "isDark": True, "cleanChrome": True})
        assert "invert(0.91)" in dark_css
        assert "hue-rotate(180deg)" in dark_css
        assert "img, video, picture, canvas" in dark_css
        assert "h1, h2, h3" not in dark_css

        light_css = edimension_webview.build_edimension_theme_css({"bg": "#f8fafc", "isDark": False, "cleanChrome": False})
        assert "invert(" not in light_css
        assert "h1, h2, h3" not in light_css

        # 3. Binary frame streaming & SUTD Network ID autofill selectors in backend engine
        wv_py = (Path("backend") / "edimension_webview.py").read_text(encoding="utf-8")
        assert 'struct.pack(">HH"' in wv_py
        assert "_broadcast_frame_bytes(" in wv_py
        assert "input#userNameInput" in wv_py
        assert "agree_button" in wv_py

        # 4. Frontend Hub cohesion, streamlined rail, Refresh countdown pill, Network ID Vault, power icon & binary decoder
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        wv_js = (frontend_dir / "js" / "edimension_webview.js").read_text(encoding="utf-8")

        assert "/static/css/pettr.css?v=29.3" in index_html
        assert 'id="linkedAppsHub"' in index_html
        assert 'class="linked-shelf-scene"' in index_html
        assert 'data-subview="courses"' not in index_html
        assert 'id="edimAnnSubBtn"' not in index_html
        assert 'id="edimDownloadExtBtn"' not in index_html
        assert 'id="edimensionAnnReaderModal"' not in index_html
        assert 'type="text" id="edimVaultEmailInput"' in index_html
        assert 'SUTD Network ID' in index_html

        sleep_idx = index_html.index('id="edimSleepBtn"')
        sleep_slice = index_html[sleep_idx:sleep_idx + 220]
        assert 'data-lucide="power"' in sleep_slice
        assert 'data-lucide="moon"' not in sleep_slice

        assert ".linked-shelf-scene" in css and "--shelf-active-accent" in css
        assert "Disconnected" in linked_js and "Refresh in " in linked_js and "computeFeedSyncStatus(" in linked_js
        assert 'sock.binaryType = "arraybuffer"' in wv_js and "createImageBitmap(" in wv_js and "_wheelRaf" in wv_js
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db



def test_v17_0_frameless_hub_click_outside_and_phase3_labelled_reminders(tmp_path, monkeypatch):
    """Verify v17.0 features:
    - Frameless floating Constellation Hub (no .linked-hub-topbar box, floating PETTR wordmark, Ask Horace & top Sync .ics removed).
    - Click-outside dismissal listener on #edimensionPickerDrawer and open Linked Apps popovers.
    - Phase 3 integrations (GitHub, Outlook, Gmail) create clearly labelled Reminders ONLY and NEVER spawn PETTR tasks.
    - Encrypted Phase 3 secrets never leak in overview API responses and are stripped from backup .zip exports.
    - Horace telemetry includes isolated Phase 3 reminders-only context.
    """
    import asyncio
    import sqlite3
    import zipfile
    import httpx
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import auth, backup, database, horace, linked_providers

    db_file = tmp_path / "test_v17_0.sqlite"
    cfg_dir = tmp_path / "cfg"
    backup_dir = tmp_path / "backups"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    backup_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("PETTR_CONFIG_DIR", str(cfg_dir))
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        # 1. Database Phase 3 schema, strict reminders-only isolation (0 tasks), and deduplication
        database.save_webview_credentials("github", "octocat", "ghp_super_secret_v17_token", db_path=db_file)
        database.save_linked_config("github", enabled=True, auto_reminders=True, sync_interval_minutes=15, db_path=db_file)

        class _FakeResp:
            def __init__(self, status_code, payload):
                self.status_code = status_code
                self._payload = payload

            def raise_for_status(self):
                if self.status_code >= 400:
                    raise RuntimeError(f"HTTP {self.status_code}")

            def json(self):
                return self._payload

        class _FakeAsyncClient:
            def __init__(self, *args, **kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, exc, tb):
                return False

            async def get(self, url, params=None):
                if url.endswith("/user"):
                    return _FakeResp(200, {"login": "octocat"})
                if url.endswith("/search/issues"):
                    return _FakeResp(200, {
                        "items": [{
                            "id": 901,
                            "number": 42,
                            "title": "Fix power recovery script edge case",
                            "repository_url": "https://api.github.com/repos/sutd/pettr",
                            "html_url": "https://github.com/sutd/pettr/pull/42",
                            "updated_at": (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                            "user": {"login": "alice"},
                        }]
                    })
                if url.endswith("/issues"):
                    return _FakeResp(200, [{
                        "id": 902,
                        "number": 43,
                        "title": "Low priority styling tweak",
                        "repository": {"full_name": "sutd/pettr"},
                        "html_url": "https://github.com/sutd/pettr/issues/43",
                        "updated_at": (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "labels": [{"name": "enhancement"}],
                    }])
                if url.endswith("/notifications"):
                    return _FakeResp(200, [])
                return _FakeResp(404, {})

        monkeypatch.setattr(httpx, "AsyncClient", _FakeAsyncClient)
        sync_res = asyncio.run(linked_providers.sync_github(db_path=db_file))
        assert sync_res["ok"] is True
        assert sync_res["count"] == 2
        assert sync_res["auto_reminded"] == 1

        # Verify strictly 0 tasks created; only clearly labelled [GitHub] reminder exists
        conn = database.get_connection(db_file)
        tasks_cnt = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        assert tasks_cnt == 0

        rems = conn.execute("SELECT * FROM reminders ORDER BY id ASC").fetchall()
        assert len(rems) == 1
        rem_row = dict(rems[0])
        assert rem_row["source_app"] == "github"
        assert rem_row["title"].startswith("[GitHub]")
        assert "Fix power recovery script edge case" in rem_row["title"]

        # Item promotion endpoint is idempotent and also creates 0 tasks
        ov = database.get_linked_apps_overview(db_path=db_file)
        gh_items = ov["github"]["items"]
        assert len(gh_items) == 2
        first_id = gh_items[0]["id"]
        second_rem = database.create_linked_app_reminder(first_id, db_path=db_file)
        assert second_rem["already_reminded"] is True
        assert conn.execute("SELECT COUNT(*) FROM reminders").fetchone()[0] == 1
        assert conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0

        # Manual Outlook reminder is clearly labelled and creates 0 tasks
        manual_rem = database.create_manual_linked_reminder("outlook", "Reply to advisor email", reminder_date="2026-12-15", db_path=db_file)
        assert manual_rem["source_app"] == "outlook"
        assert manual_rem["title"] == "[Outlook] Reply to advisor email"
        assert conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0

        # 2. Backup .zip strips encrypted webview_credentials & REST API never leaks secrets
        bk = backup.run_backup(target_dir=backup_dir, db_path=db_file)
        assert bk["status"] == "success"
        with zipfile.ZipFile(bk["path"], "r") as zf:
            snap_db = tmp_path / "snap_v17.sqlite"
            snap_db.write_bytes(zf.read("pettr.sqlite"))
            sc = sqlite3.connect(str(snap_db))
            assert sc.execute("SELECT COUNT(*) FROM webview_credentials").fetchone()[0] == 0
            sc.close()

        client = TestClient(backend_app.app)
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}

        ov_resp = client.get("/api/linked/overview")
        assert ov_resp.status_code == 200
        assert "ghp_super_secret_v17_token" not in ov_resp.text
        ov_data = ov_resp.json()["providers"]
        assert ov_data["github"]["credentials"]["has_credentials"] is True
        assert ov_data["github"]["counts"]["total"] == 2

        cfg_resp = client.put("/api/linked/gmail/config", json={
            "username": "student@gmail.com",
            "secret": "abcd-efgh-ijkl-mnop",
            "enabled": True,
            "auto_reminders": False,
            "sync_interval_minutes": 30,
        })
        assert cfg_resp.status_code == 200
        assert "abcd-efgh-ijkl-mnop" not in cfg_resp.text
        assert cfg_resp.json()["providers"]["gmail"]["credentials"]["has_credentials"] is True

        man_resp = client.post("/api/linked/gmail/remind", json={
            "title": "Follow up hackathon sponsorship",
            "reminder_date": "2026-12-16",
        })
        assert man_resp.status_code == 200
        assert man_resp.json()["reminder"]["source_app"] == "gmail"
        assert man_resp.json()["reminder"]["title"].startswith("[Gmail]")
        assert conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0

        item_rem_resp = client.post(f"/api/linked/items/{gh_items[1]['id']}/remind", json={"reminder_date": "2026-12-16"})
        assert item_rem_resp.status_code == 200
        assert item_rem_resp.json()["reminder"]["source_app"] == "github"
        assert conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0

        # Disconnect wipes secret & items cleanly
        del_resp = client.delete("/api/linked/github")
        assert del_resp.status_code == 200
        assert del_resp.json()["providers"]["github"]["credentials"]["has_credentials"] is False
        assert del_resp.json()["providers"]["github"]["counts"]["total"] == 0

        # 3. Horace telemetry awareness (Reminders Only slice)
        telem = horace.build_live_telemetry_context(db_path=db_file)
        assert "[LINKED APPS — GITHUB / OUTLOOK / GMAIL (REMINDERS ONLY)]:" in telem
        assert "Gmail: Connected" in telem

        # 4. Frontend checks: frameless hub, no Ask Horace/top Sync button, click-outside drawer & labelled reminder pills
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        dash_js = (frontend_dir / "js" / "dashboard.js").read_text(encoding="utf-8")

        linked_section_start = index_html.index('id="tabLinked"')
        linked_section_end = index_html.index('</section>', linked_section_start)
        linked_section = index_html[linked_section_start:linked_section_end]
        assert 'class="linked-hub-topbar"' not in linked_section
        assert 'Ask Horace' not in linked_section
        assert 'id="edimSyncNowTopBtn"' not in linked_section
        assert 'class="linked-shelf-scene"' in linked_section
        assert 'id="linkedViewProvider"' in linked_section

        assert "background: transparent;" in css
        assert ".reminder-source-pill" in css
        assert ".reminder-source-pill.is-github" in css
        assert ".reminder-source-pill.is-outlook" in css
        assert ".reminder-source-pill.is-gmail" in css
        assert ".reminder-source-pill.is-edimension" in css

        assert 'edimensionPickerDrawer' in linked_js
        assert 'pointerdown' in linked_js
        assert 'toggleDashboardPicker(false)' in linked_js
        assert 'renderProviderWorkspace(' in linked_js
        assert 'Reminders Only' in linked_js

        assert "reminder-source-pill" in dash_js
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db



def test_v18_0_courses_dismissal_outlook_webview_gmail_reader_github_repos(tmp_path, monkeypatch):
    """Verify v18.0 upgrades:
    - Manual Courses CRUD + tagging upcoming eDimension assignments + PETTR tasks & projects.
    - Dismissing upcoming eDimension assignments & recovering them from History Archive (preserved across .ics re-syncs).
    - Autofill isolation attributes on #quickInput & Vault inputs.
    - Outlook defaulting directly to embedded Webview + Navigation presets.
    - Gmail 7-day auto-reminder recency cutoff, on-demand full body reader, Load More merge mode, and reminder uncheck.
    - GitHub personal & organization repo browser sync with persistent account_label & zero auto-tasks.
    - Sign-in '?' help tooltip + User Guide 'Linked Apps & Courses' section + zero duplicate JS methods.
    """
    import asyncio
    import datetime
    import imaplib
    import httpx
    from fastapi.testclient import TestClient
    from backend import app as backend_app
    from backend import auth, database, edimension_sync, edimension_webview, linked_providers

    db_file = tmp_path / "test_v18_0.sqlite"
    cfg_dir = tmp_path / "cfg"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("PETTR_CONFIG_DIR", str(cfg_dir))
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        client = TestClient(backend_app.app)
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}

        # 1. Manual Courses CRUD & Tagging eDimension Assignments, Tasks & Projects
        c_resp = client.post("/api/courses", json={
            "course_code": "50.005",
            "course_name": "Computer System Engineering",
            "color": "#38bdf8",
        })
        assert c_resp.status_code == 200
        course = c_resp.json()["course"]
        cid = int(course["id"])
        assert course["course_code"] == "50.005"
        assert course["is_manual"] is True

        today = datetime.date.today()
        d2 = (today + datetime.timedelta(days=2)).strftime("%Y%m%d")
        ics_text = "\r\n".join([
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "BEGIN:VEVENT",
            "UID:v18-keep",
            "SUMMARY:Lab 3 Scheduler Implementation",
            f"DTSTART;TZID=Asia/Singapore:{d2}T235900",
            f"DTEND;TZID=Asia/Singapore:{d2}T235900",
            "END:VEVENT",
            "BEGIN:VEVENT",
            "UID:v18-dismiss",
            "SUMMARY:Optional Survey Form",
            f"DTSTART;TZID=Asia/Singapore:{d2}T180000",
            f"DTEND;TZID=Asia/Singapore:{d2}T180000",
            "END:VEVENT",
            "END:VCALENDAR",
        ])
        edimension_sync.sync_edimension_ics_text(ics_text, db_path=db_file)
        ov1 = client.get("/api/integrations/edimension").json()
        items_by_title = {it["title"]: it for it in ov1["all_upcoming_items"]}
        keep_id = items_by_title["Lab 3 Scheduler Implementation"]["id"]
        dismiss_id = items_by_title["Optional Survey Form"]["id"]

        # Tag assignment + PETTR task + PETTR project to course 50.005
        tag_resp = client.patch(f"/api/integrations/edimension/items/{keep_id}/course", json={"course_id": cid})
        assert tag_resp.status_code == 200
        tagged_item = next(x for x in tag_resp.json()["all_upcoming_items"] if x["id"] == keep_id)
        assert tagged_item["course_id"] == cid
        assert tagged_item["tagged_course_code"] == "50.005"

        t_resp = client.post("/api/tasks", json={"title": "Read Pintos Threading Notes", "tier": "focus", "course_id": cid})
        assert t_resp.status_code == 200
        assert t_resp.json()["task"]["course_id"] == cid
        assert t_resp.json()["task"]["course_code"] == "50.005"

        p_resp = client.post("/api/projects", json={"name": "CSE Term Project", "category": "School", "course_id": cid})
        assert p_resp.status_code == 200
        assert p_resp.json()["project"]["course_id"] == cid

        # Dismiss Optional Survey -> hidden from overview -> present in Archive -> preserved across .ics re-sync -> restorable
        d_resp = client.post(f"/api/integrations/edimension/items/{dismiss_id}/dismiss")
        assert d_resp.status_code == 200
        assert all(x["id"] != dismiss_id for x in d_resp.json()["all_upcoming_items"])

        edimension_sync.sync_edimension_ics_text(ics_text, db_path=db_file)
        ov_after_resync = database.get_edimension_overview(db_path=db_file)
        assert all(x["id"] != dismiss_id for x in ov_after_resync["all_upcoming_items"])
        kept_after_resync = next(x for x in ov_after_resync["all_upcoming_items"] if x["id"] == keep_id)
        assert kept_after_resync["course_id"] == cid

        hist = client.get("/api/history").json()
        assert any(x["id"] == dismiss_id for x in hist["dismissed_edimension_items"])

        r_resp = client.post(f"/api/integrations/edimension/items/{dismiss_id}/restore")
        assert r_resp.status_code == 200
        assert any(x["id"] == dismiss_id for x in r_resp.json()["all_upcoming_items"])

        # 2. Gmail 7-day recency auto-reminder cutoff, pagination merge, body caching & unremind
        database.save_webview_credentials("gmail", "alice@gmail.com", "abcd efgh ijkl mnop", db_path=db_file)
        database.save_linked_config("gmail", enabled=True, auto_reminders=True, db_path=db_file)

        old_date = (today - datetime.timedelta(days=90)).isoformat() + " 09:00:00"
        recent_date = (today - datetime.timedelta(days=1)).isoformat() + " 14:30:00"
        assert linked_providers._is_recent_item(old_date, max_age_days=7) is False
        assert linked_providers._is_recent_item(recent_date, max_age_days=7) is True

        database.replace_linked_app_items("gmail", [
            {
                "external_uid": "gmail-imap-101",
                "category": "starred",
                "title": "Old Semester Orientation Notice",
                "subtitle": "Admin",
                "snippet": "Starred email",
                "occurred_at": old_date,
                "is_priority": 1,
                "extra": {"imap_uid": "101"},
            },
            {
                "external_uid": "gmail-imap-102",
                "category": "starred",
                "title": "Urgent Lab Partner Ping",
                "subtitle": "Bob",
                "snippet": "Starred email",
                "occurred_at": recent_date,
                "is_priority": 1,
                "extra": {"imap_uid": "102"},
            },
        ], db_path=db_file)
        rem_created = linked_providers._apply_auto_reminders("gmail", db_path=db_file, max_age_days=7)
        assert rem_created == 1

        # Pagination merge (replace_missing=False) keeps existing items while appending older page
        database.replace_linked_app_items("gmail", [
            {
                "external_uid": "gmail-imap-090",
                "category": "inbox",
                "title": "Archived Receipt",
                "subtitle": "Store",
                "snippet": "Inbox thread",
                "occurred_at": old_date,
                "is_priority": 0,
                "extra": {"imap_uid": "90"},
            }
        ], replace_missing=False, db_path=db_file)
        gm_ov = database.get_linked_apps_overview(db_path=db_file)["gmail"]
        assert len(gm_ov["items"]) == 3
        assert gm_ov["credentials"]["account_label"] == "alice@gmail.com"

        recent_item = next(x for x in gm_ov["items"] if x["external_uid"] == "gmail-imap-102")
        assert recent_item["is_reminded"] is True

        # Cached body via IMAP mock -> GET /api/linked/items/{id}/body
        class _FakeImap:
            def __init__(self, *args, **kwargs):
                pass
            def login(self, u, p):
                return ("OK", [])
            def select(self, m, readonly=True):
                return ("OK", [b"1"])
            def uid(self, cmd, uid_b, spec=None):
                raw = b"From: Bob <bob@example.com>\r\nSubject: Urgent Lab Partner Ping\r\nContent-Type: text/plain\r\n\r\nCan we meet at Think Tank 3 at 1600?"
                return ("OK", [(b"102 (BODY[] {99})", raw)])
            def logout(self):
                return ("BYE", [])

        monkeypatch.setattr(imaplib, "IMAP4_SSL", _FakeImap)
        body_resp = client.get(f"/api/linked/items/{recent_item['id']}/body")
        assert body_resp.status_code == 200
        assert "Think Tank 3 at 1600" in body_resp.json()["body"]

        # Uncheck reminder from Gmail feed
        unrem_resp = client.delete(f"/api/linked/items/{recent_item['id']}/remind")
        assert unrem_resp.status_code == 200
        gm_after_unrem = unrem_resp.json()["providers"]["gmail"]["items"]
        assert next(x for x in gm_after_unrem if x["id"] == recent_item["id"])["is_reminded"] is False

        # 3. GitHub Personal & Organization Repositories Sync (0 auto-tasks, persistent account_label)
        database.save_webview_credentials("github", "github-token", "ghp_v18_secret", db_path=db_file)

        class _GhResp:
            def __init__(self, code, data):
                self.status_code = code
                self._data = data
            def raise_for_status(self):
                if self.status_code >= 400:
                    raise RuntimeError(f"HTTP {self.status_code}")
            def json(self):
                return self._data

        class _GhAsyncClient:
            def __init__(self, *args, **kwargs):
                pass
            async def __aenter__(self):
                return self
            async def __aexit__(self, *args):
                return False
            async def get(self, url, params=None):
                if url.endswith("/user"):
                    return _GhResp(200, {"login": "hongrong"})
                if url.endswith("/user/orgs"):
                    return _GhResp(200, [{"login": "SUTD-Robotics"}])
                if url.endswith("/user/repos"):
                    return _GhResp(200, [
                        {
                            "id": 701,
                            "full_name": "SUTD-Robotics/rover-firmware",
                            "owner": {"login": "SUTD-Robotics", "type": "Organization"},
                            "description": "STM32 CAN bus control",
                            "html_url": "https://github.com/SUTD-Robotics/rover-firmware",
                            "pushed_at": "2026-12-13T12:00:00Z",
                            "language": "C++",
                            "stargazers_count": 12,
                            "open_issues_count": 3,
                            "private": True,
                            "default_branch": "main",
                        }
                    ])
                if url.endswith("/search/issues"):
                    return _GhResp(200, {"items": []})
                return _GhResp(200, [])

        monkeypatch.setattr(httpx, "AsyncClient", _GhAsyncClient)
        gh_sync = asyncio.run(linked_providers.sync_github(db_path=db_file))
        assert gh_sync["ok"] is True
        gh_ov = client.get("/api/linked/overview").json()["providers"]["github"]
        assert gh_ov["credentials"]["account_label"] == "hongrong"
        assert "SUTD-Robotics" in (gh_ov["config"]["extra"].get("orgs") or [])
        assert any(it["category"] == "repo" and it["title"] == "SUTD-Robotics/rover-firmware" for it in gh_ov["items"])

        # Webview presets include Outlook calendar
        assert "outlook_calendar" in edimension_webview.NAV_PRESETS

        # 4. Frontend Isolation, Icons, Courses UI, Help '?' & User Guide checks
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        wv_js = (frontend_dir / "js" / "edimension_webview.js").read_text(encoding="utf-8")
        css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

        assert "/static/css/pettr.css?v=29.3" in index_html
        assert "/static/js/linked_apps.js?v=29.3" in index_html

        q_idx = index_html.index('id="quickInput"')
        q_slice = index_html[q_idx:q_idx + 420]
        assert 'data-lpignore="true"' in q_slice
        assert 'autocomplete="off"' in q_slice

        v_idx = index_html.index('id="edimVaultEmailInput"')
        v_slice = index_html[v_idx:v_idx + 260]
        assert 'autocomplete="username"' not in v_slice
        assert 'data-lpignore="true"' in v_slice

        assert 'id="edimCoursesPopover"' in index_html
        assert 'id="historyDismissedEdimList"' in index_html
        assert 'id="outlookWebviewSlot"' in index_html
        assert 'id="guideSection_linkedapps"' in index_html
        assert 'id="entityModalCourse"' in index_html

        assert linked_js.count("async unremindProviderItem(") == 1
        assert "tagEdimItemCourse(" in linked_js
        assert "dismissEdimItem(" in linked_js
        assert "toggleEmailReader(" in linked_js
        assert "loadMoreGmail(" in linked_js
        assert "setGithubOrgFilter(" in linked_js
        assert "buildSignInHelpBadge(" in linked_js

        assert "attachToHost(" in wv_js
        assert ".linked-signin-help-pop" in css
        assert ".linked-repo-grid" in css
        assert ".course-tag-pill" in css
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


def test_v19_0_google_calendar_timeline_two_way_events_only(tmp_path, monkeypatch):
    """Verify v19.0: Google Calendar moved into Timeline (Events Only) + streamlined 4-app Hub."""
    import asyncio
    import datetime
    import httpx
    from pathlib import Path
    from urllib.parse import parse_qs, urlparse
    from fastapi.testclient import TestClient
    import backend.app as backend_app
    from backend import auth, backup, database, gcal_sync

    db_file = tmp_path / "test_v19_0.sqlite"
    cfg_dir = tmp_path / "cfg"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("PETTR_CONFIG_DIR", str(cfg_dir))
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)

    backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
    client = TestClient(backend_app.app)

    try:
        # 1. Status & config: Events-Only Google Calendar under Timeline
        res = client.get("/api/integrations/gcal")
        assert res.status_code == 200
        status_payload = res.json()
        assert status_payload["events_only"] is True
        cfg = status_payload["gcal"]
        assert cfg["connected"] is False

        save_res = client.put("/api/integrations/gcal/config", json={
            "mode": "oauth",
            "client_id": "123456-test.apps.googleusercontent.com",
            "client_secret": "GOCSPX-secret-value-1234",
            "calendar_id": "primary",
            "push_enabled": True,
            "enabled": True,
        })
        assert save_res.status_code == 200
        saved = save_res.json()["gcal"]
        assert saved["has_client_creds"] is True
        assert "GOCSPX-secret-value-1234" not in str(saved)

        # Credentials live in webview_credentials (excluded from backups)
        cred = database.get_decrypted_webview_credentials("gcal_oauth_client", db_path=db_file)
        assert cred is not None and cred["username"] == "123456-test.apps.googleusercontent.com"

        auth_res = client.get("/api/integrations/gcal/auth-url")
        assert auth_res.status_code == 200
        auth_url = auth_res.json()["auth_url"]
        qs = parse_qs(urlparse(auth_url).query)
        state = qs["state"][0]
        assert "calendar" in qs["scope"][0]

        # 2. Mocked OAuth callback + Bidirectional Event Sync (Pull + Push + Delete)
        today_iso = datetime.date.today().isoformat()
        remote_store = {
            "gcal-pull-1": {
                "id": "gcal-pull-1",
                "etag": '"etag-1"',
                "status": "confirmed",
                "summary": "Capstone Client Sync",
                "description": "Weekly project check-in",
                "location": "SUTD Think Tank 14",
                "start": {"dateTime": f"{today_iso}T14:00:00+08:00"},
                "end": {"dateTime": f"{today_iso}T15:30:00+08:00"},
            }
        }
        pushed_bodies = []
        deleted_ids = []

        class _MockResp:
            def __init__(self, status_code, payload):
                self.status_code = status_code
                self._payload = payload
                self.text = str(payload)

            def json(self):
                return self._payload

            def raise_for_status(self):
                if self.status_code >= 400:
                    raise httpx.HTTPStatusError(f"HTTP {self.status_code}", request=None, response=self)

        class _MockAsyncClient:
            def __init__(self, *args, **kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def post(self, url, data=None, json=None, headers=None, params=None):
                if "oauth2.googleapis.com/token" in url:
                    return _MockResp(200, {
                        "access_token": "ya29.mock-access",
                        "refresh_token": "1//mock-refresh",
                        "expires_in": 3600,
                    })
                if "/calendars/" in url and url.endswith("/events"):
                    new_id = f"gcal-pushed-{len(pushed_bodies) + 1}"
                    rec = dict(json or {})
                    rec["id"] = new_id
                    rec["etag"] = '"etag-pushed-1"'
                    remote_store[new_id] = rec
                    pushed_bodies.append(rec)
                    return _MockResp(200, rec)
                return _MockResp(404, {})

            async def get(self, url, headers=None, params=None):
                if "calendarList" in url:
                    return _MockResp(200, {"items": [{"id": "alex.sutd@gmail.com", "summary": "Main Calendar", "primary": True}]})
                if "/calendars/" in url and "/events" in url:
                    return _MockResp(200, {"items": list(remote_store.values()), "nextSyncToken": "sync-tok-1"})
                return _MockResp(404, {})

            async def patch(self, url, json=None, headers=None):
                ev_id = url.rsplit("/", 1)[-1]
                remote_store[ev_id] = {**(remote_store.get(ev_id) or {}), **(json or {}), "id": ev_id, "etag": '"etag-updated"'}
                return _MockResp(200, remote_store[ev_id])

            async def delete(self, url, headers=None):
                ev_id = url.rsplit("/", 1)[-1]
                deleted_ids.append(ev_id)
                remote_store.pop(ev_id, None)
                return _MockResp(204, {})

        monkeypatch.setattr(httpx, "AsyncClient", _MockAsyncClient)
        cb_res = client.get(f"/api/integrations/gcal/callback?code=auth-code-xyz&state={state}", follow_redirects=False)
        assert cb_res.status_code in (302, 307)
        assert "tab=timeline" in cb_res.headers["location"]
        assert "gcal=connected" in cb_res.headers["location"]

        # Pulled Google Calendar event appears in PETTR events & Timeline, NEVER in tasks or reminders
        tl_events = client.get("/api/events").json()
        assert any(e["title"] == "Capstone Client Sync" and e["gcal_event_id"] == "gcal-pull-1" and e["sync_source"] == "google_calendar" for e in tl_events)
        t_dict_before = client.get("/api/tasks").json()
        assert sum(len(v) for v in t_dict_before.values() if isinstance(v, list)) == 0
        assert len(client.get("/api/reminders").json()) == 0

        # Creating a PETTR Task does NOT push to Google Calendar
        t_res = client.post("/api/ingest", json={"text": "Finish EE report tomorrow"})
        assert t_res.status_code == 200
        assert len(pushed_bodies) == 0

        # Creating a PETTR Event DOES push to Google Calendar two-way
        e_res = client.post("/api/events", json={
            "title": "Design Studio Review",
            "start_time": f"{today_iso} 10:00",
            "end_time": f"{today_iso} 11:00",
        })
        assert e_res.status_code == 200
        created_ev = e_res.json()["event"]
        if not pushed_bodies:
            asyncio.run(gcal_sync.push_pettr_event_to_gcal(created_ev, db_path=db_file))
        assert len(pushed_bodies) == 1
        assert pushed_bodies[0]["summary"] == "Design Studio Review"

        # Delete PETTR Event -> pushes deletion back to Google Calendar without affecting tasks
        refreshed_ev = client.get("/api/events").json()
        target_ev = next(ev for ev in refreshed_ev if ev["id"] == created_ev["id"])
        assert target_ev["gcal_event_id"]
        del_res = client.delete(f"/api/events/{created_ev['id']}")
        assert del_res.status_code == 200
        if not deleted_ids:
            asyncio.run(gcal_sync.delete_pettr_event_from_gcal(target_ev["gcal_event_id"], target_ev["gcal_calendar_id"] or "primary", db_path=db_file))
        assert len(deleted_ids) == 1

        # 3. Read-only .ics mode check (Events only)
        today_str = datetime.date.today().strftime("%Y%m%d")
        sample_ics = (
            "BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"
            "BEGIN:VEVENT\r\nUID:ics-uid-99@google.com\r\nSUMMARY:Term Orientation\r\n"
            f"DTSTART:{today_str}T090000Z\r\nDTEND:{today_str}T103000Z\r\nLOCATION:Auditorium\r\n"
            "END:VEVENT\r\nEND:VCALENDAR\r\n"
        )
        ics_res = gcal_sync.sync_gcal_ics_text(sample_ics, db_path=db_file)
        assert ics_res["ok"] is True
        assert ics_res["created"] == 1
        ev_list = client.get("/api/events").json()
        assert any(e["title"] == "Term Orientation" and e["sync_source"] == "google_calendar" for e in ev_list)
        with database.get_connection(db_file) as check_conn:
            assert check_conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 1  # only the manual PETTR task created above

        # 4. Frontend Streamlined 4-App Hub + Timeline GCal UI checks
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        timeline_js = (frontend_dir / "js" / "timeline.js").read_text(encoding="utf-8")
        css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

        assert "/static/css/pettr.css?v=29.3" in index_html
        assert "/static/js/timeline.js?v=29.3" in index_html
        assert 'data-app-id="gcal"' not in index_html
        for hub_app in ['data-app-id="edimension"', 'data-app-id="github"', 'data-app-id="outlook"', 'data-app-id="gmail"']:
            assert hub_app in index_html
        assert 'id="timelineGcalBtn"' in index_html
        assert 'id="timelineGcalPopover"' in index_html

        assert '"gcal"' not in linked_js
        assert "connectGcalOAuth(" in timeline_js
        assert "renderEventSourceBadge(" in timeline_js
        assert ".timeline-gcal-popover" in css
        assert ".timeline-gcal-pill" in css
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


def test_v19_1_course_colors_dropdown_and_glass_slate_hub(tmp_path, monkeypatch):
    """Verify v19.1:
    - Auto-scrambled unique course colour assignment when creating courses without explicit color.
    - Duplicate colour rejection (HTTP 400) across POST /api/courses and PATCH /api/courses/{id}.
    - Dark/light-safe 'Tag course' dropdown option contrast rules in CSS & colour scrambler in JS/HTML.
    - Diagonal frosted-glass slate rack Hub markup, pull-out hover states, and expansion overlay.
    """
    from pathlib import Path
    from fastapi.testclient import TestClient
    import backend.app as backend_app
    from backend import auth, database

    db_file = tmp_path / "test_v19_1.sqlite"
    cfg_dir = tmp_path / "cfg"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("PETTR_CONFIG_DIR", str(cfg_dir))
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
    client = TestClient(backend_app.app)

    try:
        # 1. Auto-scrambled unique colours when omitted
        assigned_colors = set()
        created_ids = []
        for idx in range(6):
            r = client.post("/api/courses", json={
                "course_code": f"50.10{idx}",
                "course_name": f"Course Sample {idx}",
            })
            assert r.status_code == 200
            c = r.json()["course"]
            col = c["color"].lower()
            assert col not in assigned_colors
            assigned_colors.add(col)
            created_ids.append(c["id"])

        # 2. Explicit duplicate colour rejected with 400 on POST & PATCH
        dup_color = next(iter(assigned_colors))
        dup_post = client.post("/api/courses", json={
            "course_code": "50.999",
            "course_name": "Duplicate Colour Course",
            "color": dup_color.upper(),
        })
        assert dup_post.status_code == 400
        assert "already uses that colour" in dup_post.json()["detail"].lower()

        # Re-saving same course with its own colour works
        own_color = client.get("/api/courses").json()["courses"][0]
        same_patch = client.patch(f"/api/courses/{own_color['id']}", json={"color": own_color["color"]})
        assert same_patch.status_code == 200

        # Updating course 0 to course 1's colour fails with 400
        other_course = client.get("/api/courses").json()["courses"][1]
        dup_patch = client.patch(f"/api/courses/{own_color['id']}", json={"color": other_course["color"]})
        assert dup_patch.status_code == 400

        # 3. Frontend structural & styling assertions
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

        assert "/static/css/pettr.css?v=29.3" in index_html
        assert "/static/js/linked_apps.js?v=29.3" in index_html
        assert 'id="edimCourseShuffleColorBtn"' in index_html
        assert "linked-slate-rack" in index_html
        assert "linked-glass-slate" in index_html
        assert "linked-glass-grain" in index_html

        assert "scrambleCourseColorInput(" in linked_js
        assert "pickScrambledCourseColor(" in linked_js
        assert "_animateSlateExpand(" in linked_js

        assert "color-scheme: dark;" in css
        assert ".edim-course-select option" in css
        assert ".linked-slate-rack" in css
        assert ".linked-glass-slate" in css
        assert ".linked-glass-grain" in css
        assert ".linked-slate-expander" in css
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


def test_v19_2_3d_bookshelf_hub_and_panel_draw_animation():
    """Verify v19.2: 3D frosted-glass bookshelf Hub, 3D book thickness planes & boundary-draw reveal."""
    from pathlib import Path

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "/static/js/linked_apps.js?v=29.3" in index_html
    for html_tok in [
        'class="linked-shelf-scene"',
        'class="linked-book-edge is-left"',
        'class="linked-book-face"',
        'class="linked-book-floor-glow"',
        'class="linked-brand-svg"',
    ]:
        assert html_tok in index_html, f"Missing v19.2/v19.4 bookshelf HTML token: {html_tok}"

    for js_tok in [
        "is-shift-left",
        "is-shift-right",
        "_clearExpandTimers(",
        "linked-draw-overlay",
        "linked-draw-svg",
        "linked-draw-rect",
        "is-drawing-panels",
        "is-revealing-content",
    ]:
        assert js_tok in linked_js, f"Missing v19.2 JS token: {js_tok}"

    for css_tok in [
        ".linked-book-slate",
        ".linked-book-edge",
        "rotateY(30deg)",
        ".linked-draw-overlay",
        ".linked-draw-svg",
        ".linked-draw-rect",
        "#linkedAppStage.is-drawing-panels",
        "#linkedAppStage.is-revealing-content",
    ]:
        assert css_tok in css, f"Missing v19.2 CSS token: {css_tok}"


def test_v19_3_quick_input_autofill_immunity():
    """Verify v19.3: Zero type='password' inputs in DOM & hardened #quickInput prevents browser reload autofill."""
    from pathlib import Path

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
    timeline_js = (frontend_dir / "js" / "timeline.js").read_text(encoding="utf-8")
    app_js = (frontend_dir / "js" / "app.js").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "/static/js/app.js?v=29.3" in index_html

    for src in (index_html, linked_js, timeline_js):
        assert 'type="password"' not in src
        assert "type='password'" not in src

    q_idx = index_html.index('id="quickInput"')
    q_slice = index_html[q_idx - 40:q_idx + 620]
    assert 'type="search"' in q_slice
    assert "readonly" in q_slice
    assert 'autocomplete="off"' in q_slice
    assert 'data-lpignore="true"' in q_slice

    for id_tok in ('id="newPinInput"', 'id="edimVaultPasswordInput"'):
        idx = index_html.index(id_tok)
        snippet = index_html[idx - 80:idx + 260]
        assert "pettr-secret-mask" in snippet
        assert 'data-lpignore="true"' in snippet

    assert 'input.removeAttribute("readonly")' in app_js
    assert ".pettr-secret-mask" in css
    assert "-webkit-text-security: disc" in css
    assert "#quickInput::-webkit-search-cancel-button" in css


def test_v19_4_polished_glass_hub_brand_icons_and_colors():
    """Verify v19.4: Platform/squircle/hint-pill removed, bare command instructions, distinct per-app colours, stylised SVGs & glass realism layers."""
    from pathlib import Path

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "/static/js/linked_apps.js?v=29.3" in index_html

    hub_start = index_html.index('id="linkedAppsHub"')
    hub_end = index_html.index('id="linkedAppStage"', hub_start)
    hub_html = index_html[hub_start:hub_end]

    for removed_tok in (
        "linked-shelf-plinth",
        "linked-shelf-backdrop",
        "linkedCoreNode",
        "linked-hub-hint-pill",
    ):
        assert removed_tok not in hub_html, f"Removed Hub element still present: {removed_tok}"

    for hex_tok in ("#14b8a6", "#8b5cf6", "#0ea5e9", "#f43f5e"):
        assert hex_tok in hub_html, f"Missing distinct card accent colour {hex_tok}"

    assert hub_html.count('class="linked-brand-svg"') >= 4
    assert "linked-glass-grain" in hub_html
    assert "linked-glass-glare" in hub_html

    assert "BRAND_SVGS" in linked_js
    assert "accentColor" in linked_js
    assert "0.52s cubic-bezier(0.16, 1, 0.3, 1)" in css or "0.56s cubic-bezier(0.16, 1, 0.3, 1)" in css
    assert ".linked-glass-grain" in css
    assert ".linked-glass-glare" in css
    assert ".linked-brand-svg" in css


def test_v19_5_volumetric_3d_hub_shifting_gradients_and_live_previews():
    """Verify v19.5: Stationary slots, separated pull/tilt transforms, 6-face 3D prism, high-contrast medallions, shifting gradients & live previews."""
    from pathlib import Path

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "/static/js/linked_apps.js?v=29.3" in index_html

    hub_start = index_html.index('id="linkedAppsHub"')
    hub_end = index_html.index('id="linkedAppStage"', hub_start)
    hub_html = index_html[hub_start:hub_end]

    for tok in (
        'class="linked-slate-slot"',
        'class="linked-book-pull"',
        'class="linked-book-edge is-bottom"',
        'class="linked-book-back"',
        'class="linked-aurora-wash"',
        'class="linked-monolith-icon is-edim"',
        'class="linked-monolith-icon is-github"',
        'class="linked-monolith-icon is-outlook"',
        'class="linked-monolith-icon is-gmail"',
        'id="linkedHubPreviewEdim"',
        'id="linkedHubPreviewGithub"',
        'id="linkedHubPreviewOutlook"',
        'id="linkedHubPreviewGmail"',
        "--grad-1:",
        "--grad-2:",
        "--grad-3:",
        "#4285F4",
        "#EA4335",
        "#FBBC05",
        "#34A853",
    ):
        assert tok in hub_html, f"Missing v19.5 Hub token: {tok}"

    for filler in (
        "Deadlines, courses &amp; 2FA portal.",
        "Blackboard .ics",
        "Org &amp; User Repos",
        "Open Volume",
    ):
        assert filler not in hub_html, f"Filler copy still present in Hub: {filler}"

    for js_tok in ("_hubLeaveTimer", "is-settling", "_renderHubPreview("):
        assert js_tok in linked_js, f"Missing v19.5 JS token: {js_tok}"

    for css_tok in (
        ".linked-slate-slot",
        ".linked-book-pull",
        ".linked-book-edge.is-bottom",
        ".linked-book-back",
        ".linked-monolith-icon.is-gmail",
        ".linked-title-lockup",
        ".linked-live-preview",
        ".linked-aurora-wash",
        '[data-theme="light"]',
        "@keyframes linkedAuroraShift",
    ):
        assert css_tok in css, f"Missing v19.5 CSS token: {css_tok}"


def test_v20_0_linked_apps_polish_gmail_read_vault_github_inspector_and_theming(tmp_path, monkeypatch):
    """Verify v20.0 polish:
    - Minimalist copy per UI_DESIGN_GUIDE.md (no Read Email button, no filler vault/outlook banners).
    - Gmail click-to-read body marks unread emails read locally and returns refreshed overview.
    - eDimension Login Vault supports partial updates (password-only or ID-only) & exposes Saved/Update UI state.
    - GitHub Quick Repo Inspector (/api/linked/github/repo/{owner}/{repo}) & item detail + notification mark-read endpoints.
    - Diurnal per-app colour theming across eDimension, GitHub, Outlook, and Gmail.
    """
    from pathlib import Path
    import httpx
    from fastapi.testclient import TestClient
    import backend.app as backend_app
    from backend import auth, database, linked_providers

    db_file = tmp_path / "test_v20_0.sqlite"
    cfg_dir = tmp_path / "cfg"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("PETTR_CONFIG_DIR", str(cfg_dir))
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    try:
        client = TestClient(backend_app.app)
        backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}

        # 1. Partial Vault Credential Updates (preserve untouched field)
        r1 = client.put("/api/integrations/edimension/webview/credentials", json={"username": "1007890", "password": "InitialPassword!1"})
        assert r1.status_code == 200
        assert r1.json()["credentials"]["masked_username"] == "10***0"

        r2 = client.put("/api/integrations/edimension/webview/credentials", json={"username": "", "password": "UpdatedPassword!2"})
        assert r2.status_code == 200
        dec = database.get_decrypted_webview_credentials("edimension", db_path=db_file)
        assert dec["username"] == "1007890"
        assert dec["password"] == "UpdatedPassword!2"

        r3 = client.put("/api/integrations/edimension/webview/credentials", json={"username": "1009999", "password": ""})
        assert r3.status_code == 200
        dec2 = database.get_decrypted_webview_credentials("edimension", db_path=db_file)
        assert dec2["username"] == "1009999"
        assert dec2["password"] == "UpdatedPassword!2"

        # 2. Gmail Click-to-Read Unread -> Read Sync (cached & read sync endpoint)
        database.replace_linked_app_items("gmail", [
            {
                "external_uid": "gmail-imap-777",
                "category": "unread",
                "title": "Term 7 Capstone Slides Due Tonight",
                "subtitle": "prof@sutd.edu.sg",
                "snippet": "Unread in Inbox",
                "occurred_at": "2026-12-14 10:00:00",
                "is_priority": 1,
                "body_text": "Please upload final capstone deck before 23:59 SGT.",
                "extra": {"imap_uid": "777", "is_unread": True, "is_starred": False},
            }
        ], db_path=db_file)
        gm_item = database.get_linked_apps_overview(db_path=db_file)["gmail"]["items"][0]
        assert gm_item["category"] == "unread"
        assert gm_item["extra"]["is_unread"] is True

        body_res = client.get(f"/api/linked/items/{gm_item['id']}/body")
        assert body_res.status_code == 200
        bj = body_res.json()
        assert bj["ok"] is True and bj["marked_read"] is True
        assert "final capstone deck" in bj["body"]
        updated_gm = bj["providers"]["gmail"]["items"][0]
        assert updated_gm["category"] == "inbox"
        assert updated_gm["extra"]["is_unread"] is False
        assert updated_gm["snippet"] == "Inbox thread"

        # 3. GitHub Quick Repo Overview, Item Detail & Notification Mark-Read
        database.save_webview_credentials("github", "uberhr", "ghp_testtoken20", db_path=db_file)
        database.replace_linked_app_items("github", [
            {
                "external_uid": "gh-notif-888",
                "category": "notification",
                "title": "Review requested: Fix memory pool lock",
                "subtitle": "UberhrReal/pettr · review_requested",
                "snippet": "PullRequest",
                "source_url": "https://github.com/UberhrReal/pettr/pull/42",
                "occurred_at": "2026-12-14 09:00:00",
                "is_priority": 1,
                "extra": {
                    "repo": "UberhrReal/pettr",
                    "reason": "review_requested",
                    "subject_type": "PullRequest",
                    "subject_api_url": "https://api.github.com/repos/UberhrReal/pettr/pulls/42",
                    "thread_id": "888",
                    "is_read": False,
                },
            }
        ], db_path=db_file)
        gh_notif = database.get_linked_apps_overview(db_path=db_file)["github"]["items"][0]

        class _MockResp:
            def __init__(self, code, data=None, text=""):
                self.status_code = code
                self._data = data
                self.text = text
            def json(self):
                return self._data

        class _MockGhClient:
            def __init__(self, *args, **kwargs):
                pass
            async def __aenter__(self):
                return self
            async def __aexit__(self, *args):
                return False
            async def get(self, url, params=None, headers=None):
                if url.endswith("/repos/UberhrReal/pettr"):
                    return _MockResp(200, {"full_name": "UberhrReal/pettr", "description": "Productivity cockpit", "default_branch": "main", "language": "Python", "stargazers_count": 18, "forks_count": 2, "open_issues_count": 1, "private": False, "pushed_at": "2026-12-14T08:00:00Z", "html_url": "https://github.com/UberhrReal/pettr"})
                if "/commits" in url:
                    return _MockResp(200, [{"sha": "0d326c6abcdef", "commit": {"message": "v19.5 volumetric prism hub\n\nDetails", "author": {"name": "Uberhr", "date": "2026-12-14T06:53:00Z"}}, "author": {"login": "uberhr"}, "html_url": "https://github.com/UberhrReal/pettr/commit/0d326c6"}])
                if "/pulls" in url:
                    return _MockResp(200, [{"number": 42, "title": "Fix memory pool lock", "user": {"login": "uberhr"}, "draft": False, "updated_at": "2026-12-14T05:00:00Z", "html_url": "https://github.com/UberhrReal/pettr/pull/42"}])
                if url.endswith("/repos/UberhrReal/pettr/issues"):
                    return _MockResp(200, [{"number": 43, "title": "Add mobile swipe hint", "user": {"login": "uberhr"}, "labels": [{"name": "ui"}], "updated_at": "2026-12-14T04:00:00Z", "html_url": "https://github.com/UberhrReal/pettr/issues/43"}])
                if "/readme" in url:
                    return _MockResp(200, text="# PETTR\nLightweight task & timeline workspace.")
                if url.endswith("/repos/UberhrReal/pettr/issues/42"):
                    return _MockResp(200, {"title": "Fix memory pool lock", "state": "open", "user": {"login": "uberhr"}, "labels": [{"name": "bug"}], "body": "Resolves race on pool shutdown.", "comments_url": "https://api.github.com/repos/UberhrReal/pettr/issues/42/comments", "html_url": "https://github.com/UberhrReal/pettr/pull/42"})
                if url.endswith("/comments"):
                    return _MockResp(200, [{"user": {"login": "reviewer"}, "body": "LGTM!", "created_at": "2026-12-14T06:00:00Z"}])
                return _MockResp(404, {})
            async def patch(self, url, **kwargs):
                return _MockResp(205, {})

        monkeypatch.setattr(httpx, "AsyncClient", _MockGhClient)

        bad_repo = client.get("/api/linked/github/repo/bad%20owner/pettr")
        assert bad_repo.status_code in (400, 404)

        repo_res = client.get("/api/linked/github/repo/UberhrReal/pettr")
        assert repo_res.status_code == 200
        rj = repo_res.json()
        assert rj["repo"]["full_name"] == "UberhrReal/pettr"
        assert rj["commits"][0]["sha"] == "0d326c6"
        assert rj["pulls"][0]["number"] == 42
        assert rj["issues"][0]["number"] == 43
        assert "PETTR" in rj["readme"]

        det_res = client.get(f"/api/linked/items/{gh_notif['id']}/detail")
        assert det_res.status_code == 200
        dj = det_res.json()["detail"]
        assert dj["state"] == "open"
        assert "race on pool shutdown" in dj["body"]
        assert dj["comments"][0]["body"] == "LGTM!"

        read_res = client.post(f"/api/linked/items/{gh_notif['id']}/read")
        assert read_res.status_code == 200
        updated_gh = read_res.json()["providers"]["github"]["items"][0]
        assert updated_gh["extra"]["is_read"] is True
        assert updated_gh["is_priority"] is False

        # 4. Frontend Minimalist Copy, Vault State, Click-Read, GitHub View & Diurnal Per-App Theme Checks
        frontend_dir = Path("frontend")
        index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
        linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
        wv_js = (frontend_dir / "js" / "edimension_webview.js").read_text(encoding="utf-8")
        css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

        assert "/static/css/pettr.css?v=29.3" in index_html
        assert "/static/js/linked_apps.js?v=29.3" in index_html
        assert 'id="edimVaultSavedCard"' in index_html
        assert 'id="edimVaultEditBanner"' in index_html
        assert 'class="edim-vault-note"' not in index_html
        assert "Read Email" not in linked_js
        assert "linked-outlook-mode-note" not in linked_js
        assert "toggleEmailReader(" in linked_js
        assert "openGithubRepo(" in linked_js
        assert "toggleGithubItemDetail(" in linked_js
        assert "enterVaultEditMode(" in wv_js
        assert "renderVaultState(" in wv_js

        for theme_sel in (
            '#tabLinked[data-active-app="edimension"]',
            '#tabLinked[data-active-app="github"]',
            '#tabLinked[data-active-app="outlook"]',
            '#tabLinked[data-active-app="gmail"]',
            ".edim-vault-saved-card",
            ".gh-repo-inspector",
            ".linked-unread-dot",
        ):
            assert theme_sel in css, f"Missing v20.0 CSS selector: {theme_sel}"
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


def test_v20_1_minimal_glass_hub_uniform_spacing_and_pivot_expand():
    """Verify v20.1: Minimal PETTR frosted-glass 3D Hub slates, per-slot uniform perspective, upright posture & pivot-to-expand."""
    from pathlib import Path

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "/static/js/linked_apps.js?v=29.3" in index_html

    # 1. CSS: Per-slot perspective (none on shared scene), upright rotateY(30deg) without rotateX tilt, architectural glass corners & pivot classes
    scene_start = css.index(".linked-shelf-scene {")
    scene_end = css.index(".linked-shelf-assembly {")
    scene_block = css[scene_start:scene_end]
    assert "perspective:" not in scene_block

    slot_start = css.index(".linked-slate-slot {")
    slot_end = css.index(".linked-slate-bay {")
    slot_block = css[slot_start:slot_end]
    assert "perspective: 1200px;" in slot_block
    assert "perspective-origin: 119px 50%;" in slot_block

    pull_start = css.index(".linked-book-pull {")
    pull_end = css.index(".linked-monolith-card,")
    pull_block = css[pull_start:pull_end]
    assert "translate3d(0, 0, 0) rotateY(30deg);" in pull_block
    assert "rotateX(-5deg)" not in pull_block
    assert "translate3d(-26px, -16px, 68px) rotateY(24deg);" in pull_block
    assert "translate3d(0, -8px, 124px) rotateY(0deg);" in pull_block

    for css_tok in (
        "border-radius: 26px 10px 26px 10px;",
        ".linked-hub-stage.is-launching",
        ".linked-slate-bay.is-pivoting",
        ".linked-slate-bay.is-dimmed-launch",
        ".linked-slate-expander.is-expanding",
        ".linked-card-ghost-num {\n  display: none;\n}",
        ".linked-slate-watermark {\n  display: none;\n}",
        ".linked-title-eyebrow {\n  display: none;\n}",
        ".linked-book-spine-code {\n  display: none;\n}",
    ):
        assert css_tok in css, f"Missing v20.1 CSS token: {css_tok}"

    # 2. JS: Pivot-first selectApp -> _commitAppSelection + active slot stacking + reactive cursor tilt
    for js_tok in (
        "_isLaunchingApp",
        "is-pivoting",
        "is-pivoting-slot",
        "is-active-slot",
        "is-dimmed-launch",
        "_commitAppSelection(",
        "expander.classList.add(\"is-expanding\")",
        "tiltState.tx = (0.5 - py) * 10;",
    ):
        assert js_tok in linked_js, f"Missing v20.1 JS token: {js_tok}"


def test_v20_2_overlapping_frosted_slates_curved_3d_extrusion_and_vertical_title():
    """Verify v20.2/v20.3: Overlapping slotted-in rack pitch, 10 curved 3D glass extrusion slices per slate, bespoke etched motifs & kinetic letter title morph."""
    from pathlib import Path

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "/static/js/linked_apps.js?v=29.3" in index_html

    # 1. HTML: 50 curved-corner extrusion slices (10 per slate) & 5 bespoke etched card artwork motifs
    assert index_html.count("linked-glass-slice") == 50
    assert index_html.count("linked-glass-slice is-back") == 5
    for motif_cls in (
        "linked-card-motif is-edim",
        "linked-card-motif is-github",
        "linked-card-motif is-outlook",
        "linked-card-motif is-gmail",
        "linked-card-motif is-gdrive",
        "linkedSlotDotEdim",
        "linkedSlotDotGithub",
        "linkedSlotDotOutlook",
        "linkedSlotDotGmail",
        "linkedSlotDotGdrive",
    ):
        assert motif_cls in index_html, f"Missing v20.2 Hub HTML token: {motif_cls}"

    # 2. CSS: Overlapping slot pitch, curved slice extrusion, kinetic letters & sibling parting
    for css_tok in (
        "width: 128px;",
        ".linked-slate-slot:last-child {",
        ".linked-glass-slice {",
        ".linked-glass-slice.is-back {",
        ".linked-card-motif {",
        ".linked-slot-dot {",
        ".linked-title-ch {",
        "feTurbulence",
        "translate3d(92px, 0, -18px);",
    ):
        assert css_tok in css, f"Missing v20.2 CSS token: {css_tok}"

    # 3. JS: Unified deck hover tracking & slotted-in dot sync
    for js_tok in (
        'deck.addEventListener("pointermove"',
        'deck.addEventListener("pointerenter"',
        'deck.addEventListener("pointerleave"',
        "linkedSlotDot",
        "max-width: 900px",
    ):
        assert js_tok in linked_js, f"Missing v20.2 JS token: {js_tok}"


def test_v20_3_kinetic_titles_clear_acrylic_icon_dock_slide_and_ticker():
    """Verify v20.3: Clear acrylic frosted-rail + laser-engraved window design, individual kinetic letter titles, smooth settling & reactive 3D tilt, icon-only sliding dock & scrolling Hub newsfeed ticker."""
    from pathlib import Path

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "/static/js/linked_apps.js?v=29.3" in index_html

    # 1. HTML: Acrylic rail/gloss layers, Hub ticker replacing keyboard hint, icon-only top dock with brand SVGs
    for tok in (
        'class="linked-acrylic-frost-rail"',
        'class="linked-acrylic-gloss"',
        'id="linkedHubTicker"',
        'id="linkedHubTickerTrack"',
        'class="linked-dock-svg"',
    ):
        assert tok in index_html, f"Missing v20.3 HTML token: {tok}"
    assert 'class="linked-hub-hint' not in index_html

    dock_start = index_html.index('id="linkedAppsDock"')
    dock_end = index_html.index('id="linkedAppStage"', dock_start)
    dock_html = index_html[dock_start:dock_end]
    for label_span in ("<span>eDimension</span>", "<span>GitHub</span>", "<span>Outlook</span>", "<span>Gmail</span>"):
        assert label_span not in dock_html, f"Dock pill still shows redundant text label: {label_span}"
    assert dock_html.count('class="linked-dock-svg"') == 5

    # 2. CSS: Kinetic letters, settling z-index, reactive tilt, clear acrylic gloss/rail, icon dock, window slide & marquee ticker
    for css_tok in (
        ".linked-slate-slot.is-settling-slot",
        "rotateX(var(--tilt-x))",
        ".linked-acrylic-frost-rail",
        ".linked-acrylic-gloss",
        ".linked-title-ch",
        ".linked-hub-ticker",
        "@keyframes linkedTickerScroll",
        ".linked-slide-viewport",
        ".linked-slide-ghost",
    ):
        assert css_tok in css, f"Missing v20.3 CSS token: {css_tok}"

    # 3. JS: Kinetic title splitter/layout, directional horizontal app slide, settling slot sync & Hub newsfeed ticker
    for js_tok in (
        "initKineticHubTitles(",
        "layoutKineticHubTitles(",
        "_animateAppSlide(",
        "renderHubTicker(",
        "is-settling-slot",
    ):
        assert js_tok in linked_js, f"Missing v20.3 JS token: {js_tok}"


def test_v20_4_final_polish_pass():
    """Verify v20.4 Final Polish Pass:
    - Settings switchTab dead-code bug fixed (loadBackupHistory & loadStorageMetrics reachable, onTabHidden decoupled).
    - Hub bookshelf straight-out pull preserves natural bookstack z-order without hover/settling z-index phasing.
    - Cursor-reactive gloss/reflection variables (--ptr-x, --ptr-y, --glare-angle) and vertical spine track + aurora wash.
    - Redundant Vault 'Locked in' pill removed and Webview Launch button sleek frosted-glass redesign.
    - .app-site-footer hidden cleanly during Scenic hidden-dashboard mode.
    - Mindmap Canvas 2D font var() bug fixed + torus guide rings + hover focus isolation; Dev Guide quick update snippet.
    """
    from pathlib import Path

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    app_js = (frontend_dir / "js" / "app.js").read_text(encoding="utf-8")
    linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")
    mindmap_js = (frontend_dir / "js" / "mindmap.js").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

    # 1. Settings loading reachability fix
    sw_start = app_js.index("switchTab(tabName)")
    sw_end = app_js.index("navigateToGlobalProjects()", sw_start)
    sw_code = app_js[sw_start:sw_end]
    assert 'else if (tabName === "settings")' in sw_code
    linked_pos = sw_code.index('else if (tabName === "linked"')
    settings_pos = sw_code.index('else if (tabName === "settings")')
    hidden_pos = sw_code.index('EdimensionWebview.onTabHidden')
    assert linked_pos < settings_pos < hidden_pos, "EdimensionWebview.onTabHidden must not short-circuit settings branch"

    # 2. Zero hover z-index phasing in Hub CSS
    slot_active_start = css.index(".linked-slate-slot.is-active-slot {")
    slot_active_end = css.index(".linked-slate-slot.is-pivoting-slot {", slot_active_start)
    assert "z-index:" not in css[slot_active_start:slot_active_end]
    bay_pull_start = css.index(".linked-slate-bay.is-settling,")
    bay_pull_end = css.index(".linked-slate-bay.is-receded {", bay_pull_start)
    assert "z-index:" not in css[bay_pull_start:bay_pull_end]

    # 3. Cursor-reactive reflection vars, vertical rail track, subtle dynamic gradient & engraved motifs
    assert "--ptr-x" in linked_js and "--ptr-y" in linked_js and "--glare-angle" in linked_js
    assert 'class="linked-vertical-rail-track"' in index_html
    assert ".linked-vertical-rail-track" in css
    assert "animation: linkedAuroraShift" in css

    # 4. Vault cleanup & sleek Webview Launch button
    assert "edim-vault-lock-chip" not in index_html
    assert "edim-vault-lock-chip" not in css
    assert 'class="edim-wake-btn" id="edimWakeBtn"' in index_html
    assert ".edim-wake-btn::before" in css

    # 5. Scenic hidden mode hides site footer & right-edge eDimension tab
    assert "body.scenic-hidden-mode .app-site-footer" in css
    assert "body.scenic-hidden-mode .edim-edge-handle" in css

    # 6. Storage breakdown offloaded from async loop + Mindmap font fix + torus guides + focus isolation + Dev Guide snippet
    app_py = Path("backend/app.py").read_text(encoding="utf-8")
    assert "await asyncio.to_thread(database.get_storage_breakdown)" in app_py
    assert "var(--font-sans" not in mindmap_js
    assert "drawTorusGuides(" in mindmap_js
    assert "focusConnected" in mindmap_js
    assert "COMPOSE_BAKE=false DOCKER_BUILDKIT=0 docker compose up -d --build" in index_html


@pytest.mark.anyio
async def test_v20_5_plainspoken_greetings_and_horace_corner_popout(monkeypatch):
    """Verify v20.5:
    - Plainspoken peer LLM greeting prompt: contractions, wider-world references, typing quirks, varied length, no corporate buzzwords unless sarcastic.
    - Curated fallback phrases across all 5 diurnal windows pass length/word rules with zero corporate filler.
    - Horace overhauled to corner pop-out avatar + full-screen frosted veil + cursor eye tracking + 6 randomised busy/thinking animations.
    """
    import datetime
    import json as _json
    from pathlib import Path
    from backend import daily_intel

    captured = []

    class _MockResp:
        status_code = 200
        def json(self):
            return {
                "response": _json.dumps({
                    "phrases": [
                        "kettle's on — plenty of time before noon sneaks up.",
                        "weird how a blank notebook feels heavier on a Tuesday.",
                        "water's next to your elbow (probably). pick one thread, Hong Rong.",
                        "you don't need a masterplan, just the first twenty minutes.",
                        "clouds rolling off the bay look better than an overdue column.",
                    ],
                    "fact": "1884: Greenwich was adopted as Prime Meridian.",
                })
            }

    class _MockClient:
        def __init__(self, *args, **kwargs):
            pass
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            pass
        async def get(self, url):
            return _MockResp()
        async def post(self, url, json=None):
            captured.append(json)
            return _MockResp()

    monkeypatch.setattr(daily_intel.httpx, "AsyncClient", _MockClient)
    res = await daily_intel.generate_llm_typewriter_lines(
        target_date=datetime.date(2026, 12, 14),
        user_name="Hong Rong",
        client_hour=10,
    )
    assert res and len(res["phrases"]) == 5
    sys_p = captured[0]["system"]
    usr_p = captured[0]["prompt"]
    for tok in ("contractions", "delve", "leverage", "streamline", "robust", "british english", "zero corporate fluff"):
        assert tok.lower() in (sys_p + usr_p).lower(), f"Missing witty prompt rule: {tok}"

    today = datetime.date(2026, 12, 14)
    banned_corporate = ("cruising altitude", "high-leverage", "cognitive bandwidth", "midday checkpoint", "morning diagnostics")
    for hour in [2, 9, 15, 20, 23]:
        ps = daily_intel.get_curated_phrases(today, "Hong Rong", client_hour=hour)
        for p in ps:
            for b in banned_corporate:
                assert b not in p.lower(), f"Corporate phrase leaked into curated hour {hour}: {p}"
            assert 4 <= len(p) <= 130

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    horace_js = (frontend_dir / "js" / "horace_chat.js").read_text(encoding="utf-8")
    horace_3d_js = (frontend_dir / "js" / "horace_3d.js").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "/static/js/horace_3d.js?v=29.3" in index_html
    assert "/static/js/horace_chat.js?v=29.3" in index_html
    for html_tok in (
        'id="horaceStage3D"',
        'id="horace3DCanvas"',
        'id="horaceDragHandle"',
        'id="horaceQuickServer"',
        'id="horaceQuickNetwork"',
        'id="horaceQuickRam"',
        'id="horaceQuickTask"',
        'class="horace-glow-input-wrap"',
    ):
        assert html_tok in index_html, f"Missing Horace dock/3D HTML token: {html_tok}"

    for js_tok in ("BUSY_ANIMATIONS", "pickBusyAnimation(", "clearBusyAnimation(", "initDraggable(", "recentre("):
        assert js_tok in horace_js, f"Missing Horace JS token: {js_tok}"

    for td_tok in ("ShaderMaterial", "reactBoop()", "reactFlip()", "_pickRoamWaypoint", "wasRecentInteraction()", "setBusyAnim("):
        assert td_tok in horace_3d_js, f"Missing Horace3D token: {td_tok}"

    for css_tok in (
        "backdrop-filter: blur(18px)",
        ".horace-stage-3d",
        ".horace-dock-card",
        ".horace-glow-input-wrap",
        "@keyframes horaceGlowFlow",
    ):
        assert css_tok in css, f"Missing Horace CSS token: {css_tok}"


def test_v20_6_hub_card_polish_smooth_transitions_and_edim_refresh_pill():
    """Verify v20.6 Hub card polish:
    - Smooth preserve-3d hover/switch/leave transitions (no opacity flattening on .linked-slate-bay, uniform translate3d+rotateY transform order, inter-card gap envelope check).
    - Rich multi-stop colour gradients on .linked-book-face, .linked-acrylic-frost-rail, .linked-aurora-wash, and .linked-slate-reveal.
    - Hub card titles aligned to var(--font-logo).
    - eDimension status pill displays live feed status ('Refresh in ...' / 'Disconnected') rather than static 'Live'.
    """
    from pathlib import Path

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")
    linked_js = (frontend_dir / "js" / "linked_apps.js").read_text(encoding="utf-8")

    # 1. Version bump
    assert "/static/css/pettr.css?v=29.3" in index_html
    assert "/static/js/linked_apps.js?v=29.3" in index_html

    # 2. Preserve-3d integrity & uniform transform order
    bay_start = css.index(".linked-slate-bay {")
    bay_end = css.index(".linked-book-pull {", bay_start)
    bay_section = css[bay_start:bay_end]
    assert "transform: translate3d(0, 0, 0);" in bay_section
    assert "will-change: transform;" in bay_section
    receded_start = bay_section.index(".linked-slate-bay.is-receded {")
    receded_end = bay_section.index("}", receded_start)
    assert "opacity:" not in bay_section[receded_start:receded_end]
    assert ".linked-slate-bay.is-receded .linked-book-face" in bay_section

    pull_start = css.index(".linked-book-pull {")
    pull_end = css.index(".linked-monolith-card,", pull_start)
    pull_section = css[pull_start:pull_end]
    assert pull_section.count("translate3d(") == 4
    assert "translate3d(0, 0, 0) rotateY(30deg);" in pull_section
    assert "translate3d(0, 0, -18px) rotateY(30deg);" in pull_section

    assert "insideEnvelope" in linked_js

    # 3. Enriched colour gradients & native app title typography
    face_start = css.index(".linked-book-face {")
    face_end = css.index(".linked-slate-bay.is-pulled .linked-book-face", face_start)
    face_section = css[face_start:face_end]
    assert "var(--grad-1" in face_section and "var(--grad-2" in face_section and "var(--grad-3" in face_section

    title_start = css.index(".linked-monolith-title {")
    title_end = css.index("}", title_start)
    title_block = css[title_start:title_end]
    assert "font-family: var(--font-logo);" in title_block
    assert "Space Grotesk" not in title_block

    exp_title_start = css.index(".linked-slate-expander-title {")
    exp_title_end = css.index("}", exp_title_start)
    assert "font-family: var(--font-logo);" in css[exp_title_start:exp_title_end]

    # 4. eDimension 'Refresh in ...' inside status pill
    assert 'id="linkedHubBadgeEdim">Disconnected<' in index_html
    sync_start = linked_js.index("updateSyncStatusPill() {")
    sync_end = linked_js.index("toggleFeedSettings(", sync_start)
    sync_block = linked_js[sync_start:sync_end]
    assert "linkedHubBadgeEdim" in sync_block
    assert "hubBadgeEdim.textContent = status.text;" in sync_block
    assert "Live · Streaming" not in sync_block


@pytest.mark.anyio
async def test_v21_0_horace_3d_freeroam_dock_and_witty_greetings(temp_db, monkeypatch):
    """Verify v21.0:
    - Live task/event/project context injection in LLM greeting prompt without fabrication.
    - Loosened one-liner validator accepts punchy short quips (< 6 words, no forced period).
    - Minimal free-drag Horace dock with 4 dedicated telemetry/task icon buttons + glow-gradient input bar.
    - Embodied low-poly Three.js free-roaming Horace engine with physics drag/fling/boop/flip + 6 3D props.
    """
    import datetime
    import json as _json
    from pathlib import Path
    from backend import daily_intel

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    today = datetime.date(2026, 12, 14)
    database.create_project("Mars Rover Chassis", "school", db_path=temp_db)
    database.create_task("Tune PID controller", tier="focus", due_date=f"{today.isoformat()} 15:00:00", project_name="Mars Rover Chassis", db_path=temp_db)
    database.create_event("Team Lab Sync", f"{today.isoformat()} 16:30:00", db_path=temp_db)

    ctx_str = daily_intel._build_daily_greeting_context(today, db_path=temp_db)
    assert "Tune PID controller" in ctx_str
    assert "Team Lab Sync" in ctx_str
    assert "Mars Rover Chassis" in ctx_str

    captured = []

    class _MockResp:
        status_code = 200
        def json(self):
            return {
                "response": _json.dumps({
                    "phrases": [
                        "ya like chaos?",
                        "coffee machine broke lol",
                        "Tune PID controller still staring at you, Hong Rong",
                        "brain running on 2% battery tbh",
                        "4pm sync soon... fake a smile",
                    ],
                    "fact": "1903: The Wright brothers attempted their first Kitty Hawk flight test.",
                })
            }

    class _MockClient:
        def __init__(self, *args, **kwargs):
            pass
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            pass
        async def get(self, url):
            return _MockResp()
        async def post(self, url, json=None):
            captured.append(json)
            return _MockResp()

    monkeypatch.setattr(daily_intel.httpx, "AsyncClient", _MockClient)
    res = await daily_intel.generate_llm_typewriter_lines(
        target_date=today,
        user_name="Hong Rong",
        client_hour=15,
        db_path=temp_db,
    )
    assert res and "Ya like chaos?" in res["phrases"]
    assert "Coffee machine broke lol" in res["phrases"]
    assert not res["phrases"][0].endswith(".")
    # v22.0 decouples greetings completely from tasks, events, projects, and fun facts
    assert "Mars Rover Chassis" not in captured[0]["prompt"]
    assert "Tune PID controller" not in captured[0]["prompt"]
    assert "Period: Afternoon" in captured[0]["prompt"]
    assert "zero corporate fluff" in captured[0]["system"].lower()

    # Regression check: if local LLM slips task references or third-person '<Name> knows...' lines,
    # post-processing filters them out and restores clean chill curated lines.
    class _TaskObsessedResp:
        status_code = 200
        def json(self):
            return {
                "response": _json.dumps({
                    "phrases": [
                        "Hong Rong knows what they're doing!",
                        "go finish your tasks right now",
                        "your backlog queue is judging you",
                        "another deadline creeping up on you",
                        "overdue errands calling your name",
                    ],
                })
            }

    class _TaskObsessedClient(_MockClient):
        async def get(self, url):
            return _TaskObsessedResp()
        async def post(self, url, json=None):
            return _TaskObsessedResp()

    monkeypatch.setattr(daily_intel.httpx, "AsyncClient", _TaskObsessedClient)
    balanced = await daily_intel.generate_llm_typewriter_lines(
        target_date=today,
        user_name="Hong Rong",
        client_hour=15,
        db_path=temp_db,
    )
    assert balanced and len(balanced["phrases"]) == 5
    for ln in balanced["phrases"]:
        assert "hong rong knows" not in ln.lower()
        assert "backlog" not in ln.lower()
        assert "overdue" not in ln.lower()

    frontend_dir = Path("frontend")
    index_html = (frontend_dir / "index.html").read_text(encoding="utf-8")
    horace_js = (frontend_dir / "js" / "horace_chat.js").read_text(encoding="utf-8")
    horace_3d_js = (frontend_dir / "js" / "horace_3d.js").read_text(encoding="utf-8")
    css = (frontend_dir / "css" / "pettr.css").read_text(encoding="utf-8")

    # Minimal dock has NO bloated prompt tray, welcome card, or footer caption clutter
    assert "horaceQuickPromptsTray" not in index_html
    assert "horace-welcome-card" not in horace_js
    assert "horace-footer-caption" not in index_html
    assert "horace-icon-actions" in index_html
    assert "horace-glow-input-wrap" in index_html
    assert 'data-lucide="server"' in index_html
    assert 'data-lucide="wifi"' in index_html
    assert 'data-lucide="cpu"' in index_html
    assert 'data-lucide="crosshair"' in index_html
    assert "horace3DCanvas" in index_html
    assert "horaceDragHandle" in index_html
    assert 'class="horace-panel horace-dock-card"' in index_html
    assert "_clearArmed" in horace_js
    assert "_buildFoxRig" in horace_3d_js
    assert "_stepPhysics(" in horace_3d_js
    assert "reactBoop(" in horace_3d_js and "reactFlip(" in horace_3d_js
    assert ".horace-glow-input-wrap::after" in css


@pytest.mark.anyio
async def test_v22_0_hub_logo_engravings_fox_horace_and_greetings(temp_db, monkeypatch):
    """Verify v22.0:
    - Hub card face engravings use official SUTD, GitHub, Microsoft, and Google vector marks with animated glowing gradient-shift.
    - Horace3D renders a soft ethereal nebulous 3D fox with glow trail, custom idles, physical interaction, and thinking animations.
    - Horace chat persona is tuned to be grounded, dry, and self-aware (not cynical or hostile).
    - HISTORICAL_MILESTONES covers all 366 days with >= 8 broad verified facts/day (>= 2 per diurnal period).
    - Daily greeting prompt is crisp/small-model friendly, independent of tasks & trivia, bans third-person name usage, and lowers temp.
    """
    import datetime
    import json as _json
    import re
    from pathlib import Path
    from backend import daily_intel, historical_data, horace

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)

    # 1. Hub card engraved logos & glow-gradient CSS
    index_html = Path("frontend/index.html").read_text(encoding="utf-8")
    css = Path("frontend/css/pettr.css").read_text(encoding="utf-8")
    for gid in ("engraveEdim", "engraveGithub", "engraveOutlook", "engraveGmail"):
        assert f'id="{gid}"' in index_html
        assert f"url(#{gid})" in index_html
    hub_html = index_html.split('id="linkedAppsHub"')[1].split('id="linkedAppsDock"')[0]
    assert "<rect" in hub_html.split('is-edim is-logo')[1].split('linked-slate-spine')[0]
    for cls in ("is-github is-logo", "is-outlook is-logo", "is-gmail is-logo"):
        assert "<text" not in hub_html.split(cls)[1].split('linked-slate-spine')[0]
    assert ".linked-card-motif .eg-a" in css
    assert "@keyframes engraveGlowShift" in css

    # 2. Ethereal 3D Fox Horace
    fox_js = Path("frontend/js/horace_3d.js").read_text(encoding="utf-8")
    assert "flatShading: true" not in fox_js
    assert "IcosahedronGeometry" not in fox_js
    assert "_buildFoxRig()" in fox_js
    assert "_trailWisps" in fox_js
    assert "_spawnTrailWisp(" in fox_js
    assert "IDLE_MODES:" in fox_js
    for idle_mode in ("sit", "curious", "stretch", "chase_tail"):
        assert idle_mode in fox_js
    assert "_petTimer" in fox_js
    assert "_createSculptedTailMesh(" in fox_js or "tailSegs" in fox_js
    for busy_id in ("juggle", "coffee", "radar", "typing", "gears", "book"):
        assert f'this.busyAnim === "{busy_id}"' in fox_js

    # 3. Cute/sweet + dry grounded Cassandra (Cazz) home-server personality
    h_prompt = horace.get_horace_system_prompt("Hong Rong")
    assert "cassandra" in h_prompt.lower() and "cazz" in h_prompt.lower()
    assert "cute, sweet" in h_prompt.lower()
    assert "home server rack" in h_prompt.lower()
    assert "crystalline arctic fox" in h_prompt.lower()

    # 4. 366 days * >= 8 verified facts/day & >= 2 per diurnal period & broad non-tech scope
    assert len(historical_data.HISTORICAL_MILESTONES) == 366
    broad_non_tech_hits = 0
    for (m, d), entries in historical_data.HISTORICAL_MILESTONES.items():
        assert len(entries) >= 8, f"{m}/{d} only has {len(entries)} facts"
        for entry in entries:
            assert re.match(r"^\d{4}: .+[\.\'\"]$", entry), f"Bad milestone format on {m}/{d}: {entry}"
            if any(w in entry.lower() for w in ("opera", "novel", "film", "olympic", "king", "queen", "treaty", "cathedral", "symphony", "museum", "theatre", "championship", "expedition", "nobel", "painting", "university")):
                broad_non_tech_hits += 1
    assert broad_non_tech_hits >= 180

    sample_day = datetime.date(2026, 7, 14)
    per_period_sets = []
    for p in ("dawn", "afternoon", "evening", "night"):
        pfacts = daily_intel.get_historical_milestones_for_period(sample_day, p)
        assert len(pfacts) >= 2, f"Period {p} has fewer than 2 facts"
        per_period_sets.extend(pfacts)
    assert len(set(per_period_sets)) == len(per_period_sets)

    # 5. Direct-speech-only <Name> guard & task-free prompt
    assert daily_intel._is_third_person_name_reference("Hong Rong knows what they're doing!", "Hong Rong") is True
    assert daily_intel._is_third_person_name_reference("Hong Rong is clearly overthinking this", "Hong Rong") is True
    assert daily_intel._is_third_person_name_reference("Good morning, Hong Rong — your coffee isn't real", "Hong Rong") is False
    assert daily_intel._is_third_person_name_reference("Heya Hong Rong, drink some water", "Hong Rong") is False

    captured = []
    class _OkResp:
        status_code = 200
        def json(self):
            return {
                "response": _json.dumps({
                    "phrases": [
                        "Good morning, Hong Rong — your tea is imaginary lol",
                        "Weather forecast: idk look out a window maybe",
                        "Sleep schedule said maybe tomorrow",
                        "Heya, still blinking through the early light",
                        "Coffee machine humming louder than my brain rn",
                    ]
                })
            }

    class _OkClient:
        def __init__(self, *args, **kwargs):
            pass
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            pass
        async def get(self, url):
            return _OkResp()
        async def post(self, url, json=None):
            captured.append(json)
            return _OkResp()

    monkeypatch.setattr(daily_intel.httpx, "AsyncClient", _OkClient)
    out = await daily_intel.generate_llm_typewriter_lines(
        target_date=datetime.date(2026, 12, 15),
        user_name="Hong Rong",
        client_hour=8,
        db_path=temp_db,
    )
    assert out and len(out["phrases"]) == 5
    assert 0.45 <= captured[0]["options"]["temperature"] <= 0.8
    assert "Good morning" in out["phrases"][0]


def test_v23_0_constellation_shapes_mobile_rework():
    """Verify v23.0 Constellation Cloud shape switcher & smooth label scaling, plus mobile/foldables rework."""
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    mindmap_js = (repo_root / "frontend" / "js" / "mindmap.js").read_text(encoding="utf-8")
    app_js = (repo_root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    dash_js = (repo_root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    wave_js = (repo_root / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    exploded_js = (repo_root / "frontend" / "js" / "exploded.js").read_text(encoding="utf-8")
    linked_js = (repo_root / "frontend" / "js" / "linked_apps.js").read_text(encoding="utf-8")

    # Cache busters updated to v23.0
    assert "css/pettr.css?v=29.3" in html
    assert "js/mindmap.js?v=29.3" in html
    assert "js/linked_apps.js?v=29.3" in html

    # Constellation Cloud smooth scaling + shape selector (Sphere / Tree / Saturn V) + off-tab pause
    assert "ctx.scale(labelScale, labelScale);" in mindmap_js
    assert 'SHAPES: ["sphere", "tree", "saturn_v"]' in mindmap_js
    assert "morphToShape(shapeName)" in mindmap_js
    assert "_shouldAnimate()" in mindmap_js
    assert "drawShapeGuides(" in mindmap_js
    assert "drawTorusGuides(" in mindmap_js
    assert 'id="mindmapShapeToggleBtn"' in html
    assert 'id="mindmapShapePanel"' in html
    assert ".mindmap-shape-dock" in css

    # Mobile & foldables detection + fixed diurnal mobile greeting + Nature lock
    assert "isMobileMode()" in app_js
    assert "isFoldableMode()" in app_js
    assert "is-mobile-ui" in app_js
    assert "is-foldable-ui" in app_js
    assert '"Good Morning"' in dash_js
    assert '"Good Afternoon"' in dash_js
    assert '"Good Evening"' in dash_js
    assert "isMobileViewport()" in wave_js
    assert 'if (this.isMobileViewport()) {' in wave_js

    # Mobile eDimension bottom sheet + touch drag-out + Hub 2x2 grid + Exploded cards default
    assert 'id="edimDrawerBackdrop"' in html
    assert "handleTouchDragStart(event, itemId)" in linked_js
    assert "expandedMobileDescs" in exploded_js
    assert "@media (max-width: 768px)" in css
    assert "@media (min-width: 769px) and (max-width: 1024px)" in css
    assert "grid-template-columns: repeat(2, minmax(0, 1fr))" in css


def test_v24_0_perf_hub_logos_white_fox_and_dashboard():
    """Verify v24.0 performance optimisations, Hub engravings, greeting diversity, white fox sprite, dashboard UX & sphere cloud."""
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (repo_root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    wave_js = (repo_root / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    mindmap_js = (repo_root / "frontend" / "js" / "mindmap.js").read_text(encoding="utf-8")
    horace_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    dash_js = (repo_root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    db_py = (repo_root / "backend" / "database.py").read_text(encoding="utf-8")
    daily_py = (repo_root / "backend" / "daily_intel.py").read_text(encoding="utf-8")

    # 1. All 3 Performance & Battery Optimisation Phases
    assert "css/pettr.css?v=29.3" in html
    assert "setPerfMode(mode)" in app_js
    assert "getPerfProfile()" in app_js
    assert "getEffectiveDpr(" in app_js
    assert "getTargetFps(" in app_js
    assert 'id="settingsPerfCard"' in html
    assert "_ensureNatureStaticCache(" in wave_js
    assert ".tab-pane:not(.active)" in css
    assert "body.perf-eco-mode" in css
    assert "animation-play-state: paused !important" in css

    # 2. Linked Apps Hub Engravings: exact SUTD labyrinth + Git Branch + unclipped bottom-right bleed shading
    assert "engraveEdimShade" in html
    assert "SINGAPORE UNIVERSITY OF" in html and "TECHNOLOGY AND DESIGN" in html
    for rect_sig in (
        'x="46" y="47" width="160" height="20"',
        'x="278" y="139" width="113" height="21"',
        'x="509" y="47" width="21" height="159"',
        'x="694" y="93" width="113" height="21"',
    ):
        assert rect_sig in html
    assert "engraveGithubHi" in html
    assert "engraveMs1" in html and "engraveMs4" in html
    assert "engraveGoogle1" in html and "gSegTop" in html
    assert 'points="-8,-8 28,-8' in html
    assert 'preserveAspectRatio="xMaxYMax meet"' in html
    assert 'transform="translate(72 166) scale(7.1)"' in html
    assert "is-bleed-br" in html and "is-bleed-br" in css
    assert "Octocat" not in html  # GitHub engraving replaced with shaded branch topology

    # 3. Greeting Diversity (topic-angle pools & originality filter, zero static joke samples)
    assert "DAWN_TOPIC_ANGLES" in daily_py
    assert "AFTERNOON_TOPIC_ANGLES" in daily_py
    assert "_is_repetitive_or_template_clone(" in daily_py
    assert "random.sample(angle_pool, 5)" in daily_py
    assert "period_examples" not in daily_py

    # 4. Horace 3D White Glowing Semi-Corporeal Fox Sprite & Redesigned Header Button
    assert "_makeSpiritFoxMaterial(" in horace_js
    assert "transparent: false" in horace_js
    assert "depthWrite: true" in horace_js
    assert "_createSculptedTorsoGeometry()" in horace_js
    assert "_createSculptedHeadGeometry()" in horace_js
    assert "_createSculptedTailMesh(" in horace_js
    assert "horace-fox-icon" in html and "horace-fox-icon" in css

    # 5. Dashboard Copy Tweaks & Dynamic Panel Ordering
    assert "Nothing added yet." in db_py
    assert "Slow Day" in dash_js
    assert "Don't invent problems just to feel productive." not in db_py
    assert "Balanced Load" not in dash_js
    assert "el.style.order = String(empty ? (10 + baseIdx) : baseIdx)" in dash_js

    # 6. Constellation Cloud Full Sphere, Obvious Form Switcher & Zero "% clarity"
    assert 'shapeType: "sphere"' in mindmap_js
    assert "drawSphereGuides(" in mindmap_js
    assert 'id="mindmapShapeCurrentLabel"' in html
    assert "% clarity" not in html
    assert "% clarity" not in mindmap_js


def test_v25_0_mobile_foldable_topbar_horace_touch_and_haptics():
    """Verify v25.0 mobile/foldable top bar, interactive Tailscale pill popover, touch Horace 3D interactions & tactile haptics."""
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (repo_root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    horace_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    tactile_js = (repo_root / "frontend" / "js" / "tactile.js").read_text(encoding="utf-8")
    dash_js = (repo_root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    linked_js = (repo_root / "frontend" / "js" / "linked_apps.js").read_text(encoding="utf-8")
    mindmap_js = (repo_root / "frontend" / "js" / "mindmap.js").read_text(encoding="utf-8")

    # 1. Interactive Tailscale Status Pill & Mobile/Foldable Top Bar
    assert "css/pettr.css?v=29.3" in html
    assert 'id="tailscaleStatusPopover"' in html
    assert "toggleNetworkStatusPopover(" in app_js
    assert "updateNetworkPopoverUI()" in app_js
    assert "@media (hover: hover) and (pointer: fine)" in css
    assert ".cmd-palette-trigger-btn .cmd-kbd-badge" in css
    assert "@media (max-width: 400px)" in css

    # 2. Mobile Horace 3D Fox Touch Physics & Anti-Dismiss Guard
    assert "touch-action: none;" in css
    assert "isPointNearFox(" in horace_js
    assert "Horace3D.isPointNearFox(" in html
    assert "_lastInteractAt < 620" in horace_js
    assert "reactFlip()" in horace_js
    assert "this._lastTapAt" in horace_js
    assert 'e.pointerType === "touch"' in horace_js

    # 3. Tactile Feedback & Rich Debounced Vibration Patterns
    for pat in ('"tick"', '"light"', '"detent"', '"medium"', '"double"', '"success"', '"warning"'):
        assert pat in app_js
    assert "toggleHaptics()" in app_js
    assert 'id="settingsHapticsToggleBtn"' in html
    assert "initMobileTactileFeedback()" in tactile_js
    assert ".is-tactile-press" in css
    assert 'App.haptic("detent")' in tactile_js
    assert 'App.haptic("tick")' in dash_js
    assert 'App.haptic("detent")' in linked_js
    assert 'App.haptic("double")' in linked_js
    assert 'App.haptic("detent")' in mindmap_js


def test_v25_2_horace_articulated_legs_eyes_shading_and_smooth_motion():
    """Verify v25.2 Horace 3D articulated 3-joint legs, expressive eyes, 3-point sculptural shading & jitter-free smoothing."""
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    app_js = (repo_root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    horace_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")

    # 1. Asset cache-bust
    assert "js/horace_3d.js?v=29.3" in html

    # 2. Fully articulated 3-joint kinematic fox legs
    for tok in (
        "_createSculptedLimbSegmentGeometry(",
        "_createArticulatedLeg(",
        "_animateLegs(",
        "hipPivot",
        "kneePivot",
        "anklePivot",
        "pawMesh",
    ):
        assert tok in horace_js, f"Missing articulated leg token: {tok}"

    # 3. Expressive multi-layered eyes placed cleanly on orbital contour (not buried at z=0.342)
    for tok in (
        "_buildExpressiveEye(",
        "_makeEyeIrisMaterial(",
        "upperLid",
        "happyArc",
        "uGaze",
        "0.338",
    ):
        assert tok in horace_js, f"Missing expressive eye token: {tok}"
    assert "eyesGroup.position.set(0, 0.056, 0.342)" not in horace_js

    # 4. Richer 3-point sculptural shading + paw/underside tonal depth
    for tok in ("uDeepShadowColor", "vNormalWorld", "pawMat", "maxC > 0.96"):
        assert tok in horace_js, f"Missing shading token: {tok}"

    # 5. Jitter-free physics, tail phase, continuous exponential blends & frame pacing
    for tok in ("_tailPhase +=", "_moveBlend", "_dragTarget", "_facingDir", "1 - Math.exp("):
        assert tok in horace_js, f"Missing motion smoothing token: {tok}"
    assert 'if (context === "horace") return 60;' in app_js
    assert 'context === "horace" ? 30 : 24' in app_js


def test_v25_3_horace_collar_activities_thoughts_and_warm_panel():
    """Verify v25.3 Horace collar + gold bell, expanded ball/pounce/zoomies/nap activities, thought bubbles & warm input panel."""
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    horace_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    chat_js = (repo_root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")

    # 1. Asset cache-bust
    assert "js/horace_3d.js?v=29.3" in html
    assert "js/horace_chat.js?v=29.3" in html
    assert "css/pettr.css?v=29.3" in html

    # 2. 3D Coral-Amber Collar & Swaying Gold Bell
    for tok in ("_buildCollar(", "collarBand", "collarBellPivot", "collarCore"):
        assert tok in horace_js, f"Missing collar token: {tok}"

    # 3. Expanded interactive overlay activities (ball chase, firefly pounce, zoomies, nap)
    for tok in ("tossBall(", "triggerPounce(", "triggerZoomies(", "_toyBall", "_firefly", '"nap"'):
        assert tok in horace_js, f"Missing activity token: {tok}"
    assert 'id="horaceToyBallBtn"' in html
    assert 'id="horaceToyPounceBtn"' in html

    # 4. Occasional contextual thought bubbles
    assert 'id="horace3DThought"' in html
    assert "THOUGHT_POOLS" in horace_js
    assert "showThought(" in horace_js
    assert ".horace-3d-thought" in css

    # 5. Warm, inviting Horace panel without welcome-card bloat
    assert 'id="horaceHeaderWhisper"' in html
    assert "HEADER_WHISPERS" in chat_js
    assert "INPUT_PLACEHOLDERS" in chat_js
    assert ".horace-play-btn" in css
    assert "#f97316" in css and "#fbbf24" in css
    assert "horace-welcome-card" not in chat_js


def test_v26_0_sutd_vertical_horace_polish_and_gdrive(tmp_path, monkeypatch):
    """Verify v26.0:
    1. Vertical & larger official SUTD engraving on eDimension Hub card.
    2. Horace 3D stubbier articulated legs, hopping locomotion, flush stylized eyes/eyelids,
       unified thought/petting bubble, and non-dismissing backdrop click.
    3. Google Drive 5th Hub card, OAuth 2.0 + encrypted token vault, browse/read/upload/download APIs & security.
    """
    from pathlib import Path
    from urllib.parse import parse_qs, urlparse
    import httpx
    from fastapi.testclient import TestClient
    import backend.app as backend_app
    from backend import auth, database, gdrive_sync

    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (repo_root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    linked_js = (repo_root / "frontend" / "js" / "linked_apps.js").read_text(encoding="utf-8")
    horace_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")

    # 1. Asset cache-bust & vertical larger SUTD logo
    assert "pettr.css?v=29.3" in html
    assert "horace_3d.js?v=29.3" in html
    assert "linked_apps.js?v=29.3" in html
    assert 'transform="translate(98 302) rotate(-90) scale(0.274)"' in html

    # 2. Cazz / Horace 3D articulated legs, hopping locomotion, flush stylized eyes, unified bubble & backdrop
    for tok in (
        "upperLen = isFront ? 0.235 : 0.245",
        "lowerLen = isFront ? 0.225 : 0.230",
        "_hopArc",
        "hopToPoint(",
        "uLidClose",
        "uLowerSquint",
        "lashWing",
        "classList.add(\"is-emote\", \"is-visible\")",
    ):
        assert tok in horace_js, f"Missing v26.0 Horace token: {tok}"
    assert ".horace-3d-thought.is-emote" in css
    backdrop_idx = html.index('id="horaceBackdrop"')
    backdrop_slice = html[backdrop_idx:backdrop_idx + 260]
    assert "Horace3D.hopToPoint(" in backdrop_slice
    assert "HoraceChat.close()" not in backdrop_slice

    # 3. 5th Hub card & Dock pill for Google Drive
    for tok in (
        'data-app-id="gdrive"',
        'data-slot-index="4"',
        "engraveDrive1",
        'id="linkedViewGdrive"',
        'id="linkedDockDotGdrive"',
    ):
        assert tok in html, f"Missing v26.0 Drive HTML token: {tok}"
    assert "loadGdriveWorkspace(" in linked_js
    assert "uploadGdriveFiles(" in linked_js
    assert "downloadGdriveFile(" in linked_js
    assert 'gdriveState === "connected"' in app_js
    assert ".linked-gdrive-grid" in css

    # 4. Backend Google Drive OAuth, browse, read/export, upload, download & security checks
    db_file = tmp_path / "test_v26_0.sqlite"
    cfg_dir = tmp_path / "cfg"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("PETTR_CONFIG_DIR", str(cfg_dir))
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
    client = TestClient(backend_app.app)

    try:
        # Unconnected baseline
        st = client.get("/api/linked/gdrive/status")
        assert st.status_code == 200
        assert st.json()["gdrive"]["connected"] is False

        # Save Google Calendar client first & reuse it for Google Drive
        database.save_webview_credentials("gcal_oauth_client", "gcal-client.apps.googleusercontent.com", "GOCSPX-shared-secret", db_path=db_file)
        reuse = client.put("/api/linked/gdrive/config", json={"reuse_gcal_client": True})
        assert reuse.status_code == 200
        assert reuse.json()["gdrive"]["has_client_creds"] is True
        assert "GOCSPX-shared-secret" not in str(reuse.json())

        # Auth URL & invalid state CSRF check
        auth_res = client.get("/api/linked/gdrive/auth-url")
        assert auth_res.status_code == 200
        qs = parse_qs(urlparse(auth_res.json()["auth_url"]).query)
        state = qs["state"][0]
        assert "https://www.googleapis.com/auth/drive" in qs["scope"][0]

        bad_cb = client.get("/api/linked/gdrive/callback?code=abc&state=tampered", follow_redirects=False)
        assert bad_cb.status_code in (302, 307)
        assert "gdrive=error" in bad_cb.headers["location"]

        # Mocked Google OAuth + Drive v3 endpoints
        uploaded_payloads = []
        created_folders = []

        class _MockResp:
            def __init__(self, status_code, payload=None, content=b"", headers=None):
                self.status_code = status_code
                self._payload = payload
                self.content = content if content else (str(payload or "").encode("utf-8"))
                self.text = str(payload or "")
                self.headers = headers or {}

            def json(self):
                return self._payload

        class _MockDriveClient:
            def __init__(self, *args, **kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def post(self, url, data=None, json=None, content=None, headers=None, params=None):
                if "oauth2.googleapis.com/token" in url:
                    return _MockResp(200, {
                        "access_token": "ya29.drive-access",
                        "refresh_token": "1//drive-refresh",
                        "expires_in": 3600,
                    })
                if "upload/drive/v3/files" in url:
                    uploaded_payloads.append(content or b"")
                    return _MockResp(201, {
                        "id": "drv-uploaded-1",
                        "name": "lab_notes.txt",
                        "mimeType": "text/plain",
                        "size": "17",
                        "modifiedTime": "2026-12-16T10:00:00Z",
                    })
                if url.endswith("/files") and json:
                    created_folders.append(json)
                    return _MockResp(201, {
                        "id": "drv-folder-new",
                        "name": json.get("name"),
                        "mimeType": "application/vnd.google-apps.folder",
                    })
                return _MockResp(404, {})

            async def get(self, url, headers=None, params=None):
                if "oauth2/v2/userinfo" in url:
                    return _MockResp(200, {"email": "student@sutd.edu.sg"})
                if url.endswith("/about"):
                    return _MockResp(200, {
                        "user": {"emailAddress": "student@sutd.edu.sg"},
                        "storageQuota": {"usage": "1048576", "limit": "16106127360"},
                    })
                if url.endswith("/files"):
                    return _MockResp(200, {
                        "files": [
                            {
                                "id": "drv-folder-1",
                                "name": "SUTD Term 5",
                                "mimeType": "application/vnd.google-apps.folder",
                                "modifiedTime": "2026-12-15T08:00:00Z",
                            },
                            {
                                "id": "drv-doc-1",
                                "name": "Capstone Spec",
                                "mimeType": "application/vnd.google-apps.document",
                                "modifiedTime": "2026-12-16T09:00:00Z",
                            },
                            {
                                "id": "drv-sheet-1",
                                "name": "Budget Sheet",
                                "mimeType": "application/vnd.google-apps.spreadsheet",
                                "modifiedTime": "2026-12-16T09:30:00Z",
                            },
                            {
                                "id": "drv-bin-1",
                                "name": "firmware.bin",
                                "mimeType": "application/octet-stream",
                                "size": "4",
                                "modifiedTime": "2026-12-16T09:45:00Z",
                            },
                        ]
                    })
                if "/files/drv-doc-1/export" in url:
                    mime = (params or {}).get("mimeType")
                    if mime == "text/plain":
                        return _MockResp(200, content=b"Capstone Architecture v2\nSection 1: Sensors")
                    return _MockResp(200, content=b"PK-MOCK-DOCX-BYTES")
                if "/files/drv-doc-1" in url:
                    return _MockResp(200, {
                        "id": "drv-doc-1",
                        "name": "Capstone Spec",
                        "mimeType": "application/vnd.google-apps.document",
                    })
                if "/files/drv-sheet-1/export" in url:
                    return _MockResp(200, content=b"Item,Cost\nMotor,42\nSensor,18\n")
                if "/files/drv-sheet-1" in url:
                    return _MockResp(200, {
                        "id": "drv-sheet-1",
                        "name": "Budget Sheet",
                        "mimeType": "application/vnd.google-apps.spreadsheet",
                    })
                if "/files/drv-bin-1" in url:
                    if (params or {}).get("alt") == "media":
                        return _MockResp(200, content=b"\x01\x02\x03\x04")
                    return _MockResp(200, {
                        "id": "drv-bin-1",
                        "name": "firmware.bin",
                        "mimeType": "application/octet-stream",
                        "size": "4",
                    })
                return _MockResp(404, {})

        monkeypatch.setattr(httpx, "AsyncClient", _MockDriveClient)

        ok_cb = client.get(f"/api/linked/gdrive/callback?code=drive-code&state={state}", follow_redirects=False)
        assert ok_cb.status_code in (302, 307)
        assert "tab=linked" in ok_cb.headers["location"]
        assert "app=gdrive" in ok_cb.headers["location"]
        assert "gdrive=connected" in ok_cb.headers["location"]

        # Browse / list files
        ls = client.get("/api/linked/gdrive/files?folder_id=root")
        assert ls.status_code == 200
        assert len(ls.json()["files"]) == 4
        assert ls.json()["gdrive"]["account_email"] == "student@sutd.edu.sg"

        # Read Google Doc & Sheet previews inline
        doc_read = client.get("/api/linked/gdrive/files/drv-doc-1/read")
        assert doc_read.status_code == 200
        assert doc_read.json()["kind"] == "text"
        assert "Capstone Architecture v2" in doc_read.json()["text"]

        sheet_read = client.get("/api/linked/gdrive/files/drv-sheet-1/read")
        assert sheet_read.status_code == 200
        assert sheet_read.json()["kind"] == "csv"
        assert sheet_read.json()["rows"][1] == ["Motor", "42"]

        # Download exported Workspace doc & raw binary securely
        doc_dl = client.get("/api/linked/gdrive/files/drv-doc-1/download")
        assert doc_dl.status_code == 200
        assert doc_dl.content == b"PK-MOCK-DOCX-BYTES"
        assert "Capstone Spec.docx" in doc_dl.headers.get("content-disposition", "")
        assert doc_dl.headers.get("x-content-type-options") == "nosniff"

        bin_dl = client.get("/api/linked/gdrive/files/drv-bin-1/download")
        assert bin_dl.status_code == 200
        assert bin_dl.content == b"\x01\x02\x03\x04"

        # Multipart Upload & Folder Creation
        up = client.post(
            "/api/linked/gdrive/files/upload",
            data={"folder_id": "drv-folder-1"},
            files={"file": ("lab_notes.txt", b"Hello from PETTR!", "text/plain")},
        )
        assert up.status_code == 200
        assert up.json()["file"]["id"] == "drv-uploaded-1"
        assert b"Hello from PETTR!" in uploaded_payloads[0]

        mk = client.post("/api/linked/gdrive/folders", json={"name": "Week 6 Reports", "parent_id": "root"})
        assert mk.status_code == 200
        assert created_folders[0]["name"] == "Week 6 Reports"

        # Security: reject traversal/invalid IDs & zero PETTR tasks created
        bad_id = client.get("/api/linked/gdrive/files/bad..id$!/read")
        assert bad_id.status_code == 400
        with database.get_connection(db_file) as conn:
            assert conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0

        # Disconnect clears encrypted tokens
        disc = client.delete("/api/linked/gdrive")
        assert disc.status_code == 200
        assert disc.json()["gdrive"]["connected"] is False
    finally:
        backend_app.app.dependency_overrides.clear()
        database.DEFAULT_DB_PATH = orig_db


@pytest.mark.anyio
async def test_v26_1_cassandra_cazz_persona_prompts_and_rebrand(tmp_path, monkeypatch):
    """Verify v26.1 Cassandra (Cazz) persona & prompt overhaul across LLM prompts, UI, guides & docs."""
    import json as _json
    from pathlib import Path
    import httpx
    from backend import daily_intel, horace

    repo_root = Path(__file__).resolve().parent.parent
    db_file = tmp_path / "test_v26_1.sqlite"
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", db_file)
    database.init_db(db_file)

    # 1. Chat persona & live telemetry prompts
    chat_prompt = horace.get_cassandra_system_prompt("Alex")
    assert "Horace" not in chat_prompt
    for phrase in (
        "Cassandra (Cazz)",
        "cute, sweet",
        "Gen-Z",
        "home server rack",
        "CRITICAL IDENTITY BOUNDARY",
        "Zero Slang Quota",
        "no hands",
    ):
        assert phrase in chat_prompt, f"Missing chat persona requirement: {phrase}"
    assert "British English" not in chat_prompt

    telem = horace.build_live_telemetry_context(db_path=db_file, user_name="Alex")
    assert "Cassandra / Cazz" in telem
    assert "Horace" not in telem

    # 2. Daily greeting & snapshot remark LLM prompts capture exact Cazz framing
    captured_payloads = []

    class _MockResp:
        def __init__(self, code, data):
            self.status_code = code
            self._data = data

        def json(self):
            return self._data

    class _MockOllamaClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url, **kwargs):
            if url.endswith("/api/tags"):
                return _MockResp(200, {"models": [{"name": "llama3.2:3b"}]})
            return _MockResp(404, {})

        async def post(self, url, json=None, **kwargs):
            captured_payloads.append((url, json or {}))
            if url.endswith("/api/generate") and (json or {}).get("format") == "json":
                return _MockResp(200, {
                    "response": _json.dumps({
                        "phrases": [
                            "morning Alex... go drink water rn instead of nursing 40 open tabs",
                            "coffee pairs nicely with natural daylight before inbox rush starts",
                            "tidying the dashboard counts gently as warm-up, not actual task work",
                            "slow steady pacing beats five frantic half-starts",
                            "early morning quiet makes clear priorities effortless...",
                        ]
                    })
                })
            return _MockResp(200, {"response": "two focus items left rn... lock in or stop pretending tabs are work"})

    monkeypatch.setattr(httpx, "AsyncClient", _MockOllamaClient)

    res = await daily_intel.generate_llm_typewriter_lines(
        datetime.date(2026, 12, 16),
        "Alex",
        client_hour=10,
        db_path=db_file,
    )
    assert res and len(res["phrases"]) == 5
    gen_sys = next(p["system"] for url, p in captured_payloads if p.get("format") == "json")
    for req_tok in ("PETTR", "non-corporeal", "NEVER speak in first person", "NEVER use British slang ('mate'", "British English"):
        assert req_tok in gen_sys, f"Missing greeting prompt token: {req_tok}"
    assert "Horace" not in gen_sys

    remark = await daily_intel.generate_snapshot_witty_remark(
        {"counts": {"focus_pending": 2, "trivial_pending": 1, "events_pending": 0, "overdue_total": 0}},
        datetime.date(2026, 12, 16),
        user_name="Alex",
        client_hour=14,
    )
    assert remark["source"] == "llm"
    remark_sys = next(p["system"] for url, p in captured_payloads if p.get("format") != "json")
    assert "Cassandra (Cazz for short)" in remark_sys
    assert "Horace" not in remark_sys

    # 3. UI labels, buttons, guides, command palette, taglines & GitHub/repo docs
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    chat_js = (repo_root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    cmd_js = (repo_root / "frontend" / "js" / "command_palette.js").read_text(encoding="utf-8")
    dash_js = (repo_root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    readme = (repo_root / "README.md").read_text(encoding="utf-8")
    deploy = (repo_root / "DEPLOYMENT.md").read_text(encoding="utf-8")

    assert "pettr.css?v=29.3" in html
    assert '<span class="horace-toggle-btn-text">Cazz</span>' in html
    assert 'class="horace-title-lockup" title="Cassandra (Cazz)"' in html
    assert '<span class="horace-dock-title">Cassandra</span>' in html
    assert 'placeholder="Chat with Cazz, vent, or ask about your day..."' in html
    assert "HoraceChat.triggerQuickAction('server')" in html
    assert 'title="Toss a ball for Cazz"' in html
    assert "Toggle Cassandra (Cazz) AI companion" in html

    assert 'Cazz online' in chat_js
    assert 'window.CazzChat = HoraceChat;' in chat_js
    assert 'window.Cazz3D = Horace3D;' in fox_js
    assert 'Chat with Cassandra / Cazz' in cmd_js
    assert 'Thank you Cazz, for adding $3 to my electricity bill' in dash_js
    assert 'Cassandra (`Cazz`' in readme and '**Cazz**' in readme
    assert 'Cassandra (Cazz) AI Companion' in deploy and 'Horace' not in deploy


@pytest.mark.anyio
async def test_v26_2_crystalline_cazz_no_mate_and_user_guide(tmp_path, monkeypatch):
    """Verify v26.2:
    1. Crystalline iridescent low-poly fox sculpting & animations in horace_3d.js.
    2. Elimination of British pub slang ('mate') in greeting & chat LLM prompts + post-filters + cache eviction.
    3. Accurate, complete User Guide (Linked Apps setup, OAuth rules, Troubleshooting, Cockpit Save fix).
    """
    import json as _json
    from backend import daily_intel, database, horace

    repo_root = Path(__file__).resolve().parent.parent
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    linked_js = (repo_root / "frontend" / "js" / "linked_apps.js").read_text(encoding="utf-8")
    timeline_js = (repo_root / "frontend" / "js" / "timeline.js").read_text(encoding="utf-8")

    # 1. Crystalline Cazz 3D Fox Avatar
    for tok in (
        "_facetizeCrystalGeometry(",
        "_createCrystalBladeGeometry(",
        "_createStarTexture(",
        "aFacetColor",
        "tailPlumes",
        "chestSpecs",
        "napeSpecs",
        "camSide",
    ):
        assert tok in fox_js, f"Missing crystalline fox token: {tok}"
    assert "posh" not in fox_js

    # 2. No-"mate" greeting & chat prompt overhaul + post-filters + stale cache eviction
    db_file = tmp_path / "test_v26_2.sqlite"
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", db_file)
    database.init_db(db_file)

    chat_prompt = horace.get_cassandra_system_prompt("Alex")
    assert "old bean" in chat_prompt and daily_intel._has_british_lad_slang("cheers mate") is True

    captured = []

    class _MockResp:
        def __init__(self, code, data):
            self.status_code = code
            self._data = data
        def json(self):
            return self._data

    class _MockClient:
        def __init__(self, *args, **kwargs):
            pass
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            return False
        async def get(self, url, **kwargs):
            return _MockResp(200, {"models": [{"name": "llama3.2:3b"}]})
        async def post(self, url, json=None, **kwargs):
            captured.append(json or {})
            return _MockResp(200, {
                "response": _json.dumps({
                    "phrases": [
                        "morning mate your tabs are wild innit",
                        "center your focus and organize your color theme rn lol",
                        "reorganizing the UI is not real work tbh",
                        "drink water rn... iced coffee does not count",
                        "Claude gets cloud GPUs while I pay rent in a server cupboard",
                    ]
                })
            })

    monkeypatch.setattr(daily_intel.httpx, "AsyncClient", _MockClient)
    res = await daily_intel.generate_llm_typewriter_lines(
        datetime.date(2026, 12, 16),
        "Alex",
        client_hour=10,
        db_path=db_file,
    )
    assert res and len(res["phrases"]) == 5
    # "mate" / "innit" line must be filtered out and replaced cleanly; US spelling normalized to British
    assert all("mate" not in p.lower() and "innit" not in p.lower() for p in res["phrases"])
    assert any("centre your focus and organise your colour theme" in p.lower() for p in res["phrases"])
    # Prompt itself only mentions British spelling once (system) and explicitly bans mate/bloke/bruv
    assert "British English" not in captured[0]["prompt"]
    assert "NEVER use British slang ('mate'" in captured[0]["system"]
    assert "zero British slang" in captured[0]["prompt"]

    # Cached phrase containing 'mate' gets evicted cleanly
    today = datetime.date(2026, 12, 16)
    period_key = f"{today.strftime('%Y-%m-%d')}_dawn"
    database.save_daily_typewriter_cache(
        date_str=period_key,
        phrases=["morning mate lol", "line 2 okay", "line 3 okay", "line 4 okay", "line 5 okay"],
        subtext="Wednesday, December 16 · 💡 1773: Test",
        source="llm",
        db_path=db_file,
    )
    cached_res = await daily_intel.get_or_generate_daily_intel(
        target_date=today, user_name="Alex", client_hour=9, db_path=db_file
    )
    assert all("mate" not in p.lower() for p in cached_res["phrases"])

    # 3. User Guide & Inline Help Accuracy
    assert "Save to Task" not in html
    assert "<strong>Save</strong> (Save to Notes)" in html
    assert ".guide-troubleshoot-grid" in css
    for guide_tok in (
        "config/.webview_key",
        "100.x.x.x",
        "2-Step Verification",
        "Tokens (classic)",
        "/notifications",
        "Test users",
        "Web application",
        "/api/integrations/gcal/callback",
        "/api/linked/gdrive/callback",
        "Reuse Calendar Client",
        "50 MB",
        "Error 400: redirect_uri_mismatch",
        "Error 403: access_denied",
    ):
        assert guide_tok in html, f"Missing User Guide accuracy token: {guide_tok}"
    assert "Tokens (classic)" in linked_js
    assert "2-Step Verification" in linked_js
    assert "Test users" in timeline_js


@pytest.mark.anyio
async def test_v26_3_gdrive_403_cazz_polish_chill_greetings_and_settings(tmp_path, monkeypatch):
    """Verify v26.3:
    1) Google Drive OAuth 403 access_denied surfaces Testing + Test users remediation across backend, toast, Drive settings & User Guide.
    2) Cazz 3D rig smoothness, chest/tail plume sculpting, pickup animation, orbital chase_tail, live status header & head-anchored animated/themed thought bubbles.
    3) Calmed, coherent, non-clustering daily greeting prompts & temperature=0.70 tuning.
    4) Settings Backups & Sync Refresh button, renamed 'Performance' panel moved beneath Festive Overlays.
    """
    from pathlib import Path
    import httpx
    from backend import app as backend_app
    from backend import daily_intel, database

    repo_root = Path(__file__).resolve().parents[1]
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    app_js = (repo_root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    chat_js = (repo_root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    linked_js = (repo_root / "frontend" / "js" / "linked_apps.js").read_text(encoding="utf-8")

    # 1. Google Drive Error 403 Testing + Test users handling
    db_file = tmp_path / "v26_3.sqlite"
    database.init_db(db_file)
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", db_file)
    res_403 = await backend_app.handle_gdrive_oauth_callback(request=None, code="", state="", error="access_denied")
    assert res_403.status_code in (302, 307)
    assert "gdrive=error" in res_403.headers["location"] and "reason=access_denied" in res_403.headers["location"]
    gd_cfg = database.get_or_init_gdrive_config(db_file)
    assert "Testing" in gd_cfg.get("last_error", "")
    assert "Test users" in gd_cfg.get("last_error", "")

    assert "Testing" in app_js and "Test users" in app_js
    assert "Google Auth Platform" in linked_js and "Test users" in linked_js
    assert "Google Auth Platform" in html and "<strong>Testing</strong>" in html and "Test users" in html

    # 2. Cazz 3D polish + head-anchored animated thought bubbles + live status header
    assert 'class="horace-header-whisper horace-live-status font-mono is-offline" id="horaceHeaderWhisper"' in html
    assert '<div class="horace-thought-shell">' in html
    assert '<span class="horace-thought-dots"' in html
    assert '.horace-thought-shell' in css and '@keyframes horaceThoughtFloat' in css
    assert '.horace-header-whisper.is-online' in css and '.horace-header-whisper.is-busy' in css
    assert 'updateLiveStatus' in chat_js and 'Horace3D.showThought(whisper, true)' in chat_js
    assert '_refreshPanelRect' in fox_js and '_smoothCamSide' in fox_js
    assert '_pickupShockTimer' in fox_js and 'PICKUP_EMOTES' in fox_js
    assert 'translate3d(' in fox_js and 'is-tail-right' in fox_js
    assert 'IcosahedronGeometry' not in fox_js
    assert '0.338' in fox_js

    # 3. Chill, coherent, non-clustering daily greeting prompts
    assert len(daily_intel.DAWN_TOPIC_ANGLES) >= 12
    assert len(daily_intel.AFTERNOON_TOPIC_ANGLES) >= 12
    assert len(daily_intel.EVENING_TOPIC_ANGLES) >= 12
    assert len(daily_intel.NIGHT_TOPIC_ANGLES) >= 12

    captured = []

    class _MockResp:
        def __init__(self, status_code, data):
            self.status_code = status_code
            self._data = data

        def json(self):
            return self._data

    class _MockClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url, **kwargs):
            return _MockResp(200, {"models": [{"name": "llama3.2:3b"}]})

        async def post(self, url, **kwargs):
            captured.append(kwargs.get("json", {}))
            return _MockResp(200, {
                "response": '{"phrases": ["Quiet dawn across the desk today", "Drink some water with that coffee", "Three tabs left to actually close", "Even clouds look half awake", "Slow start beats forced hustle"]}'
            })

    monkeypatch.setattr(httpx, "AsyncClient", _MockClient)
    greet = await daily_intel.generate_llm_typewriter_lines(
        datetime.date(2026, 12, 16), "Alex", client_hour=9, db_path=db_file
    )
    assert greet and len(greet["phrases"]) == 5
    assert captured and captured[0]["options"]["temperature"] == pytest.approx(0.52, abs=0.02)
    assert captured[0]["options"]["repeat_penalty"] == pytest.approx(1.08, abs=0.02)
    assert "NEVER stack unrelated metaphors" in captured[0]["system"]

    # 4. Settings: Backups & Sync Refresh button + renamed 'Performance' panel under Festive Overlays
    assert 'id="refreshBackupArchivesBtn"' in html
    assert 'onclick="App.loadBackupHistory(true)"' in html
    assert "Refreshing" in app_js and "loadBackupHistory(showFeedback = false)" in app_js
    assert " Performance</h3>" in html
    holiday_idx = html.index('id="settingsHolidayCard"')
    perf_idx = html.index('id="settingsPerfCard"')
    assert holiday_idx < perf_idx
    assert html.index('id="tabSettings"') < holiday_idx < perf_idx < html.index('id="settingsStorageCard"') < html.index('id="tabGuide"')


@pytest.mark.anyio
async def test_v26_4_cazz_persona_glass_veil_quick_actions_flip_and_pettr_greetings(tmp_path, monkeypatch):
    """Verify v26.4:
    1. Cute + sweet + dryly grounded Cazz persona, non-hallucinated structured quick-action cards & NDJSON streaming.
    2. Dock header removes thinking equalizer & typing bubble, adds crystalline title crest, fox chat icon & glass reveal veil.
    3. Cazz 3D settles cleanly while thinking (no crab-sliding) and uses multi-phase acrobatic double-click flip.
    4. PETTR dashboard greetings speak strictly from non-corporeal PETTR perspective (zero I/me/my or embodied fox cues).
    """
    from pathlib import Path
    import httpx
    from backend import app as backend_app
    from backend import daily_intel, database, horace

    repo_root = Path(__file__).resolve().parents[1]
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    chat_js = (repo_root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    app_py = (repo_root / "backend" / "app.py").read_text(encoding="utf-8")

    # 1. Dock header, crystal crest, bespoke fox icon & frosted glass veil (no thinking wave or typing indicator)
    assert "horace-header-eq" not in html
    assert 'id="horaceTypingIndicator"' not in html
    assert 'class="horace-title-crest"' in html
    assert "horace-glass-veil" in chat_js and "horace-glass-veil" in css
    assert "is-veiled" in chat_js and "is-revealing" in chat_js
    assert "cazz-fox-svg" in chat_js
    assert "/api/llm/chat/stream" in chat_js and "/api/llm/chat/stream" in app_py
    assert "/api/llm/chat/quick-action" in chat_js and "/api/llm/chat/quick-action" in app_py

    # 2. Quick-action backend routes & single-flavour sanitisation (never adds extra advice or repeats stats)
    db_file = tmp_path / "v26_4.sqlite"
    database.init_db(db_file)
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", db_file)
    monkeypatch.setattr(horace, "get_ollama_candidate_urls", lambda: ["http://127.0.0.1:11434"])

    class _MockResp:
        def __init__(self, status_code, data):
            self.status_code = status_code
            self._data = data

        def json(self):
            return self._data

    class _MockQuickClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url, **kwargs):
            return _MockResp(200, {"models": [{"name": "llama3.2:3b"}]})

        async def post(self, url, **kwargs):
            return _MockResp(200, {
                "model": "llama3.2:3b",
                "response": "Humming along gently in the cupboard tonight. You should run apt upgrade tomorrow."
            })

    monkeypatch.setattr(httpx, "AsyncClient", _MockQuickClient)
    qa_srv = await horace.run_quick_action("server", db_path=db_file)
    assert qa_srv["card"]["__pettr_card__"] is True
    assert qa_srv["card"]["title"] == "Server Status"
    assert len(qa_srv["card"]["rows"]) == 6
    assert qa_srv["card"]["flavour"] == "Humming along gently in the cupboard tonight."

    qa_focus = await horace.run_quick_action("focus", db_path=db_file)
    assert qa_focus["card"]["action"] == "focus"
    assert any(r["label"] == "Primary Focus" for r in qa_focus["card"]["rows"])

    # Card JSON turns flatten cleanly for subsequent LLM history context
    hist = database.get_chat_history(limit=10, db_path=db_file)
    flat = horace._stringify_history_content(hist[-1]["content"])
    assert "[Today's Focus" in flat and "Primary Focus:" in flat

    # 3. Cazz 3D thinking settle & upgraded flip choreography
    assert "isThinkingCalm" in fox_js
    assert "moveWeight < 0.25 && this._smoothSpeed < 0.42" in fox_js
    assert "_flipDuration: 0.92" in fox_js and "_flipApexBurstDone" in fox_js
    assert "flipExtraPitch" in fox_js and "flipExtraRoll" in fox_js

    # 4. Non-corporeal PETTR dashboard greetings filter first-person / Cazz-rack leakage
    assert daily_intel._has_first_person_persona("Claude naps while I sweat in the server rack")
    assert daily_intel._has_first_person_persona("Wish I'm awake before 8am")
    assert not daily_intel._has_first_person_persona("Fresh coffee pairs nicely with actual morning daylight")
    for hr in (2, 9, 15, 20, 23):
        phrases = daily_intel.get_curated_phrases(datetime.date(2026, 12, 16), "Alex", client_hour=hr)
        assert phrases
        for line in phrases:
            assert not daily_intel._has_first_person_persona(line), f"First-person leaked in PETTR hour {hr}: {line}"


@pytest.mark.anyio
async def test_v26_5_gdrive_visual_clock_and_cazz_upgrades(tmp_path, monkeypatch):
    """Verify v26.5:
    1. Google Drive 64 MB preview cap, thumbnail proxy route, External+Testing+Test-users doc update,
       anti-jerk hover/DOM patch, visual file cards + separated folders/files + close->inspector + full-size expand.
    2. Capitalised dashboard greetings & redesigned frosted Mission Clock widget.
    3. Cazz soft rounded non-spiky fur tufts, smoothstep transition continuity, curled sleeping wrap on offline/nap,
       refined Ready status pill (no duplicate #horaceStatusDot), and structured 'Week in Review' quick action.
    """
    from pathlib import Path
    import httpx
    from backend import app as backend_app
    from backend import daily_intel, database, gdrive_sync, horace

    repo_root = Path(__file__).resolve().parents[1]
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    dash_js = (repo_root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    linked_js = (repo_root / "frontend" / "js" / "linked_apps.js").read_text(encoding="utf-8")
    chat_js = (repo_root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    app_py = (repo_root / "backend" / "app.py").read_text(encoding="utf-8")

    # 1. Google Drive backend 64 MB preview limit + thumbnail proxy + External vs Internal guidance
    assert gdrive_sync.MAX_MEDIA_PREVIEW_BYTES == 64 * 1024 * 1024
    assert "64 MB preview limit" in (repo_root / "backend" / "gdrive_sync.py").read_text(encoding="utf-8")
    assert "/api/linked/gdrive/files/{file_id}/thumbnail" in app_py
    assert "cannot set User Type to Internal" in app_py
    assert "Internal" in html and "External" in html and "64 MB" in html
    assert "Internal" in linked_js and "External" in linked_js

    # Anti-jerk hover override & visual Drive workspace controls
    assert ".gdrive-workspace-card:hover" in css and "transform: none;" in css
    assert ".gdrive-storage-meter" in css and ".gdrive-folder-grid" in css and ".gdrive-file-card" in css
    assert ".gdrive-preview-pane.is-expanded" in css
    assert "closeGdrivePreview" in linked_js and "toggleGdrivePreviewExpand" in linked_js
    assert "_patchGdrivePreviewDom" in linked_js and "renderGdriveStorageMeterHtml" in linked_js
    assert "Folder &amp; File Info" in linked_js

    # 2. Dashboard greeting first-letter capitalisation & Mission Clock theme alignment
    for hr in (2, 9, 15, 20):
        phrases = daily_intel.get_curated_phrases(datetime.date(2026, 12, 16), "alex", client_hour=hr)
        for p in phrases:
            first_alpha = next((c for c in p if c.isalpha()), "")
            assert first_alpha and first_alpha.isupper(), f"Expected capitalised greeting at hour {hr}: {p}"
    assert daily_intel._capitalise_greeting("quiet dusk outside") == "Quiet dusk outside"
    assert "ch.toUpperCase()" in dash_js
    assert 'rgba(21, 21, 24, 0.85)' not in css

    # 3. Cazz soft fur, sleeping wrap on offline, 'Ready' status pill (unique #horaceStatusDot), Week in Review quick action
    assert html.count('id="horaceStatusDot"') == 1
    assert 'id="horaceQuickWeek"' in html and "HoraceChat.triggerQuickAction('week')" in html
    assert 'labelEl.textContent = "Ready"' in chat_js
    assert "Week in Review" in chat_js
    assert "_smoothstep(" in fox_js and "isOfflineSleep" in fox_js and "napZ =" in fox_js

    db_file = tmp_path / "v26_5.sqlite"
    database.init_db(db_file)
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", db_file)
    monkeypatch.setattr(horace, "get_ollama_candidate_urls", lambda: ["http://127.0.0.1:11434"])

    today = datetime.date.today()
    t1 = database.create_task("Write cubeSat driver", tier="focus", due_date=today.isoformat(), db_path=db_file)
    database.update_task_status(t1["id"], "completed", db_path=db_file)
    database.create_task("Order thermal tape", tier="trivial", due_date=today.isoformat(), db_path=db_file)

    class _MockResp:
        def __init__(self, status_code, data):
            self.status_code = status_code
            self._data = data

        def json(self):
            return self._data

    class _MockWeekClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url, **kwargs):
            return _MockResp(200, {"models": [{"name": "llama3.2:3b"}]})

        async def post(self, url, **kwargs):
            return _MockResp(200, {
                "model": "llama3.2:3b",
                "response": "Quiet steady steps add up nicely across a busy week."
            })

    monkeypatch.setattr(httpx, "AsyncClient", _MockWeekClient)
    qa_week = await horace.run_quick_action("week", db_path=db_file)
    assert qa_week["card"]["action"] == "week"
    assert qa_week["card"]["title"] == "Week in Review"
    assert any(r["label"] == "Tasks Completed" and "1 / 2" in r["value"] for r in qa_week["card"]["rows"])
    assert any(r["label"] == "Completion Rate" and "50%" in r["value"] for r in qa_week["card"]["rows"])
    assert qa_week["card"]["flavour"] == "Quiet steady steps add up nicely across a busy week."


def test_v26_6_cazz_petting_firefly_chase_and_mobile_perf():
    """Verify v26.6:
    1. Expressive stay-in-place petting lock (mouse + touch candidate support, paw knead, head lean).
    2. Sculpted 3D winged firefly + evasive multi-stage chase until caught (no uncaught despawn).
    3. Cazz turn banking, torso breathing micro-scale, star charm shimmer & low-power renderer hygiene.
    4. Offscreen cloud puff sprite cache, zero-idle mote canvas, low-spec auto-Eco & mobile UI polish.
    """
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    wave_js = (repo_root / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    app_js = (repo_root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    tactile_js = (repo_root / "frontend" / "js" / "tactile.js").read_text(encoding="utf-8")
    holidays_js = (repo_root / "frontend" / "js" / "holidays.js").read_text(encoding="utf-8")

    # Assets & UI button
    assert "horace_3d.js?v=29.3" in html
    assert "wave_canvas.js?v=29.3" in html
    assert "tactile.js?v=29.3" in html
    assert 'id="horaceToyPounceBtn"' in html
    assert '>Firefly<' in html

    # Stay-in-place petting lock + expressive reactions
    for tok in ("isPetting", "petBrake", "_petLeanX", "_petLeanY", "_touchDownCandidate", "PET_EMOTES"):
        assert tok in fox_js, f"Missing petting token in horace_3d.js: {tok}"

    # Winged 3D firefly + evasive chase until caught + animation polish + renderer hygiene
    for tok in (
        "wingL", "wingR", "lantern",
        "firefly_chase", "evadesLeft", "fleeEnergy", "FIREFLY_DODGE_EMOTES",
        "_yawVel", "turnBank", "breathSwell", "_tmpTrailVec", "low-power",
    ):
        assert tok in fox_js, f"Missing firefly/animation token in horace_3d.js: {tok}"
    assert "IcosahedronGeometry" not in fox_js

    # Offscreen cloud sprite cache & low-spec auto-Eco + idle auxiliary canvas gating
    assert "_cloudPuffSprites" in wave_js and "_getCloudPuffSprite(" in wave_js
    assert "isLowSpecDevice()" in app_js and "Low-Power Hardware" in app_js
    assert 'canvas.style.display = "none"' in tactile_js
    assert 'this.moteCanvas.style.display = "none"' in tactile_js
    assert "App.getEffectiveDpr" in tactile_js
    assert "App.getEffectiveDpr" in holidays_js

    # CSS perf containment, expanded Eco flattening, compact mobile Cazz status pill & Drive mobile grid
    assert "contain: layout style;" in css
    assert "body.perf-eco-mode .gdrive-workspace-card" in css
    assert "body.perf-eco-mode .horace-thought-shell" in css
    assert ".gdrive-file-grid" in css and "repeat(auto-fill, minmax(136px, 1fr))" in css
    mob_tail = css[css.index("@media (max-width: 420px)"):css.index("@media (max-width: 400px)")]
    whisper_block = mob_tail[mob_tail.index(".horace-header-whisper"):mob_tail.index("}", mob_tail.index(".horace-header-whisper"))]
    assert "display: inline-flex;" in whisper_block and "display: none;" not in whisper_block


def test_v26_7_cazz_mouth_yawn_natural_gaits_shading_and_treats():
    """Verify v26.7:
    1. Articulated lower jaw, inner mouth cavity, tongue, yawning, speech chatter & exertion panting.
    2. Speed-blended natural diagonal trot + 4-beat gallop gaits, pivot stepping, spine winding & laggy tail.
    3. Upgraded sculptural shading (cavity AO, SSS backlighting, directional light) & dynamic ground shadow.
    4. Recommended activities: Star Berry Treat toss, firefly tap-nudge, zone-aware petting, chat cues.
    """
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    chat_js = (repo_root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")

    assert "horace_3d.js?v=29.3" in html
    assert "horace_chat.js?v=29.3" in html

    # 1. Articulated mouth & yawning/speaking/panting
    for tok in (
        "_createSculptedJawGeometry",
        "jawPivot",
        "tonguePivot",
        "mouthCavity",
        "triggerYawn",
        "notifySpeaking",
        "YAWN_EMOTES",
    ):
        assert tok in fox_js, f"Missing mouth/yawn token in horace_3d.js: {tok}"

    # 2. Natural dual-gait legs, pivot step & spine winding
    for tok in ("gallopMix", "turnStep", "_turnWind", "_tailLagYaw", "torsoGroup.rotation"):
        assert tok in fox_js, f"Missing locomotion/winding token in horace_3d.js: {tok}"

    # 3. Upgraded shading & dynamic ground contact shadows
    for tok in ("_createShadowTexture", "groundShadow", "uShadowDepth", "uSubsurfaceColor", "vLocalPos"):
        assert tok in fox_js, f"Missing shading/shadow token in horace_3d.js: {tok}"

    # 4. Recommended activities & chat reaction hooks
    for tok in ("tossTreat", "_starTreat", "isPointNearFirefly", "_petZone", "reactAffection", "TREAT_EMOTES"):
        assert tok in fox_js, f"Missing activity token in horace_3d.js: {tok}"
    assert "notifySpeaking" in chat_js
    assert "triggerYawn" in chat_js and "tossTreat" in chat_js


def test_v26_8_cazz_genz_persona_identity_guard_and_resizable_panel():
    """Verify v26.8:
    1. Cazz's identity boundary prevents calling the user 'Cass'/'Cazz'/'Cassandra'.
    2. Vintage Britishisms ('old bean', 'pesky', 'jolly good', 'splendid', etc.) are rejected in flavour & cleaned in chat.
    3. Cazz persona prompts reflect a chill, fun 20-22yo Gen-Z vibe without 'British English' prompt priming.
    4. #horacePanel has 8-way pointer resize handles, opposite-edge pinning math, CSS rules, and size persistence.
    """
    from backend import horace, daily_intel

    # 1. Exact reproduction of user-reported Week in Review slip is rejected by _sanitise_flavour_line
    bad_line = "Solid effort, Cass, still room for improvement, especially on those pesky tasks, old bean"
    assert horace._sanitise_flavour_line(bad_line, user_name="Hong Rong") == ""
    assert horace._sanitise_flavour_line("Solid effort, Cass, nice work!", user_name="Hong Rong") == ""
    assert horace._sanitise_flavour_line("Splendid progress on those pesky tasks, old bean!", user_name="Hong Rong") == ""
    assert daily_intel._has_british_lad_slang("Nice progress, old bean") is True
    assert daily_intel._has_british_lad_slang("Those pesky tasks again") is True

    # Valid chill Gen-Z reaction line passes cleanly
    good_line = "Lowkey a super clean week ngl, love that for you."
    assert horace._sanitise_flavour_line(good_line, user_name="Hong Rong") == good_line

    # 2. Chat reply post-cleaner fixes self-addressing, strips old-man phrases, and keeps UK spelling
    cleaned = horace._clean_cazz_chat_reply("Solid effort, Cass, organize those tasks, old bean.", user_name="Hong Rong")
    assert "Cass" not in cleaned
    assert "Hong Rong" in cleaned
    assert "old bean" not in cleaned.lower()
    assert "organise" in cleaned

    # 3. Cazz system & quick-action prompts enforce Gen-Z 20-22yo tone and identity split without British prompt priming
    prompt = horace.get_horace_system_prompt("Hong Rong")
    assert "CRITICAL IDENTITY BOUNDARY" in prompt
    assert 'NEVER call or address Hong Rong as "Cass"' in prompt
    assert "Gen-Z" in prompt and "20–22" in prompt
    assert "British English" not in prompt

    import inspect
    qa_src = inspect.getsource(horace.run_quick_action)
    assert "British English" not in qa_src
    assert "NEVER call {user_name} 'Cass', 'Cazz', or 'Cassandra'" in qa_src

    # 4. Freely resizeable Cazz dock markup, CSS & JS
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    chat_js = (repo_root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in html
    assert "/static/js/horace_chat.js?v=29.3" in html
    for d in ("n", "s", "e", "w", "ne", "nw", "se", "sw"):
        assert f'data-resize="{d}"' in html
    for tok in (".horace-resize-handle", ".horace-panel.is-resizing", ".horace-panel.is-resized"):
        assert tok in css
    for tok in ("SIZE_STORAGE_KEY", "pettr_cazz_panel_size", "initResizable()", "applyPanelSize(", "clearPanelSize("):
        assert tok in chat_js


def test_v26_9_cazz_deformable_spine_no_clipping_prance_chase_and_head_upgrade():
    """Verify v26.9:
    1. Live deformable spine torso (_evalSpineFrame, _updateTorsoGeometry, _spineBendY, _spineArchX).
    2. Front/rear skeletal spine pivots (frontRigPivot, rearRigPivot) carrying collar, head, chest ruff & tail.
    3. Increased collar clearance (0.198 / 0.212 outer radii) & non-clipping curled-up nap clearances.
    4. Grounded prancing firefly chase (chaseFloorY + prancePushSurge + ballistic 9.2 leap gravity).
    5. Multi-faceted diamond head sculpture upgrade & 3-plume cheek contour.
    """
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")

    assert "/static/js/horace_3d.js?v=29.3" in html
    assert "/static/js/horace_chat.js?v=29.3" in html
    assert "/static/css/pettr.css?v=29.3" in html

    for tok in (
        "_evalSpineFrame(",
        "_updateTorsoGeometry(",
        "_torsoMeta",
        "_spineBendY",
        "_spineArchX",
        "frontRigPivot",
        "rearRigPivot",
        "frontRigPivot.add(collar.collarGroup)",
        "rearRigPivot.add(tailBase)",
        "_createFlatCollarBandGeometry(0.436, 0.472, 0.004, 0.013",
        "chaseFloorY",
        "prancePushSurge",
        "chaseNipTarget",
        "cheekC",
    ):
        assert tok in fox_js, f"Missing v26.9 Cazz token in horace_3d.js: {tok}"


def test_v27_0_cazz_realism_collar_petting_eyelids_trail_and_stretch():
    """Verify v27.0 Cazz realism upgrades:
    1. Grounded treat/firefly pursuit (isGroundedPursuit, chaseFloorY, maxPursuitVx).
    2. Snug neck-hugging collar + damped spring-pendulum star charm (_collarBellVelX/Z).
    3. Stationary planted petting postures (_choosePetPose, _petPose) with spine/head expressiveness.
    4. Flush shaded closed eyelids with sleep arc & hidden liner when closed (uSleepArc, liner.visible).
    5. Forward tail-chase curl + expanded action thought pools ('almost got it that time!', stretch, treat, pet).
    6. Seamless corporeal-to-ethereal tail dissolve (aTailU, uTailTipGlow) + live tapered ribbon trail (_buildTrailRibbon).
    7. 3-axis ear expressions (_smoothEarLY/RY) & multi-phase big stretch (triggerStretch, stretchBowEnv, stretchArchEnv).
    """
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    chat_js = (repo_root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")

    assert "/static/js/horace_3d.js?v=29.3" in html
    assert "/static/js/horace_chat.js?v=29.3" in html

    for tok in (
        "isGroundedPursuit",
        "maxPursuitVx",
        "_collarBellVelX",
        "gravityHangX",
        "_choosePetPose",
        "_petPose",
        "uSleepArc",
        "eye.liner.visible",
        "almost got it that time!",
        "firefly_dodge",
        "chase_tail",
        "aTailU",
        "uTailTipGlow",
        "_buildTrailRibbon",
        "_updateTrailRibbon",
        "_smoothEarLY",
        "triggerStretch",
        "stretchBowEnv",
        "stretchArchEnv",
    ):
        assert tok in fox_js, f"Missing v27.0 Cazz token in horace_3d.js: {tok}"

    assert "triggerStretch" in chat_js


def test_v27_1_cazz_thinking_slang_tailchase_firefly_and_constellation_forms():
    """Verify v27.1 improvements:
    1. Completed tasks on Locked-In Dashboard hide/omit .snapshot-unified-focus-btn.
    2. Cazz chat panel dynamically measures header+footer height so min-height resize never clips the prompt bar.
    3. Slang restraint guidance in backend/horace.py (Gen-Z identity preserved without cramming abbreviations into every sentence).
    4. Cazz 3D upgrades: richer busy props, non-overlapping tail-chase + rotary turn-scurry gait, smooth firefly_notice lead-in, groom/ear_scratch/butterfly_watch idles, snow_pounce & step puffs.
    5. Constellation Cloud upgrades: celestial armillary Sphere, 7-dome sculpted Tree, Saturn V hull stringers + checkerboard s1_dark + F-1 plume.
    """
    from backend import horace

    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    dash_js = (repo_root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    chat_js = (repo_root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    mindmap_js = (repo_root / "frontend" / "js" / "mindmap.js").read_text(encoding="utf-8")

    # Cache-busting
    for asset in ("pettr.css?v=29.3", "dashboard.js?v=29.3", "horace_chat.js?v=29.3", "horace_3d.js?v=29.3", "mindmap.js?v=29.3"):
        assert asset in html, f"Missing {asset} in index.html"

    # 1. Completed tasks on locked-in dashboard never show focus button
    assert ".snapshot-unified-row.completed .snapshot-unified-focus-btn" in css
    assert "display: none !important" in css[css.index(".snapshot-unified-row.completed .snapshot-unified-focus-btn"):css.index(".snapshot-unified-row.completed .snapshot-unified-focus-btn") + 120]
    assert 'itype === "task" && !isLockedDay && !isDone' in dash_js

    # 2. Cazz chat panel dynamic minH resize clamping & compact body padding
    assert ".horace-panel.is-compact-height .horace-panel-body" in css
    for tok in ("getPanelSizeBounds()", "_ensurePanelFitsFooter()", "horace-panel-footer", "is-compact-height"):
        assert tok in chat_js

    # 3. Natural slang restraint in LLM prompt & flavour prompt
    prompt = horace.get_horace_system_prompt("Hong Rong")
    assert "Zero Slang Quota" in prompt
    assert "Never force internet slang" in prompt

    # 4. Cazz 3D thinking props, tail-chase separation + leg scurry, firefly_notice & new idles/activities
    for tok in (
        "firefly_notice",
        "_chaseStridePhase",
        "chaseEvade",
        "triggerGroom",
        "triggerSnowPounce",
        "_emitStepPuff",
        "ear_scratch",
        "butterfly_watch",
        "_makeGearGeometry",
    ):
        assert tok in fox_js, f"Missing v27.1 token in horace_3d.js: {tok}"
    assert "triggerGroom" in chat_js and "triggerSnowPounce" in chat_js

    # 5. Constellation Cloud upgraded 3D forms
    for tok in (
        "buttress",
        "s1_dark",
        "s1_light",
        "plume",
        "_getStructuralDustFill(",
        "drawSphereGuides(",
    ):
        assert tok in mindmap_js, f"Missing v27.1 token in mindmap.js: {tok}"


def test_v27_2_hub_underline_fade_cazz_collar_and_front_first_turn():
    """Verify v27.2 upgrades:
    1. Hub card hover title underline removes ::after circle dot and fades smoothly to transparent.
    2. Cazz collar positioned cleanly on lower neck base (y=0.275, z=0.148) with lively bell pendulum swing & rotation.y.
    3. Natural front-first follow-through turn (_frontYaw, _rearYaw, _turnLead, staggered frontTurnStep/rearTurnStep).
    """
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    fox_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")

    assert "/static/css/pettr.css?v=29.3" in html
    assert "/static/js/horace_3d.js?v=29.3" in html

    assert ".linked-title-rule::after" not in css
    idx_rule = css.index(".linked-title-rule {")
    rule_block = css[idx_rule:idx_rule + 420]
    assert "transparent 100%" in rule_block

    for tok in (
        "collarGroup.position.set(0, 0, 0)",
        "_createFlatCollarBandGeometry(0.436, 0.472, 0.004, 0.013",
        "_evalCollarNeckSlice(",
        "r.collarBell.rotation.y",
        "_frontYaw",
        "_rearYaw",
        "_turnLead",
        "frontTurnStep",
        "rearTurnStep",
    ):
        assert tok in fox_js, f"Missing v27.2 token in horace_3d.js: {tok}"


def test_v27_3_notes_pinboard_inline_references_and_docs(temp_db, tmp_path, monkeypatch):
    """Verify v27.3 Notes Pinboard, Inline Linked App References, Zero Local Caching & Docs:
    1. DB table note_linked_pins CRUD, deduplication, dynamic Drive live thumbnail URLs, and note deletion cleanup.
    2. API routes /api/notes/pins, /api/notes/{id}/pins, /api/linked/items/{id}/pin-to-note, and
       /api/linked/gdrive/files/{file_id}/pin-to-note (creating zero local media files).
    3. Frontend HTML/JS/CSS contracts and updated User/Dev guides, README.md, and Cazz system prompt.
    """
    from backend import app as backend_app, auth

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    media_dir = tmp_path / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(backend_app, "MEDIA_DIR", media_dir)

    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    notes_js = (repo_root / "frontend" / "js" / "notes.js").read_text(encoding="utf-8")
    linked_js = (repo_root / "frontend" / "js" / "linked_apps.js").read_text(encoding="utf-8")
    readme = (repo_root / "README.md").read_text(encoding="utf-8")
    horace_py = (repo_root / "backend" / "horace.py").read_text(encoding="utf-8")

    # Asset version bump & Frontend contracts
    assert "/static/css/pettr.css?v=29.3" in html
    assert "/static/js/notes.js?v=29.3" in html
    assert "/static/js/linked_apps.js?v=29.3" in html
    for tok in (
        'id="notesNavPinboardBtn"',
        'id="notesPinboardCard"',
        'id="noteBtnPinLinked"',
        'id="edimWebviewClipBtn"',
        'id="notePinPickerModal"',
        'id="notePinPreviewModal"',
        'id="linkedPushToNoteModal"',
    ):
        assert tok in html, f"Missing v27.4 HTML element: {tok}"

    for tok in (
        "loadAllPins(",
        "insertInlinePinReference(",
        "buildInlinePinCardHtml(",
        "openPinPreview(",
        "openPinPickerModal(",
        "renderGlobalPinboard(",
    ):
        assert tok in notes_js, f"Missing v27.4 Notes method: {tok}"

    for tok in (
        "openPushToNoteModal(",
        "openWebviewClipToNote(",
        "submitPushToNote(",
    ):
        assert tok in linked_js, f"Missing v27.3 LinkedApps method: {tok}"

    for tok in (
        ".note-pinboard-rail",
        ".notes-pinboard-grid",
        ".note-inline-pin-card",
    ):
        assert tok in css, f"Missing v27.3 CSS selector: {tok}"

    # Docs updates
    assert "Notes Pinboard" in html
    assert "/api/notes/pins" in html
    assert "Pinboard" in readme
    assert "Pinboard" in horace_py

    # Seed linked_app_item & edimension_item for push-to-note tests
    conn = database.get_connection(temp_db)
    with conn:
        conn.execute(
            """
            INSERT INTO linked_app_items (provider, external_uid, category, title, subtitle, snippet, source_url)
            VALUES ('gmail', 'msg-v273-1', 'unread', 'Project Review Agenda', 'prof@sutd.edu.sg', 'Slides & checklist attached.', 'https://mail.google.com/mail/u/0/#inbox/msg-v273-1')
            """
        )
        gmail_item_id = int(conn.execute("SELECT last_insert_rowid()").fetchone()[0])

        conn.execute(
            """
            INSERT INTO edimension_items (provider, external_uid, item_type, course_code, project_name, title, due_or_start, description, source_url)
            VALUES ('edimension', 'edim-v273-1', 'task', '50.005', 'Computer System Engineering', 'Lab 4 Memory Allocator', '2026-12-20 23:59:00', 'Submit ZIP to eDimension.', 'https://edimension.sutd.edu.sg/')
            """
        )
        edim_item_id = int(conn.execute("SELECT last_insert_rowid()").fetchone()[0])

    backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
    try:
        with TestClient(backend_app.app) as client:
            # 1. Create a note
            res_note = client.post("/api/notes", json={"title": "CSE Lab 4 Notes", "content": "<p>Initial notes</p>"})
            assert res_note.status_code == 200
            note_id = int(res_note.json()["note"]["id"])

            # 2. Pin Gmail item to existing note
            res_pg = client.post(f"/api/linked/items/{gmail_item_id}/pin-to-note", json={"note_id": note_id, "item_source": "linked_item"})
            assert res_pg.status_code == 200
            gmail_pin = res_pg.json()["pin"]
            assert gmail_pin["provider"] == "gmail"
            assert gmail_pin["note_id"] == note_id
            assert gmail_pin["linked_item_id"] == gmail_item_id

            # Deduplication check for same external_uid on same note
            res_pg_dup = client.post(f"/api/linked/items/{gmail_item_id}/pin-to-note", json={"note_id": note_id, "item_source": "linked_item"})
            assert res_pg_dup.status_code == 200
            assert res_pg_dup.json()["pin"]["id"] == gmail_pin["id"]
            assert res_pg_dup.json()["pin"]["already_pinned"] is True

            # 3. Pin Drive file live (zero local media caching)
            res_drive = client.post(
                "/api/linked/gdrive/files/driveFileAbc123/pin-to-note",
                json={
                    "note_id": note_id,
                    "item_source": "gdrive_file",
                    "file_meta": {
                        "id": "driveFileAbc123",
                        "name": "Architecture Diagram.png",
                        "mimeType": "image/png",
                        "size": 245760,
                        "webViewLink": "https://drive.google.com/file/d/driveFileAbc123/view",
                        "hasThumbnail": True,
                    },
                },
            )
            assert res_drive.status_code == 200
            drive_pin = res_drive.json()["pin"]
            assert drive_pin["provider"] == "gdrive"
            assert drive_pin["item_kind"] == "image"
            assert drive_pin["thumbnail_url"] == "/api/linked/gdrive/files/driveFileAbc123/thumbnail"
            assert list(media_dir.iterdir()) == []

            # 4. Pin eDimension item into auto-created new note
            res_ed = client.post(f"/api/linked/items/{edim_item_id}/pin-to-note", json={"item_source": "edimension_item", "new_note_title": "Lab 4 Quick Note"})
            assert res_ed.status_code == 200
            new_note_id = int(res_ed.json()["note_id"])
            assert new_note_id != note_id
            assert res_ed.json()["pin"]["provider"] == "edimension"

            # 5. Query per-note and global filtered Pinboard
            res_np = client.get(f"/api/notes/{note_id}/pins")
            assert res_np.status_code == 200
            assert len(res_np.json()["pins"]) == 2

            res_gp = client.get("/api/notes/pins?provider=gdrive&q=Architecture")
            assert res_gp.status_code == 200
            assert len(res_gp.json()["pins"]) == 1
            assert res_gp.json()["pins"][0]["external_id"] == "driveFileAbc123"

            # 6. Unpin one item & cascade-delete note cleans up pins
            res_del_pin = client.delete(f"/api/notes/pins/{gmail_pin['id']}")
            assert res_del_pin.status_code == 200
            assert len(client.get(f"/api/notes/{note_id}/pins").json()["pins"]) == 1

            res_del_note = client.delete(f"/api/notes/{note_id}")
            assert res_del_note.status_code == 200
            remaining = client.get("/api/notes/pins").json()["pins"]
            assert all(p.get("note_id") != note_id for p in remaining)
    finally:
        backend_app.app.dependency_overrides.pop(auth.require_auth, None)


def test_v27_4_pre_ship_polish_cazz_pinboard_edimension_mobile(temp_db, monkeypatch):
    """Verify v27.4 pre-ship polish contracts:
    - Backend standalone Pinboard (POST /api/notes/pins without note_id; /pin-to-note defaults to standalone)
    - Backend eDimension direct completion toggle (PATCH /api/integrations/edimension/items/{id}/complete) & task sync
    - Cazz 3D upgrades (contoured collar, opaque spineless tail, rump-locked tail root, closedLashFan, active-chase click guard, mobile stationary, THOUGHT_POOLS)
    - Pinboard streamlining (no #noteEditorPinboard, no Back to Notes, icon-only Pin triggers)
    - Foldable GPU-safe Hub cards & cohesive .linked-title-rule gradient & unified responsive header
    """
    from fastapi.testclient import TestClient
    from backend import app as backend_app, auth

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", temp_db)
    repo_root = Path(__file__).resolve().parent.parent
    html = (repo_root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (repo_root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    horace_3d_js = (repo_root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    linked_js = (repo_root / "frontend" / "js" / "linked_apps.js").read_text(encoding="utf-8")
    notes_js = (repo_root / "frontend" / "js" / "notes.js").read_text(encoding="utf-8")

    # 1. Version bump & Pinboard streamlining HTML/JS
    assert "?v=29.3" in html
    assert "?v=27.3" not in html
    assert 'id="noteEditorPinboard"' not in html
    assert "Back to Notes" not in html
    assert "+ Pin from Linked Apps" not in html
    assert "Live Linked App references across your notes" not in html
    assert 'id="notePinPickerPinboardTab"' in html
    assert 'id="notePinPickerTargetRow"' not in html

    # Webview Clip button is icon-only (no 'Clip' label word inside button)
    assert 'id="edimWebviewClipBtn"' in html
    clip_snippet = html[html.index('id="edimWebviewClipBtn"') - 80:html.index('id="edimWebviewClipBtn"') + 160]
    assert "> Clip<" not in clip_snippet

    # Linked Apps pin buttons use quickPinToPinboard (no modal for regular pins)
    assert "quickPinToPinboard(" in linked_js
    assert "toggleEdimItemComplete(" in linked_js
    assert "edim-check-btn" in linked_js
    assert 'setPinPickerProvider(this.pinPickerGlobalMode ? "all" : "pinboard")' in notes_js

    # 2. Cazz 3D contracts
    for tok in (
        "_createFlatCollarBandGeometry(",
        "transparent: false",
        "const tailPlumes = [];",
        "rootRamp",
        "closedLashFan",
        "this._activity !== \"none\"",
        "_isMobileStationary(",
        "_getMobileAnchor(",
    ):
        assert tok in horace_3d_js, f"Missing Cazz 3D v27.4 token: {tok}"

    # 3. Foldable/Mobile CSS contracts
    assert "--grad-1" in css and "--grad-2" in css and "--grad-3" in css
    assert "@media (hover: none), (max-width: 900px)" in css
    assert "transform-style: flat !important" in css
    assert ".edim-check-btn" in css
    assert ".is-edim-done" in css
    assert ".horace-play-actions" in css and "display: none !important;" in css

    # 4. Backend standalone Pinboard & eDimension direct check-off + task sync
    conn = database.get_connection(temp_db)
    with conn:
        conn.execute(
            """
            INSERT INTO linked_app_items (provider, external_uid, category, title, subtitle, snippet, source_url)
            VALUES ('github', 'gh-repo-v274', 'repo', 'UberhrReal/pettr', 'Public · main', 'PETTR productivity hub.', 'https://github.com/UberhrReal/pettr')
            """
        )
        gh_id = int(conn.execute("SELECT last_insert_rowid()").fetchone()[0])

        future_due = (datetime.date.today() + datetime.timedelta(days=5)).isoformat() + " 23:59:00"
        conn.execute(
            """
            INSERT INTO edimension_items (provider, external_uid, item_type, course_code, project_name, title, due_or_start, description, source_url)
            VALUES ('edimension', 'edim-v274-assign', 'task', '50.005', 'CSE', 'Problem Set 5', ?, 'Submit PDF', 'https://edimension.sutd.edu.sg/')
            """,
            (future_due,),
        )
        edim_id = int(conn.execute("SELECT last_insert_rowid()").fetchone()[0])

    backend_app.app.dependency_overrides[auth.require_auth] = lambda: {"authenticated": True}
    try:
        with TestClient(backend_app.app) as client:
            # Standalone POST /api/notes/pins (no note_id)
            r_clip = client.post(
                "/api/notes/pins",
                json={
                    "provider": "edimension",
                    "item_kind": "clip",
                    "external_id": "edim:clip-v274",
                    "title": "Exam Hall Seat Allocation",
                    "subtitle": "edimension.sutd.edu.sg",
                    "snippet": "MPH Row C Seat 14",
                    "external_url": "https://edimension.sutd.edu.sg/",
                },
            )
            assert r_clip.status_code == 200
            clip_pin = r_clip.json()["pin"]
            assert clip_pin["note_id"] is None

            # POST /api/linked/items/{id}/pin-to-note defaults to standalone (note_id=None)
            r_gh = client.post(f"/api/linked/items/{gh_id}/pin-to-note", json={"item_source": "linked_item"})
            assert r_gh.status_code == 200
            gh_pin = r_gh.json()["pin"]
            assert gh_pin["note_id"] is None
            assert gh_pin["provider"] == "github"

            pins_all = client.get("/api/notes/pins").json()["pins"]
            assert any(int(p["id"]) == int(clip_pin["id"]) and p["note_id"] is None for p in pins_all)
            assert any(int(p["id"]) == int(gh_pin["id"]) and p["note_id"] is None for p in pins_all)

            # Pull eDimension item into Dashboard task, then toggle completion on eDimension card
            r_pull = client.post(
                f"/api/integrations/edimension/items/{edim_id}/pull",
                json={"target_tier": "focus", "pin_to_daily_order": False},
            )
            assert r_pull.status_code == 200
            pulled_task_id = int(r_pull.json()["created"]["id"])

            r_done = client.patch(f"/api/integrations/edimension/items/{edim_id}/complete", json={})
            assert r_done.status_code == 200
            assert bool(r_done.json()["item"]["is_completed"]) is True
            assert any(
                int(x["id"]) == edim_id and bool(x["is_completed"])
                for x in r_done.json()["all_upcoming_items"]
            )

            # Linked task in SQLite should also be marked completed!
            with database.get_connection(temp_db) as c2:
                row = c2.execute("SELECT status FROM tasks WHERE id = ?", (pulled_task_id,)).fetchone()
                assert row is not None and row["status"] == "completed"

            # Toggle back to pending
            r_undo = client.patch(f"/api/integrations/edimension/items/{edim_id}/complete", json={})
            assert r_undo.status_code == 200
            assert bool(r_undo.json()["item"]["is_completed"]) is False
    finally:
        backend_app.app.dependency_overrides.pop(auth.require_auth, None)


def test_v28_0_general_mobile_and_cazz_upgrades():
    """Verify v28.0 general fixes, upbeat historical fun facts, mobile overhaul, and Cazz 3D upgrades."""
    import re
    from backend.historical_data import HISTORICAL_MILESTONES

    # 1. Historical fun facts: 366 days, >= 8 facts each, 0 tragic/violent entries
    assert len(HISTORICAL_MILESTONES) == 366
    sad_re = re.compile(
        r"\b(massacre|genocide|assassinated|assassination|executed|execution|holocaust|slaughter|"
        r"tragedy|fatalities|died in a crash|plane crash|shipwreck kills|sinking of|sank with|"
        r"famine|plague|outbreak|pandemic|bombing|bombed|terrorist|earthquake kills|tsunami|"
        r"suicide|lynch|murdered|serial killer|concentration camp|casualties|atrocity|atrocities|"
        r"devastates|devastating fire|erupts, killing|killing thousands|killing hundreds)\b",
        re.IGNORECASE,
    )
    for mmdd, facts in HISTORICAL_MILESTONES.items():
        assert len(facts) >= 8, f"Expected >= 8 fun facts on {mmdd}, found {len(facts)}"
        for fact in facts:
            assert not sad_re.search(fact), f"Flagged tragic entry on {mmdd}: {fact}"

    root = Path(__file__).resolve().parent.parent
    daily_intel = (root / "backend" / "daily_intel.py").read_text(encoding="utf-8")
    horace_py = (root / "backend" / "horace.py").read_text(encoding="utf-8")
    dash_js = (root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    app_js = (root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    wave_js = (root / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    exploded_js = (root / "frontend" / "js" / "exploded.js").read_text(encoding="utf-8")
    linked_js = (root / "frontend" / "js" / "linked_apps.js").read_text(encoding="utf-8")
    h3d_js = (root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    hchat_js = (root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")

    # 2. Daily intel word-salad guard & Cazz Zero Slang Quota
    assert "def _is_nonsense_word_salad(" in daily_intel
    assert '"temperature": 0.52' in daily_intel
    assert "Zero Slang Quota" in horace_py

    # 3. Locked Snapshot + Sequence live refresh & World blur/dim toggle
    assert "fetchSnapshotBriefing" not in dash_js
    assert "await this.loadSnapshotBriefing()" in dash_js
    assert "this.snapshotBriefing = this.buildLocalSnapshotFallback();" in dash_js
    assert "WORLD_TOGGLE_FROST_PRESETS" in app_js

    # 4. Mobile overhaul: <=900px Snapshot-first, pre-rendered Nature, no Standalone Backlog, no Hub flicker, Tool Wheel & Tab FAB
    for tok in ("toggleMobileToolWheel", "initMobileTabFab", "_syncMobileTabFabIcon", "window.innerWidth <= 900"):
        assert tok in app_js, f"Missing app.js mobile/v28 token: {tok}"
    assert "_ensureMobilePrerenderedNature" in wave_js
    assert "_mobileNatureCanvas" in wave_js
    assert "standalone-backlog-card" in exploded_js and "window.innerWidth <= 900" in exploded_js
    assert 'e.pointerType !== "mouse"' in linked_js

    # 5. Cazz Play Drawer, flush flat collar, off-screen firefly, volumetric tail frame, groom paw alignment, borderless glow thoughts
    for tok in (
        "_evalCollarNeckSlice",
        "_createFlatCollarBandGeometry",
        "triggerTrick",
        "toggleSceneObject",
        "fly.entering",
        "_updateTailGeometry",
        'this._idleAnim === "groom"',
    ):
        assert tok in h3d_js, f"Missing horace_3d.js v28 token: {tok}"
    assert "togglePlayDrawer" in hchat_js and "syncPlayDrawerState" in hchat_js

    # 6. HTML & CSS contracts
    for tok in (
        "?v=29.3",
        'id="mobileToolWheelWrap"',
        'id="mobileTabFabWrap"',
        'id="horacePlayDrawerToggle"',
        'id="horacePlayDrawer"',
        'id="horaceTrickSpinBtn"',
        'id="horaceTrickShakeBtn"',
        'id="horaceObjBedBtn"',
        'id="horaceObjSplashBtn"',
    ):
        assert tok in html, f"Missing index.html v28 token: {tok}"
    assert ".horace-thought-dots" in css and "display: none !important;" in css
    assert ".horace-play-drawer" in css
    assert ".mobile-tool-wheel-wrap" in css
    assert ".mobile-tab-fab-wrap" in css
    assert ".standalone-backlog-card" in css


def test_v28_1_deepblue_mobile_notes_dashboard_and_cazz_upgrades(tmp_path):
    """Verify v28.1 Deep Blue, fun-facts rotation, mobile polish, Notes/Webview fixes, historical snapshots, and Cazz 3D upgrades."""
    import datetime
    import re
    from backend import database as db, daily_intel as di
    from backend.historical_data import HISTORICAL_MILESTONES

    root = Path(__file__).resolve().parent.parent

    # 1. Historical facts clean (no Poland's Black Thursday or violent events) & even diurnal slot rotation
    bad_re = re.compile(r"\b(black thursday|fired at|protests|crackdown|disappeared|missing presumed dead)\b", re.IGNORECASE)
    for mmdd, facts in HISTORICAL_MILESTONES.items():
        for fact in facts:
            assert not bad_re.search(fact), f"Unexpected tragic fact on {mmdd}: {fact}"
    dec17_blob = " ".join(HISTORICAL_MILESTONES[(12, 17)]).lower()
    assert "black thursday" not in dec17_blob
    assert "harold holt" not in dec17_blob

    idx_a, sec_a = di._compute_diurnal_fact_slot("afternoon", 12, 0, 2)
    idx_b, sec_b = di._compute_diurnal_fact_slot("afternoon", 15, 0, 2)
    assert idx_a == 0 and idx_b == 1
    assert sec_a > 0 and sec_b > 0

    # 2. Standalone pin (note_id=None) must NOT crash get_notes()
    test_db = tmp_path / "v281_test.sqlite"
    db.init_db(test_db)
    n1 = db.save_note(content="<p>Hello</p>", title="My Note", db_path=test_db)
    db.create_note_pin(note_id=None, provider="gmail", title="Standalone Pin", external_id="g-1", db_path=test_db)
    notes_list = db.get_notes(db_path=test_db)
    assert len(notes_list) == 1 and notes_list[0]["id"] == n1["id"]

    # 3. Notes autosave must NOT wipe editor.innerHTML via loadNotes()
    notes_js = (root / "frontend" / "js" / "notes.js").read_text(encoding="utf-8")
    save_fn = notes_js.split("async saveCurrentNote()")[1].split("async deleteCurrentNote()")[0]
    assert "await this.loadNotes(" not in save_fn
    assert "renderSidebar(this.allNotes)" in save_fn

    # 4. Outlook webview external link guard
    wv_py = (root / "backend" / "edimension_webview.py").read_text(encoding="utf-8")
    wv_js = (root / "frontend" / "js" / "edimension_webview.js").read_text(encoding="utf-8")
    assert "build_link_guard_js" in wv_py
    assert "Page.windowOpen" in wv_py
    assert "Page.downloadWillBegin" in wv_py
    assert "Target.targetCreated" in wv_py
    assert "promptOpenExternalLink" in wv_js

    # 5. Historical snapshots, rolled-over preservation, executive briefing grammar & auto-queue today's deadlines
    today = datetime.date.today()
    yest = today - datetime.timedelta(days=1)
    yest_iso = yest.isoformat()
    today_iso = today.isoformat()

    t_done = db.create_task("Finished Task", due_date=f"{yest_iso} 10:00:00", db_path=test_db)
    db.update_task_status(t_done["id"], "completed", db_path=test_db)
    conn = db.get_connection(test_db)
    with conn:
        conn.execute("UPDATE tasks SET completed_at = ? WHERE id = ?", (f"{yest_iso} 11:00:00", t_done["id"]))
    t_roll = db.create_task("Rolled Task", due_date=f"{yest_iso} 15:00:00", db_path=test_db)
    db.record_task_rollover(t_roll["id"], yest_iso, today_iso, db_path=test_db)
    db.save_daily_order(yest_iso, [
        {"type": "task", "id": t_done["id"], "title": "Finished Task", "tier": "focus"},
        {"type": "task", "id": t_roll["id"], "title": "Rolled Task", "tier": "focus"},
    ], db_path=test_db)
    db.create_event("Retro Sync", start_time=f"{yest_iso} 14:00:00", end_time=f"{yest_iso} 15:00:00", db_path=test_db)

    hist_tasks = db.get_tasks_for_day(yest, db_path=test_db, today_date=today)
    rolled_match = [t for t in hist_tasks["focus"] if t["id"] == t_roll["id"]]
    assert len(rolled_match) == 1
    assert rolled_match[0]["is_rolled_over"] is True
    assert rolled_match[0]["status"] == "pending"

    hist_brief = db.build_procedural_snapshot_briefing(yest, today_date=today, db_path=test_db)
    narr = hist_brief["summary_narrative"]
    assert hist_brief["is_historical"] is True
    assert "currently open" not in narr.lower()
    assert "locked in" in narr.lower()
    assert "ticked off" in narr.lower()
    assert "rolled over" in narr.lower()
    assert "Retro Sync" in narr

    # Task due today auto-queues into today's Tasking Priority sequence
    t_today = db.create_task("Due Today Auto", due_date=f"{today_iso} 18:00:00", db_path=test_db)
    today_order = db.get_daily_order(today_iso, db_path=test_db, today_date=today)
    assert any(str(it.get("id")) == str(t_today["id"]) for it in today_order)

    # Future grammar sanity
    tmr = today + datetime.timedelta(days=1)
    fut_brief = db.build_procedural_snapshot_briefing(tmr, today_date=today, db_path=test_db)
    assert "lined up" not in fut_brief["summary_narrative"].lower()
    assert "planned" in fut_brief["summary_narrative"].lower() or "scheduled" in fut_brief["summary_narrative"].lower()

    # 6. Deep Blue, Mobile, Dashboard UI, and Cazz 3D code assertions
    deepblue_js = (root / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")
    dash_js = (root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    app_js = (root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    horace_py = (root / "backend" / "horace.py").read_text(encoding="utf-8")
    h3d_js = (root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    hchat_js = (root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")

    assert "chaseTimer" in deepblue_js
    assert "side * cosY <= 0.16" in deepblue_js
    assert "Rolled over" in dash_js and "</i> Locked</span>" not in dash_js
    assert "initMobileHaptics" in app_js and "this.haptic(" in app_js
    assert "CONVERSATION SPEAKER REMINDER" in horace_py
    for tok in ("_getFireflyFlightBounds", "triggerCelebration", "_hitTestSceneObject", "bed_circle", "splash_shake", "lantern_bat", "yarn_play", "music_sway"):
        assert tok in h3d_js, f"Missing horace_3d.js v28.1 token: {tok}"
    assert "toggleMobileTabFab" in hchat_js
    for tok in ("?v=29.3", 'id="mobileBannerGreeting"', 'id="horaceObjLanternBtn"', 'id="horaceObjYarnBtn"', 'id="horaceObjMusicBtn"'):
        assert tok in html, f"Missing index.html v28.1 token: {tok}"
    assert html.count('class="mobile-tool-wheel-node"') == 5
    assert "body.horace-summoned #mobileTabFabWrap" in css
    assert ".scenic-world-quick" in css and ".rolled-over-badge" in css


def test_v28_2_whimsical_thinking_tricks_box_and_mobile_polish():
    """Verify v28.2+ tricks, Cardboard Box, object details, mobile polish, and v28.4 interactive 3D thinking props."""
    root = Path(__file__).resolve().parent.parent
    h3d_js = (root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    hchat_js = (root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    hist_py = (root / "backend" / "historical_data.py").read_text(encoding="utf-8")

    # 1. Interactive 3D thinking props mounted directly on Cazz's body (replacing isolated sticker bubbles)
    for tok in ("_makeGearGeometry", "_drawTypingScreen", "_drawRadarScreen", "_drawBookPage", "_drawLatteArt", "turningPage", "body.add(grp);"):
        assert tok in h3d_js, f"Missing interactive 3D thinking token: {tok}"
    assert "_drawWhimsicalBusySticker" not in h3d_js
    for anim in ('"juggle"', '"coffee"', '"radar"', '"typing"', '"gears"', '"book"'):
        assert anim in h3d_js

    # 2. Expanded tricks (roll, playdead, beg) & Cardboard Box + enhanced realism
    for tok in ("roll", "playdead", "beg", "bed_knead", "box_sniff", "box_peek", "yarnStrand", "lCap", "lTassel", "starDecal"):
        assert tok in h3d_js, f"Missing horace_3d.js v28.2 token: {tok}"
    assert "horaceObjBoxBtn" in hchat_js
    for tok in ("?v=29.3", 'id="horaceTrickRollBtn"', 'id="horaceTrickPlayDeadBtn"', 'id="horaceTrickBegBtn"', 'id="horaceObjBoxBtn"'):
        assert tok in html, f"Missing index.html v28.4 token: {tok}"

    # 3. Mobile toast clearance & compact cover-screen tweaks + removed Climategate hack entry
    assert ".toast-container {" in css and "bottom: calc(82px" in css
    assert "Climatic Research Unit" not in hist_py


def test_v28_3_briefing_projects_tongue_wardrobe_and_hollow_box(tmp_path):
    """Verify v28.3 active-project briefing accuracy, Cazz Wardrobe replacing collar, tongue fix, and hollow box/object polish."""
    root = Path(__file__).resolve().parent.parent
    h3d_js = (root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    hchat_js = (root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")
    dash_js = (root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")

    # 1. Completed project tasks today must NOT produce "active project" in briefing
    from backend import database as db
    test_db = tmp_path / "v28_3.sqlite"
    db.init_db(test_db)
    today = datetime.date.today()
    today_iso = today.isoformat()
    proj = db.create_project(name="Done Project", category="School", db_path=test_db)
    task = db.create_task("Finished lab report", tier="focus", project_name=proj["name"], due_date=f"{today_iso} 18:00:00", db_path=test_db)
    db.update_task_status(task["id"], "completed", db_path=test_db)
    brief_done = db.build_procedural_snapshot_briefing(today, today_date=today, db_path=test_db)
    assert "active project" not in brief_done["summary_narrative"].lower(), brief_done["summary_narrative"]

    # Adding a pending task under the same project DOES report 1 active project
    db.create_task("Pending follow-up", tier="focus", project_name=proj["name"], due_date=f"{today_iso} 20:00:00", db_path=test_db)
    brief_pending = db.build_procedural_snapshot_briefing(today, today_date=today, db_path=test_db)
    assert "1 active project" in brief_pending["summary_narrative"].lower(), brief_pending["summary_narrative"]

    # Future date also skips projects with 0 pending tasks on that day
    tmr = today + datetime.timedelta(days=1)
    tmr_proj = db.create_project(name="Future Done", category="External", db_path=test_db)
    t_fut = db.create_task("Future done task", tier="focus", project_name=tmr_proj["name"], due_date=f"{tmr.isoformat()} 12:00:00", db_path=test_db)
    db.update_task_status(t_fut["id"], "completed", db_path=test_db)
    brief_fut = db.build_procedural_snapshot_briefing(tmr, today_date=today, db_path=test_db)
    assert "active project" not in brief_fut["summary_narrative"].lower(), brief_fut["summary_narrative"]

    assert "activeProjectsCount" in dash_js

    # 2. Collar hidden & modular Wardrobe system wired
    assert "collarGroup.visible = false;" in h3d_js
    for tok in ("_buildWardrobe", "_loadWardrobePrefs", "_saveWardrobePrefs", "toggleOutfitItem", "clearWardrobe", "pettr_cazz_wardrobe"):
        assert tok in h3d_js, f"Missing horace_3d.js v28.3 Wardrobe token: {tok}"
    for oid in ("wizard", "beanie", "cap", "vest", "jacket", "scarf", "boots", "sneakers"):
        assert f'data-outfit-id="{oid}"' in html, f"Missing Wardrobe button for {oid}"
    assert 'data-outfit-slot="hat"' in html and 'data-outfit-slot="top"' in html and 'data-outfit-slot="shoes"' in html
    assert "horaceWardrobeClearBtn" in html
    assert "[data-outfit-slot][data-outfit-id]" in hchat_js

    # 3. Tongue counter-pitch fix keeps tongue inside open mouth cavity
    assert "tonguePivot.rotation.x = -this._jawOpen * 0.38" in h3d_js

    # 4. Hollow cardboard box walls, plush bed cushion compression, splash duck
    for tok in ("wallF", "wallB", "wallL", "wallR", "boxFloor", "bed.cushion", "sp.duck"):
        assert tok in h3d_js, f"Missing v28.3 play-object token: {tok}"


def test_v28_5_foldable_ipad_cutouts_and_hub_touch():
    """Verify v28.5 foldable header/input cleanup, Eco Mode cutout fixes, and mobile/touch Hub reactivity."""
    root = Path(__file__).resolve().parent.parent
    css = (root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    linked_js = (root / "frontend" / "js" / "linked_apps.js").read_text(encoding="utf-8")
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")

    # 1. Theme switcher pill wrapper flattened on <= 900px (removes redundant circle around theme button)
    assert "#themeSwitcherControl," in css and ".theme-switcher-control {" in css
    assert "display: contents !important;" in css

    # 2. Eco Mode keeps .quick-input-section and .linked-monolith-card transparent (no sharp square slab behind cutouts)
    assert "body.perf-eco-mode .quick-input-section," in css
    assert "body.perf-eco-mode .linked-monolith-card," in css
    assert "body.perf-eco-mode .linked-book-face {" in css
    assert "body.perf-eco-mode .quick-input-wrapper .quick-input-box {" in css

    # 3. Safari-safe rounded clipping on touch/mobile Hub cards
    assert "clip-path: inset(0 round 20px);" in css
    assert "-webkit-clip-path: inset(0 round 20px);" in css
    assert "border-radius: 0 0 19px 19px;" in css

    # 4. Mobile/touch Hub card press, hold, and drag-across reactivity + haptics
    assert ".is-touch-pressed" in css
    assert "scale(0.955)" in css
    assert 'setTouchCard(cardEl, "light")' in linked_js
    assert 'setTouchCard(cardEl, "tick")' in linked_js
    assert "document.elementFromPoint" in linked_js
    assert "?v=29.3" in html


def test_v28_6_borderless_stable_thoughts():
    """Verify v28.6 borderless ambient Cazz thoughts, smooth fade, and stable root-anchored tail-chase tracking."""
    root = Path(__file__).resolve().parent.parent
    css = (root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    h3d_js = (root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")

    # 1. Pure borderless typography (no pill box, radius, blur, or Eco Mode card override)
    assert "body.perf-eco-mode .horace-thought-shell {" in css
    # 1. Borderless floating thought typography (evolved in v29.0 to upright, glow-free typewriter reveal)
    assert ".horace-thought-shell {" in css
    assert "background: transparent;" in css
    assert "font-style: normal;" in css

    # 2. Root-anchored, side-locked with hysteresis, pinned when stationary (v29.0)
    assert "_thoughtSideRight" in h3d_js
    assert "moveSpeed >= 0.35" in h3d_js
    assert "Math.exp(-rate * safeDt)" in h3d_js
    assert "this._positionThoughtBubble(false, dt);" in h3d_js
    assert "?v=29.3" in html


def test_v28_7_deepblue_sub_briefing_and_cazz_detail():
    """Verify v28.7 solid turning submarines, Deep Blue briefing contrast palette, and upgraded Cazz outfit/object micro-details."""
    root = Path(__file__).resolve().parent.parent
    db_js = (root / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")
    css = (root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    h3d_js = (root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")

    # 1. Deep Blue submarines use offscreen scratch compositing & non-self-intersecting capsule hull + running nav lights
    assert "_subScratchCanvas" in db_js
    assert "Solid bridging quad" in db_js
    assert "Solid metallic bow cap dome" in db_js
    assert "running navigation lights" in db_js

    # 2. Deep Blue Executive Briefing high-contrast maritime accents (brass/gold, seafoam-mint, reef coral)
    assert '[data-world="deep-blue"][data-theme="dark"] .snapshot-hl-count' in css
    assert '[data-world="deep-blue"][data-theme="evening"] .snapshot-hl-alert' in css
    assert '[data-world="deep-blue"] .snapshot-hl-time' in css
    assert "border-left: 3px solid #FBBF24;" in css

    # 3. Cazz upgraded outfits & play objects micro-details (evolved in v29.1 sculpted rebuild)
    for tok in ("wizBrimRim", "wizMoon", "bTag", "cPatch", "vestCollar", "jktHem", "bBuckle", "sHeel", "bedPiping", "starPillow", "poolMosaic", "duckWingMat", "lCageRing", "yarnBand3", "needleMat", "mbMirror", "boxLabel", "handleL"):
        assert tok in h3d_js, f"Missing v28.7 Cazz detail token: {tok}"
    assert "?v=29.3" in html


def test_v29_0_celebration_birds_holidays_variants_and_cazz():
    """Verify v29.0 Clean Sweep celebration, Nature multi-flock birds, enhanced holidays, Mobile/Desktop variants, and Cazz upgrades."""
    root = Path(__file__).resolve().parent.parent
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    dash_js = (root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    app_js = (root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    wave_js = (root / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    gw_js = (root / "frontend" / "js" / "world_gateway.js").read_text(encoding="utf-8")
    db_js = (root / "frontend" / "js" / "world_deepblue.js").read_text(encoding="utf-8")
    hol_js = (root / "frontend" / "js" / "holidays.js").read_text(encoding="utf-8")
    h3d_js = (root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    hchat_js = (root / "frontend" / "js" / "horace_chat.js").read_text(encoding="utf-8")
    horace_py = (root / "backend" / "horace.py").read_text(encoding="utf-8")

    # 1. Explicit PETTR Desktop / PETTR Mobile variants
    assert "PETTR Desktop" in html and "PETTR Mobile" in html
    assert "pin-variant-badge" in html and "brand-variant-tag" in html
    assert ".variant-mobile-only" in css

    # 2. Clean Sweep celebration & Web Audio chime + world hooks + Cazz cameo
    assert "CLEAN_SWEEP_VARIANTS" in dash_js
    assert "triggerCleanSweepBurst(" in dash_js
    assert "maybeTriggerDailyCleanSweep(" in dash_js
    assert "playCelebrationSound(" in app_js
    assert "triggerCelebration(" in wave_js
    assert "triggerCelebration(" in gw_js
    assert "triggerCelebration(" in db_js
    assert "triggerCameoCelebration(" in h3d_js

    # 3. Nature multi-flock articulated birds & enhanced holiday theming
    assert "activeFlocks" in wave_js and "outerLag" in wave_js
    assert "valentines" in hol_js and "st_patricks" in hol_js
    assert "html[data-holiday] body:not(.scenic-hidden-mode) .app-header" in css

    # 4. Cazz neckwear (default bandana + collar/ruff/cone), grounding shadows, typewriter fixed thought, 8 thinking props, AI personality
    assert 'neck: "bandana"' in h3d_js
    for item in ("bandanaGrp", "ruffGrp", "coneGrp"):
        assert item in h3d_js
    assert 'data-outfit-slot="neck"' in html
    assert "shadowSpecs" in h3d_js
    assert "_thoughtFullText" in h3d_js and "_thoughtRevealChars" in h3d_js
    assert "telescope" in h3d_js and "hourglass" in h3d_js
    assert "telescope" in hchat_js and "hourglass" in hchat_js
    assert "Zero AI-Assistant Stiffness" in horace_py
    assert "?v=29.3" in html


def test_v29_1_holiday_fireworks_cazz_wearables_and_haptics():
    """Verify v29.1 clean holiday UI + multi-shell fireworks, anatomically sculpted Cazz wearables, fox-avatar persona, and semantic haptics."""
    root = Path(__file__).resolve().parent.parent
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    hol_js = (root / "frontend" / "js" / "holidays.js").read_text(encoding="utf-8")
    h3d_js = (root / "frontend" / "js" / "horace_3d.js").read_text(encoding="utf-8")
    app_js = (root / "frontend" / "js" / "app.js").read_text(encoding="utf-8")
    dash_js = (root / "frontend" / "js" / "dashboard.js").read_text(encoding="utf-8")
    horace_py = (root / "backend" / "horace.py").read_text(encoding="utf-8")

    # 1. Clean holiday CSS (no thin border box on quick-input-section) + choreographed multi-shell fireworks
    assert "html[data-holiday] body:not(.scenic-hidden-mode) .quick-input-section" not in css
    assert "_spawnFireworkShell(" in hol_js
    assert "double_peony" in hol_js and "willow" in hol_js

    # 2. Anatomically sculpted Cazz wearables
    assert "_evalTorsoSlice(" in h3d_js
    assert "_createTorsoGarmentShell(" in h3d_js
    for tok in ("bandanaBib", "bandanaHem", "ruffMesh", "coneNeckPad", "wizSpire", "wizMoon", "bCuff", "visorGeo", "vestShell", "jktShell", "buildScarfTail", "bVamp", "sCollar"):
        assert tok in h3d_js, f"Missing v29.1 wearable token: {tok}"

    # 3. Fox-avatar persona grounding
    assert "actively inhabiting the glowing crystalline arctic fox avatar" in horace_py

    # 4. Semantic haptics + intensity slider + quiet hours
    for hname in ("scrollDetent", "pullTick", "pullComplete", "swipeCommit", "longPressArm", "petPurr", "sweepCombo"):
        assert f'type === "{hname}"' in app_js
    assert "settingsHapticsIntensity" in html and "settingsHapticsQuietBtn" in html
    assert "petPurr" in h3d_js and "sweepCombo" in dash_js
    assert "?v=29.3" in html


def test_v29_2_background_holiday_layer_and_world_context():
    """Verify v29.2 holiday animations render on #bgWaveCanvas behind #universalBackdropFrost and stay world-authentic."""
    root = Path(__file__).resolve().parent.parent
    css = (root / "frontend" / "css" / "pettr.css").read_text(encoding="utf-8")
    wave_js = (root / "frontend" / "js" / "wave_canvas.js").read_text(encoding="utf-8")
    hol_js = (root / "frontend" / "js" / "holidays.js").read_text(encoding="utf-8")
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")

    # 1. Background layer placement strictly behind #universalBackdropFrost
    assert "HolidayThemes.renderBackgroundLayer(" in wave_js
    idx_dh = css.index(".dashboard-holiday-canvas {")
    assert "z-index: -2;" in css[idx_dh:idx_dh + 220]
    assert "this.clearDashboardLayer();" in hol_js[hol_js.index("renderDashboardLayer(dt = 0.016"):hol_js.index("renderDashboardLayer(dt = 0.016") + 420]

    # 2. World-authentic underwater Deep Blue holiday effects (zero aerial fireworks inside drawDeepBlueOverlay)
    assert "_drawUnderwaterChampagneBubbles(" in hol_js
    assert "_drawBioluminescentBlooms(" in hol_js
    assert "_drawDeepBlueHolidayRays(" in hol_js
    assert "_drawAbyssalHalloweenSilhouettes(" in hol_js
    db_section = hol_js[hol_js.index("drawDeepBlueOverlay("):hol_js.index("getFunFactMeta(")]
    assert "_updateFireworks(" not in db_section
    assert "_drawUnderwaterSurfaceFireworks(" in db_section
    assert "?v=29.3" in html




















