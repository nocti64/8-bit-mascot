# 8-bit 桌面吉祥物

在 Windows 桌面上走動的 8-bit 小角色（Tim、Melody、王老闆）。用 PyQt6 做，右下角系統匣可以叫出控制面板。

## 本機跑

```bash
pip install -r requirements.txt
python main.py
pytest            # 跑測試
```

沒有網址，是桌面程式。

## 主要檔案

| 檔案 | 用途 |
|---|---|
| `main.py` | 啟動：讀 `characters/*.yaml`，每個角色開一個視窗 |
| `character.py` | 角色視窗、動畫和走動 |
| `pet_controller.py` | 系統匣圖示和右鍵選單 |
| `control_panel.py` | 控制面板 |
| `sprite_sheet.py`、`config_loader.py` | 讀圖片和角色設定 |
| `characters/` | 角色設定（名字、圖片資料夾、速度、大小） |
| `assets/wang-boss/` | 王老闆角色的產生工具 |
| `scripts/` | 做假圖、拼接圖片的小工具 |
| `tests/` | pytest 測試 |
| `docs/superpowers/` | 設計和計畫文件 |
