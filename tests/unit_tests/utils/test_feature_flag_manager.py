# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
from unittest.mock import MagicMock

from superset.utils.feature_flag_manager import FeatureFlagManager


def _make_app(
    default_flags: dict[str, bool] | None = None,
    feature_flags: dict[str, bool] | None = None,
    get_func: object = None,
    is_enabled_func: object = None,
) -> MagicMock:
    """Create a mock Flask app with the expected config keys."""
    app = MagicMock()
    app.config = {
        "DEFAULT_FEATURE_FLAGS": default_flags or {},
        "FEATURE_FLAGS": feature_flags or {},
        "GET_FEATURE_FLAGS_FUNC": get_func,
        "IS_FEATURE_ENABLED_FUNC": is_enabled_func,
    }
    return app


def test_get_feature_flags_returns_merged_flags():
    """Merged default + override flags should be returned."""
    app = _make_app(
        default_flags={"A": True, "B": False},
        feature_flags={"B": True, "C": True},
    )
    mgr = FeatureFlagManager()
    mgr.init_app(app)
    flags = mgr.get_feature_flags()
    assert flags == {"A": True, "B": True, "C": True}


def test_is_feature_enabled_true():
    """Should return True for an enabled feature."""
    app = _make_app(default_flags={"FEATURE_X": True})
    mgr = FeatureFlagManager()
    mgr.init_app(app)
    assert mgr.is_feature_enabled("FEATURE_X") is True


def test_is_feature_enabled_false():
    """Should return False for a disabled feature."""
    app = _make_app(default_flags={"FEATURE_X": False})
    mgr = FeatureFlagManager()
    mgr.init_app(app)
    assert mgr.is_feature_enabled("FEATURE_X") is False


def test_is_feature_enabled_unknown_feature():
    """Should return False for a feature not in the flags dict."""
    app = _make_app(default_flags={"FEATURE_X": True})
    mgr = FeatureFlagManager()
    mgr.init_app(app)
    assert mgr.is_feature_enabled("NONEXISTENT") is False


def test_get_feature_flags_custom_func():
    """Should delegate to GET_FEATURE_FLAGS_FUNC when set."""
    custom_func = MagicMock(return_value={"CUSTOM": True})
    app = _make_app(
        default_flags={"A": True},
        get_func=custom_func,
    )
    mgr = FeatureFlagManager()
    mgr.init_app(app)
    flags = mgr.get_feature_flags()
    assert flags == {"CUSTOM": True}
    custom_func.assert_called_once()


def test_is_feature_enabled_custom_func():
    """Should use IS_FEATURE_ENABLED_FUNC when set."""
    is_enabled_func = MagicMock(return_value=True)
    app = _make_app(
        default_flags={"FEATURE_X": False},
        is_enabled_func=is_enabled_func,
    )
    mgr = FeatureFlagManager()
    mgr.init_app(app)
    assert mgr.is_feature_enabled("FEATURE_X") is True
    is_enabled_func.assert_called_once_with("FEATURE_X", False)


def test_is_feature_enabled_custom_func_unknown_feature():
    """IS_FEATURE_ENABLED_FUNC with unknown feature should return False."""
    is_enabled_func = MagicMock(return_value=True)
    app = _make_app(
        default_flags={"FEATURE_X": True},
        is_enabled_func=is_enabled_func,
    )
    mgr = FeatureFlagManager()
    mgr.init_app(app)
    assert mgr.is_feature_enabled("NONEXISTENT") is False
    is_enabled_func.assert_not_called()


def test_feature_flags_override_takes_precedence():
    """FEATURE_FLAGS should override DEFAULT_FEATURE_FLAGS."""
    app = _make_app(
        default_flags={"A": True, "B": True},
        feature_flags={"A": False},
    )
    mgr = FeatureFlagManager()
    mgr.init_app(app)
    assert mgr.is_feature_enabled("A") is False
    assert mgr.is_feature_enabled("B") is True
