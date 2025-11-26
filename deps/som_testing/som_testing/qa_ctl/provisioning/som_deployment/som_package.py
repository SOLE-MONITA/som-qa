from abc import ABC, abstractmethod

from som_testing.qa_ctl.provisioning.som_deployment.som_installation import SomInstallation


class SomPackage(SomInstallation, ABC):
    """Install Som from the given sources. In this case, the installation
        will be done from a package file.

    Args:
        version (string): The version of Som.
        system (string): System of the Som installation files.
        som_target (string): Type of the Som instance desired (agent or manager).
        installation_files_path (string): Path where is located the Som instalation files.
        qa_ctl_configuration (QACTLConfiguration): QACTL configuration.

    Attributes:
        version (string): The version of Som.
        system (string): System of the Som installation files.
        som_target (string): Type of the Som instance desired (agent or manager).
        installation_files_path (string): Path where is located the Som instalation files.
        qa_ctl_configuration (QACTLConfiguration): QACTL configuration.
    """
    def __init__(self, version, system, som_target, installation_files_path, qa_ctl_configuration):
        self.version = version
        self.system = system
        super().__init__(som_target=som_target, installation_files_path=installation_files_path,
                         qa_ctl_configuration=qa_ctl_configuration)

    @abstractmethod
    def download_installation_files(self, inventory_file_path, ansible_tasks, hosts='all'):
        """Download the installation files of Som.

        Args:
            inventory_file_path (string): path where the instalation files are going to be stored
            ansible_tasks (ansible object): ansible instance with already provided tasks to run
            hosts (string): Parameter set to `all` by default
        """
        super().download_installation_files(inventory_file_path, ansible_tasks, hosts)
