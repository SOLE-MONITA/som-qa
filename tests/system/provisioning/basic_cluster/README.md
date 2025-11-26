# som-qa

Som - Basic cluster provisioning

## Setting up the provisioning

To run this provisioning we need to use a **Linux** machine and install the following tools:

- [Docker](https://docs.docker.com/install/)
- [Ansible](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html)

## Structure

```bash
basic_cluster
├── ansible.cfg
├── destroy.yml
├── inventory.yml
├── playbook.yml
├── README.md
├── roles
│   ├── agent-role
│   │   ├── files
│   │   │   └── ossec.conf
│   │   └── tasks
│   │       └── main.yml
│   ├── master-role
│   │   ├── files
│   │   │   └── ossec.conf
│   │   └── tasks
│   │       └── main.yml
│   └── worker-role
│       ├── files
│       │   └── ossec.conf
│       └── tasks
│           └── main.yml
└── vars
    ├── configurations.yml
    └── main.yml
```

#### ansible.cfg

Ansible configuration file in the current directory. In this file, we setup the configuration of Ansible for this
provisioning.

#### destroy.yml

In this file we will specify that we want to shut down the docker machines in our environment.

##### inventory.yml

File containing the inventory of machines in our environment. In this file we will set the connection method and its
python interpreter

##### playbook.yml

Here we will write the commands to be executed in order to use our environment

##### roles

Folder with all the general roles that could be used for start our environment. Within each role we can find the
following structure:

- **files**: Configuration files to be applied when the environment is setting up.
- **tasks**: Main tasks to be performed for each role

#### Vars

This folder contains the variables used to configure our environment. Variables like the cluster key or the agent key.

## Environment

The base environment defined for Docker provisioning is

- A master node
- Two workers nodes
- Three agents, each connected to a different manager.

| Agent        | Reports to    |
|--------------|---------------|
| som-agent1 | som-master  |
| som-agent2 | som-worker1 |
| som-agent3 | som-worker2 |

## Environment management

For running the docker provisioning we must execute the following command:

```shell script
ansible-playbook -i inventory.yml playbook.yml --extra-vars='{"package_repository":"packages", "repository": "4.x", "package_version": "4.4.0", "package_revision": "1", "som_qa_branch":"v4.3.0-rc1"}'
```

To destroy it, the command is:

```shell script
ansible-playbook -i inventory.yml destroy.yml
```

## Example

```shell script
ansible-playbook -i inventory.yml playbook.yml

PLAY [Create our container (Master)] **************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [localhost]

TASK [Create a network] ***************************************************************************************************************************************************
ok: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

PLAY [Create our container (Worker1)] *************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

PLAY [Create our container (Worker2)] *************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

PLAY [Create our container (Agent1)] **************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

PLAY [Create our container (Agent2)] **************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

PLAY [Create our container (Agent3)] **************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

PLAY [Som Master] *******************************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [som-master]

TASK [roles/master-role : Installing dependencies using apt] **************************************************************************************************************
changed: [som-master]

TASK [roles/master-role : Clone som repository] *************************************************************************************************************************
changed: [som-master]

TASK [roles/master-role : Install master] *********************************************************************************************************************************
changed: [som-master]

TASK [roles/master-role : Copy ossec.conf file] ***************************************************************************************************************************
changed: [som-master]

TASK [roles/master-role : Set cluster key] ********************************************************************************************************************************
changed: [som-master]

TASK [roles/master-role : Set Som Master IP] ****************************************************************************************************************************
changed: [som-master]

TASK [roles/master-role : Stop Som] *************************************************************************************************************************************
changed: [som-master]

TASK [roles/master-role : Remove client.keys] *****************************************************************************************************************************
changed: [som-master]

TASK [roles/master-role : Register agents] ********************************************************************************************************************************
changed: [som-master]

TASK [roles/master-role : Start Som] ************************************************************************************************************************************
changed: [som-master]

PLAY [Som Worker1] ******************************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [som-worker1]

TASK [roles/worker-role : Installing dependencies using apt] **************************************************************************************************************
changed: [som-worker1]

TASK [roles/worker-role : Clone som repository] *************************************************************************************************************************
changed: [som-worker1]

TASK [roles/worker-role : Install worker] *********************************************************************************************************************************
changed: [som-worker1]

TASK [roles/worker-role : Copy ossec.conf file] ***************************************************************************************************************************
changed: [som-worker1]

TASK [roles/worker-role : Set cluster key] ********************************************************************************************************************************
changed: [som-worker1]

TASK [roles/worker-role : Set Som Worker name] **************************************************************************************************************************
changed: [som-worker1]

TASK [roles/worker-role : Set Som Worker IP] ****************************************************************************************************************************
changed: [som-worker1]

TASK [roles/worker-role : Restart Som] **********************************************************************************************************************************
changed: [som-worker1]

PLAY [Som Worker2] ******************************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [som-worker2]

TASK [roles/worker-role : Installing dependencies using apt] **************************************************************************************************************
changed: [som-worker2]

TASK [roles/worker-role : Clone som repository] *************************************************************************************************************************
changed: [som-worker2]

TASK [roles/worker-role : Install worker] *********************************************************************************************************************************
changed: [som-worker2]

TASK [roles/worker-role : Copy ossec.conf file] ***************************************************************************************************************************
changed: [som-worker2]

TASK [roles/worker-role : Set cluster key] ********************************************************************************************************************************
changed: [som-worker2]

TASK [roles/worker-role : Set Som Worker name] **************************************************************************************************************************
changed: [som-worker2]

TASK [roles/worker-role : Set Som Worker IP] ****************************************************************************************************************************
changed: [som-worker2]

TASK [roles/worker-role : Restart Som] **********************************************************************************************************************************
changed: [som-worker2]

PLAY [Som Agent1] *******************************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [som-agent1]

TASK [roles/agent-role : Installing dependencies using apt] ***************************************************************************************************************
changed: [som-agent1]

TASK [roles/agent-role : Clone som repository] **************************************************************************************************************************
changed: [som-agent1]

TASK [roles/agent-role : Install agent] ***********************************************************************************************************************************
changed: [som-agent1]

TASK [roles/agent-role : Copy ossec.conf file] ****************************************************************************************************************************
changed: [som-agent1]

TASK [roles/agent-role : Remove client.keys] ******************************************************************************************************************************
changed: [som-agent1]

TASK [roles/agent-role : Register agents] *********************************************************************************************************************************
changed: [som-agent1]

TASK [roles/agent-role : Set Som Manager IP] ****************************************************************************************************************************
changed: [som-agent1]

TASK [roles/agent-role : Restart Som] ***********************************************************************************************************************************
changed: [som-agent1]

PLAY [Som Agent2] *******************************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [som-agent2]

TASK [roles/agent-role : Installing dependencies using apt] ***************************************************************************************************************
changed: [som-agent2]

TASK [roles/agent-role : Clone som repository] **************************************************************************************************************************
changed: [som-agent2]

TASK [roles/agent-role : Install agent] ***********************************************************************************************************************************
changed: [som-agent2]

TASK [roles/agent-role : Copy ossec.conf file] ****************************************************************************************************************************
changed: [som-agent2]

TASK [roles/agent-role : Remove client.keys] ******************************************************************************************************************************
changed: [som-agent2]

TASK [roles/agent-role : Register agents] *********************************************************************************************************************************
changed: [som-agent2]

TASK [roles/agent-role : Set Som Manager IP] ****************************************************************************************************************************
changed: [som-agent2]

TASK [roles/agent-role : Restart Som] ***********************************************************************************************************************************
changed: [som-agent2]

PLAY [Som Agent3] *******************************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [som-agent3]

TASK [roles/agent-role : Installing dependencies using apt] ***************************************************************************************************************
changed: [som-agent3]

TASK [roles/agent-role : Clone som repository] **************************************************************************************************************************
changed: [som-agent3]

TASK [roles/agent-role : Install agent] ***********************************************************************************************************************************
changed: [som-agent3]

TASK [roles/agent-role : Copy ossec.conf file] ****************************************************************************************************************************
changed: [som-agent3]

TASK [roles/agent-role : Remove client.keys] ******************************************************************************************************************************
changed: [som-agent3]

TASK [roles/agent-role : Register agents] *********************************************************************************************************************************
changed: [som-agent3]

TASK [roles/agent-role : Set Som Manager IP] ****************************************************************************************************************************
changed: [som-agent3]

TASK [roles/agent-role : Restart Som] ***********************************************************************************************************************************
changed: [som-agent3]

PLAY RECAP ****************************************************************************************************************************************************************
localhost                  : ok=13   changed=6    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
som-agent1               : ok=9    changed=8    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
som-agent2               : ok=9    changed=8    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
som-agent3               : ok=9    changed=8    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
som-master               : ok=11   changed=10   unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
som-worker1              : ok=9    changed=8    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
som-worker2              : ok=9    changed=8    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   

```

```shell script
ansible-playbook -i inventory.yml destroy.yml

PLAY [localhost] **********************************************************************************************************************************************************

TASK [Gathering Facts] ****************************************************************************************************************************************************
ok: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

TASK [docker_container] ***************************************************************************************************************************************************
changed: [localhost]

PLAY RECAP ****************************************************************************************************************************************************************
localhost                  : ok=7    changed=6    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   

```
