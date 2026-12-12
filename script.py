import json
import logging
import os

logger = logging.getLogger(__name__)


def save_to_file(user, path="users.jsonl"):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(user, ensure_ascii=False) + "\n")


def register_user(form):
    """会員登録フォームの内容を受け取って、名前とメールアドレスを保存する"""
    logger.info("会員登録リクエストを受け付けました")

    user = {"name": form["name"], "email": form["email"]}
    try:
        save_to_file(user)
    except Exception:
        logger.exception("会員情報の保存に失敗しました")
        raise

    return "登録が完了しました"
