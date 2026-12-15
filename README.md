# 香港銀行定存利率比較 — Android APK 自動編譯專案

本專案使用 Capacitor 封裝網頁應用程式，並內附 GitHub Actions 自動編譯腳本，無需在本地安裝 Android Studio 即可免費取得 `.apk` 安裝檔。

## 步驟一：上傳至 GitHub
1. 解壓縮本檔案夾。
2. 在 GitHub 建立一個新的 Repository（公開或私人皆可）。
3. 將解壓後的全部檔案（包含隱藏資料夾 `.github`）上傳至該 Repository。

## 步驟二：自動編譯 APK
1. 上傳後，點擊 GitHub 頁面頂部的 **Actions** 分頁。
2. 選擇 **Build Android APK**（如未自動啟動，可點擊 **Run workflow** 手動觸發）。
3. 等待約 2–3 分鐘編譯完成。

## 步驟三：下載並安裝到 Android 手機
1. 編譯完成後，點擊該次執行紀錄底部的 **Artifacts → hk-td-rates-apk** 下載壓縮檔並解壓，即可取得 `app-debug.apk`。
2. 將 `app-debug.apk` 傳送至你的 Android 手機，點擊安裝即可（首次安裝需於系統設定允許「安裝未知應用程式」）。
