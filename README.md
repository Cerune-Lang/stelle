# Stelle

[English](README.en.md)

**Stelle（ステラ）** は Cerune で書いた小さな RPG です。第1章は CLI、Cerune の地図、ブラウザの2Dプレビューで遊べます。移動と探索のルールは [world.ceru](src/world.ceru) にあります。戦闘デモも収録しています。

## 第1章を地図で遊ぶ

[![森に囲まれた村でリュナの隣に立つ主人公](docs/images/chapter1.png)](src/chapter1_map.ceru)

Windows x64 では [Cerune v0.12.0](https://github.com/Cerune-Lang/Cerune/releases/tag/v0.12.0) のコンパイラと GUI を展開し、両方を PATH に加えます。Stelle のルートで起動してください。

```powershell
cerune-gui --size 432x548 -- run src/chapter1_map.ceru
```

Tab で地図に移り、矢印キーで1マスずつ歩きます。Enter か「Investigate」で足元を調べます。最初はその場でリュナに話しかけてみましょう。ボタンから地図に戻るときは Tab で枠を移します。[操作記録](scripts/chapter1_map.txt)を再生すると、橋を渡って日記を見つけるまでを確認できます。

## ブラウザで遊ぶ（2D プレビュー）

**Windows の PowerShell でも操作できます。** 既存の Cerune の `world.ceru` が移動・イベント・状態遷移を担当し、ブラウザは2D描画とキー入力のみを担当します。現在はローカル用の Python HTTP サーバーから Cerune をパイプで起動する方式です。独立した配布用ゲームアプリや WebAssembly 版ではありません。

Stelle のリポジトリ直下で、Cerune と Python 3 を用意して実行してください。

```powershell
python browser/server.py --binary cerune --port 8765
```

ブラウザで <http://127.0.0.1:8765/> を開きます。**村の2Dマップを画面全体に表示**し、右上の「メニュー」に操作説明とオプションをまとめています。**矢印キー / WASD** を押し続けると8方向に連続移動（斜め移動可能）、**E / Space** で調査・会話、**R** で確認後に最初からやり直します。会話は画面下に表示し、不要になれば閉じられます。メニューから全画面表示や画面上の操作ボタンの表示も選べます。サーバーの終了はターミナルで Ctrl+C です。

リュナとの会話はキャラクターがリュナの方向を向いているときだけ始まります。初期位置では右向きなのでそのまま E で話せます。移動できない方向へキーを押した場合も向きだけ変わります。ゲームの台詞はこの2D画面向けの表示文であり、ストーリーや進行条件は `src/world.ceru` の既存ルールから変更していません。ブラウザからの操作はローカルの Cerune プロセスへ送られます。**公開ネットワーク向けのサーバーではありません。**

```sh
python3 scripts/check_browser.py --binary cerune
python3 scripts/check_browser_http.py --binary cerune
```

地図とブラウザは、橋や家を描いてから主人公を重ねます。橋を渡る間も足元に橋板が残り、星の欠片は拾ったときに消えます。

[ブラウザ用のプログラム](src/browser_bridge.ceru)は通常、主人公を `@` で示す `STELLE/3` を出力します。サーバーは `--terrain` を指定し、`END` の直前に足元の1文字を加えた `STELLE/4` を受け取ります。HTTP では従来の `tiles` に加え、`underfoot` からその文字を読めます。

最初のテストでは初期表示、移動、リセット、不正な入力を確認し、日記を見つけるまでの75画面を IR・MIR・SSA・VM で比較します。次のテストでは一時的なローカルサーバーで星を拾う前後の応答を確認します。

## 実行方法

最新の [Cerune](https://github.com/Cerune-Lang/Cerune) をビルドするか、インストールしてください。

### 戦闘デモ

```sh
cerune check src/main.ceru
cerune run src/main.ceru
```

`1` で攻撃、`2` で回復、`3` で逃走します。無効な入力では戦闘ターンが進みません。勝利・敗北・逃走・入力終了（EOF）のいずれかで戦闘を終了します。入力待ちの前には、プロンプトを明示的にフラッシュしています。

**入力環境の制限：** Cerune の `std:io::read_line` は、Linux のターミナル、および Windows/Linux のファイルやパイプからの入力に対応しています。一方、**Windows の PowerShell・コンソールからの直接入力には、現時点では対応していません。** 対話操作には Linux または WSL を使用してください。Windows ではファイルから入力する方法もあります。たとえば PowerShell では、次のように実行できます。

```powershell
"1`n1`n1" | Set-Content -Encoding utf8 commands.txt
cmd /c "cerune run src/main.ceru < commands.txt"
```

従来の非対話式デモは、次のコマンドで実行できます。

```sh
cerune run src/demo.ceru
```

## ファイル構成

| ファイル | 役割 |
| --- | --- |
| `src/battle.ceru` | 戦闘ルールと純粋な状態遷移 `advance(state, action) -> Turn`、従来の表示用ラッパー |
| `src/main.ceru` | 標準入力を使う対話式の戦闘ループ |
| `src/demo.ceru` | スクリプトによる戦闘デモ |
| `src/engine_checks.ceru` | 戦闘状態の遷移チェック |
| `scripts/check_engine.py` | 戦闘の状態遷移を複数の実行方式で比較するテスト |
| `scripts/check_interactive.py` | 4つの実行方式に対する8種類の入力シナリオのテスト |
| `src/world.ceru` | 第1章のワールド状態、移動・調査ルール、マップのタイル表示 |
| `src/chapter1.ceru` | 第1章の文章表示とターミナル入力 |
| `src/world_checks.ceru` | ワールド状態の遷移チェック |
| `scripts/check_chapter1.py` | 第1章のシナリオとワールドの回帰テスト |

現在のエンジンは、汎用フレームワークではなく Stelle 専用の小さな基盤です。ダメージ、回復アイテム、敵のターン処理を書き換えずに、入力方法や UI を変更できる構造になっています。

## テスト

```sh
python3 scripts/check_engine.py --binary cerune
python3 scripts/check_interactive.py --binary cerune
```

対話式戦闘のテストは、Windows のコンソール入力ではなく、パイプ経由で入力バイト列を送ります。勝利・逃走・不正な操作・回復・回復アイテムの枯渇・敗北・CRLF・改行のない最終行・EOF を検証します。CI は [setup-cerune](https://github.com/Cerune-Lang/setup-cerune) で Cerune v0.12.0 を用意します。

## 第1章：橋のない村（プレビュー）

戦闘デモとは別に、第1章「The Village Without a Bridge」の短いストーリープレビューを遊べます。

```sh
cerune run src/chapter1.ceru
```

`w` / `a` / `s` / `d` で移動、`e` で現在地を調査、`q` で終了します。各コマンドを入力したら Enter を押してください。マップ上の `@` は主人公の位置です。

開始地点でリュナ（Lyuna）に話しかけて星のランタンを受け取り、森に隠れた星の欠片を見つけ、ビーコンを再起動します。橋を復元したら渡り、家の中にある日記を読んでください。**このプレビューには、まだ戦闘はありません。**

ワールドのルールとマップ表示は `src/world.ceru` に、文章表示と入力処理は `src/chapter1.ceru` に分かれています。将来 2D 描画に切り替える場合も、同じワールド状態を使い、謎解きルールを二重に実装しないことを意図しています。

```sh
python3 scripts/check_chapter1.py --binary cerune
```

実際のターミナルから対話操作するには、現行の Cerune の標準入力仕様上、Linux または Linux 版 Cerune を使用する WSL が必要です。Windows のネイティブコンソールからの直接入力には対応していません。

**言語について：** この README は日本語ですが、現時点のゲーム内表示テキストは英語です。ゲーム本文の日本語化は別の変更として扱います。
