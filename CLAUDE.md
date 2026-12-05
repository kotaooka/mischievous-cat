# Claude 向けの作業規則

<!-- common-rules:begin kotaooka/kotaooka.github.io の rules/common.md から tools/sync_rules.py で同期する。この区画は直接直さない -->
## 共通の規則
- 返答は日本語。コード内コメントは書かない。
- 頼まれていない機能・画面要素・変更は足さない。範囲外の変更が必要なら、先に理由を添えて確認する。
- 作業中に依頼の範囲外の問題・改善点を見つけたら、直さずに Issue に起票して報告する。ラベルはリポジトリにあるもの（不具合・改善など）から選ぶ。`.github/ISSUE_TEMPLATE/` があれば、本文はその欄（現象・期待する動き・根拠・完了の条件など）に沿って書く。
- テストを通すために期待値・許容差を緩めたり、テストを消したり飛ばしたりしない。合わないときは原因を調べ、直せなければ報告する。
- Issue の「完了の条件」を満たしたことを確かめてから閉じる。満たせない点が残れば、Issue にコメントで書いて開いたままにする。
- コミットの作者・コミッタは `kotaooka <115392256+kotaooka@users.noreply.github.com>`。コミット前にこのリポジトリで次を実行する。
  ```
  git config user.name "kotaooka"
  git config user.email "115392256+kotaooka@users.noreply.github.com"
  ```
- Issue を直すコミットには `Fixes #番号` を付ける。1 つのコミットに複数の Issue の修正を混ぜない。
<!-- common-rules:end -->

## 作業の前に
- `development.md` を読む（ファイル構成・単位・実装のメモ・公開の手順がある）。版ごとの変更の経緯は `CHANGELOG.md` にあり、必要なときだけ読む。
- 画面・README の色・字体・文言・配置は kotaooka/kotaooka.github.io の `DESIGN.md` に従う。

## push する前に（CI は無いので手元で実行する。すべて通るまで push しない）
```
pip install playwright
python -m playwright install chromium
python tests/run_all.py
```

## 公開ファイルを更新したとき
- 公開しているファイル（ページ・JS・アイコン・文言）を変えたら `sw.js` の `VERSION` を上げる。上げないと PWA で古い版が残る。
- 公開に新しいファイルを加えたら `sw.js` の `CORE` にも足す。
