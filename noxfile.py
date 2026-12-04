# Copyright 2017, PyPA
# The Python Packaging User Guide is licensed under a Creative Commons
# Attribution-ShareAlike license:
#   http://creativecommons.org/licenses/by-sa/3.0.


import os

import nox

nox.options.sessions = []


@nox.session()
def translation(session):
    """
    Build the gettext .pot files.
    """
    session.install("-r", "requirements.txt")
    target_dir = "locales"
    session.run(
        "sphinx-build",
        "-b",
        "gettext",  # build gettext-style message catalogs (.pot file)
        "-d",
        session.cache_dir / ".doctrees",  # path to put the cache
        "source/",  # where the rst files are located
        target_dir,  # where to put the .pot file
    )


@nox.session()
def build(session, autobuild=False):
    """
    Make the website.
    """
    session.install("-r", "requirements.txt")

    if autobuild:
        command = "sphinx-autobuild"
        extra_args = "--host", "0.0.0.0"
    else:
        # NOTE: This branch adds options that are unsupported by autobuild
        command = "sphinx-build"
        extra_args = (
            "--color",  # colorize the output
            "--keep-going",  # don't interrupt the build on the first warning
        )

    session.run(
        command,
        *extra_args,
        "-j",
        "auto",  # parallelize the build
        "-b",
        "html",  # use HTML builder
        "-d",
        session.cache_dir / ".doctrees",  # path to put the cache
        "-n",  # nitpicky warn about all missing references
        "-W",  # Treat warnings as errors.
        *session.posargs,
        "source",  # where the rst files are located
        "build",  # where to put the html output
    )


@nox.session()
def preview(session):
    """
    Make and preview the website.
    """
    session.install("sphinx-autobuild")
    build(session, autobuild=True)


@nox.session()
def linkcheck(session):
    """
    Check for broken links.
    """
    session.install("-r", "requirements.txt")
    if base := os.getenv("LINKCHECK_BASE_REF"):
        session.run(
            "python",
            "scripts/linkcheck.py",
            "prepare",
            "--base",
            base,
            "--report",
            os.environ["LINKCHECK_BASELINE"],
        )
    session.run(
        "sphinx-build",
        "-b",
        "linkcheck",  # use linkcheck builder
        "-d",
        session.cache_dir / ".doctrees",  # path to put the cache
        "--color",
        "-n",
        "-W",
        "--keep-going",  # be strict
        "source",  # where the rst files are located
        "build",  # where to put the check output
        *session.posargs,
    )


@nox.session()
def tests(session):
    """Test the linkcheck CI helpers and their Sphinx integration."""
    session.install("-r", "requirements.txt", "pytest>=8,<10")
    session.run("python", "-m", "pytest", "tests", *session.posargs)


@nox.session()
def checkqa(session):
    """
    Format the guide using pre-commit.
    """
    session.install("pre-commit")
    session.run(
        "pre-commit",
        "run",
        "--all-files",
        "--show-diff-on-failure",
    )


@nox.session()
def sphinx_lint(session):
    """
    Check for reST format issues in source rst files,
    accepting another path as positional argument.
    """
    session.install("sphinx-lint==1.0.2")
    target = session.posargs or ["source"]
    session.run("sphinx-lint", *target)
