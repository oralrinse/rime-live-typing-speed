import sqlite3
from contextlib import closing
from datetime import datetime


TRAY_WINDOW_SECONDS = 10


class TypingRates:
    def __init__(self, directory, database):
        self.directory = directory
        self.database = database
        self.tray_mode = "zh"
        with closing(sqlite3.connect(database)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS cursor (file TEXT PRIMARY KEY, offset INTEGER);
                CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY, gap INTEGER);
                CREATE TABLE IF NOT EXISTS daily (
                    day TEXT, language TEXT, amount INTEGER, seconds REAL, peak REAL,
                    PRIMARY KEY (day, language));
                CREATE TABLE IF NOT EXISTS pending (
                    language TEXT PRIMARY KEY, day TEXT, start REAL, end REAL,
                    amount INTEGER, first_amount INTEGER, events INTEGER);
                CREATE TABLE IF NOT EXISTS tray_samples (
                    stamp REAL, amount INTEGER, language TEXT);
                CREATE TABLE IF NOT EXISTS input_mode (id INTEGER PRIMARY KEY, language TEXT);
            """)

    @staticmethod
    def segment_peak(language, seconds, amount, events, measured):
        units = events if language == "zh" else amount
        return measured * 60 / seconds if seconds >= 1 and units >= 2 else None

    @staticmethod
    def finish(db, language):
        segment = db.execute("SELECT day, start, end, amount, first_amount, events FROM pending WHERE language=?",
                             (language,)).fetchone()
        if segment is None:
            return
        day, start, end, amount, first, events = segment
        seconds = end - start
        if seconds > 0:
            measured = amount - first
            peak = TypingRates.segment_peak(language, seconds, amount, events, measured)
            db.execute("""
                INSERT INTO daily VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(day, language) DO UPDATE SET
                    amount=daily.amount+excluded.amount, seconds=daily.seconds+excluded.seconds,
                    peak=CASE WHEN daily.peak IS NULL THEN excluded.peak
                              WHEN excluded.peak IS NULL THEN daily.peak
                              ELSE max(daily.peak, excluded.peak) END
            """, (day, language, measured, seconds, peak))
        db.execute("DELETE FROM pending WHERE language=?", (language,))

    def record(self, db, day, stamp, language, amount, gap):
        previous = db.execute("SELECT day, end FROM pending WHERE language=?", (language,)).fetchone()
        if previous and (day != previous[0] or not 0 <= stamp - previous[1] <= gap):
            self.finish(db, language)
        db.execute("""
            INSERT INTO pending VALUES (?, ?, ?, ?, ?, ?, 1)
            ON CONFLICT(language) DO UPDATE SET end=excluded.end,
                amount=pending.amount+excluded.amount, events=pending.events+1
        """, (language, day, stamp, stamp, amount, amount))
        db.execute("DELETE FROM tray_samples WHERE stamp < ? OR stamp > ?",
                   (stamp - TRAY_WINDOW_SECONDS, stamp))
        db.execute("INSERT INTO tray_samples VALUES (?, ?, ?)", (stamp, amount, language))

    def update(self, now, gap):
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            previous = db.execute("SELECT gap FROM settings WHERE id=1").fetchone()
            # Process events already queued using the settings active when they were captured.
            capture_gap = previous[0] if previous else gap
            offsets = dict(db.execute("SELECT file, offset FROM cursor"))
            switch = db.execute("SELECT language FROM input_mode WHERE id=1").fetchone()
            mode = switch[0] if switch else self.tray_mode
            today = datetime.fromtimestamp(now).date().isoformat()
            for path in sorted(self.directory.glob("typing-events-????-??-??.csv")):
                offset = offsets.get(path.name, 0)
                with path.open("rb") as stream:
                    stream.seek(offset)
                    while line := stream.readline():
                        if not line.endswith(b"\n"):
                            break
                        offset = stream.tell()
                        try:
                            parts = line.strip().split(b",")
                            raw_stamp, chinese, english = map(int, parts[:3])
                        except ValueError:
                            continue
                        # Old log rows use whole Unix seconds.
                        stamp = raw_stamp / 1000 if raw_stamp >= 100_000_000_000 else raw_stamp
                        day = datetime.fromtimestamp(stamp).date().isoformat()
                        if len(parts) == 4 and parts[3] in (b"en", b"zh"):
                            mode = parts[3].decode("ascii")
                            switch = (mode,)
                            db.execute("INSERT OR REPLACE INTO input_mode VALUES (1, ?)", switch)
                            db.execute("DELETE FROM tray_samples")
                        for language, amount in (("zh", chinese), ("en", english)):
                            if amount > 0:
                                if not switch:
                                    mode = language
                                self.record(db, day, stamp, language, amount, capture_gap)
                if offset != offsets.get(path.name, 0):
                    db.execute("INSERT OR REPLACE INTO cursor VALUES (?, ?)", (path.name, offset))
            for language, day, end in db.execute("SELECT language, day, end FROM pending").fetchall():
                if capture_gap != gap or day != today or now - end > gap:
                    self.finish(db, language)
            if previous is None or capture_gap != gap:
                db.execute("INSERT OR REPLACE INTO settings VALUES (1, ?)", (gap,))
            self.tray_mode = mode
            recent = db.execute("SELECT stamp, amount FROM tray_samples WHERE language=? ORDER BY rowid",
                                (mode,)).fetchall()
            if (len(recent) >= 2 and 0 <= now - recent[-1][0] <= TRAY_WINDOW_SECONDS
                    and recent[-1][0] > recent[0][0]):
                return round(sum(amount for _, amount in recent[1:]) * 60 /
                             (recent[-1][0] - recent[0][0]))
            return None

    def history(self, language):
        with closing(sqlite3.connect(self.database)) as db:
            db.execute("BEGIN")
            rows = {day: (amount, seconds, peak) for day, amount, seconds, peak in db.execute(
                "SELECT day, amount, seconds, peak FROM daily WHERE language=?", (language,))}
            segment = db.execute(
                "SELECT day, start, end, amount, first_amount, events FROM pending WHERE language=?",
                (language,)).fetchone()
            if segment:
                day, start, end, amount, first, events = segment
                elapsed = end - start
                if elapsed > 0:
                    total, seconds, peak = rows.get(day, (0, 0, None))
                    measured = amount - first
                    current_peak = self.segment_peak(language, elapsed, amount, events, measured)
                    if current_peak is not None:
                        peak = max(peak or 0, current_peak)
                    rows[day] = (total + measured, seconds + elapsed, peak)
        divisor = 5 if language == "en" else 1
        return [(day, amount * 60 / seconds / divisor, None if peak is None else peak / divisor)
                for day, (amount, seconds, peak) in sorted(rows.items())]
