"""サービスアカウントでGoogleスプレッドシートに行を追加します。"""

from pathlib import Path

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build


# ダウンロードしたサービスアカウントのJSON鍵を同じフォルダに置きます。
SERVICE_ACCOUNT_FILE = Path(__file__).with_name("service_account.json")

# URLの /d/ と /edit の間の文字列を指定します（gidではありません）。
SPREADSHEET_ID = "1XayiCQp2Xi4EHWyUyJlXvewLq3uAb-5qysMuzsPvFJQ"
SHEET_NAME = "シート1"
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def append_rows(rows):
    """二次元リストを既存の表の末尾に追加し、APIの応答を返します。"""
    if SPREADSHEET_ID == "ここにスプレッドシートIDを入力":
        raise ValueError("SPREADSHEET_IDを設定してください。")
    if not rows:
        raise ValueError("送信する行を1行以上指定してください。")
    if not SERVICE_ACCOUNT_FILE.is_file():
        raise FileNotFoundError(
            "このスクリプトと同じフォルダにservice_account.jsonを置いてください。"
        )

    credentials = Credentials.from_service_account_file(
        str(SERVICE_ACCOUNT_FILE), scopes=SCOPES
    )
    # シート名に空白やシングルクォートがあっても扱えるようにします。
    escaped_sheet_name = SHEET_NAME.replace("'", "''")

    with build("sheets", "v4", credentials=credentials) as service:
        return (
            service.spreadsheets()
            .values()
            .append(
                spreadsheetId=SPREADSHEET_ID,
                range=f"'{escaped_sheet_name}'!A1",
                valueInputOption="RAW",  # 文字列を数式や日付に自動変換しません。
                insertDataOption="INSERT_ROWS",
                body={"majorDimension": "ROWS", "values": rows},
            )
            .execute()
        )


if __name__ == "__main__":
    # 各リストが1行、各値が左からA列、B列、C列に対応します。
    data = [["名前", "日付", "金額"],
        ["2026-10-27", "りんご", 100],
        ["2026-10-27", "みかん", 200],
    ]
    result = append_rows(data)
    updates = result.get("updates", {})
    print(f"送信完了: {updates.get('updatedRows', 0)}行を追加しました。")
    print(f"書き込み範囲: {updates.get('updatedRange', '')}")
