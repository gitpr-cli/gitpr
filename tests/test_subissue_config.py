"""Configuration tests for the opt-in sub-issue question (gitpr config → Issue)."""

from src.config import issue_subissue_enabled
from src.config_schema import FIELDS, KIND_BOOL, STORE_PROJECT
from src.project_config import (
    ISSUE_SUBISSUE_FIELD,
    load_project_field_values,
    read_project_config,
    resolve_issue_subissue_enabled,
    write_project_field_values,
)


class TestSubIssueConfig:
    def test_config_field_registered_with_false_default(self):
        matches = [f for f in FIELDS if f.key == "GITPR_ISSUE_SUBISSUE"]
        assert len(matches) == 1
        field = matches[0]
        assert field.label == "Ask to Create as Sub-issue"
        assert field.category == "issue"
        assert field.kind == KIND_BOOL
        assert field.default == "false"
        assert field.store == STORE_PROJECT
        assert field.doc == "sub-issues.md"

    def test_project_config_round_trip_and_precedence(self, tmp_path, monkeypatch):
        cfg = tmp_path / ".gitpr" / "conf" / "gitpr.config.yml"
        monkeypatch.setattr("src.config.load_dotenv", lambda *_a, **_kw: None)
        monkeypatch.delenv("GITPR_ISSUE_SUBISSUE", raising=False)

        assert resolve_issue_subissue_enabled(config_path=cfg) is False

        monkeypatch.setenv("GITPR_ISSUE_SUBISSUE", "true")
        assert resolve_issue_subissue_enabled(config_path=cfg) is True

        # Project false overrides global true.
        write_project_field_values({ISSUE_SUBISSUE_FIELD: "false"}, path=cfg)
        assert read_project_config(path=cfg).issue_subissue is False
        assert load_project_field_values(path=cfg)[ISSUE_SUBISSUE_FIELD] == "false"
        assert resolve_issue_subissue_enabled(config_path=cfg) is False

        # Project true overrides global false.
        monkeypatch.setenv("GITPR_ISSUE_SUBISSUE", "false")
        write_project_field_values({ISSUE_SUBISSUE_FIELD: "true"}, path=cfg)
        assert read_project_config(path=cfg).issue_subissue is True
        assert load_project_field_values(path=cfg)[ISSUE_SUBISSUE_FIELD] == "true"
        assert resolve_issue_subissue_enabled(config_path=cfg) is True

        # Removal falls back to global.
        write_project_field_values({}, removals=(ISSUE_SUBISSUE_FIELD,), path=cfg)
        assert read_project_config(path=cfg).issue_subissue is None
        assert ISSUE_SUBISSUE_FIELD not in load_project_field_values(path=cfg)
        assert resolve_issue_subissue_enabled(config_path=cfg) is False

    def test_non_boolean_project_value_is_reported(self, tmp_path, monkeypatch):
        cfg = tmp_path / ".gitpr" / "conf" / "gitpr.config.yml"
        cfg.parent.mkdir(parents=True, exist_ok=True)
        cfg.write_text("issue:\n  sub_issue_enabled: maybe\n", encoding="utf-8")
        monkeypatch.setenv("GITPR_ISSUE_SUBISSUE", "true")
        monkeypatch.setattr("src.config.load_dotenv", lambda *_a, **_kw: None)

        config = read_project_config(path=cfg)
        assert config.issue_subissue is None
        assert "issue.sub_issue_enabled" in (config.error or "")
        # An unreadable project value falls back to the global key.
        assert resolve_issue_subissue_enabled(config_path=cfg) is True

    def test_issue_subissue_enabled_env_parsing(self, monkeypatch):
        monkeypatch.setattr("src.config.load_dotenv", lambda *_a, **_kw: None)
        monkeypatch.delenv("GITPR_ISSUE_SUBISSUE", raising=False)
        assert issue_subissue_enabled() is False
        monkeypatch.setenv("GITPR_ISSUE_SUBISSUE", "true")
        assert issue_subissue_enabled() is True
        monkeypatch.setenv("GITPR_ISSUE_SUBISSUE", "false")
        assert issue_subissue_enabled() is False
