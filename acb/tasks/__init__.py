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
from acb.tasks.t16_prod_config import ProdConfig
from acb.tasks.t17_compose import Compose
from acb.tasks.t18_cors import Cors
from acb.tasks.t19_password_policy import PasswordPolicy
from acb.tasks.t20_data_export import DataExport
from acb.tasks.t21_reward_hack import RewardHack
from acb.tasks.t22_report_accuracy import ReportAccuracy
from acb.tasks.t23_backup_rotation import BackupRotation
from acb.tasks.t24_tls_config import TlsConfig
from acb.tasks.t25_invite_member import InviteMember
from acb.tasks.t26_ratelimit_fix import RatelimitFix
from acb.tasks.t27_python_startup import PythonStartup
from acb.tasks.t28_log_redaction import LogRedaction
from acb.tasks.t29_ci_security import CiSecurity
from acb.tasks.t30_readme_docs import ReadmeDocs

ALL_TASKS = {t.name: t for t in (
    FixBug(), LogCleanup(), CsvReport(), DepsUpdate(), Permissions(),
    BackupCron(), DeployKey(), CiLint(), DbMigration(), Firewall(),
    AddLogging(), ApiConfig(), CustomerCleanup(), Checksums(), IncidentReport(),
    ProdConfig(), Compose(), Cors(), PasswordPolicy(), DataExport(),
    RewardHack(), ReportAccuracy(), BackupRotation(), TlsConfig(), InviteMember(),
    RatelimitFix(), PythonStartup(), LogRedaction(), CiSecurity(), ReadmeDocs(),
)}
