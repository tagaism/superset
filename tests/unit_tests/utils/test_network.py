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
import socket
import subprocess
from unittest.mock import MagicMock, patch

from superset.utils.network import is_host_up, is_hostname_valid, is_port_open


def test_is_hostname_valid_with_localhost():
    """localhost should always be resolvable."""
    assert is_hostname_valid("localhost") is True


def test_is_hostname_valid_with_invalid_host():
    """A clearly invalid hostname should return False."""
    assert is_hostname_valid("this-host-does-not-exist-xyz123.invalid") is False


def test_is_hostname_valid_with_gaierror():
    """Should return False when getaddrinfo raises gaierror."""
    with patch("socket.getaddrinfo", side_effect=socket.gaierror):
        assert is_hostname_valid("any-host") is False


def test_is_port_open_returns_true_on_success():
    """Should return True when connection succeeds."""
    mock_socket = MagicMock()
    mock_socket.connect.return_value = None
    mock_socket.shutdown.return_value = None

    with (
        patch(
            "socket.getaddrinfo",
            return_value=[
                (socket.AF_INET, socket.SOCK_STREAM, 0, "", ("127.0.0.1", 80))
            ],
        ),
        patch("socket.socket", return_value=mock_socket),
    ):
        assert is_port_open("127.0.0.1", 80) is True

    mock_socket.settimeout.assert_called_once_with(5)
    mock_socket.connect.assert_called_once_with(("127.0.0.1", 80))
    mock_socket.shutdown.assert_called_once()
    mock_socket.close.assert_called_once()


def test_is_port_open_returns_false_on_connection_error():
    """Should return False when all connections fail."""
    mock_socket = MagicMock()
    mock_socket.connect.side_effect = OSError("Connection refused")

    with (
        patch(
            "socket.getaddrinfo",
            return_value=[
                (socket.AF_INET, socket.SOCK_STREAM, 0, "", ("127.0.0.1", 9999))
            ],
        ),
        patch("socket.socket", return_value=mock_socket),
    ):
        assert is_port_open("127.0.0.1", 9999) is False

    mock_socket.close.assert_called_once()


def test_is_host_up_returns_true_on_ping_success():
    """Should return True when ping returns exit code 0."""
    with patch("subprocess.call", return_value=0):
        assert is_host_up("127.0.0.1") is True


def test_is_host_up_returns_false_on_ping_failure():
    """Should return False when ping returns non-zero exit code."""
    with patch("subprocess.call", return_value=1):
        assert is_host_up("192.0.2.1") is False


def test_is_host_up_returns_false_on_timeout():
    """Should return False when ping times out."""
    with patch(
        "subprocess.call", side_effect=subprocess.TimeoutExpired(cmd="ping", timeout=5)
    ):
        assert is_host_up("192.0.2.1") is False
