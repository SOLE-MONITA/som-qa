# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2
from typing import Literal

from pydantic import BaseModel, field_validator

class ExtraVars(BaseModel):
    """Extra vars for testing module."""
    component: Literal['manager', 'agent', 'central_components']
    som_version: str
    som_revision: str
    som_branch: str | None = None
    working_dir: str = '/tmp/tests'
    live: bool = False

class InputPayload(ExtraVars):
    """Input payload for testing module."""
    tests: list[str]
    targets: list[str]
    dependencies: list[str] | None = None
    cleanup: bool = True
    live: bool = False


    @field_validator('tests', mode='before')
    def validate_tests(cls, value) -> list[str]:
        """Validate tests names."""
        if type(value) is str:
            value = value.split(',')

        return value
