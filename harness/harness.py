"""기능 ↔ 코드 ↔ 테스트 매핑 점검 · 영향 범위 선별 도구 (표준 라이브러리만 쓴다).

사용:
  python harness/harness.py check                 ID · 매핑 점검 (실패가 있으면 종료 코드 1)
  python harness/harness.py impact [--base REF]   바뀐 파일 → 영향 기능 → 돌릴 테스트 명령
  python harness/harness.py impact --files A B    파일 목록을 직접 준다
  python harness/harness.py impact --run          선별한 테스트를 실제로 돌린다
  python harness/harness.py table                 notes/FEATURE_MAP.md에 붙일 기능 표를 낸다

기준 문서: notes/FEATURE_MAP.md · AGENTS.md §5-5 · harness/feature_map.json
이 도구는 파일을 쓰지 않는다(읽기와 git 조회만 한다).
"""

import argparse
import fnmatch
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_PATH = os.path.join(ROOT, "harness", "feature_map.json")
CHECKLIST = os.path.join(ROOT, "notes", "FEATURE_CHECKLIST.md")
MAP_DOC = os.path.join(ROOT, "notes", "FEATURE_MAP.md")
EXPECTED_DIR = os.path.join(ROOT, "tests", "expected")
FUNCTIONAL_DIR = os.path.join(ROOT, "tests", "functional")

F_RE = re.compile(r"^F-([A-Z]+)-(\d{3})$")
T_RE = re.compile(r"^T-([A-Z]+)-(\d{3})-([A-Z]+)-(\d{3})$")


def load_map():
    with open(MAP_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def read_lines(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read().splitlines()


# ---------------------------------------------------------------- 수집

def checklist_features():
    """FEATURE_CHECKLIST.md 기능 카드 표의 첫 칸(F-ID)을 순서대로 모은다."""
    found = []
    in_cards = False
    for line in read_lines(CHECKLIST):
        if line.startswith("## "):  # 「4. 기능 목록」 절 안의 표만 기능 카드다(§5 커버리지 표 제외)
            in_cards = line.startswith("## 4.")
        match = re.match(r"^\|\s*(F-[A-Z]+-\d{3})\s*\|", line)
        if in_cards and match:
            found.append(match.group(1))
    return found


def expected_tests():
    """tests/expected/*.json → [(파일, 테스트 ID, [기능 ID], [행 ID])]"""
    out = []
    for path in sorted(glob.glob(os.path.join(EXPECTED_DIR, "*.json"))):
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        for entry in data.get("tests", []):
            out.append((os.path.basename(path), entry["test"], list(entry.get("feature", [])),
                        [row["case"] for row in entry.get("rows", [])]))
    return out


def code_tests():
    """tests/functional/*.py → 테스트 메서드별 {file, line, method, comment_f, comment_t, tag_f}.

    관례(AGENTS.md §5 · TEST_STANDARD): 메서드 바로 위에
      `# 기능: … · F-… · T-…` 주석 한 줄, 그 아래 `@tag("F-…")`.
    """
    out = []
    for path in sorted(glob.glob(os.path.join(FUNCTIONAL_DIR, "test_*.py"))):
        pending = None
        tags = None
        for number, line in enumerate(read_lines(path), 1):
            stripped = line.strip()
            if stripped.startswith("# 기능:"):
                pending = {"comment_f": re.findall(r"F-[A-Z]+-\d{3}", stripped),
                           "comment_t": re.findall(r"T-[A-Z]+-\d{3}-[A-Z]+-\d{3}", stripped), "line": number}
                tags = None
            elif stripped.startswith("@tag("):
                tags = re.findall(r"F-[A-Z]+-\d{3}", stripped)
            elif stripped.startswith("def test_"):
                name = re.match(r"def (test_\w+)", stripped).group(1)
                out.append({"file": os.path.relpath(path, ROOT).replace(os.sep, "/"), "method": name,
                            "line": number,
                            "comment_f": pending["comment_f"] if pending else None,
                            "comment_t": pending["comment_t"] if pending else None,
                            "tag_f": tags})
                pending = None
                tags = None
    return out


def tracked_files():
    """git이 아는 파일 + 아직 추적 전인 새 파일(.gitignore 제외)."""
    cmds = (["git", "ls-files"], ["git", "ls-files", "--others", "--exclude-standard"])
    files = set()
    for cmd in cmds:
        result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        if result.returncode != 0:
            raise SystemExit("git 조회 실패: " + result.stderr.strip())
        files.update(line.strip() for line in result.stdout.splitlines() if line.strip())
    return sorted(files)


# ---------------------------------------------------------------- 경로 판정

def expand(paths, groups):
    out = []
    for item in paths:
        if item.startswith("@"):
            out.extend(groups[item[1:]])
        else:
            out.append(item)
    return out


def matches(path, pattern):
    return fnmatch.fnmatchcase(path, pattern)


def classify(path, fmap, scan):
    """파일 하나 → {kind, features, reason}. kind: all | features | ignore | unknown"""
    groups = fmap["groups"]
    for pattern in fmap["global_all"]["paths"]:
        if matches(path, pattern):
            return {"kind": "all", "features": [], "reason": "전체 영향(global_all: %s)" % pattern}

    # 테스트 자신: 기대값 · 테스트 파일은 그 안의 기능만
    if path.startswith("tests/expected/") and path.endswith(".json"):
        name = os.path.basename(path)
        feats = sorted({f for (file, _t, fs, _c) in scan["expected"] if file == name for f in fs})
        return {"kind": "features", "features": feats, "reason": "기대값 파일의 기능"} if feats else \
            {"kind": "unknown", "features": [], "reason": "기대값 파일에 기능이 없음"}
    if path.startswith("tests/functional/") and path.endswith(".py"):
        feats = sorted({f for rec in scan["code"] if rec["file"] == path for f in (rec["tag_f"] or [])})
        return {"kind": "features", "features": feats, "reason": "테스트 파일의 @tag 기능"} if feats else \
            {"kind": "unknown", "features": [], "reason": "테스트 파일에 @tag 없음"}

    hits = {"direct": [], "indirect": []}
    for fid, spec in fmap["features"].items():
        for level in ("direct", "indirect"):
            if any(matches(path, pattern) for pattern in expand(spec.get(level, []), groups)):
                hits[level].append(fid)
    feats = sorted(set(hits["direct"]) | set(hits["indirect"]))
    if feats:
        return {"kind": "features", "features": feats,
                "reason": "직접 %d · 간접 %d" % (len(hits["direct"]), len(hits["indirect"]))}

    for pattern, why in fmap["ignore"]["paths"].items():
        if matches(path, pattern):
            return {"kind": "ignore", "features": [], "reason": why}
    return {"kind": "unknown", "features": [], "reason": "어느 기능에도 매핑되지 않음"}


# ---------------------------------------------------------------- check

class Report:
    def __init__(self):
        self.fail = []
        self.warn = []
        self.ok = []

    def add(self, level, label, detail=""):
        getattr(self, level).append((label, detail))


def check():
    fmap = load_map()
    scan = {"expected": expected_tests(), "code": code_tests()}
    rep = Report()
    features = fmap["features"]
    domains, types = set(fmap["domains"]), set(fmap["types"])
    retired = set(fmap.get("retired", []))

    # 1. ID 형식
    bad = [f for f in features if not (F_RE.match(f) and F_RE.match(f).group(1) in domains)]
    rep.add("fail" if bad else "ok", "기능 ID 형식(F-{DOMAIN}-{NNN})", ", ".join(bad) or "%d개 모두 형식 맞음" % len(features))
    all_t = [t for spec in features.values() for t in spec["tests"]]
    bad = [t for t in all_t if not (T_RE.match(t) and T_RE.match(t).group(1) in domains and T_RE.match(t).group(3) in types)]
    rep.add("fail" if bad else "ok", "테스트 ID 형식(T-{DOMAIN}-{NNN}-{TYPE}-{NNN})", ", ".join(bad) or "%d개 모두 형식 맞음" % len(set(all_t)))

    # 2. 중복
    dup_f = sorted({f for f in checklist_features() if checklist_features().count(f) > 1})
    rep.add("fail" if dup_f else "ok", "체크리스트의 기능 ID 중복", ", ".join(dup_f) or "없음")
    exp_ids = [t for (_f, t, _fs, _c) in scan["expected"]]
    dup_t = sorted({t for t in exp_ids if exp_ids.count(t) > 1})
    rep.add("fail" if dup_t else "ok", "기대값 파일의 테스트 ID 중복", ", ".join(dup_t) or "없음")
    code_ids = [t for rec in scan["code"] for t in (rec["comment_t"] or [])]
    dup_c = sorted({t for t in code_ids if code_ids.count(t) > 1})
    rep.add("fail" if dup_c else "ok", "테스트 코드의 테스트 ID 중복", ", ".join(dup_c) or "없음")
    dup_case = [t + "#" + c for (_f, t, _fs, cases) in scan["expected"] for c in set(cases) if cases.count(c) > 1]
    rep.add("fail" if dup_case else "ok", "행(case) ID 중복", ", ".join(dup_case) or "없음")
    reused = sorted(retired & (set(features) | set(all_t)))
    rep.add("fail" if reused else "ok", "삭제한 ID 재사용", ", ".join(reused) or "없음(삭제 목록 %d개)" % len(retired))

    # 3. 체크리스트 ↔ 매핑
    listed = set(checklist_features())
    missing = sorted(listed - set(features))
    extra = sorted(set(features) - listed)
    rep.add("fail" if missing else "ok", "체크리스트 기능이 매핑에 있다", ", ".join(missing) or "%d개 모두 있음" % len(listed))
    rep.add("fail" if extra else "ok", "매핑 기능이 체크리스트에 있다", ", ".join(extra) or "모두 있음")

    # 4. 기능마다 코드 · 테스트가 있다(누락)
    no_test = sorted(f for f, s in features.items() if not s["tests"])
    rep.add("fail" if no_test else "ok", "테스트가 없는 기능(누락)", ", ".join(no_test) or "없음")
    no_code = sorted(f for f, s in features.items() if not s["direct"])
    rep.add("fail" if no_code else "ok", "직접 코드가 없는 기능(누락)", ", ".join(no_code) or "없음")

    # 5. 끊어진 참조: 매핑 ↔ 기대값 ↔ 테스트 코드
    exp_map = {t: set(fs) for (_f, t, fs, _c) in scan["expected"]}
    code_map = {}
    for rec in scan["code"]:
        for t in rec["comment_t"] or []:
            code_map[t] = rec
    map_tests = {t for t in all_t}
    problems = []
    # INT 테스트는 두 화면의 결과를 서로 비교하므로 기대값 행이 없다(기대값 파일 대신 코드의 주석 · @tag가 기준).
    needs_expected = {t for t in map_tests if T_RE.match(t) and T_RE.match(t).group(3) != "INT"}
    for t in sorted(needs_expected - set(exp_map)):
        problems.append("매핑의 %s 가 기대값 파일에 없음" % t)
    for t in sorted(set(exp_map) - map_tests):
        problems.append("기대값의 %s 가 매핑에 없음" % t)
    for t in sorted(map_tests - set(code_map)):
        problems.append("매핑의 %s 에 해당하는 테스트 메서드가 없음" % t)
    for t in sorted(set(code_map) - map_tests):
        problems.append("테스트 코드의 %s 가 매핑에 없음" % t)
    for t, fs in sorted(exp_map.items()):
        owners = {f for f, s in features.items() if t in s["tests"]}
        if t in map_tests and owners != fs:
            problems.append("%s: 매핑의 기능 %s ≠ 기대값의 기능 %s" % (t, sorted(owners), sorted(fs)))
        for f in fs - set(features):
            problems.append("기대값 %s 가 없는 기능 %s 를 가리킴" % (t, f))
    for t, rec in sorted(code_map.items()):
        tag_f = set(rec["tag_f"] or [])
        com_f = set(rec["comment_f"] or [])
        owners = {f for f, s in features.items() if t in s["tests"]}
        want = exp_map.get(t, owners)  # 기대값이 없으면(INT) 매핑의 기능이 기준
        if not (tag_f == com_f == want):
            problems.append("%s: 기능 불일치 — @tag %s · 주석 %s · 기준 %s (%s:%d)" % (
                t, sorted(tag_f), sorted(com_f), sorted(want), rec["file"], rec["line"]))
    for rec in scan["code"]:
        if not rec["comment_t"] or not rec["tag_f"]:
            problems.append("%s:%d %s 에 `# 기능:` 주석 또는 @tag가 없음" % (rec["file"], rec["line"], rec["method"]))
    rep.add("fail" if problems else "ok", "매핑 · 기대값 · 테스트 코드의 일치(끊어진 참조)",
            "; ".join(problems) if problems else "테스트 %d개 모두 세 곳이 같음" % len(map_tests))

    # 6. 매핑이 가리키는 코드가 실제로 있다
    files = tracked_files()
    groups = fmap["groups"]
    dead = []
    for f, spec in features.items():
        for level in ("direct", "indirect"):
            for item in spec.get(level, []):
                if item.startswith("@") and item[1:] not in groups:
                    dead.append("%s: 없는 그룹 %s" % (f, item))
            for pattern in expand([i for i in spec.get(level, []) if not i.startswith("@") or i[1:] in groups], groups):
                if not any(matches(p, pattern) for p in files):
                    dead.append("%s: %s 에 맞는 파일 없음" % (f, pattern))
    rep.add("fail" if dead else "ok", "매핑한 코드 경로가 실제로 있다", "; ".join(sorted(set(dead))) or "모두 있음")

    # 7. 코드 파일 중 어디에도 안 걸린 것(매핑 누락 보고)
    unclaimed = [p for p in files if classify(p, fmap, scan)["kind"] == "unknown"]
    rep.add("warn" if unclaimed else "ok", "기능 · 전체영향 · 제외 어디에도 안 걸린 파일(매핑 누락)",
            ", ".join(unclaimed) or "없음")

    # 8. 사람이 읽는 표(notes/FEATURE_MAP.md)와 맞는다
    if os.path.exists(MAP_DOC):
        doc = "\n".join(read_lines(MAP_DOC))
        rows = {}
        for line in doc.splitlines():
            match = re.match(r"^\|\s*(F-[A-Z]+-\d{3})\s*\|", line)
            if match:
                rows[match.group(1)] = line
        diff = []
        for f in sorted(set(features) - set(rows)):
            diff.append("%s 행이 표에 없음" % f)
        for f in sorted(set(rows) - set(features)):
            diff.append("%s 행이 매핑에 없음" % f)
        for f, line in rows.items():
            if f in features:
                for t in features[f]["tests"]:
                    if t not in line:
                        diff.append("%s 행에 %s 가 없음" % (f, t))
        rep.add("fail" if diff else "ok", "notes/FEATURE_MAP.md 표와 일치", "; ".join(diff) or "기능 %d행 · 테스트 ID 모두 같음" % len(rows))
    else:
        rep.add("fail", "notes/FEATURE_MAP.md 표와 일치", "파일이 없음")

    return rep


def print_report(rep):
    for level, mark in (("ok", "[통과]"), ("warn", "[주의]"), ("fail", "[실패]")):
        for label, detail in getattr(rep, level):
            print("%s %s — %s" % (mark, label, detail))
    print("\n통과 %d · 주의 %d · 실패 %d" % (len(rep.ok), len(rep.warn), len(rep.fail)))


# ---------------------------------------------------------------- impact

def changed_files(base, extra):
    if extra:
        return sorted(set(p.replace("\\", "/") for p in extra))
    out = set()
    cmds = [["git", "diff", "--name-only", base or "HEAD"], ["git", "ls-files", "--others", "--exclude-standard"]]
    for cmd in cmds:
        result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        if result.returncode != 0:
            raise SystemExit("git 조회 실패: " + result.stderr.strip())
        out.update(l.strip() for l in result.stdout.splitlines() if l.strip())
    return sorted(out)


def impact(args):
    fmap = load_map()
    scan = {"expected": expected_tests(), "code": code_tests()}
    files = changed_files(args.base, args.files)
    if not files:
        print("바뀐 파일이 없습니다. 돌릴 테스트 없음.")
        return 0
    features, reasons, run_all, unknown, ignored = set(), [], False, [], []
    for path in files:
        info = classify(path, fmap, scan)
        reasons.append((path, info))
        if info["kind"] == "all":
            run_all = True
        elif info["kind"] == "unknown":
            run_all = True
            unknown.append(path)
        elif info["kind"] == "ignore":
            ignored.append((path, info["reason"]))
        else:
            features.update(info["features"])

    print("바뀐 파일 %d개 (기준: %s)" % (len(files), args.base or "HEAD + 추적 전 파일"))
    for path, info in reasons:
        label = {"all": "전체", "features": "기능 %d개" % len(info["features"]), "ignore": "제외", "unknown": "미매핑"}[info["kind"]]
        print("  %-10s %s — %s" % (label, path, info["reason"]))

    tests = sorted({t for f in features for t in fmap["features"][f]["tests"]})
    if run_all:
        why = "전체 영향 파일이 있음" if not unknown else "매핑 안 된 파일이 있어 영향 범위를 확정할 수 없음: " + ", ".join(unknown)
        print("\n판정: 전체 테스트를 돌린다 — %s" % why)
        cmd = [sys.executable, "manage.py", "test", "tests"]
    elif features:
        print("\n판정: 영향 기능 %d개 · 테스트 %d개" % (len(features), len(tests)))
        print("  기능: " + " ".join(sorted(features)))
        print("  테스트: " + " ".join(tests))
        cmd = [sys.executable, "manage.py", "test", "tests"]
        for f in sorted(features):
            cmd += ["--tag", f]
    else:
        print("\n판정: 선별할 테스트 없음(문서 · 서버 테스트 밖 파일만 바뀜). 서버 테스트로는 검증되지 않았음을 보고한다.")
        return 0
    if ignored:
        print("  ※ 서버 테스트로 검증되지 않는 변경: " + "; ".join("%s(%s)" % x for x in ignored))
    print("  ※ 병합(커밋) 전에는 위와 상관없이 전체 회귀: %s manage.py test tests" % sys.executable)
    print("명령: " + " ".join(cmd))
    if args.run:
        return subprocess.call(cmd, cwd=ROOT)
    return 0


# ---------------------------------------------------------------- table

def table():
    fmap = load_map()
    print("| 기능 ID | 기능 | 직접 코드 | 간접 코드 | 테스트 |")
    print("|---|---|---|---|---|")
    for fid, spec in fmap["features"].items():
        def fmt(items):
            return "<br>".join("`%s`" % i.replace("bakerydemo/", "", 1) if not i.startswith("@") else "`%s`" % i for i in items) or "—"
        print("| %s | %s | %s | %s | %s |" % (fid, spec["title"], fmt(spec["direct"]), fmt(spec["indirect"]), "<br>".join(spec["tests"])))


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    p_imp = sub.add_parser("impact")
    p_imp.add_argument("--base", help="비교 기준(기본 HEAD). 예: legacy-start")
    p_imp.add_argument("--files", nargs="*", help="git 대신 파일 목록을 직접 준다")
    p_imp.add_argument("--run", action="store_true", help="선별한 테스트를 실행한다")
    sub.add_parser("table")
    args = parser.parse_args()
    if args.cmd == "check":
        rep = check()
        print_report(rep)
        return 1 if rep.fail else 0
    if args.cmd == "impact":
        return impact(args)
    table()
    return 0


if __name__ == "__main__":
    sys.exit(main())
