# 実行と集計

プロジェクト既存のツールやテストランナーを優先する。Quintがなければ一時領域にCLIを用意する。実行前にバージョンと利用するサブコマンドのヘルプを確認する。モデルの構文とバックエンド対応は公式資料で確認できる。[Quint CLI](https://quint.sh/docs/quint) · [モデル検査](https://quint.sh/docs/model-checkers) · [MBTとITF](https://quint.sh/docs/model-based-testing)

## 例

下記は一時領域の `Spec.qnt` と `Impl.qnt` がそれぞれ初期操作 `init`、遷移 `step`、性質 `safe` を持つ場合の例。名前、シード数、ステップ数、生成本数は対象に合わせて決める。モデルを一つだけ使う場合はそのファイルを指定する。シェル例は一時作業領域をカレントディレクトリとしている。

```sh
quint --version
quint run --help
quint verify --help
quint typecheck Spec.qnt
quint typecheck Impl.qnt
mkdir -p traces
```

各モデル・シードを個別に記録する。違反時は終了理由と操作列を回収し、続く実行と区別する。

```sh
for model in Spec Impl; do
  for seed in 1701 1702; do
    quint run "$model.qnt" --backend=typescript --invariant=safe \
      --seed="$seed" --max-samples=200 --max-steps=25 \
      > "$model-$seed.log" 2>&1
    echo "$model $seed exit=$?"
  done
done
```

TLCでは有限化したモデルの探索完了、または違反による停止を確認する。Apalacheの結果には探索深さを添える。いずれも環境エラー、タイムアウト、途中停止を記録する。下記は選択したバックエンドで検査する例。

```sh
quint verify Spec.qnt --backend=tlc --invariant=safe
quint verify Impl.qnt --backend=tlc --invariant=safe
# 深さを制限した検査を選ぶ場合
quint verify Impl.qnt --backend=apalache --invariant=safe --max-steps=12
```

進行性を扱う場合は、公平性などの前提を含む時相性質（例 `progressUnderFairness`）を定義し、対応バックエンドで `quint verify Spec.qnt --backend=tlc --temporal=progressUnderFairness` のように別途検査する。有限の成功トレースは到達可能性の証拠に使う。

反例の出力は対応するバックエンドの `--out-itf` または状態列のログを保存する。正常・拒否を含むMBT用の系列は仕様モデルからも生成し、シードごとに別のファイル名を使う。

```sh
quint run Spec.qnt --backend=typescript --invariant=safe --mbt \
  --seed=1703 --max-samples=40 --max-steps=20 --n-traces=40 \
  --out-itf='traces/spec-1703-{seq}.itf.json'
```

## ドライバーの境界

1. 新しいテストデータで実装を初期化し、最初のITF状態と照合する。
2. 以降の各状態から遷移のラベル・入力・期待される観測値を読む。モデルの明示的なイベント変数、または利用した版で記録される `mbt::actionTaken` や `mbt::nondetPicks` を確認する。ITFの整数・集合・タプル・写像などのタグは型を保って変換する。
3. ラベルを実装の操作に対応付ける。開始と完了が別操作なら各操作で該当する待ち合わせだけを解放する。拒否時の結果や観測可能な副作用も照合する。
4. 失敗時はシード、ITF、最初の相違、期待値・観測値、最小化した再現列を結び付ける。出力から逆算して期待値を作らない。

たとえば実装モデルの反例が「要求Aを開始 → Aを再試行 → 初回の応答が到着」なら、その入力と完了順序だけを固定して仕様モデルで再生する。古い応答を受け取るステップの期待値は、この再生で得た契約上の戻り値と状態を使う。仕様モデルがその入力を表現できなければ、拒否や無視の振る舞いを契約から確認する。

## 数を報告するとき

- シミュレーションは指定した上限、実行済みサンプル数、途中停止の有無を区別する。実測値を取得できない指標は「未取得」と書く。
- 入力コーパスの集計には同梱の `scripts/itf_stats.py` を使える。スキルのルートディレクトリを `SKILL_DIR` として、`python3 "$SKILL_DIR/scripts/itf_stats.py" traces` を実行する。各ファイルを1トレース、初期状態以後の状態間の遷移を1ステップと数える。重複除外やテスト実行結果の判定は行わない。
- MBTは実装に投入したトレース単位で、一致／不一致／環境等で比較未完了の件数を集計する。途中で比較を打ち切る場合は、生成した総操作数と、実装に投入した操作数を個別に記録する。再試行、異なる根本原因の件数は別に記録する。モデル検査の状態数はバックエンドが報告した値を使う。
