# Copyright (C) 2015-2022, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is free software; you can redistribute it and/or modify it under the terms of GPLv2
import os
import platform
import subprocess
import sys


if sys.platform == 'win32':
    SOM_PATH = os.path.join("C:", os.sep, "Program Files (x86)", "ossec-agent")
    SOM_CONF = os.path.join(SOM_PATH, 'ossec.conf')
    SOM_LOCAL_INTERNAL_OPTIONS = os.path.join(SOM_PATH, 'local_internal_options.conf')
    SOM_SOURCES = os.path.join('/', 'som')
    AGENT_CONF = os.path.join(SOM_PATH, 'shared', 'agent.conf')
    LOG_FILE_PATH = os.path.join(SOM_PATH, 'ossec.log')
    CLIENT_KEYS_PATH = os.path.join(SOM_PATH, 'client.keys')
    PREFIX = os.path.join('c:', os.sep)
    GEN_OSSEC = None
    SOM_API_CONF = None
    SOM_SECURITY_CONF = None
    API_LOG_FILE_PATH = None
    API_JSON_LOG_FILE_PATH = None
    API_LOG_FOLDER = None
    AGENT_STATISTICS_FILE = os.path.join(SOM_PATH, 'som-agent.state')
    LOGCOLLECTOR_STATISTICS_FILE = os.path.join(SOM_PATH, 'som-logcollector.state')
    REMOTE_STATISTICS_FILE = None
    ANALYSIS_STATISTICS_FILE = None
    UPGRADE_PATH = os.path.join(SOM_PATH, 'upgrade')
    AGENT_AUTH_BINARY_PATH = os.path.join(SOM_PATH, 'agent-auth.exe')
    ANALYSISD_BINARY_PATH = None
    HOSTS_FILE_PATH = os.path.join("C:", os.sep, "Windows", "System32", "drivers", "etc", "hosts")
    GLOBAL_DB_PATH = None
    SOM_UNIX_USER = 'som'
    SOM_UNIX_GROUP = 'som'
    GLOBAL_DB_PATH = os.path.join(SOM_PATH, 'queue', 'db', 'global.db')
    ARCHIVES_LOG_FILE_PATH = os.path.join(SOM_PATH, 'logs', 'archives', 'archives.log')
    ACTIVE_RESPONSE_BINARY_PATH = os.path.join(SOM_PATH, 'active-response', 'bin')
else:
    SOM_SOURCES = os.path.join('/', 'som')

    SOM_UNIX_USER = 'som'
    SOM_UNIX_GROUP = 'som'

    if sys.platform == 'darwin':
        SOM_PATH = os.path.join("/", "Library", "Ossec")
        PREFIX = os.path.join('/', 'private', 'var', 'root')
        GEN_OSSEC = None
    else:
        SOM_PATH = os.path.join("/", "var", "ossec")
        GEN_OSSEC = os.path.join(SOM_SOURCES, 'gen_ossec.sh')
        PREFIX = os.sep

    SOM_CONF_RELATIVE = os.path.join('etc', 'ossec.conf')
    SOM_LOCAL_INTERNAL_OPTIONS = os.path.join(SOM_PATH, 'etc', 'local_internal_options.conf')
    SOM_CONF = os.path.join(SOM_PATH, SOM_CONF_RELATIVE)
    AGENT_CONF = os.path.join(SOM_PATH, 'etc', 'shared', 'agent.conf')
    SOM_API_CONF = os.path.join(SOM_PATH, 'api', 'configuration', 'api.yaml')
    SOM_SECURITY_CONF = os.path.join(SOM_PATH, 'api', 'configuration', 'security', 'security.yaml')
    LOG_FILE_PATH = os.path.join(SOM_PATH, 'logs', 'ossec.log')
    CLIENT_KEYS_PATH = os.path.join(SOM_PATH, 'etc', 'client.keys')
    API_LOG_FILE_PATH = os.path.join(SOM_PATH, 'logs', 'api.log')
    API_JSON_LOG_FILE_PATH = os.path.join(SOM_PATH, 'logs', 'api.json')
    API_LOG_FOLDER = os.path.join(SOM_PATH, 'logs', 'api')
    ARCHIVES_LOG_FILE_PATH = os.path.join(SOM_PATH, 'logs', 'archives', 'archives.log')
    AGENT_STATISTICS_FILE = os.path.join(SOM_PATH, 'var', 'run', 'som-agentd.state')
    LOGCOLLECTOR_STATISTICS_FILE = os.path.join(SOM_PATH, 'var', 'run', 'som-logcollector.state')
    LOGCOLLECTOR_FILE_STATUS_PATH = os.path.join(SOM_PATH, 'queue', 'logcollector', 'file_status.json')
    REMOTE_STATISTICS_FILE = os.path.join(SOM_PATH, 'var', 'run', 'som-remoted.state')
    ANALYSIS_STATISTICS_FILE = os.path.join(SOM_PATH, 'var', 'run', 'som-analysisd.state')
    UPGRADE_PATH = os.path.join(SOM_PATH, 'var', 'upgrade')
    PYTHON_PATH = os.path.join(SOM_PATH, 'framework', 'python')
    AGENT_AUTH_BINARY_PATH = os.path.join(SOM_PATH, 'bin', 'agent-auth')
    ANALYSISD_BINARY_PATH = os.path.join(SOM_PATH, 'bin', 'som-analysisd')
    ACTIVE_RESPONSE_BINARY_PATH = os.path.join(SOM_PATH, 'active-response', 'bin')
    AGENT_GROUPS_BINARY_PATH = os.path.join(SOM_PATH, 'bin', 'agent_groups')

    if sys.platform == 'sunos5':
        HOSTS_FILE_PATH = os.path.join('/', 'etc', 'inet', 'hosts')
    else:
        HOSTS_FILE_PATH = os.path.join('/', 'etc', 'hosts')
    GLOBAL_DB_PATH = os.path.join(SOM_PATH, 'queue', 'db', 'global.db')

    try:
        import grp
        import pwd

        SOM_UID = pwd.getpwnam(SOM_UNIX_USER).pw_uid
        SOM_GID = grp.getgrnam(SOM_UNIX_GROUP).gr_gid
    except (ImportError, KeyError, ModuleNotFoundError):
        pass


def get_version():

    if platform.system() in ['Windows', 'win32']:
        with open(os.path.join(SOM_PATH, 'VERSION'), 'r') as f:
            version = f.read()
            return version[:version.rfind('\n')]

    else:  # Linux, sunos5, darwin, aix...
        return subprocess.check_output([
          f"{SOM_PATH}/bin/som-control", "info", "-v"
        ], stderr=subprocess.PIPE).decode('utf-8').rstrip()


def get_service():
    if platform.system() in ['Windows', 'win32']:
        return 'som-agent'

    else:  # Linux, sunos5, darwin, aix...
        service = subprocess.check_output([
          f"{SOM_PATH}/bin/som-control", "info", "-t"
        ], stderr=subprocess.PIPE).decode('utf-8').strip()

    return 'som-manager' if service == 'server' else 'som-agent'


_data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'data')

CUSTOM_RULES_PATH = os.path.join(SOM_PATH, 'etc', 'rules')
LOCAL_RULES_PATH = os.path.join(CUSTOM_RULES_PATH, 'local_rules.xml')
LOCAL_DECODERS_PATH = os.path.join(SOM_PATH, 'etc', 'decoders', 'local_decoder.xml')

SERVER_KEY_PATH = os.path.join(SOM_PATH, 'etc', 'manager.key')
SERVER_CERT_PATH = os.path.join(SOM_PATH, 'etc', 'manager.cert')

CLIENT_CUSTOM_KEYS_PATH = os.path.join(_data_path, 'sslmanager.key')
CLIENT_CUSTOM_CERT_PATH = os.path.join(_data_path, 'sslmanager.cert')

SOM_LOGS_PATH = os.path.join(SOM_PATH, 'logs')
ALERT_FILE_PATH = os.path.join(SOM_LOGS_PATH, 'alerts', 'alerts.json')
ALERT_LOGS_PATH = os.path.join(SOM_LOGS_PATH, 'alerts', 'alerts.log')
CLUSTER_LOGS_PATH = os.path.join(SOM_LOGS_PATH, 'cluster.log')
QUEUE_SOCKETS_PATH = os.path.join(SOM_PATH, 'queue', 'sockets')
QUEUE_ALERTS_PATH = os.path.join(SOM_PATH, 'queue', 'alerts')
QUEUE_DB_PATH = os.path.join(SOM_PATH, 'queue', 'db')
CLUSTER_SOCKET_PATH = os.path.join(SOM_PATH, 'queue', 'cluster')


AGENT_INFO_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, '.agent_info')
ANALYSISD_ANALISIS_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'analysis')
ANALYSISD_QUEUE_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'queue')
AUTHD_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'auth')
EXECD_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'com')
LOGCOLLECTOR_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'logcollector')
LOGTEST_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'logtest')
MONITORD_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'monitor')
REMOTED_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'remote')
SYSCHECKD_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'syscheck')
SOM_DB_SOCKET_PATH = os.path.join(QUEUE_DB_PATH, 'wdb')
MODULESD_WMODULES_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'wmodules')
MODULESD_DOWNLOAD_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'download')
MODULESD_CONTROL_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'control')
MODULESD_KREQUEST_SOCKET_PATH = os.path.join(QUEUE_SOCKETS_PATH, 'krequest')
MODULESD_C_INTERNAL_SOCKET_PATH = os.path.join(CLUSTER_SOCKET_PATH, 'c-internal.sock')
ACTIVE_RESPONSE_SOCKET_PATH = os.path.join(QUEUE_ALERTS_PATH, 'ar')

SOM_SOCKETS = {
    'som-agentd': [],
    'som-apid': [],
    'som-agentlessd': [],
    'som-csyslogd': [],
    'som-analysisd': [
                        ANALYSISD_ANALISIS_SOCKET_PATH,
                        ANALYSISD_QUEUE_SOCKET_PATH
                       ],
    'som-authd': [AUTHD_SOCKET_PATH],
    'som-execd': [EXECD_SOCKET_PATH],
    'som-logcollector': [LOGCOLLECTOR_SOCKET_PATH],
    'som-monitord': [MONITORD_SOCKET_PATH],
    'som-remoted': [REMOTED_SOCKET_PATH],
    'som-maild': [],
    'som-syscheckd': [SYSCHECKD_SOCKET_PATH],
    'som-db': [SOM_DB_SOCKET_PATH],
    'som-modulesd': [
                        MODULESD_WMODULES_SOCKET_PATH,
                        MODULESD_DOWNLOAD_SOCKET_PATH,
                        MODULESD_CONTROL_SOCKET_PATH,
                        MODULESD_KREQUEST_SOCKET_PATH
                      ],
    'som-clusterd': [MODULESD_C_INTERNAL_SOCKET_PATH],
    'som-integratord': []
}

# These sockets do not exist with default Som configuration
SOM_OPTIONAL_SOCKETS = [
    MODULESD_KREQUEST_SOCKET_PATH,
    AUTHD_SOCKET_PATH
]

# Som daemons
LOGCOLLECTOR_DAEMON = 'som-logcollector'
AGENTLESS_DAEMON = 'som-agentlessd'
CSYSLOG_DAEMON = 'som-csyslogd'
REMOTE_DAEMON = 'som-remoted'
ANALYSISD_DAEMON = 'som-analysisd'
API_DAEMON = 'som-apid'
MAIL_DAEMON = 'som-maild'
SYSCHECK_DAEMON = 'som-syscheckd'
EXEC_DAEMON = 'som-execd'
MODULES_DAEMON = 'som-modulesd'
CLUSTER_DAEMON = 'som-clusterd'
INTEGRATOR_DAEMON = 'som-integratord'
MONITOR_DAEMON = 'som-monitord'
DB_DAEMON = 'som-db'
AGENT_DAEMON = 'som-agentd'


ALL_MANAGER_DAEMONS = [LOGCOLLECTOR_DAEMON, AGENTLESS_DAEMON, CSYSLOG_DAEMON, REMOTE_DAEMON, ANALYSISD_DAEMON,
                       API_DAEMON, MAIL_DAEMON, SYSCHECK_DAEMON, EXEC_DAEMON, MODULES_DAEMON, CLUSTER_DAEMON,
                       INTEGRATOR_DAEMON, MONITOR_DAEMON, DB_DAEMON]
ALL_AGENT_DAEMONS = [AGENT_DAEMON, EXEC_DAEMON, LOGCOLLECTOR_DAEMON, SYSCHECK_DAEMON, MODULES_DAEMON]
API_DAEMONS_REQUIREMENTS = [API_DAEMON, MODULES_DAEMON, ANALYSISD_DAEMON, EXEC_DAEMON, DB_DAEMON, REMOTE_DAEMON]


DISABLE_MONITORD_ROTATE_LOG_OPTION = {'monitord.rotate_log': '0'}
ANALYSISD_LOCAL_INTERNAL_OPTIONS = {'analysisd.debug': '2'}.update(DISABLE_MONITORD_ROTATE_LOG_OPTION)
AGENTD_LOCAL_INTERNAL_OPTIONS = {'agent.debug': '2', 'execd': '2'}.update(DISABLE_MONITORD_ROTATE_LOG_OPTION)
GCLOUD_LOCAL_INTERNAL_OPTIONS = {'analysisd.debug': '2',
                                 'som_modules.debug': '2'}.update(DISABLE_MONITORD_ROTATE_LOG_OPTION)
LOGTEST_LOCAL_INTERNAL_OPTIONS = {'analysisd.debug': '2'}
REMOTED_LOCAL_INTERNAL_OPTIONS = {'remoted.debug': '2', 'som_database.interval': '2', 'som_db.commit_time': '2',
                                  'som_db.commit_time_max': '3'}.update(DISABLE_MONITORD_ROTATE_LOG_OPTION)
VD_LOCAL_INTERNAL_OPTIONS = {'som_modules.debug': '2'}.update(DISABLE_MONITORD_ROTATE_LOG_OPTION)
WPK_LOCAL_INTERNAL_OPTIONS = {'som_modules.debug': '2'}
