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

from superset.utils.class_utils import load_class_from_name


def test_load_class_from_name_builtin():
    """Should load a well-known stdlib class."""
    cls = load_class_from_name("collections.OrderedDict")
    from collections import OrderedDict

    assert cls is OrderedDict


def test_load_class_from_name_nested_module():
    """Should load a class from a nested module path."""
    cls = load_class_from_name("os.path.join")
    import os.path

    assert cls is os.path.join


def test_load_class_from_name_empty_string():
    """Should raise ValueError for empty string."""
    with pytest.raises(ValueError, match="Invalid class name"):
        load_class_from_name("")


def test_load_class_from_name_none():
    """Should raise ValueError for None-like falsy input."""
    with pytest.raises((ValueError, TypeError)):
        load_class_from_name(None)  # type: ignore[arg-type,unused-ignore]


def test_load_class_from_name_nonexistent_module():
    """Should raise ModuleNotFoundError for a bad module path."""
    with pytest.raises(ModuleNotFoundError):
        load_class_from_name("nonexistent_module_xyz.SomeClass")


def test_load_class_from_name_nonexistent_attribute():
    """Should raise AttributeError if the class doesn't exist in the module."""
    with pytest.raises(AttributeError):
        load_class_from_name("collections.NonExistentClass")


def test_load_class_from_name_single_segment():
    """A single-segment name (no dot) should attempt import of empty module."""
    with pytest.raises((ModuleNotFoundError, ValueError)):
        load_class_from_name("JustAClassName")
