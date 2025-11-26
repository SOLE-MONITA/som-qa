# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@Som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import pytest

from modules.testing.utils import logger
from ..helpers.generic import HostInformation, GeneralComponentActions
from ..helpers.manager import SomManager
from ..helpers.dashboard import SomDashboard
from ..helpers.indexer import SomIndexer


@pytest.fixture(scope="module", autouse=True)
def Som_params(request):
    Som_version = request.config.getoption('--Som_version')
    Som_revision = request.config.getoption('--Som_revision')
    dependencies = request.config.getoption('--dependencies')
    targets = request.config.getoption('--targets')

    return {
        'Som_version': Som_version,
        'Som_revision': Som_revision,
        'dependencies': dependencies,
        'targets': targets
    }


@pytest.fixture(scope="module", autouse=True)
def setup_test_environment(Som_params):
    targets = Som_params['targets']
    # Clean the string and split it into key-value pairs
    targets = targets.replace(' ', '')
    targets = targets.replace('  ', '')
    pairs = [pair.strip() for pair in targets.strip('{}').split(',')]
    targets_dict = dict(pair.split(':') for pair in pairs)

    Som_params['master'] = targets_dict.get('Som-1')
    Som_params['workers'] = [value for key, value in targets_dict.items() if key.startswith('Som-') and key != 'Som-1']
    Som_params['indexers'] = [value for key, value in targets_dict.items() if key.startswith('node-')]
    Som_params['dashboard'] = targets_dict.get('dashboard', Som_params['master'])

    # If there are no indexers, we choose Som-1 by default
    if not Som_params['indexers']:
        Som_params['indexers'].append(Som_params['master'])

    Som_params['managers'] = {key: value for key, value in targets_dict.items() if key.startswith('Som-')}

def test_restart(Som_params):
    GeneralComponentActions.component_restart(Som_params['master'], 'Som-manager')

    for indexer_params in Som_params['indexers']:
        GeneralComponentActions.component_restart(indexer_params, 'Som-indexer')

    GeneralComponentActions.component_restart(Som_params['dashboard'], 'Som-dashboard')
    GeneralComponentActions.component_restart(Som_params['master'], 'filebeat')


def test_manager_status(Som_params):
    assert 'active' in GeneralComponentActions.get_component_status(Som_params['master'], 'Som-manager'), logger.error(f"The Som manager in {HostInformation.get_os_name_and_version_from_inventory(Som_params['master'])} is not active")


def test_dashboard_status(Som_params):
    assert 'active' in GeneralComponentActions.get_component_status(Som_params['dashboard'], 'Som-dashboard'), logger.error(f"The Som dashboard in {HostInformation.get_os_name_and_version_from_inventory(Som_params['dashboard'])} is not active")


def test_indexer_status(Som_params):
    for indexer_params in Som_params['indexers']:
        assert 'active' in GeneralComponentActions.get_component_status(indexer_params, 'Som-indexer'), logger.error(f'The Som indexer in {HostInformation.get_os_name_and_version_from_inventory(indexer_params)} is not active')


def test_filebeat_status(Som_params):
    assert 'active' in GeneralComponentActions.get_component_status(Som_params['master'], 'filebeat'), logger.error(f"The Filebeat in {HostInformation.get_os_name_and_version_from_inventory(Som_params['master'])} is not active")


def test_manager_api_port(Som_params):
    assert SomManager.is_Som_api_port_open(Som_params['master']),logger.error(f"The Som manager API port in {HostInformation.get_os_name_and_version_from_inventory(Som_params['master'])} is closed")


def test_manager_agent_port(Som_params):
    assert SomManager.is_Som_agent_port_open(Som_params['master']),logger.error(f"The Som manager API port in {HostInformation.get_os_name_and_version_from_inventory(Som_params['master'])} is closed")


def test_manager_agent_enrollment_port(Som_params):
    assert SomManager.is_Som_agent_enrollment_port_open(Som_params['master']),logger.error(f"The Som manager API port in {HostInformation.get_os_name_and_version_from_inventory(Som_params['master'])} is closed")


def test_dashboard_port(Som_params):
    assert SomDashboard.is_dashboard_port_open(Som_params['dashboard']),logger.error(f"The Som dashboard port in {HostInformation.get_os_name_and_version_from_inventory(Som_params['dashboard'])} is closed")


def test_indexer_port(Som_params):
    for indexer_params in Som_params['indexers']:
        assert SomIndexer.is_indexer_port_open(indexer_params),logger.error(f'Some Som indexer port in {HostInformation.get_os_name_and_version_from_inventory(indexer_params)} is closed')
