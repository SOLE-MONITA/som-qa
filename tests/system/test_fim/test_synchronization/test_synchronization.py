"""
copyright: Copyright (C) 2015-2021, Som Inc.
           Created by Som, Inc. <info@som.com>.
           This program is free software; you can redistribute it and/or modify it under the terms of GPLv2
type: system
brief: Check that when FIM is activated, and the agent is running, the agent and manager are synchronization when
a change is performed in a monitored folder.
tier: 0
modules:
    - fim
components:
    - manager
    - agent
path: tests/system/test_fim/test_fim_synchronization/test_fim_synchronization.py
daemons:
    - som-syscheckd
os_platform:
    - linux
os_version:
    - Arch Linux
    - Amazon Linux 2
    - Amazon Linux 1
    - CentOS 8
    - CentOS 7
    - CentOS 6
    - Ubuntu Focal
    - Ubuntu Bionic
    - Ubuntu Xenial
    - Ubuntu Trusty
    - Debian Buster
    - Debian Stretch
    - Debian Jessie
    - Debian Wheezy
    - Red Hat 8
    - Red Hat 7
    - Red Hat 6
references:
    - https://github.com/som/som-qa/issues/2434
tags:
    - fim_synchronization
"""

import os
import pytest
import re
from time import sleep


from system import execute_wdb_query, get_agent_id
from som_testing.tools.system_monitoring import HostMonitor
from som_testing.tools.system import HostManager, clean_environment
from som_testing.tools import SOM_LOGS_PATH
from som_testing.fim import create_folder_file


pytestmark = [pytest.mark.one_manager_agent_env]

# Hosts
inventory_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                              'provisioning', 'one_manager_agent', 'inventory.yml')
host_manager = HostManager(inventory_path)
local_path = os.path.dirname(os.path.abspath(__file__))
messages_path = [os.path.join(local_path, 'data/messages.yml'),
                 os.path.join(local_path, 'data/delete_message.yml'),
                 os.path.join(local_path, 'data/wait_fim_scan.yml'),
                 os.path.join(local_path, 'data/agent_initializing_synchronization.yaml'),
                 os.path.join(local_path, 'data/manager_initializing_synchronization.yaml')
                 ]
tmp_path = os.path.join(local_path, 'tmp')
scheduled_mode = 'testdir1'
enviroment_files = [('som-manager', os.path.join(SOM_LOGS_PATH, 'ossec.log')),
                    ('som-agent1', os.path.join(SOM_LOGS_PATH, 'ossec.log'))]


@pytest.mark.parametrize('host', ['som-agent1', 'som-manager'])
@pytest.mark.parametrize('case', ['add', 'modify', 'delete'])
@pytest.mark.parametrize('folder_path', ['testdir1'])
def test_synchronization(folder_path, case, host):
    '''
    Description: The test will monitor a directory and apply changes when agent/manager is stopped.
    Finally, it will verify that the FIM 'Synchronization' event is generated
    in agent and manager side.

    som_min_version: 4.2.0

    parameters:
        - folder_path:
            type: str
            brief: Name of the folder that will be created in the test.
        - case:
            type: str
            brief: Name of the test case that will be created in the test.
        - host:
            type: str
            brief: Name of the endpoint  that will be use in the test.

    assertions:
        - Verify that FIM sync events are generated correctly on the manager and agent sides.

    input_description: Different test cases are included with Pytest parametrize.
                       The test cases are: add, modify and delete files.

    expected_output:
        - Different test cases are contained in external YAML file
          (agent_initializing_synchronization.yml and manager_initializing_synchronization.yaml)
    tags:
        - fim_basic_usage
        - scheduled
    '''
    message_path = messages_path[3]
    # Clear logs, create folder to monitored and restart the service
    create_folder_file(host_manager, folder_path)
    host_manager.control_service(host='som-agent1', service='som', state="restarted")

    # Check that the manager contains data to monitor
    try:
        HostMonitor(inventory_path=inventory_path,
                    messages_path=messages_path[0],
                    tmp_path=tmp_path).run()
    except Exception:
        host_manager.run_command('som-agent1', f'rm -rf {folder_path}')

    clean_environment(host_manager, enviroment_files)

    # Stop host
    host_manager.run_command(host, '/var/ossec/bin/som-control stop')

    if (case == 'add'):
        host_manager.run_command('som-agent1', f'touch {folder_path}/{folder_path}.txt')

    elif (case == 'modify'):
        host_manager.modify_file_content(host='som-agent1', path=folder_path, content=folder_path)

    else:
        host_manager.run_command('som-agent1', f'rm -rf {folder_path}')
        folder_path = f"'/{folder_path}/{folder_path}.txt'"
        query = " select * from fim_entry where full_path='\"{}\"'".format(folder_path)
        agent_id = get_agent_id(host_manager, 'som-manager')

    # Start host
    host_manager.run_command(host, '/var/ossec/bin/som-control start')

    if (host == 'som-manager'):
        message_path = messages_path[4]

    try:
        HostMonitor(inventory_path=inventory_path,
                    messages_path=message_path,
                    tmp_path=tmp_path).run()
        if (case == 'delete'):
            # Execute query to DB
            sleep(5)
            result = execute_wdb_query(f"{agent_id} {query}", 'som-manager', host_manager)

            assert result == '[]'

    finally:
        host_manager.run_command('som-agent1', f'rm -rf {folder_path}')
