# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import pytest

from modules.testing.utils import logger
from ..helpers.constants import SOM_ROOT
from ..helpers.executor import SomAPI
from ..helpers.generic import HostConfiguration, HostInformation, GeneralComponentActions
from ..helpers.manager import SomManager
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
    for manager_name, manager_params in som_params['managers'].items():
        Utils.check_inventory_connection(manager_params)
        HostConfiguration.disable_firewall(manager_params)

    # Certs create and scp from master to worker
    HostConfiguration.certs_create(som_params['som_version'], som_params['master'], som_params['dashboard'], som_params['indexers'], som_params['workers'], som_params['live'])

    for workers in som_params['workers']:
        HostConfiguration.scp_to(som_params['master'], workers, 'som-install-files.tar')

    # Install managers and perform checkfile testing
    for manager_name, manager_params in som_params['managers'].items():
        SomManager.install_manager(manager_params, manager_name, som_params['som_version'], som_params['live'])

    # Validation of activity and directory of the managers
    for manager in som_params['managers'].values():
        manager_status = GeneralComponentActions.get_component_status(manager, 'som-manager')
        assert 'active' in manager_status, logger.error(f'The {HostInformation.get_os_name_and_version_from_inventory(manager)} is not active')
        assert HostInformation.dir_exists(manager, SOM_ROOT), logger.error(f'The {SOM_ROOT} is not present in {HostInformation.get_os_name_and_version_from_inventory(manager)}')

    # Configuring cluster for all managers
    hex16_code = 'eecda366dded9b32bcfbf3b057bf3ede'
    for manager_name, manager_params in som_params['managers'].items():
        node_type = 'master' if manager_name == 'som-1' else 'worker'
        SomManager.configuring_clusters(manager_params, manager_name, node_type, som_params['master'], hex16_code, 'no')

    # Cluster info check
    cluster_info = SomManager.get_cluster_info(som_params['master'])
    for manager_name, manager_params in som_params['managers'].items():
        rest_of_managers = [k for k in som_params['managers'].keys() if k != manager_name]
        assert manager_name in cluster_info, logger.error(f'The cluster {manager_name} is not connected to {rest_of_managers}')


def test_manager_status(som_params):
    for manager in som_params['managers'].values():
        manager_status = GeneralComponentActions.get_component_status(manager, 'som-manager')
        assert 'active' in manager_status, logger.error(f'The {HostInformation.get_os_name_and_version_from_inventory(manager)} is not active')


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
