"""A blocked queue only notifies and never launches a restart."""
import json
import sys
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'dashboard'))
import pilotage_block as block


@pytest.fixture
def queue(tmp_path, monkeypatch):
    monkeypatch.setattr(block, 'state_dir', lambda: tmp_path)
    cap = {'value': 4}
    monkeypatch.setattr(block, 'read_spawn', lambda: cap['value'])
    monkeypatch.setattr(block, 'read_limit', lambda: 12)
    def change(old, new):
        if cap['value'] != old:
            return False
        cap['value'] = new
        return True
    monkeypatch.setattr(block, 'set_spawn', change)
    monkeypatch.setattr(block, '_card', lambda: {'assignee': None})
    monkeypatch.setattr(block, 'running_cards', lambda: (0, None))
    monkeypatch.setattr(block, '_t', lambda key: key)
    monkeypatch.setattr(block.subprocess, 'run', mock.Mock(side_effect=AssertionError('unexpected subprocess')))
    return cap


def test_idle_once_and_unknown_never_notifies(queue, monkeypatch):
    record = block.read_record()
    block.hold(record, 12)
    first = record['active']['since']
    block.hold(record, 12)
    assert record['active']['since'] == first
    monkeypatch.setattr(block, 'running_cards', lambda: None)
    assert block.step(0) is None and block.step(1000) is None
    monkeypatch.setattr(block, 'running_cards', lambda: (0, None))
    assert block.step(1001) is None
    assert block.step(1090) is None
    assert block.step(1091) == 'idle'
    assert block.step(1200) is None
    assert queue['value'] == 0 and block.read_record()['active']['told']


@pytest.mark.parametrize('previous', [None, 4, 12])
def test_resume_preserves_cap(queue, previous):
    queue['value'] = previous
    record = block.read_record()
    block.hold(record, 12)
    assert block.resume(record) is None
    assert queue['value'] == previous
    assert block.read_record() == {'active': None}


def test_refused_writes_leave_record_unchanged(queue, monkeypatch):
    record = block.read_record()
    monkeypatch.setattr(block, 'set_spawn', lambda *_: False)
    with pytest.raises(OSError):
        block.hold(record, 12)
    assert record == {'active': None} and queue['value'] == 4


def test_bad_record_is_rejected(queue):
    block.record_path().write_text(json.dumps({'active': {'since': 1}}))
    with pytest.raises(OSError, match='record unreadable'):
        block.read_record()


def test_refused_resume_keeps_block(queue, monkeypatch):
    record = block.read_record()
    block.hold(record, 12)
    original = block.read_record()
    monkeypatch.setattr(block, 'set_spawn', lambda *_: False)
    with pytest.raises(OSError):
        block.resume(record)
    assert queue['value'] == 0 and block.read_record() == original


def test_card_retries_once_and_drops_when_lifted(queue, monkeypatch):
    monkeypatch.setattr(block, '_card', lambda: {'assignee': 'user'})
    ask = mock.Mock(side_effect=[None, 't_example'])
    drop = mock.Mock()
    monkeypatch.setattr(block, 'ask_owner', ask)
    monkeypatch.setattr(block, 'drop_card', drop)
    block.hold(block.read_record(), 12)
    assert block.step(0) is None
    assert block.step(90) == 'idle'
    assert block.step(91) is None
    assert block.step(92) is None and ask.call_count == 2
    queue['value'] = 4
    assert block.step(93) is None
    drop.assert_called_once_with('t_example')
    assert block.read_record() == {'active': None}


def test_notify_cli_emits_only_notification(queue, capsys, monkeypatch):
    monkeypatch.setattr(block.time, 'time', lambda: 100)
    block.hold(block.read_record(), 12)
    assert block.main(['--notify']) == 0
    assert capsys.readouterr().out == ''
    monkeypatch.setattr(block.time, 'time', lambda: 190)
    assert block.main(['--notify']) == 0
    assert capsys.readouterr().out == 'idle\n'
    assert block.main(['--notify']) == 0
    assert capsys.readouterr().out == ''


def test_card_commands_are_the_only_subprocesses(queue, monkeypatch):
    import subprocess
    settings = {'board': 'default', 'assignee': 'user', 'project': 'example', 'model': None, 'provider': None}
    monkeypatch.setattr(block, '_card', lambda: settings)
    monkeypatch.setattr(block, '_hermes', lambda: 'hermes')
    calls = []
    def run(command, **kwargs):
        calls.append(command)
        assert command[:3] == ['hermes', 'kanban', '--board']
        return subprocess.CompletedProcess(command, 0, stdout='{"id":"t_example"}')
    monkeypatch.setattr(block.subprocess, 'run', run)
    block.hold(block.read_record(), 12)
    assert block.step(0) is None and block.step(90) == 'idle'
    assert block.read_record()['active']['card'] == 't_example'
    queue['value'] = 4
    assert block.step(91) is None
    assert len(calls) == 2 and 'create' in calls[0] and 'archive' in calls[1]
    assert calls[0][-2:] == ['--project', 'example']


def test_card_is_put_away_when_resumed_while_it_was_created(queue, monkeypatch):
    monkeypatch.setattr(block, '_card', lambda: {'assignee': 'user'})
    drop = mock.Mock()
    monkeypatch.setattr(block, 'drop_card', drop)
    def ask(since):
        with block.lock(block.record_path()):  # the page can still resume
            block.resume(block.read_record())
        return 't_example'
    monkeypatch.setattr(block, 'ask_owner', ask)
    block.hold(block.read_record(), 12)
    block.step(0)
    assert block.step(90) == 'idle'
    drop.assert_called_once_with('t_example')
    assert block.read_record() == {'active': None}
