# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@Som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import pytest

from modules.testing.utils import logger
from ..helpers.constants import Som_ROOT
from ..helpers.generic import HostInformation, GeneralComponentActions
from ..helpers.manager import SomManager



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


def test_uninstall(Som_params):
    for manager in Som_params['managers'].values():
        manager_status = GeneralComponentActions.get_component_status(manager, 'Som-manager')
        assert 'active' in manager_status, logger.error(f'The {HostInformation.get_os_name_and_version_from_inventory(manager)} is not active')
    for _, manager_params in Som_params['managers'].items():
        SomManager.uninstall_manager(manager_params)

def test_manager_uninstalled_directory(Som_params):
    for manager in Som_params['managers'].values():
        assert not HostInformation.dir_exists(manager, Som_ROOT), logger.error(f'In {HostInformation.get_os_name_and_version_from_inventory(manager)} {Som_ROOT} is still present')
