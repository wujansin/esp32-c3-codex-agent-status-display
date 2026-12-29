# 在另一台 Windows 電腦設定 Codex 狀態指示器

使用 Mac 時請參閱 [macOS 設定指南](setup-macos.md)。

本指南適用於已燒錄指示器韌體的 ESP32-C3-DevKitM-1。完成設定後，Codex 桌面版的事件會透過 USB 傳到指示器。

## 1. 準備檔案與軟體

1. 將整個專案複製到新電腦，例如 `C:\CodexIndicator`。保留 `start.bat`、`bridge` 和 `firmware` 資料夾。
2. 安裝 Python 3.10 以上，並確認有 Python Launcher（`py`）或可在命令列執行的 `python`。
3. 安裝並登入支援 Hooks 的 Codex 桌面版。
4. 接上 ESP32 的 USB 資料線。若 Windows 沒有顯示序列埠，安裝 [CP210x 驅動程式](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers)。

不要複製舊電腦的 `.venv`、`.indicator-state` 或 `.arduino-build`。新電腦會建立自己的 Python 環境，Hooks 也需要在新電腦重新安裝。

韌體已存放在 ESP32 上，換電腦通常不需要重新燒錄。Arduino IDE 只在需要更新韌體時使用，步驟見 [README.md](README.md#重新燒錄韌體)。

## 2. 安裝 Codex Hooks

在專案資料夾開啟 PowerShell。若使用上述範例位置，執行以下指令。

```powershell
cd C:\CodexIndicator
.\start.bat --setup-hooks
```

首次執行會建立 `.venv`。安裝工具會把 Hooks 合併到目前 Windows 使用者的 Codex 設定，若已有 `hooks.json` 會先備份。這些 Hooks 會套用到該使用者的本機 Codex 工作階段。

開啟 Codex 桌面版，在 **Settings → Hooks** 或 **Review hooks** 檢查並信任新 Hooks。若沒有看到設定，確認桌面版支援 Hooks，並重新啟動 Codex。

## 3. 啟動指示器

關閉 Arduino Serial Monitor，然後雙擊 `start.bat`。首次啟動會安裝 `pyserial`，需要網路連線。

也可以從 PowerShell 啟動。

```powershell
.\start.bat
```

程式會自動尋找唯一的 CP210x 裝置。若有多個 CP210x 裝置，指定 ESP32 的埠號，例如以下指令。

```powershell
.\start.bat COM3
```

保持視窗開啟。送出新的 Codex 任務後，指示器會依收到的事件更新。按 `Ctrl+C` 停止橋接。只要橋接程式持續執行，重新啟動 Codex 時就不需要重跑 BAT。電腦重新開機或橋接程式已停止時，請再次啟動 `start.bat`。

## 4. 確認顯示與蜂鳴器

橋接程式執行時，在另一個 PowerShell 視窗進入專案目錄，輸入以下指令即可手動切換狀態。

```powershell
.\.venv\Scripts\python.exe bridge\events.py set RUNNING
.\.venv\Scripts\python.exe bridge\events.py set APPROVAL
.\.venv\Scripts\python.exe bridge\events.py set DONE
.\.venv\Scripts\python.exe bridge\events.py set ERROR
```

完成後清除手動覆蓋，恢復由 Codex Hooks 控制。

```powershell
.\.venv\Scripts\python.exe bridge\events.py clear
```

`DONE` 只在狀態切換進入時於 1.5 秒內響三聲。`Stop` 事件代表 Codex 回合結束，可能包含提問或失敗的回合。紅燈目前需手動指定 `ERROR`。

## 5. 選用 Windows 登入自動啟動

若希望每次登入 Windows 都啟動橋接程式，可建立 `start.bat` 的捷徑，將捷徑放入目前使用者的啟動資料夾。

1. 在檔案總管對 `start.bat` 建立捷徑。
2. 在檔案總管位址列輸入 `shell:startup` 並按 Enter。
3. 將捷徑放入該資料夾。若需固定 COM 埠，在捷徑的目標路徑後加上 `COM3` 等埠號。

要取消自動啟動，從啟動資料夾移除該捷徑即可。

## 常見問題

| 問題 | 處理方式 |
|---|---|
| 找不到 Python | 安裝 Python 3.10 以上，重新開啟 PowerShell。 |
| 無法辨識 CP210x | 檢查 USB 資料線和驅動程式，在裝置管理員查看「連接埠」。也可用 `.\start.bat COM3` 指定實際埠號。 |
| COM 埠無法開啟 | 關閉 Arduino Serial Monitor 和其他占用序列埠的程式。 |
| 一直顯示 `Serial unavailable` | 確認 ESP32 已接上、埠號正確。橋接程式每三秒重試。 |
| Codex 狀態沒有更新 | 確認 Hooks 已信任、橋接視窗仍在執行，並執行 `events.py clear` 清除手動覆蓋。 |
| OLED 沒有畫面 | 確認 3V3、GND、SDA 和 SCL 接線，接線後重啟 ESP32。接線表見 [README.md](README.md#硬體接線)。 |

若要移除本專案安裝的 Hooks，請在專案目錄執行以下指令。搬移專案前也應先移除，再於新位置安裝，因為 Hooks 會記錄絕對路徑。

```powershell
.\start.bat --remove-hooks
```
