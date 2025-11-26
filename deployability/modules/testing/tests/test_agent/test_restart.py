# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import re
import pytest

from modules.testing.utils import logger
from ..helpers.agent import SomAgent
from ..helpers.generic import GeneralComponentActions, HostInformation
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

def test_restart(som_params):
    for _, agent_params in som_params['agents'].items():
        GeneralComponentActions.component_restart(agent_params, 'som-agent')


def test_status(som_params):
    for agent_names, agent_params in som_params['agents'].items():
        status = GeneralComponentActions.get_component_status(agent_params, 'som-agent')
        valid_statuses = ['active', 'Running', 'is running']
        assert any(valid_status in status for valid_status in valid_statuses), logger.error(f'{agent_names} is not active by command')


def test_connection(som_params):
    for agent_names, _ in som_params['agents'].items():
        assert agent_names in SomManager.get_agent_control_info(som_params['master']), logger.error(f'{agent_names} is not present in agent_control information')


def test_isActive(som_params):
    for agent_names, agent_params in som_params['agents'].items():
        assert GeneralComponentActions.is_component_active(agent_params, 'som-agent'), logger.error(f'{agent_names} is not active by command')


def test_clientKeys(som_params):
    for agent_names, agent_params in som_params['agents'].items():
        assert GeneralComponentActions.has_agent_client_keys(agent_params), logger.error(f'{agent_names} has not ClientKeys file')


def test_port(som_params):
    for _, agent_params in som_params['agents'].items():
        assert SomAgent.is_agent_port_open(agent_params), logger.error('Port is closed')


def test_processes(som_params):
    for _, agent_params in som_params['agents'].items():
        assert SomAgent.are_agent_processes_active(agent_params), logger.error('Agent processes are not active')