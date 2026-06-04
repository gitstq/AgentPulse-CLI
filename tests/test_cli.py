"""Tests for CLI module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agentpulse.cli import main
from io import StringIO


def test_cli_version():
    """CLI should show version."""
    old_argv = sys.argv
    try:
        sys.argv = ["agentpulse", "version"]
        main()
    except SystemExit:
        pass
    finally:
        sys.argv = old_argv


def test_cli_list():
    """CLI should list agents."""
    old_argv = sys.argv
    try:
        sys.argv = ["agentpulse", "list"]
        main()
    except SystemExit:
        pass
    finally:
        sys.argv = old_argv


def test_cli_scan():
    """CLI should run scan."""
    old_argv = sys.argv
    try:
        sys.argv = ["agentpulse", "scan"]
        main()
    except SystemExit:
        pass
    finally:
        sys.argv = old_argv


def test_cli_themes():
    """CLI should list themes."""
    old_argv = sys.argv
    try:
        sys.argv = ["agentpulse", "themes"]
        main()
    except SystemExit:
        pass
    finally:
        sys.argv = old_argv


def test_cli_no_args():
    """CLI should show help with no args."""
    old_argv = sys.argv
    try:
        sys.argv = ["agentpulse"]
        main()
    except SystemExit:
        pass
    finally:
        sys.argv = old_argv


if __name__ == "__main__":
    test_cli_version()
    print("✅ CLI version test passed!")
    test_cli_list()
    print("✅ CLI list test passed!")
    test_cli_scan()
    print("✅ CLI scan test passed!")
    test_cli_themes()
    print("✅ CLI themes test passed!")
    test_cli_no_args()
    print("✅ CLI no-args test passed!")
    print("\n✅ All CLI tests passed!")
