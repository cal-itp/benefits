import datetime
import logging
import os
import shutil
import subprocess

import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration
from sentry_sdk.integrations.logging import LoggingIntegration
from sentry_sdk.integrations.loguru import LoguruIntegration

from benefits import VERSION

SENTRY_CSP_REPORT_URI = None


def git_available():
    return bool(shutil.which("git"))


# https://stackoverflow.com/a/24584384/358804
def is_git_directory(path="."):
    with open(os.devnull, "w") as dev_null:
        return subprocess.call(["git", "-C", path, "status"], stderr=dev_null, stdout=dev_null) == 0


# https://stackoverflow.com/a/21901260/358804
def get_git_revision_hash():
    return subprocess.check_output(["git", "rev-parse", "HEAD"]).decode("ascii").strip()


def get_sha_file_path():
    current_file = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_file, "..", "static", "sha.txt")


def get_sha_from_file():
    sha_path = get_sha_file_path()
    if os.path.isfile(sha_path):
        with open(sha_path) as f:
            return f.read().strip()
    else:
        return None


def get_release() -> str:
    """Returns the first available: the SHA from Git, the value from sha.txt, or the VERSION."""

    if git_available() and is_git_directory():
        return get_git_revision_hash()
    else:
        sha = get_sha_from_file()
        if sha:
            return sha
        else:
            # one of the above *should* always be available, but including this just in case
            return VERSION


def get_traces_sample_rate():
    try:
        rate = float(os.environ.get("SENTRY_TRACES_SAMPLE_RATE", "0.0"))
        if rate < 0.0 or rate > 1.0:
            print(
                f"[{datetime.datetime.now().strftime("%d/%b/%Y %H:%M:%S")}] "
                "WARNING benefits.sentry SENTRY_TRACES_SAMPLE_RATE was not in the range [0.0, 1.0], defaulting to 0.0"
            )
            rate = 0.0
        else:
            print(
                f"[{datetime.datetime.now().strftime("%d/%b/%Y %H:%M:%S")}] "
                f"INFO benefits.sentry SENTRY_TRACES_SAMPLE_RATE set to: {rate}"
            )
    except ValueError:
        print(
            f"[{datetime.datetime.now().strftime("%d/%b/%Y %H:%M:%S")}] "
            "WARNING benefits.sentry SENTRY_TRACES_SAMPLE_RATE did not parse to float, defaulting to 0.0"
        )
        rate = 0.0

    return rate


def configure(runtime_environment):
    sentry_dsn = os.environ.get("SENTRY_DSN")
    sentry_environment = os.environ.get("SENTRY_ENVIRONMENT", runtime_environment)

    if sentry_dsn:
        release = get_release()
        print(
            f"[{datetime.datetime.now().strftime("%d/%b/%Y %H:%M:%S")}] "
            f"INFO benefits.sentry Enabling Sentry for environment '{sentry_environment}', "
            f"release '{release}'..."
        )

        # https://docs.sentry.io/platforms/python/configuration/
        sentry_sdk.init(
            # https://docs.sentry.io/platforms/python/migration/2.x-to-3.x#data-collection
            data_collection={
                "stack_frame_variables": {
                    "mode": "denylist",
                    "terms": ["sub", "name"],
                },
            },
            dsn=sentry_dsn,
            integrations=[
                DjangoIntegration(),
                # https://docs.sentry.io/platforms/python/migration/2.x-to-3.x#logging-and-loguru
                LoggingIntegration(
                    breadcrumb_level=logging.INFO,  # capture as breadcrumbs
                    level=logging.WARNING,  # capture as Sentry logs
                    event_level=logging.ERROR,  # capture as events
                ),
                LoguruIntegration(),
            ],
            traces_sample_rate=get_traces_sample_rate(),
            environment=sentry_environment,
            release=release,
            in_app_include=["benefits"],
        )

        # override the module-level variable when configuration happens, if set
        global SENTRY_CSP_REPORT_URI
        SENTRY_CSP_REPORT_URI = os.environ.get("SENTRY_REPORT_URI", "")
    else:
        print(
            f"[{datetime.datetime.now().strftime("%d/%b/%Y %H:%M:%S")}] "
            "INFO benefits.sentry SENTRY_DSN not set, so won't send events"
        )
