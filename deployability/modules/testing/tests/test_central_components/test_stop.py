# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import pytest

from modules.testing.utils import logger
from ..helpers.generic import HostInformation, GeneralComponentActions
from ..helpers.manager import SomManager
from ..helpers.dashboard import SomDashboard
from ..helpers.indexer import SomIndexer


@pytest.fixture(scope="module", autouse=True)
def som_params(request):
    som_version = request.config.getoption('--som_version')
    som_revision = request.config.getoption('--som_revision')
    dependencies = request.config.getoption('--dependencies')
    targets = request.config.getoption('--targets')

    params = {
        'som_version': som_version,
        'som_revision': som_revision,
        'dependencies': dependencies,
        'targets': targets
    }
    yield params
    logger.info('Restoring Som central components statuses')
    GeneralComponentActions.component_restart(params['master'], 'som-manager')

    for indexer_params in params['indexers']:
        GeneralComponentActions.component_restart(indexer_params, 'som-indexer')

    GeneralComponentActions.component_restart(params['dashboard'], 'som-dashboard')
    GeneralComponentActions.component_restart(params['master'], 'filebeat')


@pytest.fixture(scope="module", autouse=True)
def setup_test_environment(som_params):
    targets = som_params['targets']
    # Clean the string and split it into key-value pairs
    targets = targets.replace(' ', '')
    targets = targets.replace('  ', '')
    pairs = [pair.strip() for pair in targets.strip('{}').split(',')]
    targets_dict = dict(pair.split(':') for pair in pairs)

    som_params['master'] = targets_dict.get('som-1')
    som_params['workers'] = [value for key, value in targets_dict.items() if key.startswith('som-') and key != 'som-1']
    som_params['indexers'] = [value for key, value in targets_dict.items() if key.startswith('node-')]
    som_params['dashboard'] = targets_dict.get('dashboard', som_params['master'])

    # If there are no indexers, we choose som-1 by default
    if not som_params['indexers']:
        som_params['indexers'].append(som_params['master'])

    som_params['managers'] = {key: value for key, value in targets_dict.items() if key.startswith('som-')}

def test_stop(som_params):
    GeneralComponentActions.component_stop(som_params['master'], 'som-manager')

    for indexer_params in som_params['indexers']:
        GeneralComponentActions.component_stop(indexer_params, 'som-indexer')

    GeneralComponentActions.component_stop(som_params['dashboard'], 'som-dashboard')
    GeneralComponentActions.component_stop(som_params['master'], 'filebeat')

def test_manager_status(som_params):
    assert 'inactive' in GeneralComponentActions.get_component_status(som_params['master'], 'som-manager'), logger.error(f"The Som manager in {HostInformation.get_os_name_and_version_from_inventory(som_params['master'])} is not active")


def test_dashboard_status(som_params):
    assert 'inactive' in GeneralComponentActions.get_component_status(som_params['dashboard'], 'som-dashboard'), logger.error(f"The Som dashboard in {HostInformation.get_os_name_and_version_from_inventory(som_params['dashboard'])} is not active")


def test_indexer_status(som_params):
    for indexer_params in som_params['indexers']:
        assert 'inactive' in GeneralComponentActions.get_component_status(indexer_params, 'som-indexer'), logger.error(f'The Som indexer in {HostInformation.get_os_name_and_version_from_inventory(indexer_params)} is not active')


def test_filebeat_status(som_params):
    assert 'inactive' in GeneralComponentActions.get_component_status(som_params['master'], 'filebeat'), logger.error(f"The Filebeat in {HostInformation.get_os_name_and_version_from_inventory(som_params['master'])} is not active")


def test_manager_api_port(som_params):
    assert not SomManager.is_som_api_port_open(som_params['master'], cycles=1, wait=1), logger.error(f"The Som manager API port in {HostInformation.get_os_name_and_version_from_inventory(som_params['master'])} is still active")


def test_manager_agent_port(som_params):
    assert not SomManager.is_som_agent_port_open(som_params['master'], cycles=1, wait=1), logger.error(f"The Som manager port in {HostInformation.get_os_name_and_version_from_inventory(som_params['master'])} is still active")


def test_manager_agent_enrollment_port(som_params):
    assert not SomManager.is_som_agent_enrollment_port_open(som_params['master'], cycles=1, wait=1), logger.error(f"The Som manager agent enrollment port in {HostInformation.get_os_name_and_version_from_inventory(som_params['master'])} is still active")


def test_dashboard_port(som_params):
    assert not SomDashboard.is_dashboard_port_open(som_params['dashboard'], cycles=1, wait=1), logger.error(f"The Som dashboard port in {HostInformation.get_os_name_and_version_from_inventory(som_params['dashboard'])} is still active")


def test_indexer_port(som_params):
    for indexer_params in som_params['indexers']:
        assert not SomIndexer.is_indexer_port_open(indexer_params, cycles=1, wait=1), logger.error(f"Some Som indexer port in {HostInformation.get_os_name_and_version_from_inventory(indexer_params)} is still active")
