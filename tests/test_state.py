import pytest
from motionforge.core.state import create_workflow_state, transition_workflow


def advance_to(project, target):
    return transition_workflow(project, target, actor="test", note="test transition")


def test_workflow_state_prevents_skipping_stages(tmp_path):
    state = create_workflow_state(tmp_path, "demo")
    assert state["state"] == "INGESTED"
    with pytest.raises(ValueError):
        advance_to(tmp_path, "BRIEFED")
    state = advance_to(tmp_path, "ANALYZED")
    assert state["state"] == "ANALYZED"
    assert len(state["events"]) == 2


def test_workflow_state_enforces_rights_gate(tmp_path):
    create_workflow_state(tmp_path, "demo")
    for name in ["ANALYZED", "BRIEFED", "DIRECTION_SELECTED", "EDIT_PLANNED"]:
        advance_to(tmp_path, name)
    with pytest.raises(ValueError, match="rights"):
        transition_workflow(tmp_path, "ASSETS_READY", rights_commercial_ready=False)
    state = transition_workflow(tmp_path, "ASSETS_READY", rights_commercial_ready=True)
    assert state["state"] == "ASSETS_READY"


def test_workflow_state_requires_critical_qc_count_for_approval(tmp_path):
    create_workflow_state(tmp_path, "demo")
    route = ["ANALYZED", "BRIEFED", "DIRECTION_SELECTED", "EDIT_PLANNED", "ASSETS_READY", "MOTION_BUILT", "AUDIO_POSTED", "COLOR_FINISHED", "PREVIEW_RENDERED", "QC_REVIEW"]
    for name in route:
        if name == "ASSETS_READY":
            transition_workflow(tmp_path, name, rights_commercial_ready=True)
        else:
            advance_to(tmp_path, name)
    with pytest.raises(ValueError, match="qc_critical_count"):
        advance_to(tmp_path, "APPROVED")
    with pytest.raises(ValueError, match="critical"):
        transition_workflow(tmp_path, "APPROVED", qc_critical_count=1)
    state = transition_workflow(tmp_path, "APPROVED", qc_critical_count=0)
    assert state["state"] == "APPROVED"
