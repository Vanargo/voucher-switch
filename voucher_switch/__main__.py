"""CLI described in docs/design.md. Public outputs never include raw records."""
import argparse
import csv
import os
import sys
import zipfile
from pathlib import Path

for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[key] = "2"

from .audit import audit, require
from .core import DEMO, compare, summary
from .data import ZIP_HASH, check, digest, inspect, validate_zip
from .runs import Run, environment, load_run, read, source, write


def table(path, rows):
    with path.open("x", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def restore(path):
    def decode(k,v):
        if not v:
            return None
        if k in {"case","scenario","pair","status","unit","kind"}:
            return v
        if k in {"changed_share","replaced_share","estimate","variance","low","high","added","removed"}:
            return float(v)
        return int(v)
    with path.open(encoding="utf8",newline="") as f:
        return [{k:decode(k,v) for k,v in row.items()} for row in csv.DictReader(f,strict=True)]


def verify(folder):
    from .report import render
    m = load_run(folder, ("demo","evaluate"))
    r,c = restore(folder/"results.csv"),restore(folder/"cells.csv")
    require(len(r) == (63 if m["mode"]=="plan" else 9), "row count")
    audit(r,c)
    require(summary(r)==m["summary"], "decision")
    require(render(r,c,m["mode"])==(folder/"report.html").read_text(encoding="utf8"), "report")


def run(args):
    cmd = args.cmd
    if cmd=="verify":
        verify(args.run)
        return
    out = args.out
    with Run(out,cmd) as m:
        if cmd!="demo":
            m["archive"] = ZIP_HASH
            if cmd in ("rank","check"):
                report,license_text = inspect(args.archive)
                if cmd=="check":
                    write(out/"audit.json",report)
                    (out/"LICENSE").write_bytes(license_text)
                    return
                del report,license_text
                from .rank import generate
                generate(args.archive,out,m)
                return
            validate_zip(args.archive)
            rank = load_run(args.rank,("rank",))
            require(rank["archive"]==ZIP_HASH and rank["source"]==source()
                    and rank["environment"]==environment(), "changed inputs")
            m["frozen"] = dict(manifest=digest(args.rank/"manifest.json"),scores=rank["outputs"]["scores.csv"])
            if args.seal:
                require(read(args.seal)==m["frozen"], "seal")
            from .evaluate import evaluate
            rows,cells = evaluate(args.archive,args.rank,args.coupons)
            mode = "plan" if args.plan else "custom"
            m["coupons"] = args.coupons
        else:
            rows,cells = compare(*DEMO,[0]*8)
            mode = "demo"
        from .report import render
        audit(rows,cells)
        table(out/"results.csv",rows)
        table(out/"cells.csv",cells)
        m.update(mode=mode,summary=summary(rows))
        (out/"report.html").write_text(render(rows,cells,mode), encoding="utf8",newline="\n")


def main():
    parser = argparse.ArgumentParser(prog="python -m voucher_switch")
    sub = parser.add_subparsers(dest="cmd",required=True)
    for name in ("demo","check","rank","evaluate","verify"):
        p = sub.add_parser(name)
        if name=="verify":
            p.add_argument("--run",type=Path,required=True)
            continue
        p.add_argument("--out",type=Path,required=True)
        if name!="demo":
            p.add_argument("--archive",type=Path,required=True)
        if name=="evaluate":
            p.add_argument("--rank",type=Path,required=True)
            p.add_argument("--seal",type=Path)
            group = p.add_mutually_exclusive_group(required=True)
            group.add_argument("--plan",action="store_true")
            group.add_argument("--coupons",type=int)
    args = parser.parse_args()
    try:
        run(args)
    except (MemoryError, KeyboardInterrupt):
        code, reason = 4,"interrupted or memory reserve reached. Free memory and retry."
    except (ArithmeticError, KeyError):
        code, reason = 3,"inconsistent records or outputs. Restore the original inputs and repeat."
    except (ValueError, FileNotFoundError, FileExistsError, csv.Error, zipfile.BadZipFile):
        code = 3 if args.cmd=="verify" else 2
        reason = "check the original ZIP, fields, coupon count and unused output path."
    except Exception as error:
        code, reason = 4,type(error).__name__+". Check resources and model convergence before retrying."
    else:
        print(args.cmd, "OK")
        return 0
    print(args.cmd,reason,"Use a new output directory.",file=sys.stderr)
    return code


if __name__=="__main__":
    sys.exit(main())
