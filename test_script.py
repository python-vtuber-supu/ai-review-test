import json
import threading

import pytest

import script


@pytest.fixture
def path(tmp_path, monkeypatch):
    p = str(tmp_path / "users.jsonl")
    monkeypatch.setattr(script.save_to_file, "__defaults__", (p,))
    return p


def read(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def test_register_ok(path):
    assert script.register_user({"name": "太郎", "email": "a@example.com"}) == "登録が完了しました"
    assert read(path) == [{"name": "太郎", "email": "a@example.com"}]


@pytest.mark.parametrize("form", [{"email": "a@example.com"}, {"name": "太郎"}])
def test_register_missing_field(path, form):
    with pytest.raises(KeyError):
        script.register_user(form)


def test_duplicate_email_not_appended(path):
    form = {"name": "太郎", "email": "a@example.com"}
    script.register_user(form)
    assert script.register_user(form) == "既に登録されています"
    assert len(read(path)) == 1


def test_save_failure_is_reraised(monkeypatch, path):
    def boom(user):
        raise OSError("disk full")

    monkeypatch.setattr(script, "save_to_file", boom)
    with pytest.raises(OSError):
        script.register_user({"name": "太郎", "email": "a@example.com"})


def test_partial_write_is_rolled_back(monkeypatch, path):
    script.register_user({"name": "太郎", "email": "a@example.com"})

    def bad_fsync(fd):
        raise OSError("fsync failed")

    monkeypatch.setattr(script.os, "fsync", bad_fsync)
    with pytest.raises(OSError):
        script.register_user({"name": "花子", "email": "b@example.com"})
    monkeypatch.undo()
    assert [u["email"] for u in read(path)] == ["a@example.com"]


def test_concurrent_same_email_saved_once(path):
    form = {"name": "太郎", "email": "a@example.com"}
    threads = [threading.Thread(target=script.register_user, args=(form,)) for _ in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(read(path)) == 1
