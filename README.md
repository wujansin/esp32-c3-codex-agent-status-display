# Codex 狀態指示器

使用 ESP32-C3、三顆 LED、SSD1306 OLED 和蜂鳴器顯示 Codex 桌面版的工作狀態。Codex Hooks 將事件寫入本機，Python 橋接程式再透過 USB to UART 傳送給開發板。

在另一台電腦使用時，請參閱 [Windows 設定指南](setup.md) 或 [macOS 設定指南](setup-macos.md)。

程式資料流與模組說明見 [程式架構說明](程式架構說明.md)。

## 目前進度

- 已使用 Arduino IDE 內附的工具編譯並燒錄 LOW 觸發版韌體至 `COM3`。
- 已確認燒錄工具辨識到 ESP32-C3，Flash 資料驗證通過，並執行重啟。
- 已安裝 Adafruit OLED 函式庫，並將 Espressif 套件網址加入 Arduino IDE 設定。
- 尚未確認 LED、OLED 和蜂鳴器的實際接線與顯示。Codex 全域 Hooks 尚未安裝。

`COM3` 是本次連線的埠號，重新插拔後可能改變。

## 快速啟動

1. 接上 ESP32 的 USB，關閉 Arduino Serial Monitor。
2. 第一次使用 Codex 自動狀態時，在專案目錄執行 `.\start.bat --setup-hooks`。這會將 Hooks 安裝到 Codex 使用者設定，接著請在 **Settings → Hooks** 審查並信任。
3. 雙擊 `start.bat` 啟動橋接程式。首次執行會建立 `.venv` 並安裝 Python 套件。
4. 保持視窗開啟，送出新的 Codex 任務。按 `Ctrl+C` 停止橋接。

`start.bat` 預設自動尋找唯一的 CP210x 裝置。若有多個裝置，可在 PowerShell 指定埠號。

```powershell
.\start.bat COM3
```

移除 Hooks 可執行 `.\start.bat --remove-hooks`。使用前需安裝 Python 3.10 以上。Hooks 會記錄安裝時的 Python 與專案路徑，請保留 `.venv` 和專案目錄。

## 專案結構

```text
firmware/codex_indicator/   Arduino 韌體與狀態定義
bridge/bridge.py            USB 序列橋接程式
bridge/events.py            接收 Hooks 與手動指定狀態
bridge/install_hooks.py     預覽、安裝及移除 Codex Hooks
bridge/requirements.txt     Python 相依套件
start.bat                   建立環境與啟動橋接
```

## 硬體接線

以 Espressif ESP32-C3-DevKitM-1、SSD1306 128×64 I2C 模組為基準。接線前先拔除 USB，所有周邊與開發板需共地。

| 周邊接點 | ESP32-C3 接點 |
|---|---|
| OLED VCC | 3V3 |
| OLED GND | GND |
| OLED SDA | GPIO4 |
| OLED SCL | GPIO5 |
| 綠 LED 正極 | GPIO6 經 330Ω 電阻 |
| 黃 LED 正極 | GPIO7 經 330Ω 電阻 |
| 紅 LED 正極 | GPIO10 經 330Ω 電阻 |
| 三顆 LED 負極 | GND |
| 低電位觸發蜂鳴器模組 IN | GPIO3 |

每顆 LED 各用一顆電阻。韌體預設 `BUZZER_ACTIVE_LOW = true`，適用於 IN 為低電位時響起的主動式蜂鳴器模組。模組 VCC 接符合額定電壓的電源，GND 接 GND，IN 接 GPIO3。確認 IN 可接受 3.3V 邏輯，且不會將 GPIO 拉到 5V。

若使用兩腳蜂鳴器與下列 NPN 電晶體電路，請將韌體的 `BUZZER_ACTIVE_LOW` 改為 `false` 後重新燒錄。此電路的 GPIO 為高電位時啟動。電晶體射極接 GND，集極接蜂鳴器負端，蜂鳴器正端接符合額定電壓的電源。基極與 GND 之間接 10kΩ 電阻。

```text
GPIO3 ── 1kΩ ──┬── B  NPN
                │       C ── 蜂鳴器負端
               10kΩ     E ── GND
                │
               GND      蜂鳴器正端 ── 額定電源正端
```

確認電晶體的 B、C、E 腳位及電流規格。若為電磁式蜂鳴器，在兩端加反向保護二極體，陰極接電源正端。若使用 5V 蜂鳴器，請使用符合規格的 5V 電源並與開發板共地。

## 顯示狀態

| 指令 | LED | OLED | 蜂鳴器 |
|---|---|---|---|
| `IDLE` | 綠燈呼吸 | 圓圈與 IDLE | 靜音 |
| `RUNNING` | 黃燈每秒閃一次 | 旋轉圓點與 RUNNING | 靜音 |
| `APPROVAL` | 黃燈每秒閃兩次 | 問號與 APPROVAL | 靜音 |
| `DONE` | 綠燈常亮 | 勾勾與 DONE | 1.5 秒內響三聲 |
| `ERROR` | 紅燈常亮 | 警告圖案與 ERROR | 靜音 |

開機預設為 `IDLE`。只有進入 `DONE` 時才會蜂鳴，重複傳送 `DONE` 不會重響。每聲 250 毫秒，兩聲之間間隔 250 毫秒，第三聲約在 1.25 秒結束。OLED 會在開機時探測 I2C 位址 `0x3C` 和 `0x3D`。

## 手動操作序列埠

1. 在 Arduino IDE 選擇 `ESP32C3 Dev Module` 和開發板的 COM 埠。
2. 開啟 Serial Monitor，設定 `115200` baud 和 `New Line`。
3. 輸入上表中的指令並送出，例如 `RUNNING` 或 `DONE`。
4. 啟動 Python 橋接程式前，關閉 Serial Monitor，釋放 COM 埠。

## 啟動 Python 橋接程式

需要 Python 3.10 以上。在專案根目錄開啟 PowerShell，執行以下指令。

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r bridge\requirements.txt
.\.venv\Scripts\python.exe bridge\bridge.py --port COM3
```

若埠號已改變，將 `COM3` 換成目前的埠號。省略 `--port COM3` 時，程式會尋找唯一的 CP210x 裝置。橋接程式會重試連線，執行期間請保持視窗開啟。按 `Ctrl+C` 停止。

## 啟用 Codex 桌面版自動狀態

在專案根目錄執行以下指令。第一行僅預覽設定，第二行會將 Hooks 合併到使用者的 `hooks.json`，通常位於 `%USERPROFILE%\.codex\hooks.json`。若檔案已存在，工具會先備份。這些 Hooks 會套用到該使用者的本機 Codex 工作階段。

```powershell
py -3 bridge\install_hooks.py
py -3 bridge\install_hooks.py --install
```

在 Codex 桌面版的 **Settings → Hooks** 或 **Review hooks** 檢查並信任 Hooks。保持橋接程式執行，再送出新的 Codex 任務。若尚未載入設定，可重新啟動 Codex。

| Codex 事件 | 指示器狀態 |
|---|---|
| `UserPromptSubmit` | `RUNNING` |
| `PermissionRequest` | `APPROVAL` |
| `PostToolUse` | `RUNNING` |
| `Stop` | `DONE` |
| `Interrupt` | `IDLE` |
| `SessionEnd` | 移除該工作階段的紀錄 |

`Stop` 代表回合結束，可能包含詢問使用者或執行失敗的情況。文字提問、所有錯誤及自動審核是否顯示確認視窗，無法只靠這些 Hooks 精確判定。多個工作階段同時活動時，優先顯示等待確認，其次為執行中。超過 24 小時的紀錄預設會被忽略，可用 `--max-age` 調整秒數。

移除本專案目前路徑安裝的 Hooks 時執行以下指令。

```powershell
py -3 bridge\install_hooks.py --remove
```

Hooks 使用安裝時的 Python 與專案絕對路徑。搬移專案前先移除 Hooks，搬移後再安裝。

## 手動指定狀態

橋接程式執行時，可在另一個 PowerShell 視窗指定狀態。例如以下指令會亮紅燈。

```powershell
py -3 bridge\events.py set ERROR
```

也可指定 `IDLE`、`RUNNING`、`APPROVAL` 或 `DONE`。手動狀態會持續覆蓋 Hooks，執行以下指令後恢復自動控制。

```powershell
py -3 bridge\events.py clear
```

本機 `.indicator-state` 目錄保存狀態與更新時間，工作階段識別碼以雜湊作為檔名。Hooks 不會儲存提示詞或工具內容。

## 重新燒錄韌體

1. 在 Arduino IDE 的 **File → Preferences** 將 `https://espressif.github.io/arduino-esp32/package_esp32_index.json` 加入 Additional Boards Manager URLs。
2. 在 Boards Manager 安裝 `esp32 by Espressif Systems`。
3. 在 Library Manager 安裝 `Adafruit SSD1306` 和 `Adafruit GFX Library`，並安裝相依套件。
4. 開啟 `firmware/codex_indicator/codex_indicator.ino`，保留同資料夾內的 `indicator_state.h`。
5. 選擇 `ESP32C3 Dev Module` 和正確 COM 埠，按 Upload。

若出現 `Failed to connect`，按住 BOOT、按一下 RESET，放開 RESET 後再放開 BOOT，然後重新上傳。燒錄完成後若未啟動，按一下 RESET。

## 常見問題

- **沒有 COM 埠**　確認 USB 線可傳資料，並檢查 [CP210x 驅動程式](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers)。
- **COM 埠無法開啟**　關閉 Arduino Serial Monitor 或其他占用該埠的程式。
- **OLED 沒有畫面**　確認 VCC、GND、SDA、SCL 接線及模組位址。接線完成後重啟開發板，韌體只在開機時探測 OLED。
- **蜂鳴器不響或持續響**　確認模組觸發極性與 `BUZZER_ACTIVE_LOW` 設定一致，並檢查額定電壓及電晶體腳位。從其他狀態切換到 `DONE` 才會響。
- **Codex 狀態沒有更新**　確認 Hooks 已受信任、橋接程式正在執行，且沒有手動覆蓋。執行 `py -3 bridge\events.py clear` 可清除覆蓋。

## 參考資料

- [Espressif 開發板說明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c3/esp32-c3-devkitm-1/user_guide.html)
- [Arduino ESP32 安裝說明](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html)
- [Codex Hooks 文件](https://developers.openai.com/codex/hooks)
