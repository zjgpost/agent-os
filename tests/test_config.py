"""配置模块测试。"""

import pytest

from agent_os.config import Settings, get_settings


def test_default_settings():
    settings = Settings()
    assert settings.app_name == "Agent OS"
    assert settings.log_level == "INFO"
    assert settings.llm_model == "claude-3-5-sonnet-20240620"


def test_log_level_validation():
    with pytest.raises(ValueError):
        Settings(log_level="invalid")


def test_get_settings_singleton():
    s1 = get_settings()
    s2 = get_settings()
    assert s1 is s2
