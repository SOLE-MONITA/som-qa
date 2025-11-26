# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import re
import pytest

from modules.testing.utils import logger
from ..helpers.agent import SomAgent
from ..helpers.constants import SOM_ROOT, WINDOWS_CONFIGURATIONS_DIR, WINDOWS_ROOT_DIR, MACOS_ROOT_DIR, MACOS_CONFIGURATIONS_DIR
from ..helpers.generic import HostInformation, GeneralComponentActions, Waits
from ..helpers.manager import SomManager, SomAPI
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

def test_uninstall(som_params):
    for agent_names, agent_params in som_params['agents'].items():
        assert GeneralComponentActions.is_component_active(agent_params, 'som-agent'), logger.error(f'{agent_names} is not Active before the installation')

        os_type = HostInformation.get_os_type(agent_params)
        if os_type == 'linux':
            path_to_check = SOM_ROOT
        elif os_type == 'windows':
            path_to_check = WINDOWS_ROOT_DIR
        elif os_type == 'macos':
            path_to_check = MACOS_ROOT_DIR

        assert HostInformation.dir_exists(agent_params, path_to_check), logger.error(f'The {path_to_check} is not present in the host {agent_names}')

    # Agent uninstallation
    for agent_names, agent_params in som_params['agents'].items():
        SomAgent.uninstall_agent(agent_params, som_params['som_version'], som_params['som_revision'])

    # Manager uninstallation status check
    for agent_names, agent_params in som_params['agents'].items():
        assert 'Disconnected' in SomManager.get_agent_control_info(som_params['master']), logger.error(f'{agent_names} is still connected in the Manager')


def test_agent_uninstalled_directory(som_params):
    for agent_names, agent_params in som_params['agents'].items():
        os_type = HostInformation.get_os_type(agent_params)
        if os_type == 'linux':
            path_to_check = SOM_ROOT
        elif os_type == 'windows':
            path_to_check = WINDOWS_CONFIGURATIONS_DIR
        elif os_type == 'macos':
            path_to_check = MACOS_CONFIGURATIONS_DIR

        assert not HostInformation.dir_exists(agent_params, path_to_check), logger.error(f'The {path_to_check} is still present in the agent {agent_names}')


def test_service(som_params):
    som_api = SomAPI(som_params['master'])
    for agent_names, agent_params in som_params['agents'].items():
        assert not GeneralComponentActions.is_component_active(agent_params, 'som-agent'), logger.error(f'{agent_names} is not inactive by command')

        expected_condition_func = lambda: 'disconnected' == SomAgent.get_agent_status(som_api, agent_names)
        Waits.dynamic_wait(expected_condition_func, cycles=20, waiting_time=30)


def test_port(som_params):
    for _, agent_params in som_params['agents'].items():
        assert not SomAgent.is_agent_port_open(agent_params), logger.error('Port is still opened')


def test_processes(som_params):
    for _, agent_params in som_params['agents'].items():
        assert not SomAgent.are_agent_processes_active(agent_params), logger.error('Agent processes are still active')
