"""명령어 모음. 키트 폴더에서 `uv run kit <명령>` 으로 실행한다."""

import argparse
import hashlib
import io
import json
import platform
import re
import shutil
import sys
import time
from importlib import metadata
from pathlib import Path

import pandas as pd

from . import __version__, data, guard, lookahead
from .config import load_config
from .console import KitError, fail, head, ok, pct, setup, warn, won
from .engine import run_backtest
from .paths import OUTPUTS, PICKS, ROOT, SAMPLE, STRATEGIES, SUBMISSIONS, TEMPLATES
from .report import save_result
from .strategy import load_strategy, rebalance_label

PACKAGES = ["pandas", "numpy", "pyarrow", "finance-datareader", "pykrx", "yfinance"]


def _rel(path):
    try:
        return str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


# ---------------------------------------------------------------- check

def _sample_run(update=False):
    """가상의 원천 데이터(kit/sample/raw.csv)로 데이터 만들기 · 자르기 · 백테스트를 한 번에 시험한다."""
    cfg = load_config(SAMPLE / "sample.toml")
    raw = pd.read_csv(SAMPLE / "raw.csv", dtype={"Code": str}, parse_dates=["Date"])
    years = sorted(int(y) for y in raw["Date"].dt.year.unique())

    def load(y):
        return raw[raw["Date"].dt.year == y]

    prices, universe, stocks = data.build_dataset(load, years, cfg.data_start, cfg.research_end, cfg.top_n)
    fp = data.fingerprint(data.dataset_bytes(prices, universe, stocks))
    # 중간에서 자른 데이터 = 그 날짜로 새로 만든 데이터인지
    mid = cfg.compare_start - pd.Timedelta(days=1)
    cut = data.fingerprint(data.dataset_bytes(*data.cut_dataset(prices, universe, mid)))
    fresh = data.fingerprint(data.dataset_bytes(*data.build_dataset(load, years, cfg.data_start, mid, cfg.top_n)))
    panel = data.Panel(prices, universe, stocks, cfg.adjust_anchor)
    from .db import Store

    panel._s["db"] = Store(SAMPLE, universe)  # 추가 데이터(가상): kit/sample/db
    results = {"data": {"fingerprint": fp, "delisted": int(stocks["delisted"].sum()), "cut_matches": cut == fresh}}
    from . import result as spec

    digest, valid, replays = hashlib.sha256(), True, True
    for f in sorted((SAMPLE / "strategies").glob("*.py")):
        res = run_backtest(load_strategy(f), panel, cfg)
        results[f.stem] = {"final_equity": res.summary["final_equity"], "trades": res.summary["trades"]}
        files = spec.files_for(res, "샘플")
        digest.update(files["result.csv"])
        errors, _ = spec.validate(pd.read_csv(io.BytesIO(files["result.csv"]), encoding="utf-8-sig"),
                                  calendar=panel.dates, start=cfg.data_start, end=cfg.research_end, initial_cash=cfg.initial_cash)
        valid &= not errors
        again = spec.replay(res.weights, panel, cfg, res.equity["date"].iloc[0], res.equity["date"].iloc[-1])
        replays &= spec.compare(res.equity, again.equity)[0]
    results["spec"] = {"result_csv": digest.hexdigest()[:8], "valid": bool(valid), "replay_matches": bool(replays)}
    # 추가 데이터: 공개일 · 그때 발표값 · 투자 대상 규칙, 자른 데이터로 돌려도 결정이 같은지
    store = panel._s["db"]
    day = pd.Timestamp("2021-01-04")
    seen = {k: len(store.view(k, day)) for k in store.names()}
    same, _ = lookahead.check(SAMPLE / "strategies" / "data_signal.py", panel, cfg, cfg.data_start, cfg.research_end)
    results["db"] = {"tables": len(seen), "rows_2021_01_04": seen, "lookahead": bool(same)}
    expected_path = SAMPLE / "expected.json"
    if update:
        expected_path.write_bytes((json.dumps(results, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    return results, expected


def cmd_check(args):
    all_ok = True
    head("1. 실행 환경")
    py = sys.version_info
    if (py.major, py.minor) == (3, 13):
        ok(f"파이썬 {platform.python_version()}")
    else:
        all_ok = False
        fail(f"파이썬 {platform.python_version()} (3.13이어야 합니다. 'uv run kit check'로 실행했는지 확인해 주세요)")
    print(f"     운영체제: {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"     키트: {__version__} · 폴더: {ROOT}")
    for name in PACKAGES:
        try:
            print(f"     {name} {metadata.version(name)}")
        except metadata.PackageNotFoundError:
            all_ok = False
            fail(f"{name} 패키지가 없습니다. 'uv sync --locked'를 다시 실행해 주세요.")

    head("2. 샘플 시험 (어느 PC에서나 같은 숫자가 나와야 합니다)")
    try:
        results, expected = _sample_run(update=args.update_expected)
        for key, got in results.items():
            want = expected.get(key)
            same = want == got
            all_ok &= same
            if key == "spec":
                good = same and got["valid"] and got["replay_matches"]
                all_ok &= good
                (ok if good else fail)(f"결과 CSV      지문 {got['result_csv']} · 양식 점검 통과 · 비중으로 다시 계산 일치")
            elif key == "data":
                good = same and got["cut_matches"]
                all_ok &= good
                (ok if good else fail)(f"데이터 만들기   지문 {got['fingerprint']} · 상장폐지 {got['delisted']}종목 · 기간 자르기 일치")
            elif key == "db":
                good = same and got["lookahead"]
                all_ok &= good
                (ok if good else fail)(f"추가 데이터     표 {got['tables']}개 · 공개일 · 그때 발표값 · 투자 대상 규칙 · 미래 데이터 검사 통과")
            else:
                (ok if same else fail)(f"{key:<14} 최종 자산 {won(got['final_equity']):>14} · 거래 {got['trades']}건")
        if set(results) != set(expected):
            all_ok = False
            fail("샘플 전략 목록이 기준과 다릅니다.")
    except Exception as e:
        all_ok = False
        fail(f"샘플 시험 중 오류: {type(e).__name__}: {e}")

    head("3. 데이터 (data 폴더)")
    cfg = load_config()
    print(f"     연구 기간 ~ {cfg.research_end.date()} · 모의투자 기간 {cfg.compare_start.date()} ~ {cfg.compare_end.date()} · "
          f"시작 금액 {won(cfg.initial_cash)}" + (f" · {cfg.round_name}" if cfg.round_name else ""))
    info = data.describe(None)
    if info is None:
        warn("아직 데이터가 없습니다.")
        print("     진행자가 준 데이터 zip이 있으면: uv run kit data unpack <zip 파일 경로>")
        print("     직접 받으려면:                  uv run kit data download")
    else:
        good, detail = data.verify()
        (ok if good else warn)(f"{info['start']} ~ {info['end']} · 매달 시가총액 상위 {info.get('top_n')}종목 · "
                               f"전체 {info['codes']}종목(상장폐지 {info.get('delisted', 0)})")
        print(f"     데이터 지문: {info['fingerprint']}  (진행자 화면의 지문과 같으면 같은 데이터입니다)")
        if info.get("db_fingerprint"):
            print(f"     추가 데이터: 표 {info.get('db_tables')}개 · 지문 {info['db_fingerprint']} (data/db, 목록: uv run kit db list)")
        if not good:
            warn(detail)

    print()
    if all_ok:
        ok("세팅 완료: 샘플 결과가 기준값과 모두 같습니다.")
        return 0
    fail("세팅이 끝나지 않았습니다. 위의 [실패] 줄을 확인해 주세요.")
    return 1


# ---------------------------------------------------------------- sources

def cmd_round(args):
    """config/rounds.toml 의 라운드 보기 · 바꾸기."""
    import re as _re
    from .config import load_rounds
    from .paths import CONFIG

    path = CONFIG / "rounds.toml"
    active, rounds = load_rounds(path)
    if not rounds:
        raise KitError("config/rounds.toml 에 라운드가 없습니다.")
    if args.n is not None:
        n = int(args.n)
        if not 0 <= n <= len(rounds):
            raise KitError(f"0 ~ {len(rounds)} 사이로 적어 주세요 (0 = 라운드 끄기).")
        text = path.read_text(encoding="utf-8")
        text, k = _re.subn(r"(?m)^active\s*=\s*\d+", f"active = {n}", text, count=1)
        if not k:
            raise KitError("rounds.toml 에서 'active = ' 줄을 찾지 못했습니다.")
        path.write_text(text, encoding="utf-8", newline="\n")
        active = n
        ok("라운드를 끕니다 (kit.toml 의 기간을 씁니다)" if n == 0 else f"{rounds[n - 1].get('name', n)} 로 바꿨습니다")
    for i, r in enumerate(rounds, 1):
        mark = "▶" if i == active else " "
        print(f"  {mark} {i}. {r.get('name', '')}: 연구 ~ {r['research_end']} · 모의투자 {r['compare_start']} ~ {r['compare_end']}")
    cfg = load_config()
    print(f"     지금 설정: 연구 ~ {cfg.research_end.date()} · 모의투자 {cfg.compare_start.date()} ~ {cfg.compare_end.date()}"
          + (f" ({cfg.round_name})" if cfg.round_name else " (라운드 꺼짐)"))
    if active:
        print(f"     참가자용 데이터 묶기: uv run kit data pack --round {active}  (자르는 날 = 모의투자 시작 전날)")


def cmd_sources(args):
    from . import sources

    end = pd.Timestamp.today().normalize()
    start = end - pd.Timedelta(days=20)
    checks = [
        ("marcap 원천 (올해 파일)", lambda: [1] if sources.marcap_available(end.year) else []),
        ("FinanceDataReader 일봉", lambda: sources.get_daily("005930", start, end, source="fdr")),
        ("yfinance 일봉", lambda: sources.get_daily("005930", start, end, source="yahoo", market="KOSPI")),
        ("yfinance 1분봉", lambda: sources.get_minute("005930", "1m", 2, market="KOSPI")),
        ("pykrx 일봉", lambda: sources.get_daily("005930", start, end, source="pykrx")),
        ("FinanceDataReader 종목 목록", lambda: sources.get_listing("KRX")),
        ("FinanceDataReader 코스피 지수", lambda: sources.get_index("KOSPI", start, end)),
    ]
    head("데이터 출처 연결 점검 (삼성전자 005930 기준)")
    bad = 0
    for label, fn in checks:
        t0 = time.time()
        try:
            df = fn()
            n = len(df)
            if n and label.startswith("marcap"):
                ok(f"{label:<28}   열림 ({time.time() - t0:.1f}초)")
            elif n:
                ok(f"{label:<28} {n:>6}줄 ({time.time() - t0:.1f}초)")
            else:
                bad += 1
                fail(f"{label:<28} 받은 데이터 없음")
        except Exception as e:
            bad += 1
            fail(f"{label:<28} {type(e).__name__}: {str(e)[:80]}")
    print("\n출처별 특징과 한계: docs/data-sources.md")
    return 0 if bad == 0 else 1


# ---------------------------------------------------------------- data

def cmd_data(args):
    cfg = load_config()
    folder = Path(args.data) if args.data else None
    where = _rel(folder) if folder else "data"
    if args.action == "download":
        # 기본은 설정의 데이터 끝(data_end)까지. 최신까지 받으려면 --end today
        end = None if (args.end or "").lower() == "today" else (args.end or cfg.data_end)
        t0 = time.time()
        m = data.download(cfg, args.start, end, folder=folder, top_n=args.top, refresh=args.refresh)
        ok(f"{where} 폴더에 저장했습니다 ({time.time() - t0:.0f}초)")
        print(f"     기간 {m['start']} ~ {m['end']} · 매달 상위 {m['top_n']}종목 · 전체 {m['codes']}종목(상장폐지 {m['delisted']})")
        print(f"     데이터 지문: {m['fingerprint']}")
        if folder:
            print(f"     이 데이터로 백테스트: uv run kit backtest <전략 파일> --data {args.data}")
    elif args.action == "fundamentals":
        t0 = time.time()
        fund, m = data.add_fundamentals(cfg, folder=folder)
        ok(f"재무 표를 {where}/fundamentals.parquet 에 넣었습니다 ({len(fund)}줄 · {fund['code'].nunique()}종목, {time.time() - t0:.0f}초)")
        print("     전략에서: market.fundamentals() · market.ratios()  /  묶을 때(kit data pack) 함께 들어갑니다.")
    elif args.action == "pack":
        round_info = _round_info(args.round)
        out, m = data.pack(cfg, end=args.end, folder=folder, out=args.out, round_info=round_info)
        ok(f"묶었습니다: {_rel(out)} ({out.stat().st_size / 1e6:.0f}MB)")
        print(f"     자르는 날 {m['cut']} · 시세 {m['start']} ~ {m['end']} · 전체 {m['codes']}종목(상장폐지 {m['delisted']}) · 지문 {m['fingerprint']}")
        if m.get("db_tables"):
            print(f"     추가 데이터 표 {m['db_tables']}개 · 지문 {m['db_fingerprint']}")
        print("     zip 맨 위: README.md · 규칙.md · 데이터_목록.md")
    elif args.action == "unpack":
        if not args.file:
            raise KitError("zip 파일 경로를 적어 주세요. 예: uv run kit data unpack C:/Users/me/Downloads/data.zip")
        good, m = data.unpack(args.file, folder=folder)
        if not good:
            fail(m)
            return 1
        ok(f"풀었습니다: {m['start']} ~ {m['end']} · 전체 {m['codes']}종목(상장폐지 {m['delisted']}) · 지문 {m['fingerprint']}")
        if m.get("db_tables"):
            print(f"     추가 데이터 {where}/db: 표 {m['db_tables']}개 · 지문 {m['db_fingerprint']}  (목록: uv run kit db list)")
        docs = (folder or data.DATA) / data.DOCS_DIR
        if docs.exists():
            print(f"     먼저 읽을 문서: {_rel(docs)}/README.md · 규칙.md · 데이터_목록.md")
        r = m.get("round")
        if r and str(r.get("no")) and cfg.round_name != r.get("name"):
            warn(f"이 묶음은 {r.get('name')} 용입니다. 'uv run kit round {r.get('no')}' 로 라운드를 맞춰 주세요.")
    elif args.action == "verify":
        good, m = data.verify(folder)
        if good:
            ok(f"데이터가 받았을 때와 같습니다 · 지문 {m['fingerprint']}")
        else:
            fail(m)
            return 1
    elif args.action == "info":
        m = data.describe(folder)
        if m is None:
            warn(f"{where} 폴더에 데이터가 없습니다.")
            return 1
        print(json.dumps({k: v for k, v in m.items() if k != "files"}, ensure_ascii=False, indent=2))
        from . import db
        if db.has_db(folder):
            t = db.datasets(folder)
            print(f"추가 데이터 {where}/db: 표 {len(t)}개 · " + " · ".join(f"{k} {v}" for k, v in t["category"].value_counts().sort_index().items()))
    elif args.action == "calendar":
        panel = data.load_panel(cfg, folder)
        days = panel.dates
        if args.start:
            days = days[days >= pd.Timestamp(args.start)]
        if args.end:
            days = days[days <= pd.Timestamp(args.end)]
        out = OUTPUTS / f"calendar_{days[0]:%Y-%m-%d}_{days[-1]:%Y-%m-%d}.csv"
        OUTPUTS.mkdir(parents=True, exist_ok=True)
        pd.DataFrame({"date": days.strftime("%Y-%m-%d")}).to_csv(out, index=False, lineterminator=chr(10))
        ok(f"거래일 {len(days)}일: {days[0].date()} ~ {days[-1].date()} -> {_rel(out)}")
    elif args.action == "minute":
        if not args.file:
            raise KitError("종목코드를 적어 주세요. 예: uv run kit data minute 005930")
        code = str(args.file).zfill(6)
        market = None
        stocks_path = (folder or data.DATA) / "stocks.csv"
        if stocks_path.exists():
            st = pd.read_csv(stocks_path, dtype={"code": str}, encoding="utf-8-sig")
            market = dict(zip(st["code"], st["market"])).get(code)
        path, rows = data.save_minute(code, interval=args.interval, days=args.days, market=market)
        ok(f"{_rel(path)} 에 쌓았습니다 (지금 {rows:,}줄)")
    return 0


def _round_info(n=None):
    """--round N (없으면 지금 라운드). 라운드가 꺼져 있으면 None."""
    from .config import load_rounds

    active, rounds = load_rounds()
    n = int(n) if n is not None else active
    if not n:
        return None
    if not 1 <= n <= len(rounds):
        raise KitError(f"라운드는 1 ~ {len(rounds)} 사이로 적어 주세요.")
    r = rounds[n - 1]
    return {"no": n, "name": r.get("name", f"{n}라운드"), "research_end": r["research_end"],
            "compare_start": r["compare_start"], "compare_end": r["compare_end"]}


# ---------------------------------------------------------------- backtest

def _period(args, cfg, default_start, default_end):
    return (pd.Timestamp(args.start) if args.start else default_start,
            pd.Timestamp(args.end) if args.end else default_end)


def _research_period(args, cfg):
    """연구 명령의 기간. 연구 기간 끝을 넘기면 멈추고 알려 준다 (research_lock)."""
    start, end = _period(args, cfg, cfg.data_start, cfg.research_end)
    if cfg.research_lock and end > cfg.research_end:
        raise KitError(f"연구는 {cfg.research_end.date()}까지의 데이터로만 합니다. "
                       f"모의투자 기간({cfg.compare_start.date()} ~ {cfg.compare_end.date()})은 마지막에 "
                       "'uv run kit submit'으로 한 번 계산합니다.")
    return start, end


def _guard_or_fail(path):
    """전략 파일 점검. 문제가 있으면 줄마다 알려 주고 False."""
    problems = guard.check_file(path)
    for line, msg in problems:
        fail(f"{Path(path).name} {line}줄: {msg}")
    return not problems


def cmd_backtest(args):
    cfg = load_config()
    start, end = _research_period(args, cfg)
    if not _guard_or_fail(args.file):
        print("     전략 파일을 고친 뒤 다시 실행해 주세요. (규칙: docs/strategy-guide.md)")
        return 1
    panel = data.load_panel(cfg, args.data)
    strategy = load_strategy(args.file)
    if args.cost_x != 1.0:  # 비용 민감도: 수수료 · 세금 · 슬리피지를 배수로
        import dataclasses
        tax = {m: [(d, r * args.cost_x) for d, r in rows] for m, rows in cfg.sell_tax.items()}
        cfg = dataclasses.replace(cfg, commission=cfg.commission * args.cost_x, slippage=cfg.slippage * args.cost_x,
                                  sell_tax=tax)
        warn(f"비용을 {args.cost_x}배로 계산합니다.")
    t0 = time.time()
    result = run_backtest(strategy, panel, cfg, start, end)
    out_dir = Path(args.out) if args.out else OUTPUTS / Path(args.file).stem
    save_result(result, out_dir, data.load_index(panel.dates, args.data), person=args.name or "",
                extra_meta=_data_meta(args.data))
    s = result.summary
    if args.quiet:
        print(json.dumps({"total_return": s["total_return"], "final_equity": s["final_equity"]}))
        return 0
    head(f"{strategy.name} ({rebalance_label(strategy.rebalance)} 리밸런싱)")
    print(f"     기간       {s['start']} ~ {s['end']} ({s['days']}거래일, {time.time() - t0:.1f}초)")
    print(f"     최종 자산  {won(s['final_equity'])} (시작 {won(s['initial_cash'])})")
    print(f"     총수익률   {pct(s['total_return'])} · 연평균 {pct(s['cagr'])}")
    print(f"     최대 낙폭  {pct(s['mdd'])} · 샤프 지수 {s['sharpe']}")
    print(f"     거래       {s['trades']}건 · 수수료 {won(s['fees'])} · 세금 {won(s['taxes'])}")
    for note in result.notes[:5]:
        warn(note)
    print(f"\n결과 파일 (규격: docs/result-spec.md): {_rel(out_dir)}")
    print("     result.csv 날짜별 평가금액 · weights.csv 비중 · trades.csv 거래 · meta.json 정보 · report.html 리포트")
    return 0


def _data_meta(folder=None):
    m = data.describe(folder) or {}
    return {"data_fingerprint": m.get("fingerprint"), "data_start": m.get("start"), "data_end": m.get("end"),
            "kit_version": __version__}


def cmd_lookahead(args):
    cfg = load_config()
    start, end = _research_period(args, cfg)
    panel = data.load_panel(cfg, args.data)
    good, msg = lookahead.check(args.file, panel, cfg, start, end)
    (ok if good else fail)(msg)
    return 0 if good else 1


# ---------------------------------------------------------------- new · submit

def _safe_name(text):
    text = re.sub(r"[^\w가-힣-]+", "_", str(text).strip())
    return text.strip("_") or "strategy"


def cmd_new(args):
    name = _safe_name(args.name)
    path = STRATEGIES / f"{name}.py"
    if path.exists():
        raise KitError(f"이미 있는 파일입니다: {_rel(path)}")
    shutil.copyfile(TEMPLATES / "strategy_template.py", path)
    ok(f"새 전략 파일을 만들었습니다: {_rel(path)}")
    return 0


def _finish_submit(result, args, panel, cfg, start, end, stem):
    from . import result as spec

    s = result.summary
    print(f"     최종 평가금액 {won(s['final_equity'])} · 총수익률 {pct(s['total_return'])} · 최대 낙폭 {pct(s['mdd'])} · 거래 {s['trades']}건")
    for note in result.notes[:5]:
        warn(note)
    csv_bytes = spec.files_for(result, args.name, team=args.team or "")["result.csv"]
    errors, _ = spec.validate(pd.read_csv(io.BytesIO(csv_bytes), encoding="utf-8-sig"), calendar=panel.dates,
                              start=start, end=end, initial_cash=cfg.initial_cash)
    if errors:
        raise KitError("결과 CSV가 양식에 맞지 않습니다: " + errors[0])
    SUBMISSIONS.mkdir(parents=True, exist_ok=True)
    prefix = f"{_safe_name(args.team)}_" if args.team else ""
    out = SUBMISSIONS / f"{prefix}{_safe_name(args.name)}_{_safe_name(stem)}.csv"
    out.write_bytes(csv_bytes)
    print()
    ok(f"결과 CSV를 만들었습니다: {_rel(out)}")
    print("     이 CSV 파일 하나를 진행자에게 보내 주세요. 파일 안의 숫자는 고치지 않습니다.")
    return 0


def _load_full_panel(cfg, args, start, end):
    panel = data.load_panel(cfg, folder=Path(args.data) if getattr(args, "data", None) else None, full=True)
    if panel.dates[0] > start or panel.dates[-1] < end - pd.Timedelta(days=5):
        raise KitError(f"데이터가 {panel.dates[0].date()} ~ {panel.dates[-1].date()}입니다. 기간 {start.date()} ~ {end.date()}이 "
                       "들어 있는 데이터가 필요합니다. 모의투자 기간 결과는 전체 데이터가 있는 진행자 PC에서 계산합니다.")
    return panel


def _submit_picks(args, cfg, path, start, end):
    from . import picks

    head("1. 종목 목록 점검")
    df = picks.read(path)
    errors, warns = picks.problems(df)
    for w in warns:
        warn(w)
    for e in errors:
        fail(e)
    if errors:
        return 1
    panel = _load_full_panel(cfg, args, start, end)
    i = int(panel.dates.searchsorted(start))
    not_in_data, not_member = picks.membership(df, panel, i)
    if not_in_data:
        fail(f"데이터에 없는 종목코드: {', '.join(not_in_data)}")
    if not_member:
        fail(f"{panel.dates[i].date()} 투자 대상(시가총액 상위)이 아닌 종목: "
             + ", ".join(f"{c} {panel.name_on(c, panel.dates[i])}" for c in not_member))
    if not_in_data or not_member:
        return 1
    ok(f"{len(df)}종목 · 비중 합 {df['weight'].sum() * 100:.1f}% · 모두 {panel.dates[i].date()} 투자 대상 · 이유 모두 적힘")
    head(f"2. 결과 ({start.date()} ~ {end.date()}, 첫날 결정 → 다음 거래일 시가에 사서 끝까지 보유)")
    result = run_backtest(picks.as_strategy(path, df), panel, cfg, start, end)
    return _finish_submit(result, args, panel, cfg, start, end, path.stem)


def cmd_submit(args):
    cfg = load_config()
    path = Path(args.file)
    start = pd.Timestamp(args.start) if args.start else cfg.compare_start
    end = pd.Timestamp(args.end) if args.end else cfg.compare_end
    if path.suffix.lower() == ".csv":
        return _submit_picks(args, cfg, path, start, end)
    head("1. 코드 점검")
    if not _guard_or_fail(path):
        return 1
    ok("파일 · 인터넷 접근 없음 · 종목코드 · 이름 · 날짜를 직접 적지 않음")
    panel = _load_full_panel(cfg, args, start, end)
    head("2. 미래 데이터 · 무작위 검사")
    good, msg = lookahead.check(path, panel, cfg, cfg.data_start, min(end, panel.dates[-1]))
    (ok if good else fail)(msg)
    if not good:
        return 1
    head(f"3. 결과 ({start.date()} ~ {end.date()})")
    result = run_backtest(load_strategy(path), panel, cfg, start, end)
    return _finish_submit(result, args, panel, cfg, start, end, path.stem)


def cmd_validate(args):
    from . import result as spec

    cfg = load_config()
    try:
        calendar = data.load_panel(cfg, full=True).dates
    except KitError:
        calendar = None
    start = pd.Timestamp(args.start) if args.start else None
    end = pd.Timestamp(args.end) if args.end else None
    bad = 0
    for p in [Path(x) for x in args.files]:
        try:
            sub = spec.read_submission(p)
        except Exception as e:
            fail(f"{p.name}: {e}")
            bad += 1
            continue
        errors, warns = spec.validate(sub["result"], None, calendar, start, end, cfg.initial_cash)
        r = sub["result"]
        head(f"{p.name} · {sub['name']} · {sub['strategy']}")
        if {"date", "equity"} <= set(r.columns) and len(r):
            last = pd.to_numeric(r["equity"], errors="coerce").iloc[-1]
            print(f"     기간 {r['date'].iloc[0]} ~ {r['date'].iloc[-1]} ({len(r)}일) · 최종 평가금액 {won(float(last))}")
        for w in warns:
            warn(w)
        for e in errors:
            fail(e)
        if not errors:
            ok("결과 CSV 양식에 맞습니다.")
        bad += bool(errors)
    return 1 if bad else 0


# ---------------------------------------------------------------- race

def cmd_race(args):
    import webbrowser

    from .race import run_race

    cfg = load_config()
    try:
        panel = data.load_panel(cfg, full=True)
        calendar, index_table = panel.dates, data.load_index(panel.dates)
    except KitError:
        calendar, index_table = None, None
        warn("데이터가 없어 코스피 · 코스닥 비교선 없이 만듭니다.")
    start = pd.Timestamp(args.start) if args.start else None
    end = pd.Timestamp(args.end) if args.end else None
    folder = Path(args.folder) if args.folder else SUBMISSIONS
    html, rows, teams = run_race(folder, cfg, calendar, index_table, start, end)
    head("개인 순위 (마지막 날 평가금액)")
    for r in rows:
        team = f" [{r['팀']}]" if r.get("팀") else ""
        print(f"     {r['순위']:>2}. {r['이름']}{team} · {r['전략']} : {won(r['최종 평가금액'])} ({pct(r['총수익률'])})")
    if len(teams):
        head("팀 순위 (팀원 평균)")
        for t in teams.to_dict("records"):
            print(f"     {t['순위']:>2}. {t['팀']} ({t['팀원']}) : 평균 {won(t['평균 평가금액'])} ({pct(t['평균 수익률'])})"
                  f" · 최대 낙폭 {pct(t['최대 낙폭'])}")
    print(f"\n레이스 화면: {_rel(html)}  ([재생]을 눌러 주세요)")
    if not args.no_open:
        webbrowser.open(Path(html).resolve().as_uri())
    return 0


# ---------------------------------------------------------------- keys (외부 연동 키)

def cmd_keys(args):
    import getpass
    import importlib

    from .connectors import GROUPS
    from .connectors.base import ENV_FILE, KEYS, get_key, mask, write_key

    if args.action == "set":
        if not args.name or args.name not in KEYS:
            raise KitError("키 이름을 적어 주세요. 예: uv run kit keys set DART_API_KEY (이름 목록: uv run kit keys)")
        value = getpass.getpass(f"{args.name} 값을 붙여 넣고 Enter (화면에 보이지 않습니다): ").strip()
        if not value:
            raise KitError("값이 비어 있습니다.")
        write_key(args.name, value)
        ok(f"{args.name}을(를) {_rel(ENV_FILE)}에 저장했습니다 ({mask(value)}). 이 파일은 저장소에 올라가지 않습니다.")
        return 0
    if args.action == "test":
        bad = 0
        head("외부 연동 점검")
        for group, (module, names) in GROUPS.items():
            if args.name and args.name != group:
                continue
            if names and not all(get_key(n, required=False) for n in names):
                if group == "news" and get_key("NAVER_CLIENT_ID", required=False):
                    pass
                elif group == "ecos":
                    pass  # 키가 없으면 시험용 키로 확인
                else:
                    print(f"     {group:<6} 키 없음 (건너뜀)")
                    continue
            t0 = time.time()
            try:
                msg = importlib.import_module(module).ping()
                ok(f"{group:<6} {msg} ({time.time() - t0:.1f}초)")
            except Exception as e:
                bad += 1
                fail(f"{group:<6} {str(e).splitlines()[0][:150]}")
        return 1 if bad else 0
    head("외부 연동 키 (값은 끝 3자리만 표시)")
    for name, (desc, where, group) in KEYS.items():
        value = get_key(name, required=False)
        state = mask(value) if value else "없음"
        print(f"     {name:<24} {state:<12} {desc}")
    print(f"\n저장 위치: {_rel(ENV_FILE)} (저장소에 올라가지 않음)")
    print("설정: uv run kit keys set <키 이름>  (키 값은 터미널에서 직접 입력)")
    print("확인: uv run kit keys test        자세한 설명: docs/connectors.md")
    return 0


# ---------------------------------------------------------------- collect (가치 평가용 데이터 수집)

COLLECT_HEAVY = {"kr.price.marcap": "한 해 치 30MB 이상", "kr.nps.workplace": "한 달 파일 100MB 이상"}


def _collect_filter(args):
    from .collect.registry import all_sources
    out = []
    for s in all_sources():
        if args.group and s.group != args.group:
            continue
        if args.region and s.region != args.region:
            continue
        if args.level and s.level != args.level:
            continue
        if args.ready and s.fetch is None:
            continue
        if args.no_key and s.key:
            continue
        if args.word and args.word.lower() not in f"{s.id} {s.name} {s.provider} {s.note}".lower():
            continue
        out.append(s)
    return out


def cmd_collect(args):
    from . import collect
    from .collect import store
    from .collect.registry import GROUPS, LEVELS, REGIONS, endpoint_of, example_of, find
    from .connectors.base import get_key

    if args.action == "list":
        rows = _collect_filter(args)
        head(f"수집 출처 {len(rows)}개")
        last = None
        for s in sorted(rows, key=lambda x: (list(GROUPS).index(x.group), x.region, x.id)):
            if s.group != last:
                print(f"\n  [{GROUPS[s.group]}]  --group {s.group}")
                last = s.group
            key = "키 없음" if not s.key else s.key
            print(f"     {s.id:<22} {s.status:<4} {REGIONS[s.region]:<7} {s.freq:<8} {s.start:<10} {s.name}  ({key})")
        print("\n상태: 확인 = 실제로 받아 봄 · 미확인 = 키가 없어 문서로만 확인 · 목록만 = 받는 곳 안내만")
        print("자세히: uv run kit collect info <id>     받기: uv run kit collect get <id> [이름=값 ...]")
        return 0

    if args.action == "check":
        rows = [s for s in _collect_filter(args) if s.fetch is not None]
        head(f"수집 출처 점검 ({len(rows)}개, 기본값으로 한 번씩 받아 봄. 저장하지 않음)")
        bad = 0
        for s in rows:
            if s.id in COLLECT_HEAVY and not args.all:
                print(f"     {s.id:<22} 건너뜀 ({COLLECT_HEAVY[s.id]}, --all 로 포함)")
                continue
            if s.key and s.key != "ECOS_API_KEY" and not get_key(s.key, required=False):
                print(f"     {s.id:<22} 키 없음 ({s.key})")
                continue
            t0 = time.time()
            try:
                df = collect.get(s.id, save=False)
                if len(df) == 0:
                    if s.key == "ECOS_API_KEY" and not get_key(s.key, required=False):
                        print(f"     {s.id:<22} 시험용 키로는 확인할 수 없음 (ECOS_API_KEY 필요)")
                        continue
                    raise KitError("0건")
                span = ""
                if "date" in df.columns and df["date"].notna().any():
                    span = f"{df['date'].min().date()} ~ {df['date'].max().date()}"
                ok(f"{s.id:<22} {len(df):>7,}행  {span}  ({time.time() - t0:.1f}초)")
            except Exception as e:
                text = str(e).splitlines()[0][:120]
                if "필요합니다" in text:
                    print(f"     {s.id:<22} 선택값을 넣어야 받는 출처")
                    continue
                bad += 1
                fail(f"{s.id:<22} {text}")
        return 1 if bad else 0

    if args.action == "docs":
        from .collect.docs import write_sources_doc
        path = write_sources_doc()
        ok(f"출처별 받는 방법을 {_rel(path)}에 다시 썼습니다.")
        return 0

    if not args.id:
        raise KitError("출처 id를 적어 주세요. 예: uv run kit collect info us.vix (목록: uv run kit collect list)")
    s = find(args.id)
    if s is None:
        raise KitError(f"없는 출처입니다: {args.id}. 'uv run kit collect list'로 목록을 확인하세요.")

    if args.action == "info":
        head(f"{s.id}: {s.name}")
        print(f"     분류      {GROUPS[s.group]} · {REGIONS[s.region]} · {LEVELS[s.level]} 단위")
        print(f"     제공      {s.provider}{'' if s.official else ' (비공식 주소: 예고 없이 막힐 수 있음)'}")
        print(f"     주소      {s.url}")
        print(f"     주기      {s.freq}     시작: {s.start or '-'}")
        print(f"     키        {s.key or '없음'}")
        print(f"     발표 시차 {s.lag or '-'}")
        print(f"     과거 수정 {'있음 (받은 날을 기록해 둘 것)' if s.revises else '없음 또는 드묾'}")
        print(f"     상태      {s.status}{' (' + s.verified + ')' if s.verified else ''}")
        if s.note:
            print(f"     메모      {s.note}")
        if endpoint_of(s):
            print(f"     요청 주소 {endpoint_of(s)}")
        if s.how:
            print(f"     받는 순서 {s.how}")
        if s.terms:
            print(f"     이용 조건 {s.terms}")
        if example_of(s):
            print(f"     바로 실행 {example_of(s)}")
        if s.fetch is not None:
            print("\n     선택값")
            for name, (default, desc) in s.params.items():
                print(f"       {name:<12} 기본 {default!r:<14} {desc}")
            if not s.params:
                print("       (없음)")
            logs = store.log(s.id)
            if logs:
                last = logs[-1]
                when = pd.Timestamp(last["fetched_at"]).tz_convert("Asia/Seoul").strftime("%Y-%m-%d %H:%M")
                print(f"\n     마지막으로 받은 때 {when} (한국 시간) · {last['rows']:,}행 · {last['file']}")
        return 0

    if args.action == "get":
        params = {}
        for item in args.params:
            if "=" not in item:
                raise KitError(f"선택값은 이름=값 꼴로 적습니다: {item}")
            k, v = item.split("=", 1)
            if k in s.params and isinstance(s.params[k][0], int) and not isinstance(s.params[k][0], bool):
                try:
                    v = int(v)
                except ValueError:
                    raise KitError(f"{k}에는 숫자를 넣습니다: {v}")
            params[k] = v
        df = collect.get(s.id, **params)
        span = ""
        if "date" in df.columns and len(df) and df["date"].notna().any():
            span = f" · {df['date'].min().date()} ~ {df['date'].max().date()}"
        ok(f"{s.name}: {len(df):,}행{span}")
        last = store.log(s.id)[-1]
        print(f"     저장: {_rel(store.COLLECTED / s.id / last['file'])}")
        if s.lag:
            print(f"     발표 시차: {s.lag}")
        if len(df):
            with pd.option_context("display.width", 200, "display.max_columns", 12, "display.max_colwidth", 40):
                print(df.tail(5).to_string(index=False))
        return 0
    return 0


# ---------------------------------------------------------------- screen (오늘의 종목 리스트)

def cmd_screen(args):
    from .market import Market
    from .engine import normalize_weights
    from .helpers import KEEP

    cfg = load_config()
    panel = data.load_panel(cfg, args.data)
    day = pd.Timestamp(args.date) if args.date else panel.dates[-1]
    i = int(panel.dates.searchsorted(day, side="right")) - 1
    if i < 0:
        raise KitError("데이터 기간 안의 날짜를 적어 주세요.")
    strategy = load_strategy(args.file)
    raw = strategy.decide(Market(panel, i))
    head(f"{strategy.name} · {panel.dates[i].date()} 장 마감 기준 고른 종목")
    if raw is KEEP:
        print("     KEEP: 이날은 들고 있는 그대로 둡니다.")
        return 0
    notes = []
    picks = normalize_weights(raw, {c: k for k, c in enumerate(panel.codes)}, panel.member.iloc[i].to_numpy(), notes)
    if not picks:
        print("     고른 종목 없음 (전부 현금)")
    price = panel.price.iloc[i]
    rows = []
    for code, w in sorted(picks.items(), key=lambda x: -x[1]):
        rows.append({"code": code, "name": panel.name_on(code, panel.dates[i]), "weight": round(w, 4),
                     "price": price.get(code)})
        print(f"     {code}  {panel.name_on(code, panel.dates[i]):<14} 비중 {w:6.1%}  종가 {price.get(code, float('nan')):>12,.0f}원")
    for n in sorted(set(notes))[:5]:
        warn(n)
    if rows:
        out = OUTPUTS / f"screen_{Path(args.file).stem}_{panel.dates[i]:%Y%m%d}.csv"
        OUTPUTS.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_csv(out, index=False, encoding="utf-8-sig", lineterminator="\n")
        print(f"\n저장: {_rel(out)}")
    return 0


# ---------------------------------------------------------------- factor · event (연구 도구)

def cmd_factor(args):
    from .lab import robustness, signals

    if args.name == "list":
        head("기본 신호")
        for k, (_, desc) in signals.SIGNALS.items():
            print(f"     {k:<16} {desc}")
        return 0
    cfg = load_config()
    panel = data.load_panel(cfg, args.data)
    sig = signals.compute(panel, args.name)
    res = robustness.report(sig, panel, horizon=args.horizon, start=args.start, end=args.end, placebo_n=args.placebo)
    s, r = res["summary"], res["robust"]
    head(f"신호 검증: {args.name} ({s['start']} ~ {s['end']}, {s['days']}일, 보유 {s['horizon']}거래일)")
    print(f"     IC 평균 {s['ic_mean']:+.4f} (t {s['ic_t']}) · IC가 플러스인 날 {s['ic_positive_share']:.0%}")
    print(f"     95% 신뢰구간 {r['ic_ci_95']} · 앞 절반 {r['halves']['first_half']:+.4f} · 뒤 절반 {r['halves']['second_half']:+.4f}")
    print(f"     해마다 부호가 같은 해 {s['years_same_sign']}/{s['years']}")
    q = s["quantile_mean"]
    print("     5분위 평균 수익률: " + " · ".join(f"{k}분위 {v:+.2%}" for k, v in q.items()))
    print(f"     맨 위 - 맨 아래 {s['spread_mean']:+.2%} (t {s['spread_t']}) · 비용 빼기 전")
    if r["placebo"]:
        p = r["placebo"]
        print(f"     플라시보(무작위로 섞기 {p['n']}번): 섞은 IC 95% {p['ic_placebo_95']} · p값 {p['p_value']}")
    out = OUTPUTS / f"factor_{args.name}"
    out.mkdir(parents=True, exist_ok=True)
    res["ic"].rename("ic").to_csv(out / "ic.csv", encoding="utf-8-sig", lineterminator="\n")
    res["quantiles"].to_csv(out / "quantiles.csv", encoding="utf-8-sig", lineterminator="\n")
    res["yearly"].to_csv(out / "yearly.csv", encoding="utf-8-sig", lineterminator="\n")
    (out / "summary.json").write_text(json.dumps({"summary": s, "robust": r}, ensure_ascii=False, indent=2, default=str),
                                      encoding="utf-8")
    print(f"\n결과 파일: {_rel(out)}")
    return 0


def cmd_event(args):
    from .lab import event_study

    cfg = load_config()
    panel = data.load_panel(cfg, args.data)
    events = pd.read_csv(args.file, dtype={"code": str}, encoding="utf-8-sig")
    res = event_study.run(events, panel, horizon=args.horizon)
    s = res["summary"]
    head(f"이벤트 스터디 ({s['events']}건, {s['horizon']}거래일)")
    for row in res["curve"].itertuples(index=False):
        if row.day in (1, 2, 3, 5, 10, 20, s["horizon"]):
            print(f"     {row.day:>3}일째 누적 초과수익 {row.car_mean:+.2%} (t {row.t}) · 플러스 비율 {row.positive_share:.0%}")
    out = OUTPUTS / f"event_{Path(args.file).stem}"
    out.mkdir(parents=True, exist_ok=True)
    res["curve"].to_csv(out / "curve.csv", index=False, encoding="utf-8-sig", lineterminator="\n")
    res["events"].to_csv(out / "events.csv", index=False, encoding="utf-8-sig", lineterminator="\n")
    print(f"\n결과 파일: {_rel(out)} (비용 빼기 전)")
    return 0


# ---------------------------------------------------------------- picks (직접 고른 종목)

def cmd_picks(args):
    from . import picks
    from .market import Market

    if args.action == "new":
        if not args.file:
            raise KitError("이름을 적어 주세요. 예: uv run kit picks new 내_종목")
        PICKS.mkdir(parents=True, exist_ok=True)
        path = PICKS / f"{_safe_name(Path(args.file).stem)}.csv"
        if path.exists():
            raise KitError(f"이미 있는 파일입니다: {_rel(path)}")
        path.write_bytes(picks.HEADER.encode("utf-8-sig"))
        ok(f"만들었습니다: {_rel(path)}")
        print("     한 줄에 한 종목: 종목코드,비중(%),이유   예) 000000,20,\"이유를 적습니다\"")
        print(f"     다 적으면: uv run kit picks check {_rel(path)}")
        return 0
    if not args.file:
        raise KitError("종목 목록 CSV 경로를 적어 주세요. 예: uv run kit picks check picks/내_종목.csv")
    path = Path(args.file)
    cfg = load_config()
    df = picks.read(path)
    errors, warns = picks.problems(df)
    head(f"{path.name} 형식 점검")
    for w in warns:
        warn(w)
    for e in errors:
        fail(e)
    if errors:
        return 1
    panel = data.load_panel(cfg, args.data)
    i = len(panel.dates) - 1
    day = panel.dates[i]
    not_in_data, not_member = picks.membership(df, panel, i)
    table = picks.check_table(df, Market(panel, i))
    head(f"{day.date()} 장 마감 기준 ({len(df)}종목 · 비중 합 {df['weight'].sum() * 100:.1f}%)")
    for r in table.to_dict("records"):
        per = r.get("PER")
        pbr = r.get("PBR")
        print(f"     {r['종목코드']} {str(r['종목명'])[:12]:<12} {r['비중(%)']:>6.1f}% · {r['업종'] or '-'} · "
              f"PER {per if per is not None else '-'} · PBR {pbr if pbr is not None else '-'} · 투자 대상 {r['투자 대상']}")
    out = OUTPUTS / "picks" / f"{_safe_name(path.stem)}_점검.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out, index=False, encoding="utf-8-sig", lineterminator="\n")
    print(f"\n점검 표: {_rel(out)}")
    if not_in_data:
        fail(f"데이터에 없는 종목코드: {', '.join(not_in_data)}")
    if not_member:
        fail(f"{day.date()} 투자 대상이 아닌 종목: {', '.join(not_member)} (투자 대상 안에서만 고를 수 있습니다)")
    if not_in_data or not_member:
        return 1
    ok("형식 · 투자 대상 모두 맞습니다. 이 CSV 파일을 진행자에게 보내 주세요.")
    if cfg.round_name:
        print(f"     매매: {cfg.compare_start.date()} 장 마감 뒤 결정 → 다음 거래일 시가에 사서 {cfg.compare_end.date()}까지 보유")
    return 0


# ---------------------------------------------------------------- db (추가 데이터)

def _db_asof(args, cfg):
    """연구 기간 잠금이 켜져 있으면 모의투자 시작 전날까지 공개된 것만 (라운드 묶음에 든 것과 같음)."""
    asof = pd.Timestamp(args.asof) if getattr(args, "asof", None) else None
    if cfg.research_lock and not getattr(args, "full", False):
        limit = cfg.compare_start
        if asof is None or asof > limit:
            if asof is not None:
                warn(f"연구는 {(limit - pd.Timedelta(days=1)).date()}까지 공개된 자료로만 합니다. 그날 기준으로 보여 줍니다.")
            asof = limit
    return asof


def _db_frame(args, cfg):
    from . import db

    folder = Path(args.data) if args.data else None
    store = db.Store(folder)
    key = store.resolve(args.name)
    asof = _db_asof(args, cfg)
    codes = [c.strip().zfill(6) for c in args.code.split(",")] if getattr(args, "code", None) else None
    if asof is not None:
        df = store.view(key, asof, codes=codes)
    else:
        df = db.table(key, folder=folder, codes=codes)
    if getattr(args, "start", None):
        df = df[df["date"] >= pd.Timestamp(args.start)]
    if getattr(args, "end", None):
        df = df[df["date"] <= pd.Timestamp(args.end)]
    return store, key, df, asof


def cmd_db(args):
    from . import db

    cfg = load_config()
    folder = Path(args.data) if args.data else None
    if args.action == "index":
        cat = db.index(folder)
        ok(f"카탈로그를 맞췄습니다: 표 {len(cat['datasets'])}개 ({_rel(db.db_dir(folder) / db.CATALOG)})")
        return 0
    if not db.has_db(folder):
        raise KitError("추가 데이터(data/db)가 없습니다. 라운드 묶음 zip 을 'uv run kit data unpack <zip>' 으로 풀어 주세요.")
    cat = db.read_catalog(folder)
    if args.action == "list":
        t = db.datasets(folder)
        if args.name:
            w = args.name.lower()
            t = t[t["name"].str.lower().str.contains(w, regex=False) | t["title"].str.lower().str.contains(w, regex=False)
                  | (t["category"] == args.name)]
        cut = cat.get("end")
        head(f"추가 데이터 표 {len(t)}개" + (f" ({cut}까지 공개된 자료)" if cut else ""))
        for c, g in t.groupby("category", sort=True):
            print(f"\n  [{c}] {db.category_title(cat, c)}")
            for r in g.to_dict("records"):
                mark = " *고쳐짐" if r["revised_later"] else ""
                print(f"     {r['name']:<44} {str(r['title'])[:30]:<30} {int(r['rows'] or 0):>9,}행  "
                      f"{r['from'] or ''} ~ {r['to'] or ''}  {r['lag']}{mark}")
        print("\n표 설명: uv run kit db info <이름> · 엑셀용 CSV: uv run kit db export <이름> · 문서: data/docs/데이터_목록.md")
        return 0
    if not args.name:
        raise KitError("표 이름을 적어 주세요. 목록: uv run kit db list")
    if args.action == "info":
        e = db.info(args.name, folder)
        head(f"{e['name']} · {e.get('title', '')}")
        for label, k in (("출처", "source"), ("주기", "freq"), ("공개 시차", "lag"), ("메모", "note")):
            if e.get(k):
                print(f"     {label:<8} {e[k]}")
        print(f"     {'기간':<8} {e.get('from')} ~ {e.get('to')} (기준일) · 공개일 끝 {e.get('avail_to')} · {int(e.get('rows') or 0):,}행")
        flags = []
        if e.get("revised_later"):
            flags.append("나중에 고쳐지는 지표")
        if e.get("kind") == "vintage":
            flags.append("그때 발표값 (발표 이력)")
        if e.get("universe_only"):
            flags.append("투자 대상 종목만")
        if e.get("code_column"):
            flags.append(f"종목 열: {e['code_column']}")
        if flags:
            print(f"     {'특징':<8} {' · '.join(flags)}")
        print("\n     열")
        for c, d in (e.get("columns") or {}).items():
            print(f"       {c:<24} {d}")
        print(f"\n전략에서: market.data(\"{e['name']}\")  · 연구에서: db.table(\"{e['name']}\", asof=\"날짜\")")
        return 0
    store, key, df, asof = _db_frame(args, cfg)
    if args.action == "show":
        n = int(args.rows)
        head(f"{key} · {len(df):,}행" + (f" ({(asof - pd.Timedelta(days=1)).date()}까지 공개)" if asof is not None else ""))
        with pd.option_context("display.width", 200, "display.max_columns", 12, "display.max_colwidth", 40):
            print(df.head(n).to_string() if len(df) <= 2 * n else df.head(n).to_string() + "\n ...\n" + df.tail(n).to_string(header=False))
        return 0
    if args.action == "export":
        tag = f"_{(asof - pd.Timedelta(days=1)):%Y%m%d}" if asof is not None else ""
        out = Path(args.out) if args.out else OUTPUTS / "db" / f"{key.replace('/', '_')}{tag}.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False, encoding="utf-8-sig", lineterminator="\n", date_format="%Y-%m-%d")
        ok(f"{len(df):,}행을 저장했습니다: {_rel(out)} (엑셀로 열 수 있음)")
        return 0
    return 0


# ---------------------------------------------------------------- main

def build_parser():
    p = argparse.ArgumentParser(prog="kit", description="AI와 함께 하는 국내 주식 연구 키트")
    sub = p.add_subparsers(dest="command", metavar="<명령>")

    c = sub.add_parser("check", help="설치 점검 (샘플 전략이 모두 같은 숫자를 내는지)")
    c.add_argument("--update-expected", action="store_true", help=argparse.SUPPRESS)
    c.set_defaults(func=cmd_check)

    sub.add_parser("sources", help="데이터 출처 연결 점검").set_defaults(func=cmd_sources)

    rd = sub.add_parser("round", help="라운드 보기 · 바꾸기 (config/rounds.toml, 0 = 끄기)")
    rd.add_argument("n", nargs="?", help="바꿀 라운드 번호")
    rd.set_defaults(func=cmd_round)

    d = sub.add_parser("data", help="데이터 받기 · 풀기 · 확인 · 분봉 쌓기")
    d.add_argument("action", choices=["download", "fundamentals", "pack", "unpack", "verify", "info", "calendar", "minute"],
                   help="download 받기 · unpack zip 풀기 · verify 확인 · info 현황 · calendar 거래일 목록 · minute 분봉 쌓기 · fundamentals 재무 표 만들기(진행자, DART 키) · pack 묶기(진행자)")
    d.add_argument("file", nargs="?", help="unpack: zip 경로 · minute: 종목코드")
    d.add_argument("--start", help="시작일 (download 기본: 2000-01-01, 가장 이른 날: 1995-05-02)")
    d.add_argument("--end", help="끝 날짜 (download · pack 기본: 설정의 데이터 끝 · 최신까지는 today)")
    d.add_argument("--top", type=int, help="매달 시가총액 상위 몇 종목을 투자 대상으로 할지 (기본 200)")
    d.add_argument("--data", help="데이터 폴더 (기본: data). 개인 연구용 데이터는 research/ 아래 다른 폴더에")
    d.add_argument("--refresh", action="store_true", help="원천 파일을 새로 받기")
    d.add_argument("--interval", default="1m", help="분봉 간격 (1m · 5m · 60m 등)")
    d.add_argument("--days", type=int, default=8, help="분봉: 최근 며칠")
    d.add_argument("--round", type=int, help="pack: 라운드 묶음으로 (자르는 날 = 모의투자 시작 전날, README · 규칙 · 데이터 목록 포함)")
    d.add_argument("--out", help="pack: 만들 zip 경로")
    d.set_defaults(func=cmd_data)

    n = sub.add_parser("new", help="새 전략 파일 만들기")
    n.add_argument("name", help="전략 이름 (파일 이름이 됨)")
    n.set_defaults(func=cmd_new)

    for name, fn, text in (("backtest", cmd_backtest, "전략 백테스트 (결과는 규격 CSV로 저장)"), ("lookahead", cmd_lookahead, "미래 데이터 사용 검사")):
        b = sub.add_parser(name, help=text)
        b.add_argument("file", help="전략 파일 경로 (예: strategies/my_strategy.py)")
        b.add_argument("--start", help="시작일 (기본: 연구 기간 시작)")
        b.add_argument("--end", help="끝 날짜 (기본: 연구 기간 끝)")
        b.add_argument("--data", help="데이터 폴더 (기본: data)")
        if name == "backtest":
            b.add_argument("--out", help="결과 폴더 (기본: outputs/<파일 이름>)")
            b.add_argument("--name", help="결과 CSV의 name 칸에 넣을 이름")
            b.add_argument("--cost-x", type=float, default=1.0, help="비용 배수 (예: 1.5 = 수수료 · 세금 1.5배)")
            b.add_argument("--quiet", action="store_true", help=argparse.SUPPRESS)
        b.set_defaults(func=fn)

    s = sub.add_parser("submit", help="모의투자 기간 결과 CSV 만들기 (전략 .py 또는 직접 고른 종목 .csv)")
    s.add_argument("file", help="전략 파일(.py) 또는 직접 고른 종목 CSV(.csv) 경로")
    s.add_argument("--name", required=True, help="이름 또는 닉네임")
    s.add_argument("--team", help="팀 이름 (레이스에서 팀별 평균을 낼 때 씀)")
    s.add_argument("--start", help="기간 시작 (기본: 설정의 모의투자 기간)")
    s.add_argument("--end", help="기간 끝")
    s.add_argument("--data", help="데이터 폴더 (기본: data). 진행자가 라운드별로 전체 데이터를 따로 둘 때")
    s.set_defaults(func=cmd_submit)

    pk = sub.add_parser("picks", help="직접 고른 종목 CSV (종목코드 · 비중 · 이유) 만들기 · 점검")
    pk.add_argument("action", choices=["new", "check"], help="new 틀 만들기 · check 점검 (점검 표 CSV 저장)")
    pk.add_argument("file", nargs="?", help="new: 이름 · check: CSV 경로")
    pk.add_argument("--data", help="데이터 폴더 (기본: data)")
    pk.set_defaults(func=cmd_picks)

    db_ = sub.add_parser("db", help="추가 데이터 (data/db) 보기 · CSV로 꺼내기: list · info · show · export")
    db_.add_argument("action", choices=["list", "info", "show", "export", "index"],
                     help="list 목록 · info 설명 · show 앞뒤 몇 줄 · export CSV 저장 · index 카탈로그 맞추기(진행자)")
    db_.add_argument("name", nargs="?", help="표 이름 (예: macro/ecos_기준금리). list 에서는 거를 글자")
    db_.add_argument("--asof", help="그날 전략이 볼 수 있던 행만 (공개일이 그날보다 앞선 행)")
    db_.add_argument("--start", help="기준일 시작")
    db_.add_argument("--end", help="기준일 끝")
    db_.add_argument("--code", help="종목코드 (쉼표로 여러 개)")
    db_.add_argument("--rows", default=10, help="show: 앞 · 뒤 몇 줄 (기본 10)")
    db_.add_argument("--out", help="export: 저장할 CSV 경로")
    db_.add_argument("--data", help="데이터 폴더 (기본: data)")
    db_.add_argument("--full", action="store_true", help=argparse.SUPPRESS)
    db_.set_defaults(func=cmd_db)

    v = sub.add_parser("validate", help="결과 CSV가 양식에 맞는지 점검")
    v.add_argument("files", nargs="+", help="결과 CSV 경로 (여러 개 가능)")
    v.add_argument("--start", help="정한 기간 시작 (있으면 기간도 확인)")
    v.add_argument("--end", help="정한 기간 끝")
    v.set_defaults(func=cmd_validate)

    r = sub.add_parser("race", help="진행자용: 모은 결과 CSV로 수익 레이스 화면 만들기 (브라우저로 열림)")
    r.add_argument("folder", nargs="?", help="결과 CSV를 모은 폴더 (기본: submissions)")
    r.add_argument("--start", help="시작일 (기본: CSV들의 공통 기간)")
    r.add_argument("--end", help="끝 날짜 (기본: CSV들의 공통 기간)")
    r.add_argument("--no-open", action="store_true", help="브라우저로 열지 않기")
    r.set_defaults(func=cmd_race)

    k = sub.add_parser("keys", help="외부 연동 키 보기 · 설정 · 점검 (DART · 뉴스 · ECOS · 증권사 등)")
    k.add_argument("action", nargs="?", default="list", choices=["list", "set", "test"], help="list 보기 · set 설정 · test 점검")
    k.add_argument("name", nargs="?", help="set: 키 이름 · test: 그룹 (dart · news · ecos · kis · krx · world)")
    k.set_defaults(func=cmd_keys)

    co = sub.add_parser("collect", help="가치 평가용 데이터 수집 (list · info <id> · get <id> [이름=값] · check)")
    co.add_argument("action", choices=["list", "info", "get", "check", "docs"], nargs="?", default="list")
    co.add_argument("id", nargs="?", help="출처 id (예: kr.price.naver)")
    co.add_argument("params", nargs="*", help="선택값 (예: code=005930 start=2020-01-01)")
    co.add_argument("--group", help="분류로 거르기 (price · flow · filing · company · macro · sentiment · industry · commodity · text · event)")
    co.add_argument("--region", choices=["kr", "us", "global"], help="지역으로 거르기")
    co.add_argument("--level", choices=["market", "industry", "company"], help="단위로 거르기")
    co.add_argument("--word", help="id · 이름 · 메모에 들어 있는 글자로 거르기")
    co.add_argument("--ready", action="store_true", help="바로 받을 수 있는 출처만")
    co.add_argument("--no-key", action="store_true", help="키 없이 되는 출처만")
    co.add_argument("--all", action="store_true", help="check에서 용량이 큰 출처도 포함")
    co.set_defaults(func=cmd_collect)

    sc = sub.add_parser("screen", help="전략이 그날 고르는 종목 리스트 보기")
    sc.add_argument("file", help="전략 파일 경로")
    sc.add_argument("--date", help="기준일 (기본: 데이터 마지막 날)")
    sc.add_argument("--data", help="데이터 폴더 (기본: data)")
    sc.set_defaults(func=cmd_screen)

    f = sub.add_parser("factor", help="신호 검증 (IC · 5분위 · 우연 검사). 'kit factor list'로 신호 목록")
    f.add_argument("name", help="신호 이름 또는 list")
    f.add_argument("--horizon", type=int, default=5, help="보유 거래일 (기본 5)")
    f.add_argument("--start", help="시작일")
    f.add_argument("--end", help="끝 날짜")
    f.add_argument("--placebo", type=int, default=30, help="무작위 섞기 횟수 (0이면 건너뜀)")
    f.add_argument("--data", help="데이터 폴더 (기본: data)")
    f.set_defaults(func=cmd_factor)

    ev = sub.add_parser("event", help="이벤트 스터디 (date · code 열이 있는 CSV)")
    ev.add_argument("file", help="이벤트 CSV 경로")
    ev.add_argument("--horizon", type=int, default=10, help="볼 거래일 수 (기본 10)")
    ev.add_argument("--data", help="데이터 폴더 (기본: data)")
    ev.set_defaults(func=cmd_event)
    return p


def main(argv=None):
    setup()
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return args.func(args) or 0
    except KitError as e:
        fail(str(e))
        return 1


if __name__ == "__main__":
    sys.exit(main())
