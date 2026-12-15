# ADO — Architecture Discovery and Optimization

未知の理想アーキテクチャ T に接近するため、現在の構造 G、設計探索空間 Ω、改善関数 F を改善する独立研究プロジェクト。LogiStream は最初の実証候補であり、必須の実行依存ではない。最小構成や新規性そのものを目的としない。

## v0.1-dev（研究用参照実装）
Python 3.11+、標準ライブラリのみ。ネットワーク・外部LLM・任意コード実行・対象repoへの書き込みなし。現時点で実装するのは、版付き入力、能力差の算出、未探索領域の列挙、許可済み候補の予算内順位付け、比較条件を固定した測定値の非支配集合。真のTの距離、論文の自動取得、学習、自動実験、設計の正式採用を実現したとは主張しない。

    python -m unittest discover -s tests -v
    python -m ado examples/synthetic.json

出力は合成データによる候補計画。候補の score は調査優先度の代理指標であり、検証済み性能でも承認でもない。全ての資料/候補はデータとして扱い、実行しない。

- [研究仕様](docs/architecture.md)
- [先行研究](docs/references.md)
- [ロードマップ](docs/roadmap.md)
- [統治・作業規約](AGENTS.md)

実装・Issue・PR: xmeta。独立査読: metasquare-jp。exact HEAD CI、独立承認、merge、main 回帰、Issue 同期を区別する。ライセンスは所有者決定待ち (#10)。第三者資産は取り込んでいない。
