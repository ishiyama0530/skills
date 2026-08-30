---
name: my-react-style-guideline
description: Reactコードの生成・修正時に従うガイドラインです。コンポーネント、Hooks、状態管理、データ取得、レンダリング、パフォーマンスなど、Reactに関わる実装、レビュー、リファクタリングを行うときは常にこのスキルを使用してください。
license: MIT
metadata:
  author: ishiyama0530
  version: "0.0.1"
---

# 全般

## 実装方針
- 状態を持つ処理はカスタムフックに切り出し、それと対になるテストコードを作る
- コンポーネントは `export function Component()` の形式で宣言と同時に export する。コンポーネント名の変更に追従しづらいため `default export` は使用しない

### useEffect
useEffectの使用は最終手段とする。使用する前にそれが本当に必要かを思考し、それがベストな選択の場合は、その理由をコメントとして残す
  - 必要な例
    - Browser API や外部ライブラリとの同期
    - subscription やイベントリスナーの管理
    - cleanup が必要な副作用

### fetch
- `useEffect + fetch` による命令的なデータ取得は避け、SWR / TanStack Query を使用して宣言的に実装する。
- 単純なデータ取得は SWR、Mutation や複雑なキャッシュ管理が必要なら TanStack Query を使用する。
- 既にどちらかを採用している場合は既存ライブラリに統一する。