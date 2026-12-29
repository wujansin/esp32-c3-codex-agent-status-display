# macOS 設定指南

在 Mac 上使用 Codex 桌面版與 ESP32-C3 指示器，可透過 `start.sh` 啟動橋接程式。已燒錄韌體的 ESP32 換接 Mac 時通常不需重新燒錄。

## 1. 準備環境

1. 安裝並登入 Codex 桌面版，確認版本支援 Hooks。
2. 安裝 Python 3.10 以上。可從 [Python 官網](https://www.python.org/downloads/macos/) 取得安裝程式。
3. 將專案複製到 Mac，例如 `~/CodexIndicator`。不要複製 Windows 的 `.venv`、`.indicator-state` 或 `.arduino-build`。
4. 使用 USB 資料線接上 ESP32。若找不到序列埠，檢查 [Silicon Labs CP210x macOS 驅動程式](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers)。

確認 Python 版本

```bash
python3 --version
```

若版本低於 3.10，請安裝新版 Python，並確認終端機的 `python3` 指向新版。

## 2. 安裝 Codex Hooks

開啟 Terminal，進入專案目錄。以下以 `~/CodexIndicator` 為例。

```bash
cd ~/CodexIndicator
bash start.sh --setup-hooks
```

首次執行會建立 macOS 專用的 `.venv`，並將 Hooks 合併到目前使用者的 Codex 設定。若已有 `hooks.json`，安裝工具會先建立備份。Hooks 會套用到此使用者的本機 Codex 工作階段。

在 Codex 桌面版的 **Settings → Hooks** 或 **Review hooks** 檢查並信任 Hooks。若尚未載入設定，可重新啟動 Codex。

## 3. 啟動橋接

關閉 Arduino Serial Monitor，然後執行

```bash
bash start.sh
```

首次啟動會安裝 `pyserial`，需要網路連線。程式會自動尋找唯一的 CP210x 裝置，連線後顯示 `Connected to ...`。保持 Terminal 開啟，按 `Ctrl+C` 可停止。

送出新的 Codex 任務後，指示器應隨 Hooks 事件更新。只要橋接程式持續執行，重啟 Codex 就不需重跑腳本。Mac 重新開機或橋接停止後，需再次執行 `bash start.sh`。

## 4. 手動指定序列埠

若有多個 CP210x 裝置，或自動偵測失敗，可列出序列埠

```bash
ls /dev/cu.*
```

比較插拔 ESP32 前後的清單，找出新增的埠。名稱可能是 `/dev/cu.SLAB_USBtoUART` 或 `/dev/cu.usbserial-...`。使用實際名稱啟動，以下僅為範例。

```bash
bash start.sh /dev/cu.SLAB_USBtoUART
```

也可在建立 `.venv` 並安裝相依套件後列出 USB 裝置資訊

```bash
.venv/bin/python -m serial.tools.list_ports -v
```

## 5. 手動切換狀態

橋接執行時，在另一個 Terminal 視窗進入專案目錄，執行以下指令。

```bash
.venv/bin/python bridge/events.py set RUNNING
.venv/bin/python bridge/events.py set APPROVAL
.venv/bin/python bridge/events.py set DONE
.venv/bin/python bridge/events.py set ERROR
```

清除手動覆蓋後，恢復由 Hooks 控制

```bash
.venv/bin/python bridge/events.py clear
```

`DONE` 只在切換進入時於 1.5 秒內蜂鳴三聲。`Stop` 代表 Codex 回合結束，可能包含提問或失敗。`ERROR` 目前需手動指定。

## 6. 移除 Hooks

```bash
bash start.sh --remove-hooks
```

搬移專案前請先移除 Hooks，搬移後再安裝。Hooks 會記錄 Python 與專案的絕對路徑。

## 常見問題

- **找不到序列埠**　確認 USB 線支援資料傳輸，並依 Silicon Labs 說明檢查驅動程式。
- **序列埠無法開啟**　關閉 Arduino Serial Monitor 或其他占用該埠的程式。
- **Codex 狀態沒有更新**　確認 Hooks 已信任、橋接程式仍在執行，並清除手動覆蓋。
- **Python 環境來自 Windows**　移除從 Windows 複製來的 `.venv`，在 Mac 重新建立環境並安裝 Hooks。

硬體接線與韌體更新請參閱 [README.md](README.md)。Codex Hooks 的行為與信任流程見 [官方文件](https://developers.openai.com/codex/hooks)。
