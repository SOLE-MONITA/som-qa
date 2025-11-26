# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import re
import pytest

from modules.testing.utils import logger
from ..helpers.agent import SomAgent
from ..helpers.constants import SOM_ROOT, WINDOWS_ROOT_DIR, MACOS_ROOT_DIR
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
    som_params['agents'] = [value for key, value in targets_dict.items() if key.startswith('agent')]
    som_params['indexers'] = [value for key, value in targets_dict.items() if key.startswith('node-')]
    som_params['dashboard'] = targets_dict.get('dashboard', som_params['master'])

    # If there are no indexers, we choose som-1 by default
    if not som_params['indexers']:
        som_params['indexers'].append(som_params['master'])
    som_params['managers'] = {key: value for key, value in targets_dict.items() if key.startswith('som-')}
    som_params['agents'] = {key + '-' + re.findall(r'agent-(.*?)/', value)[0].replace('.',''): value for key, value in targets_dict.items() if key.startswith('agent')}

    updated_agents = {}
    for agent_name, agent_params in som_params['agents'].items():
        Utils.check_inventory_connection(agent_params)
        if GeneralComponentActions.is_component_active(agent_params, 'som-agent') and GeneralComponentActions.has_agent_client_keys(agent_params):
            if HostInformation.get_client_keys(agent_params) != []:
                client_name = HostInformation.get_client_keys(agent_params)[0]['name']
                updated_agents[client_name] = agent_params
            else:
                updated_agents[agent_name] = agent_params
        if updated_agents != {}:
            som_params['agents'] = updated_agents

def test_installation(som_params):
    # Checking connection
    for _, manager_params in som_params['managers'].items():
        Utils.check_inventory_connection(manager_params)

    # Certs creation, firewall management and Manager installation
    for agent_name, agent_params in som_params['agents'].items():
        HostConfiguration.disable_firewall(agent_params)


    if HostInformation.dir_exists(som_params['master'], SOM_ROOT):
        logger.info(f'Manager is already installed in {HostInformation.get_os_name_and_version_from_inventory(som_params["master"])}')
    else:
        HostConfiguration.disable_firewall(manager_params)
        HostConfiguration.certs_create(som_params['som_version'], som_params['master'], som_params['dashboard'], som_params['indexers'], som_params['workers'], som_params['live'])
        SomManager.install_manager(som_params['master'], 'som-1', som_params['som_version'], som_params['live'])
    assert HostInformation.dir_exists(som_params['master'], SOM_ROOT), logger.error(f'The {SOM_ROOT} is not present in {HostInformation.get_os_name_and_version_from_inventory(som_params["master"])}')

    # Agent installation
    for agent_name, agent_params in som_params['agents'].items():
        SomAgent.install_agent(agent_params, agent_name, som_params['som_version'], som_params['som_revision'], som_params['live'])


    # Testing installation directory
    for agent in som_params['agents'].values():
        os_type = HostInformation.get_os_type(agent)
        if os_type == 'linux':
            path_to_check = SOM_ROOT
        elif os_type == 'windows':
            path_to_check = WINDOWS_ROOT_DIR
        elif os_type == 'macos':
            path_to_check = MACOS_ROOT_DIR
        assert HostInformation.dir_exists(agent, path_to_check), logger.error(f'The {path_to_check} is not present in {HostInformation.get_os_name_and_version_from_inventory(agent)}')


def test_status(som_params):
    for agent in som_params['agents'].values():
        agent_status = GeneralComponentActions.get_component_status(agent, 'som-agent')
        valid_statuses = ['loaded', 'Stopped', 'not running']
        assert any(valid_status in agent_status for valid_status in valid_statuses), logger.error(f'The {HostInformation.get_os_name_and_version_from_inventory(agent)} status is not loaded')
