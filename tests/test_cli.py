# Copyright 2026 Christophe Le Douarec
"""Tests for the command line interface."""

import pytest

from confluenceexport.cli import main


def test_main_without_configuration_prints_usage(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Running the CLI without configuration file prints the usage."""
    monkeypatch.setattr("sys.argv", ["confluence-export"])
    main()
    # The program name computed by argparse depends on the platform and on
    # the Python version, so only the usage line itself is checked.
    usage = capsys.readouterr().out
    assert usage.startswith("usage: ")
    assert usage.rstrip().endswith("[-h] [-v] [config.yaml]")


def test_help_flag_exits(monkeypatch: pytest.MonkeyPatch) -> None:
    """The ``--help`` flag prints the help and exits."""
    monkeypatch.setattr("sys.argv", ["confluence-export", "--help"])
    with pytest.raises(SystemExit):
        main()
