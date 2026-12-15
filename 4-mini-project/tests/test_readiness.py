"""Offline tests: no API key needed. Run: pytest -q"""
import io
import json
from types import SimpleNamespace

import pytest

import readiness as rd

HEADER = ",".join(rd.REQUIRED_COLUMNS) + "\n"


def student(skills="Python;SQL", role="Data Analyst", cgpa=8, apt=70, cod=60):
    csv = HEADER + f"S1,CSE,{cgpa},{apt},{cod},{skills},{role}\n"
    return rd.score_students(rd.load_csv(io.StringIO(csv))).iloc[0]


def good_output(row, report=None):
    return json.dumps({
        "missing_skills": ["Excel", "Power BI", "Statistics"],
        "report": report or f"You scored {row['readiness_score']}/100. Keep going!",
        "learning_path": [
            {"step": i, "skill": s, "resource_type": "Online course"}
            for i, s in enumerate(["Excel", "Power BI", "Statistics"], 1)],
    })


class FakeClient:
    def __init__(self, *outputs):
        self.outputs = list(outputs)
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        out = self.outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=out))])


def test_weighted_score():
    # 0.3*80 + 0.2*70 + 0.3*60 + 0.2*40 = 64.0
    row = student()
    assert row["readiness_score"] == 64.0 and row["band"] == "Nearly"


@pytest.mark.parametrize("text,message", [
    ("", "empty"), ("a,b\n1,2\n", "Missing columns"), (HEADER, "no student rows"),
    (HEADER + "S1,CSE,11,70,60,SQL,Data Analyst\n", "cgpa"),
])
def test_bad_files(text, message):
    with pytest.raises(rd.DataError, match=message):
        rd.load_csv(io.StringIO(text))


def test_gaps_ignore_case_and_spaces():
    assert rd.missing_skills(" python ; sql ", "data analyst") == ["Excel", "Power BI", "Statistics"]


def test_empty_skills():
    row = student(skills="")
    assert row["skill_match"] == 0
    assert rd.missing_skills(row["skills"], row["target_role"]) == rd.ROLE_SKILLS["Data Analyst"]


def test_unknown_role_makes_no_api_call():
    row = student(role="Astronaut")
    assert row["missing_skills"] == "Unknown role"
    with pytest.raises(rd.AIError, match="Unknown target role"):
        rd.generate_report(FakeClient(), row)


def test_wrong_score_is_regenerated():
    row = student()
    client = FakeClient(good_output(row, "Your score is 90/100."), good_output(row))
    assert rd.generate_report(client, row)["attempts"] == 2


@pytest.mark.parametrize("raw", ["not json", "[]", "{}"])
def test_invalid_output_fails_cleanly(raw):
    with pytest.raises(rd.AIError):
        rd.generate_report(FakeClient(raw, raw, raw), student())


def test_owned_skill_reported_missing_is_rejected():
    row = student()
    data = json.loads(good_output(row))
    data["missing_skills"].append("Python")
    with pytest.raises(rd.AIError, match="did not match"):
        rd.validate(json.dumps(data), row)


def test_long_report_rejected():
    row = student()
    with pytest.raises(rd.AIError, match="120 words"):
        rd.validate(good_output(row, "good " * 121), row)


def test_api_error_is_reported():
    boom = ConnectionError("offline")
    with pytest.raises(rd.AIError, match="Groq API error"):
        rd.generate_report(FakeClient(boom, boom, boom), student())


def test_prompt_has_no_identifiers():
    sent = rd.build_messages(student())[1]["content"]
    assert "S1" not in sent and "CSE" not in sent


def test_name_and_gender_never_reach_the_prompt():
    def sent(name, gender):
        csv = HEADER.strip() + ",name,gender\n" + f"S1,CSE,8,70,60,SQL,Data Analyst,{name},{gender}\n"
        row = rd.score_students(rd.load_csv(io.StringIO(csv))).iloc[0]
        return rd.build_messages(row)

    assert sent("Asha", "F") == sent("Ravi", "M")
