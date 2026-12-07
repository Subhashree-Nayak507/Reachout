import time

from database import connect

STATUSES = ("drafted", "test_sent", "replied", "meeting", "no_response", "rejected")

def get(sid, person_id):
    with connect() as con:
        row = con.execute("select * from outreach where sid=? and person_id=?",
                          (sid, person_id)).fetchone()
    return dict(row) if row else None


def _log(con, sid, person_id, status):
    con.execute("insert into events (sid, person_id, status, at) values (?, ?, ?, ?)",
                (sid, person_id, status, time.time()))


def save_draft(sid, person_id, subject, body):
    now = time.time()
    with connect() as con:
        existing = con.execute("select status from outreach where sid=? and person_id=?",
                               (sid, person_id)).fetchone()
        if existing:
            con.execute("update outreach set subject=?, body=?, updated=? where sid=? and person_id=?",
                        (subject, body, now, sid, person_id))
        else:
            con.execute("insert into outreach (sid, person_id, subject, body, status, updated) "
                        "values (?, ?, ?, ?, 'drafted', ?)", (sid, person_id, subject, body, now))
            _log(con, sid, person_id, "drafted")


def mark_sent(sid, person_id, subject, body):
    now = time.time()
    with connect() as con:
        con.execute(
            """insert into outreach (sid, person_id, subject, body, status, updated)
               values (?, ?, ?, ?, 'test_sent', ?)
               on conflict(sid, person_id) do update set
                 subject = excluded.subject, body = excluded.body,
                 status = 'test_sent', updated = excluded.updated""",
            (sid, person_id, subject, body, now))
        _log(con, sid, person_id, "test_sent")


def set_status(sid, person_id, status, note=""):
    with connect() as con:
        row = con.execute("select status from outreach where sid=? and person_id=?",
                          (sid, person_id)).fetchone()
        if not row:
            return False
        con.execute("update outreach set status=?, note=?, updated=? where sid=? and person_id=?",
                    (status, note, time.time(), sid, person_id))
        if row["status"] != status:
            _log(con, sid, person_id, status)
    return True


def list_all(sid):
    with connect() as con:
        rows = con.execute("select * from outreach where sid=? order by updated desc", (sid,)).fetchall()
        events = con.execute("select person_id, status, at from events where sid=? order by at",
                             (sid,)).fetchall()
    history = {}
    for e in events:
        history.setdefault(e["person_id"], []).append({"status": e["status"], "at": e["at"]})
    result = []
    for row in rows:
        item = dict(row)
        item["history"] = history.get(item["person_id"], [])
        result.append(item)
    return result


def clear(sid):
    with connect() as con:
        con.execute("delete from outreach where sid=?", (sid,))
        con.execute("delete from events where sid=?", (sid,))
