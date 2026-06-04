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
from datetime import datetime
from unittest.mock import patch

import pytz

from superset.utils.dates import datetime_to_epoch, now_as_float


def test_datetime_to_epoch_unix_epoch():
    """Epoch start should return 0."""
    dttm = datetime(1970, 1, 1)
    assert datetime_to_epoch(dttm) == 0.0


def test_datetime_to_epoch_known_date():
    """A known timestamp should produce the expected millisecond value."""
    dttm = datetime(2020, 1, 1, 0, 0, 0)
    expected_ms = 1577836800000.0
    assert datetime_to_epoch(dttm) == expected_ms


def test_datetime_to_epoch_with_timezone():
    """Timezone-aware datetimes should be converted to UTC before computing epoch."""
    eastern = pytz.timezone("US/Eastern")
    dttm = eastern.localize(datetime(2020, 1, 1, 0, 0, 0))
    # US/Eastern is UTC-5, so midnight EST = 5:00 UTC
    expected_ms = (1577836800 + 5 * 3600) * 1000.0
    assert datetime_to_epoch(dttm) == expected_ms


def test_datetime_to_epoch_utc_timezone():
    """UTC-aware datetime should give the same result as naive."""
    naive = datetime(2020, 6, 15, 12, 0, 0)
    aware = pytz.utc.localize(naive)
    assert datetime_to_epoch(naive) == datetime_to_epoch(aware)


def test_now_as_float_returns_positive():
    """now_as_float should return a positive number of milliseconds."""
    result = now_as_float()
    assert result > 0


def test_now_as_float_is_recent():
    """now_as_float should be close to the mocked value."""
    fake_now = datetime(2023, 6, 1, 12, 0, 0)
    with patch("superset.utils.dates.datetime") as mock_dt:
        mock_dt.utcnow.return_value = fake_now
        result = now_as_float()
    expected = datetime_to_epoch(fake_now)
    assert result == expected
