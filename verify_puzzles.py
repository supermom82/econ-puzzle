#!/usr/bin/env python3
"""경제신문 낱말퍼즐 14회차 데이터 검증.

- 격자: 검은칸(#) / 흰칸(번호 또는 .)
- 모든 가로·세로 단어가 '최대 연속 흰칸' 구간과 정확히 일치하는지
- 번호가 단어 시작 칸에 정확히 놓여 있는지
- 가로·세로 교차 글자가 100% 일치하는지
- 빈칸 길이 == 정답 글자 수
를 검사한다.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def cells_of(e):
    dr = 1 if e["dir"] == "D" else 0
    dc = 1 if e["dir"] == "A" else 0
    return [(e["row"] + i * dr, e["col"] + i * dc) for i in range(e["len"])]


def verify(verbose=True):
    data = json.load(open(os.path.join(HERE, "puzzles.json"), encoding="utf-8"))
    rounds = data["rounds"]
    errors = []
    summary = []
    assert len(rounds) == 14, f"round count {len(rounds)}"

    for rd in rounds:
        rid = rd["id"]
        R, C = rd["rows"], rd["cols"]
        g = rd["grid"]
        def err(msg):
            errors.append(f"[{rid}회] {msg}")
        if len(g) != R or any(len(row) != C for row in g):
            err("grid shape mismatch"); continue
        white = lambda r, c: g[r][c] != "#"
        # 1) numbering: every numbered cell must start >=1 entry; every entry start must carry its number
        starts_a, starts_d = {}, {}
        for e in rd["entries"]:
            if e["len"] != len(e["answer"]):
                err(f"{e['id']} len {e['len']} != answer len {len(e['answer'])}")
            if not re.fullmatch(r"[가-힣]+", e["answer"]):
                err(f"{e['id']} answer not hangul: {e['answer']}")
            if e["row"] < 0 or e["col"] < 0 or e["row"] + (e["len"] if e["dir"] == "D" else 1) > R or e["col"] + (e["len"] if e["dir"] == "A" else 1) > C:
                err(f"{e['id']} out of bounds"); continue
            for (r, c) in cells_of(e):
                if not white(r, c):
                    err(f"{e['id']} covers black cell {r},{c}")
            if g[e["row"]][e["col"]] != str(e["num"]):
                err(f"{e['id']} start cell label {g[e['row']][e['col']]!r} != {e['num']}")
            # maximal run check
            if e["dir"] == "A":
                c0 = e["col"]
                while c0 > 0 and white(e["row"], c0 - 1): c0 -= 1
                c1 = e["col"]
                while c1 + 1 < C and white(e["row"], c1 + 1): c1 += 1
                if c0 != e["col"] or c1 - c0 + 1 != e["len"]:
                    err(f"{e['id']} across run is [{c0},{c1}] len {c1-c0+1}, entry covers [{e['col']},{e['col']+e['len']-1}]")
                starts_a[(e["row"], e["col"])] = e
            else:
                r0 = e["row"]
                while r0 > 0 and white(r0 - 1, e["col"]): r0 -= 1
                r1 = e["row"]
                while r1 + 1 < R and white(r1 + 1, e["col"]): r1 += 1
                if r0 != e["row"] or r1 - r0 + 1 != e["len"]:
                    err(f"{e['id']} down run is [{r0},{r1}] len {r1-r0+1}, entry covers [{e['row']},{e['row']+e['len']-1}]")
                starts_d[(e["row"], e["col"])] = e

        # 2) every maximal white run must be exactly an entry; every numbered cell must start something
        covered = {}
        for r in range(R):
            c = 0
            while c < C:
                if not white(r, c): c += 1; continue
                s = c
                while c < C and white(r, c): c += 1
                ln = c - s
                if ln >= 2:
                    if (r, s) not in starts_a:
                        err(f"white run across at {r},{s} len {ln} has no entry")
                    else:
                        e = starts_a[(r, s)]
                        if e["len"] != ln: err(f"{e['id']} len mismatch run {ln}")
                elif ln == 1:
                    # a single white cell cannot be an across word; must be covered vertically
                    pass
        for c in range(C):
            r = 0
            while r < R:
                if not white(r, c): r += 1; continue
                s = r
                while r < R and white(r, c): r += 1
                ln = r - s
                if ln >= 2:
                    if (s, c) not in starts_d:
                        err(f"white run down at {s},{c} len {ln} has no entry")
                    else:
                        e = starts_d[(s, c)]
                        if e["len"] != ln: err(f"{e['id']} len mismatch run {ln}")

        # 3) labels on every numbered cell; entries for labels consistent
        nums_cells = set()
        for r in range(R):
            for c in range(C):
                v = g[r][c]
                if v not in ("#", "."):
                    nums_cells.add((r, c, int(v)))
        for (r, c, n) in sorted(nums_cells):
            has_a = (r, c) in starts_a and starts_a[(r, c)]["num"] == n
            has_d = (r, c) in starts_d and starts_d[(r, c)]["num"] == n
            if not (has_a or has_d):
                err(f"numbered cell {r},{c} ({n}) matches no entry start")
        for e in rd["entries"]:
            if e["dir"] == "A" and starts_a.get((e["row"], e["col"])) is not e:
                err(f"{e['id']} duplicated across start")
            if e["dir"] == "D" and starts_d.get((e["row"], e["col"])) is not e:
                err(f"{e['id']} duplicated down start")

        # 4) crossing letters agreement + coverage of all white cells
        letter = {}
        for e in rd["entries"]:
            for (r, c), ch in zip(cells_of(e), e["answer"]):
                if (r, c) in letter and letter[(r, c)][0] != ch:
                    err(f"crossing mismatch at {r},{c}: {letter[(r,c)][0]} ({letter[(r,c)][1]}) vs {ch} ({e['id']})")
                letter.setdefault((r, c), (ch, e["id"]))
        uncovered = [(r, c) for r in range(R) for c in range(C) if white(r, c) and (r, c) not in letter]
        if uncovered:
            err(f"white cells not covered by any entry: {uncovered}")

        # 5) duplicates in answers (warning only)
        acr = [e for e in rd["entries"] if e["dir"] == "A"]
        dwn = [e for e in rd["entries"] if e["dir"] == "D"]
        summary.append({
            "round": rid, "photo": rd["photo"][:8], "size": f"{R}x{C}",
            "white_cells": sum(1 for r in range(R) for c in range(C) if white(r, c)),
            "across": len(acr), "down": len(dwn), "entries": len(rd["entries"]),
            "crossings_ok": not any(e.startswith(f"[{rid}회] crossing") for e in errors),
            "answers": {e["id"]: e["answer"] for e in rd["entries"]},
        })

    if verbose:
        for s in summary:
            print(f"{s['round']:2d}회 {s['photo']} {s['size']} 흰칸 {s['white_cells']:2d} · 가로 {s['across']} 세로 {s['down']} · 교차 {'OK' if s['crossings_ok'] else 'FAIL'}")
        print("total entries:", sum(s["entries"] for s in summary))
    if errors:
        print("\nERRORS:")
        for e in errors: print(" -", e)
        return 1, summary
    print("\n✅ 14개 회차 전부 교차 글자 100% 일치 · 빈칸 길이 = 정답 글자 수 · 번호/구간 검증 통과")
    return 0, summary


if __name__ == "__main__":
    code, _ = verify()
    sys.exit(code)
