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
from abc import ABC, abstractmethod
from typing import Any, Optional

from flask_appbuilder.models.sqla import Model
from flask_appbuilder.security.sqla.models import User

from superset.commands.utils import compute_owner_list, populate_owner_list


class BaseCommand(ABC):
    """
    Base class for all Command like Superset Logic objects
    """

    @abstractmethod
    def run(self) -> Any:
        """
        Run executes the command. Can raise command exceptions
        :raises: CommandException
        """

    @abstractmethod
    def validate(self) -> None:
        """
        Validate is normally called by run to validate data.
        Will raise exception if validation fails
        :raises: CommandException
        """


class BaseBulkDeleteCommand(BaseCommand):
    """
    Shared base for bulk-delete commands that follow the pattern:

    1. Look up models by IDs via ``dao.find_by_ids``
    2. Raise *not_found_error* when any ID is missing
    3. Check ownership for every model, raising *forbidden_error* on failure
    4. Delete the models via ``dao.delete``

    Subclasses only need to set the class-level attributes; override
    ``_validate_pre_delete`` to add domain-specific checks (e.g. blocking
    deletion when associated report schedules exist).
    """

    from superset.commands.exceptions import CommandException, ForbiddenError
    from superset.daos.base import BaseDAO

    dao: type[BaseDAO[Any]] = BaseDAO
    not_found_error: type[CommandException] = CommandException
    forbidden_error: type[ForbiddenError] = ForbiddenError

    def __init__(self, model_ids: list[int]) -> None:
        self._model_ids = model_ids
        self._models: Optional[list[Model]] = None

    def run(self) -> None:
        self.validate()
        assert self._models
        self.dao.delete(self._models)

    def validate(self) -> None:
        from superset import security_manager
        from superset.exceptions import SupersetSecurityException

        self._models = self.dao.find_by_ids(self._model_ids)
        if not self._models or len(self._models) != len(self._model_ids):
            raise self.not_found_error()
        self._validate_pre_delete()
        for model in self._models:
            try:
                security_manager.raise_for_ownership(model)
            except SupersetSecurityException as ex:
                raise self.forbidden_error() from ex

    def _validate_pre_delete(self) -> None:
        """Override to add domain-specific pre-delete validation."""


class CreateMixin:  # pylint: disable=too-few-public-methods
    @staticmethod
    def populate_owners(owner_ids: Optional[list[int]] = None) -> list[User]:
        """
        Populate list of owners, defaulting to the current user if `owner_ids` is
        undefined or empty. If current user is missing in `owner_ids`, current user
        is added unless belonging to the Admin role.

        :param owner_ids: list of owners by id's
        :raises OwnersNotFoundValidationError: if at least one owner can't be resolved
        :returns: Final list of owners
        """
        return populate_owner_list(owner_ids, default_to_user=True)


class UpdateMixin:
    @staticmethod
    def populate_owners(owner_ids: Optional[list[int]] = None) -> list[User]:
        """
        Populate list of owners. If current user is missing in `owner_ids`, current user
        is added unless belonging to the Admin role.

        :param owner_ids: list of owners by id's
        :raises OwnersNotFoundValidationError: if at least one owner can't be resolved
        :returns: Final list of owners
        """
        return populate_owner_list(owner_ids, default_to_user=False)

    @staticmethod
    def compute_owners(
        current_owners: Optional[list[User]],
        new_owners: Optional[list[int]],
    ) -> list[User]:
        """
        Handle list of owners for update events.

        :param current_owners: list of current owners
        :param new_owners: list of new owners specified in the update payload
        :returns: Final list of owners
        """
        return compute_owner_list(current_owners, new_owners)
