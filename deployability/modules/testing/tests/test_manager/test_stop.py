# Copyright (C) 2015, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is a free software; you can redistribute it and/or modify it under the terms of GPLv2

import pytest

from modules.testing.utils import logger
from ..helpers.generic import HostInformation, GeneralComponentActions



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
    for worker in params['workers']:
        GeneralComponentActions.component_restart(worker, 'som-manager')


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
    for workers in som_params['workers']:
        GeneralComponentActions.component_stop(workers, 'som-manager')

    assert 'active ' in GeneralComponentActions.get_component_status(som_params['master'], 'som-manager'), logger.error(f"The {HostInformation.get_os_name_and_version_from_inventory(som_params['master'])} is not active")
    for worker in som_params['workers']:
        assert 'inactive ' in GeneralComponentActions.get_component_status(workers, 'som-manager'), logger.error(f'The {HostInformation.get_os_name_and_version_from_inventory(worker)} is not active')
