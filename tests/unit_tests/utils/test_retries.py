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

from superset.utils.retries import retry_call


def test_retry_call_success_no_retry():
    """Function that succeeds on first call should not retry."""
    call_count = 0

    def func() -> str:
        nonlocal call_count
        call_count += 1
        return "ok"

    result = retry_call(func, max_tries=3, interval=0)
    assert result == "ok"
    assert call_count == 1


def test_retry_call_with_args_and_kwargs():
    """Should forward positional and keyword arguments to the target function."""
    received: dict = {}

    def func(a: int, b: int, key: str = "") -> str:
        received["args"] = (a, b)
        received["kwargs"] = {"key": key}
        return "done"

    retry_call(func, max_tries=1, interval=0, fargs=[1, 2], fkwargs={"key": "val"})
    assert received["args"] == (1, 2)
    assert received["kwargs"] == {"key": "val"}


def test_retry_call_retries_on_exception():
    """Should retry the specified number of times before giving up."""
    call_count = 0

    def func() -> None:
        nonlocal call_count
        call_count += 1
        raise ValueError("fail")

    with pytest.raises(ValueError, match="fail"):
        retry_call(func, exception=ValueError, max_tries=3, interval=0)
    assert call_count == 3


def test_retry_call_succeeds_after_retries():
    """Should return the result when the function eventually succeeds."""
    call_count = 0

    def func() -> str:
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise ValueError("fail")
        return "success"

    result = retry_call(func, exception=ValueError, max_tries=3, interval=0)
    assert result == "success"
    assert call_count == 3


def test_retry_call_only_catches_specified_exception():
    """Should not catch exceptions that are not in the exception parameter."""
    call_count = 0

    def func() -> None:
        nonlocal call_count
        call_count += 1
        raise TypeError("wrong type")

    with pytest.raises(TypeError, match="wrong type"):
        retry_call(func, exception=ValueError, max_tries=3, interval=0)
    assert call_count == 1
