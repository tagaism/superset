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
import pytest
from marshmallow import ValidationError

from superset.utils.schema import OneOfCaseInsensitive, validate_json


def test_one_of_case_insensitive_exact_match():
    """Exact case match should pass."""
    validator = OneOfCaseInsensitive(choices=["foo", "bar", "baz"])
    assert validator("foo") == "foo"


def test_one_of_case_insensitive_upper_case():
    """Upper-case input should pass when lower-case is in choices."""
    validator = OneOfCaseInsensitive(choices=["foo", "bar", "baz"])
    assert validator("FOO") == "FOO"


def test_one_of_case_insensitive_mixed_case():
    """Mixed-case input should pass."""
    validator = OneOfCaseInsensitive(choices=["foo", "bar", "baz"])
    assert validator("FoO") == "FoO"


def test_one_of_case_insensitive_invalid():
    """A value not in choices should raise ValidationError."""
    validator = OneOfCaseInsensitive(choices=["foo", "bar", "baz"])
    with pytest.raises(ValidationError):
        validator("qux")


def test_one_of_case_insensitive_non_string_choices():
    """Should work with non-string choices (integers)."""
    validator = OneOfCaseInsensitive(choices=[1, 2, 3])
    assert validator(1) == 1


def test_one_of_case_insensitive_non_string_invalid():
    """Non-string value not in choices should raise ValidationError."""
    validator = OneOfCaseInsensitive(choices=[1, 2, 3])
    with pytest.raises(ValidationError):
        validator(4)


def test_validate_json_valid_object():
    """Valid JSON object string should not raise."""
    validate_json('{"key": "value"}')


def test_validate_json_valid_array():
    """Valid JSON array should not raise."""
    validate_json("[1, 2, 3]")


def test_validate_json_valid_bytes():
    """Valid JSON as bytes should not raise."""
    validate_json(b'{"key": "value"}')


def test_validate_json_invalid():
    """Invalid JSON should raise ValidationError."""
    with pytest.raises(ValidationError, match="JSON not valid"):
        validate_json("{invalid json}")


def test_validate_json_empty_string():
    """Empty string is falsy and should not raise (short-circuits)."""
    validate_json("")


def test_validate_json_valid_primitives():
    """JSON primitives (number, string, bool, null) are valid JSON."""
    validate_json("42")
    validate_json('"hello"')
    validate_json("true")
    validate_json("null")
