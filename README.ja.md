<p align="center">
  <a href="https://github.com/izag8216/mockserv">
    <img src="assets/header.svg" alt="mockserv -- OpenAPI / JSON Schema からモック API サーバーを起動" width="100%">
  </a>
</p>

<p align="center">
  <a href="https://github.com/izag8216/mockserv/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/izag8216/mockserv/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI" alt="CI">
  </a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge" alt="MIT License">
  <img src="https://img.shields.io/badge/PyPI-v0.1.0-0ea5e9?style=for-the-badge&logo=pypi&logoColor=white" alt="PyPI">
</p>

<p align="center">
  <a href="README.md">English</a> | <b>日本語</b>
</p>

---

**mockserv** は、OpenAPI 3.x または JSON Schema ファイルからローカル HTTP モックサーバーを即座に起動する、ランタイム依存ゼロ（stdlib のみ）の CLI ツールです。

Node.js も Docker も不要。手動でスタブを書く必要もありません。スペックファイルを指定するだけで、モックサーバーが立ち上がります。

## 特徴

- **OpenAPI 3.x & JSON Schema 対応** -- `.yaml`、`.yml`、`.json` を読み込み
- **リアルなモックレスポンス** -- `example`、型推論、format ヒントから生成
- **カスタムレスポンス上書き** -- YAML ファイルで任意のエンドポイントを上書き
- **レイテンシシミュレーション** -- 実際のネットワーク遅延を再現
- **リクエストロギング** -- 標準出力または JSON Lines 形式で記録
- **CORS 有効** -- フロントエンド開発ですぐに使える
- **ランタイム依存ゼロ** -- `pyyaml` のみ必須、それ以外は stdlib

## インストール

```bash
pip install mockserv
```

またはソースから:

```bash
git clone https://github.com/izag8216/mockserv.git
cd mockserv
pip install -e .
```

## クイックスタート

### 1. OpenAPI スペックから起動

```bash
mockserv start petstore.yaml --port 8080
```

`http://localhost:8080` でモックサーバーが実行されます。

### 2. JSON Schema から起動

```bash
mockserv start user.json --port 8080
```

自動生成エンドポイント: `GET /users`、`POST /users`、`GET /users/{id}` など。

### 3. レイテンシを追加

```bash
mockserv start api.yaml --delay 200
```

すべてのレスポンスに 200ms の人工遅延が加わります。

### 4. レスポンスを上書き

`overrides.yaml` を作成:

```yaml
"/pets:get:200":
  - id: 99
    name: Custom Pet
    tag: dog
```

実行:

```bash
mockserv start petstore.yaml --responses overrides.yaml
```

### 5. リクエストをログ出力

```bash
mockserv start api.yaml --log --log-file requests.jsonl
```

## CLI リファレンス

```
mockserv start <spec> [options]
  --port PORT       サーバーポート (デフォルト: 8080)
  --delay MS        レイテンシ (ミリ秒, デフォルト: 0)
  --responses FILE  カスタムレスポンス上書き用 YAML ファイル
  --log             標準出力へのリクエストログを有効化
  --log-file FILE   JSON Lines 形式のログファイル出力先

mockserv validate <spec> [options]
  --strict          メタスキーマに対する厳密な検証を実行
```

## モックレスポンスの生成ルール

優先順位:

1. カスタム上書き (`--responses`)
2. スキーマの `example` フィールド
3. `examples` 配列 (最初の要素)
4. `default` フィールド
5. 型推論:
   - `string` -> `"string"` (format 対応: email, uri, uuid, date など)
   - `integer` -> `0`
   - `number` -> `0.0`
   - `boolean` -> `true`
   - `array` -> `[]` (`items` を含む)
   - `object` -> `{}` (`required` フィールドを含む)

## プロジェクト構成

```
mockserv/
  src/mockserv/       # コア実装
  tests/              # pytest テストスイート
  examples/           # サンプルスペック
  docs/               # 詳細ドキュメント
```

## コントリビューション

[CONTRIBUTING.md](CONTRIBUTING.md) をご覧ください。

## ライセンス

MIT License (c) 2024 izag8216
