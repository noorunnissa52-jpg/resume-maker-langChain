def test_sample_input_has_required_fields():
    import json
    from pathlib import Path

    data = json.loads(Path("data/sample_input.json").read_text(encoding="utf-8"))
    assert data["candidate"]["name"]
    assert data["candidate"]["email"]
    assert data["job_description"]


def test_workflow_can_be_imported():
    from app.workflow import workflow
    assert workflow is not None
