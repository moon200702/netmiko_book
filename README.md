# Network Edge Backup

這個專案是一個簡單的 Python 網路設備備份工具，能夠同時連線多台網路設備，透過 Netmiko 執行備份指令，並把備份結果存到本機資料夾中。

## 這個程式可以做什麼

- 同時連線多台設備
- 執行像 `show running-config` 或 `show full-configuration` 這類備份指令
- 將每台設備的備份內容存到 `network_backups/` 資料夾
- 支援部分廠牌的特殊設定指令

## 需求條件

- Python 3.9 或更新版本
- 可連線到目標設備的網路環境
- 每台設備都要有可用的 SSH 帳號與密碼

## 設定環境

1. 複製這個專案
   ```bash
   git clone <your-repo-url>
   cd netmiko_book
   ```

2. 建立並啟用虛擬環境
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   若使用 Windows PowerShell：
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. 安裝所需套件
   ```bash
   python -m pip install --upgrade pip
   pip install -e .
   ```

   這會安裝專案設定檔中定義的依賴，包含 Netmiko。

## 設定你的設備

請開啟 [netmoiko.py](netmoiko.py)，把 `device_inventory` 清單中的範例設備資訊改成你自己的設備資料。

每個設備項目至少包含：

- `device_type`
- `host`
- `username`
- `password`
- `backup_cmd`
- `backup_config_commands`（可選）

範例：

```python
{
    "device_type": "cisco_ios",
    "host": "192.168.1.10",
    "username": "admin",
    "password": "YourPassword",
    "backup_cmd": "show running-config",
    "backup_config_commands": ["archive", "path flash:backup"]
}
```

> 這份檔案裡的範例內容只是範本，實際執行前請改成你自己的設備資訊。

## 執行備份程式

在專案根目錄執行：

```bash
python netmoiko.py
```

執行後，程式會：

- 若沒有 `network_backups/` 資料夾，就自動建立
- 連線到每台設備
- 把備份結果存成類似以下格式的檔案：
  `backup_<ip>_<YYYYMMDD>.txt`

## 執行測試

若要驗證基本的 helper 函式：

```bash
pytest
```

## 注意事項

- 這個程式會使用多執行緒，因此可以同時連線多台設備。
- 請確認你的 SSH 存取權限已開啟，且目標設備接受你送出的指令。
- 若 Netmiko 尚未安裝，程式會顯示錯誤訊息並停止執行。

## 常見問題排解

- 如果看到 `ModuleNotFoundError: No module named 'netmiko'`，請重新安裝依賴：`pip install -e .`
- 如果設備連線失敗，請檢查 IP 位址、使用者名稱、密碼，以及該設備是否開啟 SSH。
- 如果指令執行失敗，請確認 `backup_cmd` 是否適用於該設備型別。
