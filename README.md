# ちいさきものたち — アバターカタログデータ（ID のみ・画像なし）

VRChat ワールド「ちいさきものたち」から `VRCStringDownloader` で直接読み込むカタログデータです。  
**著作権保護のため画像ファイルは一切保存・再配布せず**、各アバターの公式サムネイルはワールドアクセス時に VRChat 本家の `VRCAvatarPedestal.SwitchAvatar(avtr_...)` 経由で直接取得・表示します。

## 配信 URL（GitHub Pages / VRChat Trusted URL）
- `https://hypertuyotuyo.github.io/chiisaki-monotachi-data/avatars.json`

## データ仕様（`avatars.json` v5）
- **完全 ID 形式**：URL 本体は持たず、ID のみを格納しワールド側で動的組み立てします。
  - `id`: VRChat サンプルアバター ID（`avtr_...`）→ ワールド側でライブサムネ表示＆着替え
  - `boothId`: BOOTH 商品番号（例: `4593994`）→ `https://booth.pm/ja/items/<boothId>`
  - `worldId`: サンプルアバターワールド ID（`wrld_...`）→ ポータル開放
  - `variants`: 複数タイプがあるアバターの `{ id, label }` 一覧
- `id`（`avtr_...`）が空の試着ワールド専用エントリはワールド側で自動非表示になります。後から `id` を追記して push すれば、ワールド再アップロードなしで自動的にカタログへ表示されます。
