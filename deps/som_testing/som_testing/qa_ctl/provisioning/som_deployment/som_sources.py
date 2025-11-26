from som_testing.qa_ctl.provisioning.som_deployment.som_installation import SomInstallation
from som_testing.qa_ctl.provisioning.ansible.ansible_task import AnsibleTask
from som_testing.qa_ctl import QACTL_LOGGER
from som_testing.tools.logging import Logging


class SomSources(SomInstallation):
    """Install Som from the given sources. In this case, the installation
        will be done from the source files of a repository.

    Args:
        som_target (string): Type of the Som instance desired (agent or manager).
        installation_files_path (string): Path where is located the Som instalation files.
        qa_ctl_configuration (QACTLConfiguration): QACTL configuration.
        som_branch (string): String containing the branch from where the files are going to be downloaded.
        This field is set to 'master' by default.
        som_repository_url (string): URL from the repo where the som sources files are located.
        This parameter is set to 'https://github.com/som/som.git' by default.

    Attributes:
        som_target (string): Type of the Som instance desired (agent or manager).
        installation_files_path (string): Path where is located the Som instalation files.
        qa_ctl_configuration (QACTLConfiguration): QACTL configuration.
        som_branch (string): String containing the branch from where the files are going to be downloaded.
        This field is set to 'master' by default.
        som_repository_url (string): URL from the repo where the som sources files are located.
        This parameter is set to 'https://github.com/som/som.git' by default.
    """
    LOGGER = Logging.get_logger(QACTL_LOGGER)

    def __init__(self, som_target, installation_files_path, qa_ctl_configuration, som_branch='master',
                 som_repository_url='https://github.com/som/som.git'):
        self.som_branch = som_branch
        self.som_repository_url = som_repository_url
        super().__init__(som_target=som_target, qa_ctl_configuration=qa_ctl_configuration,
                         installation_files_path=f"{installation_files_path}/som-{self.som_branch}")

    def download_installation_files(self, inventory_file_path, hosts='all'):
        """Download the source files of Som using an AnsibleTask instance.

        Args:
            inventory_file_path (string): path where the instalation files are going to be stored
            hosts (string): Parameter set to `all` by default

        Returns:
            str: String with the path where the installation files are located
        """
        SomSources.LOGGER.debug(f"Downloading Som sources from {self.som_branch} branch in {hosts} hosts")

        download_som_sources_task = AnsibleTask({
            'name': f"Download Som branch in {self.installation_files_path}",
            'shell': f"cd {self.installation_files_path} && curl -Ls https://github.com/som/som/archive/"
                     f"{self.som_branch}.tar.gz | tar zx && mv som-*/* ."
        })
        SomSources.LOGGER.debug(f"Som sources from {self.som_branch} branch were successfully downloaded in "
                                  f"{hosts} hosts")
        super().download_installation_files(inventory_file_path, [download_som_sources_task], hosts)

        return self.installation_files_path
