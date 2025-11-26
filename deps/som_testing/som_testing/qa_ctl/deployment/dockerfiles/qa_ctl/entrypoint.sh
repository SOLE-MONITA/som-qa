#!/bin/bash

BRANCH="$1"
CONFIG_FILE_PATH="$2"
EXTRA_ARGS="${@:3}"

# Download the custom branch of som-qa repository
curl -Ls https://github.com/som/som-qa/archive/${BRANCH}.tar.gz | tar zx &> /dev/null && mv som-* som-qa

# Install python dependencies not installed from
python3 -m pip install -r som-qa/requirements.txt &> /dev/null

# Install Som QA framework
cd som-qa/deps/som_testing &> /dev/null
python3 setup.py install &> /dev/null

# Run qa-ctl tool
/usr/local/bin/qa-ctl -c /som_qa_ctl/${CONFIG_FILE_PATH} ${EXTRA_ARGS}
