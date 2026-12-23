# MiRai Server for Irodori-TTS V5 Distill

V5-Small PDD専用のMiRaiHead互換HTTPサーバー。既定は4-step、2-stepも選択可能です。

## セットアップ（Windows / NVIDIA）
[配布ZIPをダウンロード](https://github.com/Snail921/MiRai-Server-for-Irodori-TTS-V5-Distill/archive/refs/heads/main.zip)して展開し、対応するV5環境のルート（`pyproject.toml`と同じ場所）へ、次の5ファイルをコピーしてください。

- mirai_server.py
- irodori_pdd.py
- start_mirai_server.bat（4-step、既定）
- start_mirai_server_2step.bat（2-step）
- LICENSE-PDD.txt

両バッチは同じフォルダーの `.venv/Scripts/python.exe` と `irodori_tts` を使います。
別フォルダーへの参照、PYTHONPATH設定、PC固有の設定ファイルは不要です。
環境が未作成の場合は、Gitとuvを用意して以下を実行してからコピーします。

```cmd
git clone https://github.com/Aratako/Irodori-TTS.git Irodori-TTS-V5-PDD
cd Irodori-TTS-V5-PDD
git checkout --detach 671c62b078acc6477662488d12da8e5814029e45
uv sync --locked --python 3.12 --extra cu128
```

対応コミットは上記に固定しています。V4環境には配置しないでください。
使用するバッチをダブルクリックします。初回はモデルを取得します。

MiRaiHeadの接続先は `http://127.0.0.1:5000/`。LAN端末には起動時のLAN URLを使います。
V4と同時に動かす場合は `MIRAI_IRODORI_PORT=5001` などを指定してください。
モデル切り替え時はサーバーを終了して別バッチから起動します。

## API互換性
- `POST /tts`: 従来のフォーム `text`, `speaker_id`, `caption`, `seed`, `format=wav` を受理しPCM16 WAVを返します。
- `GET /health`, `GET /voices`, `POST /voice-design` を維持します。
- V5では `voice_caption`（声）と `style_caption`（話し方）を追加。
- `/tts` の旧 `caption` は `style_caption` の省略時に使用。
- `/voice-design` の旧 `caption` は参照なしなら声、参照ありなら話し方に使用。明示したV5フィールドが優先。
- 参照音声と `voice_caption` は併用不可です。
- 旧steps/CFGフィールドは受理しますがPDDの歩数と誘導はモデル固定です。

## 話者
サーバー側の `voices/名前.wav` または `voices/名前/01.wav` を配置します。
V4の潜在表現・Speaker Inversionファイルは移さず、V5で作成したもののみ使用してください。
同じIDは埋め込み、潜在、音声の順で優先。未登録IDは参照なしとなり応答の
`X-Irodori-Voice-Fallback: true` で通知します。

`MIRAI_IRODORI_VOICES_DIR`, `MIRAI_IRODORI_HOST`, `MIRAI_IRODORI_PORT`、
モデル/コーデックのDEVICE・PRECISION環境変数を利用できます。既定精度はfp32。
認証はありません。信頼できるLAN内で使用してください。

## 配布元
- https://huggingface.co/dena-ai/Irodori-TTS-v5-Small-PDD-4step
- https://huggingface.co/dena-ai/Irodori-TTS-v5-Small-PDD-2step
PDD実装のライセンスはLICENSE-PDD.txtを参照。重みのリビジョンはirodori_pdd.pyと起動バッチで固定しています。

モデルはmodel_cache、登録話者はvoicesに保存されます。これらは配布物に含めません。
MiRaiHead本体およびLAN越しの接続、音声品質の聴取評価は未実施です。

## ドロップイン検証結果（2026-12-23）
Windows / RTX 4060 Ti / Python 3.12.13 / PyTorch 2.10.0+cu128。
上記5ファイルをV5環境ルートへ配置し、別の作業ディレクトリから両バッチを起動しました。
外部Python指定やPYTHONPATHなしで、両モデルの起動時読み込み、HTTP GET /health、
POST /ttsによる48 kHz・PCM16 WAVの生成を確認しています。
検証用サーバーは終了済みです。
