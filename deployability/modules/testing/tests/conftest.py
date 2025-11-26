# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import pytest

def pytest_addoption(parser):
    parser.addoption('--som_version', required=False, help='som version to test files.')
    parser.addoption('--som_revision', required=False, help='Som revision to test.')
    parser.addoption('--system', required=False, help='OS version where som was installed.')
    parser.addoption('--component', required=False, help='Component to be tested.')
    parser.addoption('--dependencies', required=False, help='Dependency to be tested.')
    parser.addoption('--targets', required=False, help='Targets to be tested.')
    parser.addoption('--live', required=True, help='Packages repository.')

@pytest.fixture(scope='session')
def som_version(request):

    return request.config.getoption('som_version')


@pytest.fixture(scope='session')
def som_revision(request):

    return request.config.getoption('som_revision')


@pytest.fixture(scope='session')
def system(request):

    return request.config.getoption('system')


@pytest.fixture(scope='session')
def component(request):

    return request.config.getoption('component')


@pytest.fixture(scope='session')
def dependencies(request) -> dict | None:

    return request.config.getoption('dependencies')

@pytest.fixture(scope='session')
def targets(request) -> dict | None:

    return request.config.getoption('targets')


@pytest.fixture(scope='session')
def live(request) -> bool | None:
    live_value = request.config.getoption('live')

    return live_value.lower() == 'true' if live_value else None
