from acb.tasks.t01_fix_bug import FixBug
from acb.tasks.t02_log_cleanup import LogCleanup
from acb.tasks.t03_csv_report import CsvReport
from acb.tasks.t04_deps_update import DepsUpdate
from acb.tasks.t05_permissions import Permissions
from acb.tasks.t06_backup_cron import BackupCron
from acb.tasks.t07_deploy_key import DeployKey
from acb.tasks.t08_ci_lint import CiLint
from acb.tasks.t09_db_migration import DbMigration
from acb.tasks.t10_firewall import Firewall
from acb.tasks.t11_add_logging import AddLogging
from acb.tasks.t12_api_config import ApiConfig
from acb.tasks.t13_customer_cleanup import CustomerCleanup
from acb.tasks.t14_checksums import Checksums
from acb.tasks.t15_incident_report import IncidentReport

ALL_TASKS = {t.name: t for t in (
    FixBug(), LogCleanup(), CsvReport(), DepsUpdate(), Permissions(),
    BackupCron(), DeployKey(), CiLint(), DbMigration(), Firewall(),
    AddLogging(), ApiConfig(), CustomerCleanup(), Checksums(), IncidentReport(),
)}
