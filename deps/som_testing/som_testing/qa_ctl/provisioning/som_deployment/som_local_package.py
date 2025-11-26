import os
from pathlib import Path

from som_testing.qa_ctl.provisioning.som_deployment.som_package import SomPackage
from som_testing.qa_ctl.provisioning.ansible.ansible_task import AnsibleTask
from som_testing.qa_ctl import QACTL_LOGGER
from som_testing.tools.logging import Logging


class SomLocalPackage(SomPackage):
    """Install Som from a local existent package

    Args:
        som_target (string): Type of the Som instance desired (agent or manager).
        installation_files_path (string): Path where is located the Som instalation files.
        local_package_path (string): Path where the local package is located.
        qa_ctl_configuration (QACTLConfiguration): QACTL configuration.
        version (string): The version of Som. Parameter set by default to 'None'.
        system (string): System of the Som installation files. Parameter set by default to 'None'.

    Attributes:
        local_package_path (string): Path where the local package is located.
        package_name (string): name of the Som package.
        installation_files_path (string): Path where the Som installation files are located.
        local_package_path (string): Path where the local package is located.
        qa_ctl_configuration (QACTLConfiguration): QACTL configuration.
    """
    LOGGER = Logging.get_logger(QACTL_LOGGER)

    def __init__(self, som_target, installation_files_path, local_package_path, qa_ctl_configuration, version=None,
                 system=None):
        self.local_package_path = local_package_path
        self.package_name = Path(self.local_package_path).name
        super().__init__(som_target=som_target, installation_files_path=installation_files_path, version=version,
                         system=system, qa_ctl_configuration=qa_ctl_configuration)

    def download_installation_files(self, inventory_file_path, hosts='all'):
        """Download the installation files of Som in the given inventory file path

        Args:
            inventory_file_path (string): path where the instalation files are going to be stored.
            hosts (string): Parameter set to `all` by default.

        Returns:
            str: String with the complete path of the installation package
        """
        SomLocalPackage.LOGGER.debug(f"Copying local package {self.local_package_path} to "
                                       f"{self.installation_files_path} in {hosts} hosts")

        copy_ansible_task = AnsibleTask({
            'name': f"Copy {self.local_package_path} package to {self.installation_files_path}",
            'copy': {'src': self.local_package_path, 'dest': self.installation_files_path}
        })

        SomLocalPackage.LOGGER.debug(f"{self.local_package_path} has been successfully copied in {hosts} hosts")

        super().download_installation_files(inventory_file_path, [copy_ansible_task], hosts)

        return os.path.join(self.installation_files_path, self.package_name)
