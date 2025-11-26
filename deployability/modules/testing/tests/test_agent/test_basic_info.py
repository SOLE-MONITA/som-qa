# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import re
import pytest

from modules.testing.utils import logger
from ..helpers.agent import SomAgent, SomAPI, get_agent_from_inventory
from ..helpers.constants import SOM_ROOT, WINDOWS_ROOT_DIR, MACOS_ROOT_DIR
from ..helpers.generic import HostInformation, GeneralComponentActions, Waits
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


def test_som_os_version(som_params):
    som_api = SomAPI(som_params['master'])
    for agent_names, agent_params in som_params['agents'].items():
        path_to_check = ''
        os_type = HostInformation.get_os_type(agent_params)

        if os_type == 'linux':
            path_to_check = SOM_ROOT
        elif os_type == 'windows':
            path_to_check = WINDOWS_ROOT_DIR
        elif os_type == 'macos':
            path_to_check = MACOS_ROOT_DIR

        assert HostInformation.dir_exists(agent_params, path_to_check), logger.error(f'The {path_to_check} is not present in {HostInformation.get_os_name_and_version_from_inventory(agent_params)}')

        expected_condition_func = lambda: 'active' == SomAgent.get_agent_status(som_api, agent_names)
        Waits.dynamic_wait(expected_condition_func, cycles=20, waiting_time=30)

        agent = get_agent_from_inventory(agent_params)
        agent_version = agent.get_os_version()
        agent_api_version = SomAgent.get_agent_os_version_by_name(som_api, agent_names)
        logger.debug(f"Version obtained from agent: {agent_version}")
        logger.debug(f"Version obtained from Som API: {agent_api_version}")
        assert agent_version in agent_api_version, logger.error('There is a mismatch between the OS version and the OS version of the installed agent')

        if os_type == 'macos':
            os_name = 'macos'
        elif os_type == 'windows':
            os_name = 'windows'
        elif os_type == 'linux':
            os_name = HostInformation.get_os_name_from_inventory(agent_params)

        assert os_name in SomAgent.get_agent_os_name_by_name(som_api, agent_names).replace(' ', ''),  logger.error('There is a mismatch between the OS name and the OS name of the installed agent')

def test_som_version(som_params):
    for _, agent_params in som_params['agents'].items():
        assert som_params['som_version'] in GeneralComponentActions.get_component_version(agent_params), logger.error(f"The version {HostInformation.get_os_name_and_version_from_inventory(agent_params)} is not {som_params['som_version']} by command")


def test_som_revision(som_params):
    for _, agent_params in som_params['agents'].items():
        assert som_params['som_revision'] in GeneralComponentActions.get_component_revision(agent_params), logger.error(f"The revision {HostInformation.get_os_name_and_version_from_inventory(agent_params)} is not {som_params['som_revision']} by command")
