# 先行研究と適用限界

以下は先行調査で抽出した一次資料への索引。書誌・実装版・ライセンス・評価条件の全監査および独立再現は未実施 (#3/#10)。導入・性能優位を確定しない。

| 資料 | ADOでの研究用途 | 限界 |
|---|---|---|
| [ADIAS](https://arxiv.org/abs/2608.06410) | 問題と修正履歴の永続管理 | 対象ベンチマークの結果を一般化しない |
| [Meta Agent Search / ADAS](https://arxiv.org/abs/2408.08435) | プログラムとしての設計探索 | 固定評価・信頼境界が必要 |
| [SciMON](https://aclanthology.org/2024.acl-long.18/) | 文献に基づく着想生成 | 新規性より有効性を重視 |
| [Structure-Mapping](https://doi.org/10.1016/S0364-0213(83)80009-3) | 関係構造の類推 | 類似性は転用の正当性を保証しない |
| [AFlow](https://arxiv.org/abs/2410.10762) | ワークフロー探索 | 非LLM機構への拡張は仮説 |
| [MAP-Elites](https://arxiv.org/abs/1504.04909) | 多様な候補の保持 | descriptorと格子設計に依存 |
| [ShinkaEvolve](https://github.com/SakanaAI/ShinkaEvolve) | サンプル効率・候補多様性 | 評価器依存、権利別確認 |
| [Hypervolume Knowledge Gradient](https://proceedings.mlr.press/v202/daulton23a.html) | 多目的・多忠実度の実験選択 | 代理式を論文アルゴリズムと同一視しない |
| [Execution-Grounded Automated AI Research](https://arxiv.org/abs/2601.14525) | 実験結果から探索方策を改善 | 学習費・多様性低下を検証 |
| [The Ideation–Execution Gap](https://arxiv.org/abs/2506.20803) | アイデアと実装結果の乖離 | 提案評価だけで採用しない |
| [Darwin Gödel Machine](https://arxiv.org/abs/2505.22954) | 改善器の改善 | 報酬ハッキング、独立検査 |
| [AlphaEvolve](https://arxiv.org/abs/2506.13131) | 自動評価付き設計生成 | 汎用構造探索と区別 |
| [Sakana Fugu](https://arxiv.org/abs/2606.21228) | 動的協調の既知再発見ケース | 商用内部仕様は未知 |
| [Sakana Code](https://sakana.ai/sakana-code-release/) | ハーネス共進化の事例 | 外部コードの取り込みなし |
| [PHOTON](https://arxiv.org/abs/2512.20687) | 階層化・計算粒度の再発見ケース | 独自モデルのSNS報告は未再現 |

資料ID・版・著者・出版先・主張/根拠・反例・権利・取得時点を後続の監査で記録する。リンクは引用索引でありコード/データのライセンス許諾ではない。
