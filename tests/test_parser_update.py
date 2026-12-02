import subprocess
from datetime import date

from aoctools.parser_update import update_due, update_parser

DEC_2 = date(2026, 12, 2)


class FakeUv:
    """Records uv commands and bumps the installed version when it 'syncs'."""

    def __init__(self, before="2026.12.2", after="2026.12.2", fail=False):
        self.commands = []
        self.installed = before
        self.after = after
        self.fail = fail

    def run(self, command, **kwargs):
        self.commands.append(command[1:])
        if self.fail:
            raise subprocess.CalledProcessError(2, command)
        if command[1] == "sync":
            self.installed = self.after

    def version(self, package):
        return self.installed


def test_due_on_first_december_run(tmp_path):
    assert update_due(DEC_2, tmp_path / "stamp")


def test_not_due_again_the_same_day(tmp_path):
    stamp = tmp_path / "stamp"
    stamp.write_text("2026-12-02")

    assert not update_due(DEC_2, stamp)
    assert update_due(date(2026, 12, 3), stamp)


def test_not_due_outside_december(tmp_path):
    assert not update_due(date(2027, 3, 1), tmp_path / "stamp")


def test_upgrades_lock_then_syncs_and_reports_new_version(tmp_path, capsys):
    uv = FakeUv(after="2026.12.4")

    update_parser(DEC_2, tmp_path / "stamp", run=uv.run, version=uv.version)

    assert uv.commands == [
        ["lock", "--upgrade-package", "aocd-example-parser"],
        ["sync"],
    ]
    assert "2026.12.2 -> 2026.12.4" in capsys.readouterr().out
    assert (tmp_path / "stamp").read_text() == "2026-12-02"


def test_quiet_when_already_current(tmp_path, capsys):
    uv = FakeUv()

    update_parser(DEC_2, tmp_path / "stamp", run=uv.run, version=uv.version)

    assert capsys.readouterr().out == ""


def test_skips_when_already_checked_today(tmp_path):
    stamp = tmp_path / "stamp"
    stamp.write_text("2026-12-02")
    uv = FakeUv()

    update_parser(DEC_2, stamp, run=uv.run, version=uv.version)

    assert uv.commands == []


def test_failure_carries_on_and_retries_next_time(tmp_path, capsys):
    stamp = tmp_path / "stamp"
    uv = FakeUv(fail=True)

    update_parser(DEC_2, stamp, run=uv.run, version=uv.version)

    assert "using 2026.12.2" in capsys.readouterr().out
    assert not stamp.exists()


def test_missing_uv_carries_on(tmp_path, capsys):
    def no_uv(command, **kwargs):
        raise FileNotFoundError(command[0])

    update_parser(DEC_2, tmp_path / "stamp", run=no_uv, version=lambda p: "2026.12.2")

    assert "using 2026.12.2" in capsys.readouterr().out
