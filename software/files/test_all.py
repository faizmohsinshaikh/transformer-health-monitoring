import csv, os, pty, signal, subprocess, sys, time
from pathlib import Path
import pytest
import data_logger as dl
import main as app

# ---------- data_logger ----------
def test_make_record_rules():
    assert dl.make_record(25, "normal")["condition"] == "NORMAL"
    assert dl.make_record(None, "SENSOR_FAULT")["temperature_c"] == ""
    assert dl.make_record(-55, "NORMAL") and dl.make_record(125, "CRITICAL")
    for bad in [lambda: dl.make_record(float("nan"), "NORMAL"),
                lambda: dl.make_record(float("inf"), "NORMAL"),
                lambda: dl.make_record(130, "NORMAL"),
                lambda: dl.make_record(-56, "NORMAL"),
                lambda: dl.make_record(None, "WARNING"),
                lambda: dl.make_record(30, "SENSOR_FAULT"),
                lambda: dl.make_record(30, "BOGUS"),
                lambda: dl.make_record(30, "NORMAL", timestamp="not-a-date"),
                lambda: dl.make_record(30, "NORMAL", timestamp=12345)]:
        with pytest.raises(ValueError):
            bad()

def test_zero_celsius_not_treated_as_missing(tmp_path):
    p = tmp_path / "z.csv"
    dl.append_record(dl.make_record(0.0, "NORMAL"), p)
    assert dl.load_records(p)[0]["temperature_c"] == 0.0

def test_roundtrip_header_once(tmp_path):
    p = tmp_path / "a" / "r.csv"
    for t, c in [(30, "NORMAL"), (None, "SENSOR_FAULT"), (80, "CRITICAL")]:
        dl.append_record(dl.make_record(t, c), p)
    assert p.read_text().count("timestamp,temperature_c") == 1
    r = dl.load_records(p)
    assert [x["condition"] for x in r] == ["NORMAL", "SENSOR_FAULT", "CRITICAL"]
    assert r[1]["temperature_c"] is None

def test_load_skips_partial_row_and_missing_header(tmp_path):
    p = tmp_path / "r.csv"
    dl.append_record(dl.make_record(30, "NORMAL"), p)
    with p.open("a") as f: f.write("2026-01-01T00:00:00+05:30,4")   # half-written row
    assert len(dl.load_records(p)) == 1
    q = tmp_path / "bad.csv"; q.write_text("a,b\n1,2\n")
    with pytest.raises(ValueError): dl.load_records(q)
    assert dl.load_records(tmp_path / "none.csv") == []

# ---------- parser ----------
def test_parser():
    P = app.parse_esp32_message
    assert P("Temperature: 31.25 C | Condition: NORMAL")["temperature_c"] == 31.25
    assert P("Temperature: -4.50 C | Condition: warning")["condition"] == "WARNING"
    assert P("Temperature: 76.30 C | Condition: CRITICAL")["condition"] == "CRITICAL"
    assert P("FAULT: DS18B20 reading unavailable.")["condition"] == "SENSOR_FAULT"
    for ignore in ["", "   ", "Bad DS18B20 read, retrying.", "Warning threshold: 60.0 C",
                   "WARNING: Temperature has exceeded the warning threshold.",
                   "Check DATA wiring, 3.3 V, GND and the 4.7k pull-up resistor."]:
        assert P(ignore) is None, ignore
    with pytest.raises(ValueError):
        P("Temperature: 1250.00 C | Condition: NORMAL")

def test_demo_default_file_separate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert app.main.__module__ == "main"
    monkeypatch.setattr(sys, "argv", ["main.py", "--demo"])
    assert app.main() == 0
    assert (tmp_path / "demo_readings.csv").exists()
    assert not (tmp_path / "transformer_readings.csv").exists()
    r = dl.load_records(tmp_path / "demo_readings.csv")
    assert [x["condition"] for x in r] == ["NORMAL", "WARNING", "CRITICAL", "SENSOR_FAULT", "NORMAL"]
    assert len({x["timestamp"] for x in r}) == 5

def test_cli_errors(monkeypatch, capsys):
    for argv, rc in [(["m"], 2), (["m", "--port", "X", "--baud", "0"], 2)]:
        monkeypatch.setattr(sys, "argv", argv); assert app.main() == rc
    monkeypatch.setattr(sys, "argv", ["m", "--port", "/dev/does-not-exist"])
    assert app.main() == 1 and "Serial connection failed" in capsys.readouterr().err

# ---------- real serial path through a pseudo-terminal ----------
def test_serial_end_to_end(tmp_path):
    master, slave = pty.openpty()
    out = tmp_path / "live.csv"
    proc = subprocess.Popen([sys.executable, "main.py", "--port", os.ttyname(slave), "--output", str(out)],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(3.5)  # main waits 2 s after opening
    for line in ["=== BANNER ===", "Temperature: 31.25 C | Condition: NORMAL",
                 "Temperature: 9999.00 C | Condition: NORMAL",          # corrupted -> must not crash
                 "Bad DS18B20 read, retrying.",
                 "FAULT: DS18B20 reading unavailable.",
                 "Temperature: 77.00 C | Condition: CRITICAL"]:
        os.write(master, (line + "\r\n").encode()); time.sleep(0.2)
    time.sleep(1)
    assert proc.poll() is None, "logger died"
    proc.send_signal(signal.SIGINT)
    so, se = proc.communicate(timeout=10)
    assert proc.returncode == 0, (so, se)
    r = dl.load_records(out)
    assert [x["condition"] for x in r] == ["NORMAL", "SENSOR_FAULT", "CRITICAL"], (r, so, se)
    assert "Skipped invalid line" in se

# ---------- dashboard ----------
from streamlit.testing.v1 import AppTest
import dashboard

def _write(p, rows):
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=dl.CSV_FIELDS); w.writeheader()
        for ts, t, c in rows: w.writerow(dict(timestamp=ts, temperature_c=t, condition=c, raw_message=""))

def test_dashboard_data_mixed_offsets_and_ties(tmp_path):
    p = tmp_path / "d.csv"
    same = "2026-03-29T01:30:00+01:00"
    rows = [(same, i % 100, "NORMAL") for i in range(600)] + [("2026-03-29T03:30:00+02:00", 7, "NORMAL")]
    _write(p, rows)
    df = dashboard.load_dashboard_data(p)
    assert len(df) == 601
    assert df["timestamp"].is_monotonic_increasing
    df["timestamp"].dt.strftime("%Y")  # must not raise

def test_dashboard_ties_keep_arrival_order(tmp_path):
    p = tmp_path / "t.csv"
    _write(p, [("2026-01-01T00:00:00+05:30", i % 100, "NORMAL") for i in range(600)])
    df = dashboard.load_dashboard_data(p)
    assert df["temperature_c"].tolist() == [float(i % 100) for i in range(600)]

def _app_script(p):
    import sys
    sys.path.insert(0, r"/home/claude/out")
    import dashboard
    dashboard.render_dashboard(p)

def run_app(csv_path):
    return AppTest.from_function(_app_script, kwargs={"p": str(csv_path)}, default_timeout=30).run()

def test_dashboard_renders_states(tmp_path):
    p = tmp_path / "s.csv"
    _write(p, [("2026-01-01T00:00:00+05:30", 30, "NORMAL"), ("2026-01-01T00:00:02+05:30", "", "SENSOR_FAULT")])
    at = run_app(p); assert not at.exception, at.exception
    assert any("SENSOR FAULT" in e.value for e in at.error)
    _write(p, [("2026-01-01T00:00:00+05:30", 80, "CRITICAL")])
    at = run_app(p); assert not at.exception and any("CRITICAL" in e.value for e in at.error)
    _write(p, [("2026-01-01T00:00:00+05:30", 65, "WARNING")])
    at = run_app(p); assert not at.exception and at.warning
    _write(p, [("2026-01-01T00:00:00+05:30", 30, "NORMAL")])
    at = run_app(p); assert not at.exception and at.success
    _write(p, [("2026-01-01T00:00:00+05:30", "", "SENSOR_FAULT")])      # no valid temps at all
    at = run_app(p); assert not at.exception
    at = run_app(tmp_path / "missing.csv"); assert not at.exception and at.info
