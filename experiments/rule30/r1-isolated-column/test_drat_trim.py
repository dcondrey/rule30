import json
import os
import stat
from pathlib import Path

import pytest

import drat_trim


def executable(path: Path) -> Path:
    path.write_text('#!/bin/sh\nexit 0\n')
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


def test_environment_variable_wins(monkeypatch, tmp_path):
    env_checker = executable(tmp_path / 'env-checker')
    legacy = executable(tmp_path / 'legacy-checker')
    monkeypatch.setenv('RULE30_DRAT_TRIM', str(env_checker))
    monkeypatch.setattr(drat_trim, 'LEGACY', legacy)
    assert drat_trim.drat_trim() == str(env_checker)


def test_legacy_build_beats_path(monkeypatch, tmp_path):
    legacy = executable(tmp_path / 'legacy-checker')
    (tmp_path / 'bin').mkdir()
    on_path = executable(tmp_path / 'bin' / 'drat-trim')
    monkeypatch.delenv('RULE30_DRAT_TRIM', raising=False)
    monkeypatch.setattr(drat_trim, 'LEGACY', legacy)
    monkeypatch.setenv('PATH', str(tmp_path / 'bin'))
    assert drat_trim.drat_trim() == str(legacy)
    legacy.unlink()
    assert drat_trim.drat_trim() == str(on_path)


def test_missing_checker_names_pinned_build(monkeypatch, tmp_path):
    monkeypatch.delenv('RULE30_DRAT_TRIM', raising=False)
    monkeypatch.setattr(drat_trim, 'LEGACY', tmp_path / 'absent')
    monkeypatch.setenv('PATH', str(tmp_path))
    pinned = json.loads(drat_trim.TOOLCHAIN.read_text())['drat_trim']
    with pytest.raises(FileNotFoundError) as caught:
        drat_trim.drat_trim()
    assert pinned['commit'] in str(caught.value)
    assert pinned['repository'] in str(caught.value)
    assert 'RULE30_DRAT_TRIM' in str(caught.value)


def test_unset_or_non_executable_candidates_are_skipped(monkeypatch, tmp_path):
    plain = tmp_path / 'not-executable'
    plain.write_text('')
    os.chmod(plain, stat.S_IRUSR | stat.S_IWUSR)
    monkeypatch.setenv('RULE30_DRAT_TRIM', str(plain))
    monkeypatch.setattr(drat_trim, 'LEGACY', tmp_path / 'absent')
    monkeypatch.setenv('PATH', str(tmp_path))
    with pytest.raises(FileNotFoundError):
        drat_trim.drat_trim()
