# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import pytest

from modules.testing.utils import logger
from ..helpers.constants import SOM_ROOT
from ..helpers.executor import SomAPI
from ..helpers.generic import HostConfiguration, HostInformation, GeneralComponentActions
from ..helpers.manager import SomManager
from ..helpers.indexer import SomIndexer
from ..helpers.dashboard import SomDashboard
from ..helpers.central import SomCentralComponents
from ..helpers.utils import Utils


@pytest.fixture(scope="module", autouse=True)
def som_params(request):
    som_version = request.config.getoption('--som_version')
    som_revision = request.config.getoption('--som_revision')
    dependencies = request.config.getoption('--dependencies')
    targets = request.config.getoption('--targets')
    live = request.config.getoption('--live')

    return {
        'som_version': som_version,
        'som_revision': som_revision,
        'dependencies': dependencies,
        'targets': targets,
        'live': live
    }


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


def test_installation(som_params):
    # Disabling firewall for all managers
    for _, manager_params in som_params['managers'].items():
        Utils.check_inventory_connection(manager_params)
        HostConfiguration.disable_firewall(manager_params)

    # Certs create and scp from master to worker
    HostConfiguration.certs_create(som_params['som_version'], som_params['master'], som_params['dashboard'], som_params['indexers'], som_params['workers'], som_params['live'])

    # Install central components and perform checkfile testing
    for _, manager_params in som_params['managers'].items():
        SomCentralComponents.install_aio(manager_params, som_params['som_version'], som_params['live'])

    # Validation of directory of the components
    for manager in som_params['managers'].values():
        assert HostInformation.dir_exists(manager, SOM_ROOT), logger.error(f'The {SOM_ROOT} is not present in {HostInformation.get_os_name_and_version_from_inventory(manager)}')


def test_manager_status(som_params):
    assert 'active' in GeneralComponentActions.get_component_status(som_params['master'], 'som-manager'), logger.error(f'The Som manager in {HostInformation.get_os_name_and_version_from_inventory(som_params["master"])} is not active')

def test_manager_version(som_params):
    for manager in som_params['managers'].values():
        manager_status = GeneralComponentActions.get_component_version(manager)
        assert som_params['som_version'] in manager_status, logger.error(f"The version {HostInformation.get_os_name_and_version_from_inventory(manager)} is not {som_params['som_version']} by using commands")
        som_api = SomAPI(som_params['master'])
        assert som_params['som_version'] in SomManager.get_manager_version(som_api), logger.error(f"The version {HostInformation.get_os_name_and_version_from_inventory(manager)} is not {som_params['som_version']} in the API")


def test_manager_revision(som_params):
    for manager in som_params['managers'].values():
        manager_status = GeneralComponentActions.get_component_revision(manager)
        assert som_params['som_revision'] in manager_status, logger.error(f"The revision {HostInformation.get_os_name_and_version_from_inventory(manager)} is not {som_params['som_revision']} by using commands")
        som_api = SomAPI(som_params['master'])
        assert som_params['som_revision'] in str(SomManager.get_manager_revision(som_api)), logger.error(f"The revision {HostInformation.get_os_name_and_version_from_inventory(manager)} is not {som_params['som_revision']} in the API")


def test_manager_installed_directory(som_params):
    for manager in som_params['managers'].values():
        assert HostInformation.dir_exists(manager, SOM_ROOT), logger.error(f'The {SOM_ROOT} is not present in {HostInformation.get_os_name_and_version_from_inventory(manager)}')


def test_manager_api_port(som_params):
    assert SomManager.is_som_api_port_open(som_params['master']), logger.error(f"The Som manager's API port in {HostInformation.get_os_name_and_version_from_inventory(som_params['master'])} is closed")


def test_manager_agent_port(som_params):
    assert SomManager.is_som_agent_port_open(som_params['master']), logger.error(f"The Som manager port in {HostInformation.get_os_name_and_version_from_inventory(som_params['master'])} is closed")


def test_manager_agent_enrollment_port(som_params):
    assert SomManager.is_som_agent_enrollment_port_open(som_params['master']), logger.error(f"The Som manager agent enrollment port in {HostInformation.get_os_name_and_version_from_inventory(som_params['master'])} is closed")


def test_dashboard_status(som_params):
    assert 'active' in GeneralComponentActions.get_component_status(som_params['dashboard'], 'som-dashboard'), logger.error(f"The dashboard in {HostInformation.get_os_name_and_version_from_inventory(som_params['dashboard'])} is not active")
    som_api = SomAPI(som_params['dashboard'], component='dashboard')
    assert SomDashboard.is_dashboard_active(som_params['dashboard']), logger.error(f"The Som dashboard is not active in {HostInformation.get_os_name_and_version_from_inventory(som_params['dashboard'])}")


def test_dashboard_version(som_params):
    assert som_params['som_version'] == SomDashboard.get_dashboard_version(som_params['dashboard']), logger.error(f"There is dismatch in the Som dashboard version in {HostInformation.get_os_name_and_version_from_inventory(som_params['dashboard'])}")


def test_dashboard_nodes(som_params):
    som_api = SomAPI(som_params['dashboard'], component='dashboard')
    assert SomDashboard.are_dashboard_nodes_working(som_api), logger.error(f"There is a problem in the Som dashboard node in {HostInformation.get_os_name_and_version_from_inventory(som_params['dashboard'])}")


def test_dashboard_keystore(som_params):
    assert SomDashboard.is_dashboard_keystore_working(som_params['dashboard']), logger.error(f"There is a problem in the Som dashboard keystore in {HostInformation.get_os_name_and_version_from_inventory(som_params['dashboard'])}")


def test_dashboard_port(som_params):
    assert SomDashboard.is_dashboard_port_open(som_params['dashboard']), logger.error(f"The Som dashboard port in {HostInformation.get_os_name_and_version_from_inventory(som_params['dashboard'])} is closed")


def test_indexer_status(som_params):
    for indexer_params in som_params['indexers']:
        assert 'active' in GeneralComponentActions.get_component_status(indexer_params, 'som-indexer'), logger.error(f'The Som indexer in {HostInformation.get_os_name_and_version_from_inventory(indexer_params)} is not active')


def test_indexer_clusters_status(som_params):
    for indexer_params in som_params['indexers']:
        som_api = SomAPI(indexer_params, component='indexer')
        assert SomIndexer.is_index_cluster_working(som_api, indexer_params), logger.error(f'There is a problem in a Som indexer cluster in {HostInformation.get_os_name_and_version_from_inventory(indexer_params)}')


def test_indexer_indexes(som_params):
    for indexer_params in som_params['indexers']:
        som_api = SomAPI(indexer_params, component='indexer')
        assert SomIndexer.are_indexes_working(som_api, indexer_params), logger.error(f'There is a problem in a Som indexer index in {HostInformation.get_os_name_and_version_from_inventory(indexer_params)}')


def test_indexer_internalUsers(som_params):
    for indexer_params in som_params['indexers']:
        assert SomIndexer.are_indexer_internal_users_complete(indexer_params), logger.error(f'There is a problem in a Som indexer internal user in {HostInformation.get_os_name_and_version_from_inventory(indexer_params)}')


def test_indexer_version(som_params):
    for indexer_params in som_params['indexers']:
        assert som_params['som_version'] == SomIndexer.get_indexer_version(indexer_params), logger.error(f'There is dismatch in Som indexer version in {HostInformation.get_os_name_and_version_from_inventory(indexer_params)}')


def test_indexer_port(som_params):
    for indexer_params in som_params['indexers']:
        assert SomIndexer.is_indexer_port_open(indexer_params), logger.error(f"Some Som indexer port in {HostInformation.get_os_name_and_version_from_inventory(indexer_params)} is closed")


def test_filebeat_status(som_params):
    assert 'active' in GeneralComponentActions.get_component_status(som_params['master'], 'filebeat'), logger.error(f"The Filebeat in {HostInformation.get_os_name_and_version_from_inventory(som_params['master'])} is not active")


def test_indexer_conexion(som_params):
    for indexer_params in som_params['indexers']:
        assert SomManager.get_indexer_status(indexer_params), logger.error(f'IndexerConnector initialization failed {HostInformation.get_os_name_and_version_from_inventory(indexer_params)}')
