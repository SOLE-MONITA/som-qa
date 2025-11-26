# Copyright (C) 2015-2021, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is free software; you can redistribute it and/or modify it under the terms of GPLv2
import pytest

from som_testing.tools.services import control_service


@pytest.fixture(scope='package')
def restart_logcollector_required_daemons_package():
    control_service('restart', 'som-agentd')
    control_service('restart', 'som-logcollector')
    control_service('restart', 'som-modulesd')

    yield

    control_service('restart', 'som-agentd')
    control_service('restart', 'som-logcollector')
    control_service('restart', 'som-modulesd')
