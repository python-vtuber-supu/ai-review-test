import fcntl
import json
import logging
import os

logger = logging.getLogger(__name__)


def _email_exists(f, email):
    f.seek(0)
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            if json.loads(line).get("email") == email:
                return True
        except json.JSONDecodeError:
            # 壊れた行は無視して続行する（ログには内容を出さない）
            logger.warning("users ファイルに解析できない行があります")
    return False


def save_to_file(user, path="users.jsonl"):
    """ユーザーを追記する。同じメールアドレスが既にあれば追記せず False を返す。

    排他ロックで同時実行を直列化し、重複チェックと追記を一体で行う。
    書き込み中に失敗した場合は元のサイズに戻し、中途半端な行を残さない。
    """
    line = json.dumps(user, ensure_ascii=False) + "\n"
    with open(path, "a+", encoding="utf-8") as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        try:
            if _email_exists(f, user["email"]):
                return False

            f.seek(0, os.SEEK_END)
            original_size = f.tell()
            try:
                f.write(line)
                f.flush()
                os.fsync(f.fileno())
            except Exception:
                try:
                    f.truncate(original_size)
                    f.flush()
                except Exception:
                    logger.exception("書き込み失敗後の巻き戻しにも失敗しました")
                raise
            return True
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def register_user(form):
    """会員登録フォームの内容を受け取って、名前とメールアドレスを保存する"""
    logger.info("会員登録リクエストを受け付けました")

    user = {"name": form["name"], "email": form["email"]}
    try:
        saved = save_to_file(user)
    except Exception:
        logger.exception("会員情報の保存に失敗しました")
        raise

    if not saved:
        return "既に登録されています"
    return "登録が完了しました"
