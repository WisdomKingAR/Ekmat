import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

from app.corpus.fields import COLUMNS
from app.features.indexing.ingest import IngestError, ingest, write_outputs

BACKEND = Path(__file__).resolve().parents[2]


def record(**changes) -> dict:
    values = dict(state="MAHARASHTRA", district="FAKEPUR", crop="Fakecrop", category="Fake", query_type="Fake Type",
                  season="Kharif", question="fake question", answer="fake answer", year="2022", month="6")
    values.update(changes)
    return values


def write_csv(path: Path, records: list[dict], encoding: str = "utf-8-sig") -> Path:
    with path.open("w", encoding=encoding, newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(COLUMNS.values())
        writer.writerows([r[key] for key in COLUMNS] for r in records)
    return path


def test_missing_column_stops_and_shows_real_header(tmp_path):
    path = tmp_path / "fake.csv"
    path.write_text("StateName,Kcc_Answer,year\nx,y,2020\n", encoding="utf-8")
    with pytest.raises(IngestError) as caught:
        ingest([path])
    message = str(caught.value)
    assert "['StateName', 'Kcc_Answer', 'year']" in message
    assert "KccAns" in message and "fields.py" in message


def test_duplicates_merge_and_keep_newest_text(tmp_path):
    path = write_csv(tmp_path / "fake.csv", [
        record(question="Fake  Question", year="2019"),
        record(question="FAKE QUESTION", answer="fake  answer ", year="2023", month="2"),
        record(question="fake question", year="2021"),
        record(question="fake question", district="OTHERPUR"),
    ])
    result = ingest([path])
    merged, other = result.rows
    assert (merged.question, merged.answer) == ("FAKE QUESTION", "fake  answer ")
    assert (merged.year, merged.year_first, merged.month, merged.dup_count) == (2023, 2019, 2, 3)
    assert other.dup_count == 1 and other.id != merged.id
    assert result.report["duplicatesMerged"] == 2
    assert ingest([path]).rows[0].id == merged.id


def test_answer_is_byte_identical(tmp_path):
    answer = "  नकली  उत्तर:‍ 5 मिली/लि.\r\nदुसरी ओळ,  \"फवारणी\" \t "
    path = write_csv(tmp_path / "fake.csv", [record(answer=answer, question="  नकली प्रश्न आहे ")])
    result = ingest([path])
    write_outputs(result, tmp_path / "out")
    with (tmp_path / "out" / "ingested.jsonl").open(encoding="utf-8") as handle:
        stored = json.loads(handle.readline())
    assert stored["answer"].encode("utf-8") == answer.encode("utf-8")
    assert stored["question"] == "  नकली प्रश्न आहे "
    assert stored["question_lang"] == "mr"


def test_filters_drop_counts_season_and_numeric_crop(tmp_path):
    path = write_csv(tmp_path / "fake.csv", [
        record(question="a", season="zaid", crop="1137"),
        record(question="b", season="Summer"),
        record(state="Fakestate"),
        record(question="   "),
        record(answer=""),
        record(year="unknown"),
        record(question="c", state="maharashtra", season="RABI", month="abc"),
    ])
    with path.open("a", encoding="utf-8", newline="") as handle:
        handle.write("MAHARASHTRA,too,short\r\n\r\n")
    result = ingest([path])
    assert [r.season for r in result.rows] == ["JAYAD", "", "RABI"]
    assert result.rows[0].crop == "" and result.rows[2].month == 0
    assert result.report["dropped"] == {"malformed": 1, "other_state": 1, "empty_question": 1,
                                        "empty_answer": 1, "bad_year": 1,
                                        "repeated_call_id": 0, "no_answer": 0, "off_topic": 0,
                                        "referral_only": 0, "too_long": 0}
    assert result.report["totalRowsRead"] == 8
    assert result.report["totalRowsAvailable"] == 6
    assert result.report["numericCropRows"] == 1
    assert result.report["sources"] == ["fake.csv"]
    assert len(ingest([path], state="").rows) == 4
    assert [r.state for r in ingest([path], state="fakeSTATE").rows] == ["Fakestate"]


def test_limit_is_deterministic_and_spread(tmp_path):
    path = write_csv(tmp_path / "fake.csv", [record(question=f"q{i}") for i in range(100)])
    result = ingest([path], limit=4)
    assert [r.question for r in result.rows] == ["q0", "q25", "q50", "q75"]
    assert result.report["kept"] == 4 and result.report["keptBeforeLimit"] == 100
    assert result.report["totalRowsAvailable"] == 100


def test_wrong_encoding_is_explained_and_can_be_overridden(tmp_path):
    path = write_csv(tmp_path / "fake.csv", [record(answer="नकली")], encoding="utf-16")
    with pytest.raises(IngestError, match="--encoding"):
        ingest([path])
    assert ingest([path], encoding="utf-16").rows[0].answer == "नकली"


def test_script_runs_from_backend_folder(tmp_path):
    path = write_csv(tmp_path / "fake.csv", [record()])

    def run(*args):
        return subprocess.run([sys.executable, "scripts/ingest.py", str(path), *args], cwd=BACKEND,
                              capture_output=True, encoding="utf-8")

    columns = run("--print-columns")
    assert columns.returncode == 0 and "KccAns" in columns.stdout
    done = run("--out", str(tmp_path / "out"))
    assert done.returncode == 0, done.stderr
    assert json.loads((tmp_path / "out" / "ingest_report.json").read_text(encoding="utf-8"))["kept"] == 1
