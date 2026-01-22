# LLM Chat App

Streamlitを使用したLLM（大規模言語モデル）チャットアプリケーションです。Dockerを使用して簡単に環境構築・実行ができるように設計されています。
This is an LLM (Large Language Model) chat application using Streamlit. It is designed to be easily built and run using Docker.

## アーキテクチャ / Architecture

システム全体の構成図は以下の通りです。
The system architecture diagram is as follows.

![Architecture Diagram](./docs/architecture.png)

## 主な機能 / Features

- **チャットインターフェース**: Streamlitによる直感的なUI。
  - **Chat Interface**: Intuitive UI powered by Streamlit.
- **コンテナ化**: Dockerによる軽量かつ再現性の高い実行環境。
  - **Containerization**: Lightweight and reproducible environment via Docker.
- **Python 3.12**: 最新のPythonランタイムを使用。
  - **Python 3.12**: Uses the latest Python runtime.

## 技術スタック / Tech Stack

- **言語 (Language)**: Python 3.12
- **フレームワーク (Framework)**: Streamlit
- **インフラ (Infrastructure)**: Docker (Debian slim base)

## セットアップと実行 / Setup and Execution

### 1. Dockerを使用する場合（推奨） / Using Docker (Recommended)

Docker環境があれば、以下のコマンドでビルドと実行が可能です。
If you have a Docker environment, you can build and run with the following commands.

**ビルド / Build**

```bash
docker build -t chatapp .
```

**実行 / Run**

Ollama APIサーバーへの接続情報を環境変数として渡す必要があります。
You need to pass the connection information for the Ollama API server as environment variables.

```bash
# 例: ホストマシンのIPが 192.168.0.29 の場合
# Example: If your host machine IP is 192.168.0.29
docker run -p 8501:8501 \
  -e API_HOST='192.168.0.29' \
  -e API_PORT=11434 \
  chatapp
```

起動後、ブラウザで [http://localhost:8501](http://localhost:8501) にアクセスしてください。
After startup, access [http://localhost:8501](http://localhost:8501) in your browser.

### 2. ローカル環境で実行する場合 / Running Locally

Python 3.12がインストールされている必要があります。
Python 3.12 is required.

```bash
# 仮想環境の作成と有効化 / Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

# 依存関係のインストール / Install dependencies
pip install -r requirements.txt

# アプリケーションの実行 / Run application
# 必要に応じて環境変数を設定してください / Set environment variables if needed
# (Linux/Mac)
export API_HOST='localhost'
export API_PORT=11434
# (Windows PowerShell)
$env:API_HOST='localhost'
$env:API_PORT=11434

streamlit run src/app.py
```

## ディレクトリ構成 / Directory Structure

- `src/app.py`: アプリケーションのエントリーポイント / Application entry point
- `Dockerfile`: コンテナ構築用の設定ファイル / Docker configuration file
- `requirements.txt`: Python依存ライブラリ一覧 / Python dependency list