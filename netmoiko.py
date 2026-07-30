import datetime
import os
# 導入 Python 內建的高級並行運算模組（負責多執行緒）
from concurrent.futures import ThreadPoolExecutor, as_completed

# Netmiko 只有在安裝後才可使用；若未安裝，程式會在執行時給出清楚提示
try:
    from netmiko import ConnectHandler
except ImportError:  # pragma: no cover - exercised only when dependency missing
    ConnectHandler = None

# ==============================================================================
# 1. 基礎設定與設備清單
# ==============================================================================

# 定義備份檔案要存放的資料夾名稱
BACKUP_DIR = "network_backups"
# 如果資料夾不存在，就自動建立一個
if not os.path.exists(BACKUP_DIR):
    os.makedirs(BACKUP_DIR)

# 取得今天的日期，格式為 YYYYMMDD（例如 20260730）
TODAY_STR = datetime.date.today().strftime("%Y%m%d")

# 模擬大型企業的異質網路設備清單（可無限延伸）
device_inventory = [
    {
        "device_type": "cisco_ios",
        "host": "192.168.1.10",
        "username": "admin",
        "password": "CiscoPassword123",
        "backup_cmd": "show running-config",
        "backup_config_commands": ["archive", "path flash:backup"]
    },
    {
        "device_type": "aruba_os",
        "host": "192.168.1.20",
        "username": "admin",
        "password": "ArubaPassword456",
        "backup_cmd": "show running-config"
    },
    {
        "device_type": "fortinet",
        "host": "192.168.1.30",
        "username": "admin",
        "password": "FortiPassword789",
        "backup_cmd": "show full-configuration",
        "backup_config_commands": ["show full-configuration"]
    },
    # 您可以在這裡繼續貼上第 4 台、第 5 台...甚至上百台 Edge 設備
]


def build_backup_filename(host, date_str):
    return f"backup_{host}_{date_str}.txt"


def build_config_commands(device_info):
    """Return the vendor-specific configuration commands for enabling auto-backup behavior."""
    commands = device_info.get("backup_config_commands", [])
    if device_info.get("device_type") == "cisco_ios" and not commands:
        return ["archive", "path flash:backup"]
    return commands

# ==============================================================================
# 2. 定義「單一台設備」的備份邏輯函數
# ==============================================================================
def backup_single_device(device_info):
    """
    此函數負責處理單一台設備的連線、下指令與存檔。
    多執行緒會同時呼叫這個函數，各自獨立運作。
    """
    if ConnectHandler is None:
        return "[錯誤] ❌ 尚未安裝 Netmiko，請先執行 pip install netmiko"

    ip = device_info["host"]

    # 複製一份設備資訊，並把我們自訂的 'backup_cmd' 拿掉，因為 Netmiko 連線參數不需要它
    conn_params = {k: v for k, v in device_info.items() if k not in {"backup_cmd", "backup_config_commands"}}

    print(f"[開始] 🚀 正在嘗試連線至設備：{ip} ({device_info['device_type']})...")

    try:
        with ConnectHandler(**conn_params) as net_connect:
            net_connect.enable()

            config_commands = build_config_commands(device_info)
            for command in config_commands:
                net_connect.send_command(command, expect_string=r"#")

            config_output = net_connect.send_command(device_info["backup_cmd"])

            file_path = os.path.join(BACKUP_DIR, build_backup_filename(ip, TODAY_STR))

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(config_output)

            return f"[成功] ✅ 設備 {ip} 備份完成，已儲存至 {file_path}"

    except Exception as e:
        return f"[失敗] ❌ 設備 {ip} 發生錯誤：{str(e)}"

# ==============================================================================
# 3. 主程式：啟動多執行緒引擎
# ==============================================================================
if __name__ == "__main__":
    print(f"=== 網路設備自動化平行備份排程開始 [{TODAY_STR}] ===")

    if ConnectHandler is None:
        print("[錯誤] ❌ Netmiko 尚未安裝，請先執行: pip install netmiko")
    else:
        MAX_WORKERS = 10

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = [executor.submit(backup_single_device, dev) for dev in device_inventory]

            for future in as_completed(futures):
                try:
                    result_message = future.result()
                    print(result_message)
                except Exception as exc:
                    print(f"[嚴重錯誤] 任務執行期間發生非預期異常: {exc}")

    print("=== 全數設備處理完畢，自動化流程結束 ===")
