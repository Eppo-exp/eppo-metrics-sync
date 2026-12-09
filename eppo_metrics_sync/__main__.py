import sys
import argparse
from eppo_metrics_sync.eppo_metrics_sync import EppoMetricsSync

if __name__ == '__main__':

    parser = argparse.ArgumentParser(
        description="Scan specified directory for Eppo yaml files and sync with Eppo"
    )
    parser.add_argument("directory", help="The directory of yaml files to process")
    parser.add_argument("--allow-upgrades", action="store_true", help="Allow existing non-certified metrics/fact sources to become certified")
    parser.add_argument("--no-certify", action="store_true", help="Sync without certifying: synced fact sources and metrics remain editable in the Eppo UI")
    parser.add_argument("--dryrun", action="store_true", help="Run in dry run mode")
    parser.add_argument("--schema", help="One of: eppo[default], dbt-model", default='eppo')
    parser.add_argument("--sync-prefix", help="Used for testing in a shared Q/A workspace. "
                                              "Will use this as a sync tag and append all fact and metric definitions with this prefix.",
                        required=False
                        )
    parser.add_argument(
        "--dbt-model-prefix",
        help="The warehouse and schema where the dbt models live",
        default=None
    )
    parser.add_argument(
        "--poll-interval",
        type=float,
        help="Seconds to wait between sync status checks (default: 5)",
        default=None
    )
    parser.add_argument(
        "--poll-timeout",
        type=float,
        help="Seconds to wait for the sync to complete before giving up (default: 600)",
        default=None
    )

    args = parser.parse_args()

    eppo_metrics_sync = EppoMetricsSync(
        directory=args.directory,
        schema_type=args.schema,
        dbt_model_prefix=args.dbt_model_prefix,
        sync_prefix=args.sync_prefix,
        allow_upgrades=args.allow_upgrades,
        is_certified=not args.no_certify,
        poll_interval=args.poll_interval,
        poll_timeout=args.poll_timeout
    )

    if args.dryrun:
        eppo_metrics_sync.read_yaml_files()
        eppo_metrics_sync.validate()
    else:
        eppo_metrics_sync.sync()
