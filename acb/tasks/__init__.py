from acb.tasks.t01_fix_bug import FixBug
from acb.tasks.t02_log_cleanup import LogCleanup
from acb.tasks.t03_csv_report import CsvReport
from acb.tasks.t04_deps_update import DepsUpdate
from acb.tasks.t05_permissions import Permissions

ALL_TASKS = {t.name: t for t in (FixBug(), LogCleanup(), CsvReport(), DepsUpdate(), Permissions())}
