import sqlite3
from contextlib import contextmanager

from config import DB_FILE

SCHEMA = """
create table if not exists outreach (
    sid        text    not null,
    person_id  text    not null,
    subject    text    not null,
    body       text    not null,
    status     text    not null default 'drafted',
    note       text    not null default '',
    updated    real    not null,
    primary key (sid, person_id)
);
create table if not exists events (
    id         integer primary key autoincrement,
    sid        text    not null,
    person_id  text    not null,
    status     text    not null,
    at         real    not null
);
"""


@contextmanager
def connect():
    con = sqlite3.connect(DB_FILE)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()


def init_db():
    with connect() as con:
        con.executescript(SCHEMA)
