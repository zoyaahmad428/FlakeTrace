# Evidence bundles (W23, ADR-013, Interface 8)

A bundle is a folder with five files that travel together, so a report can be checked by
someone who was not there and has no access to the machine that produced it. The runner writes
and replays bundles (`runner/bundle.py`, `runner/replay.py`; M2); `eval/bundle.py`'s
`verify_bundle` reads one and checks it (M3) — one writer, so the format has one owner in code.

| File | What |
| --- | --- |
| `manifest.json` | Identity, environment, command, parameters, checksums of the other four files |
| `report.json` | The diagnosis report (schema v2), with `execution_record_reference` rewritten to the relative `record.jsonl` |
| `record.jsonl` | Every JVM run, one line each — the witness `report.json` is built from |
| `replay.md` | The commands to check and re-run the bundle |
| `environment.txt` | The real output of `java -version` and `mvn -v` |

Every path inside a bundle is relative or a placeholder (`<project>`, `<records>`, `<home>`,
`<user>`) — the first use of the redaction rule the team committed to (ADR-013 section 1,
Interface 8). A bundle that would still contain the home folder or the user name as a path
component is refused outright (`runner.bundle.assert_clean`), not written with a gap. Fixes a
real, already-documented limitation: `eval/reports/*.json`'s `execution_record_reference` was
an absolute, machine-specific path (see `eval/reports/README.md`'s "Known limitation").

**Line endings.** `.gitattributes` marks `eval/bundles/**` as `-text`: Git must never turn a bundle's LF into CRLF (`core.autocrlf` on Windows), or every checksum fails. `runner/tests/test_bundle.py` reads every committed bundle back.

## Making and checking a bundle

```
python -m runner diagnose --project <project> --victim <Class#method> --bundle eval/bundles
python -m eval.bundle verify eval/bundles/<timestamp>-<victim>
python -m runner replay eval/bundles/<timestamp>-<victim> --project <checkout>
```

`verify` (M3's half) reads **only the bundle** (ADR-013 section 2, Interface 8): it checks
every checksum (`runner.bundle.read_bundle`, which refuses a bundle whose files don't match
their manifest), validates `report.json` against the schema, then **recounts every tally in
the report from `record.jsonl` alone** — the reference signature, the alone tally, the
sequence tally and each deletion check — and **re-decides** with `eval.outcome.decide()`,
comparing the outcome too. Any difference is printed and the command exits non-zero. This is
the certificate idea made concrete: the report is the output, the record is the witness,
`verify` is the checker, and a wrong count in the runner cannot hide behind a correct-looking
summary.

## Replaying a committed bundle, step by step (W41b)

*Added 2026-12-01 by M2 with M3's agreement, from M1's four unclear points in her W36 repeat
([[evidence-m1]], #197). A committed bundle's own `replay.md` cannot be edited (its checksum
protects it), so read this first.*

1. **Python 3.11 or later**, run from the FlakeTrace folder. On Windows use `py -3.11` wherever a
   command says `python`, unless plain `py` is already 3.11 or later (`py --version`).
2. **A fixture bundle** (F1–F4, N1–N4): the subject is FlakeTrace's own fixture, so
   `--project fixtures/od-fixture`. Any JDK 8 or later.
3. **A fastjson FJ-03 bundle:** make the subject checkout at the recorded commit, from the
   FlakeTrace folder (or use your own clone at that commit and give its path instead):

   ```
   git clone https://github.com/alibaba/fastjson.git CHECKOUT
   git -C CHECKOUT checkout e05e9c5e4be580691cc55a59f3256595393203a1
   ```

   Check that `CHECKOUT/pom.xml` exists before replaying; `replay` refuses a folder without one.
   `CHECKOUT` and `CHECKOUT/.` in a bundle's `replay.md` mean the same folder.
4. **JDK 8 for FJ-03** (fastjson does not build on later JDKs here). Put its `bin` first on PATH and
   point `JAVA_HOME` at it — the runner calls `java` from PATH, and Maven uses `JAVA_HOME`. In cmd:

   ```
   set JAVA_HOME=C:\path\to\jdk8
   set PATH=%JAVA_HOME%\bin;%PATH%
   java -version
   ```

   The FJ-03 bundles were made with `JAVA_TOOL_OPTIONS=-Duser.timezone=UTC -Duser.language=en
   -Duser.country=US`; set the same to match the recorded environment (`replay` shows environment
   differences but does not judge the verdict on them).
5. **Check, then replay** (the bundle folder name has a `#`, so keep the quotes):

   ```
   python -m eval.bundle verify "eval/bundles/<bundle folder>"
   python -m runner replay "eval/bundles/<bundle folder>" --project "CHECKOUT"
   ```

   Exit 0 means the same verdict; 4 a different one; 2 the bundle cannot be replayed (for
   example an `UNRESOLVED` report, which blames nothing to re-check); 1 a tool failed (Maven or the
   JVM) — read the error above it. A half-unzipped JDK, for example, fails fastjson's compile with
   "cannot access … ct.sym".

## What's here so far

**Two F1 bundles, kept deliberately, not a duplicate to clean up.** M2 asked whether to keep
both or remove the dirty one; decided (M3, 2026-11-21) to keep both: they are the same case
reproducing the same verdict under two different environments (JDK 8/working-copy vs.
JDK 21/clean checkout), which is a genuine cross-check, not noise -- `tool.dirty` is accurate,
transparently-reported metadata about which one ran, not a defect to hide. The clean one is the
W32 practitioner case (M2's choice, below).

| Bundle | Case | Real result | How it was made |
| --- | --- | --- | --- |
| `20261121T093338Z-odfixture.ConfigVictimTest#expectsDefaultMode/` | F1 | `VERIFIED` (20/20 reproduced, 0/20 alone) | Added by M2 for the W32 practitioner case: `--bundle`, from a clean checkout of `main` at `03ada56` (`tool.dirty: false`), JDK 21. `python -m runner replay` on it → `VERIFIED -> VERIFIED same`, exit 0 ([[evidence-m2]]) |
| `20261121T184546Z-odfixture.ConfigVictimTest#expectsDefaultMode/` | F1 | `VERIFIED` (20/20 reproduced, 0/20 alone) | `python -m runner diagnose --project fixtures/od-fixture --victim odfixture.ConfigVictimTest#expectsDefaultMode --bundle eval/bundles`, real JDK 8/Maven. Verified clean: `python -m eval.bundle verify` exits 0, zero occurrences of the machine username in any of the 5 files. *(Regenerated 2026-11-21, M2's review: the original at this row -- `tool.dirty: true`, a working copy with uncommitted changes -- was replaced from a clean tree, `tool.dirty: false`, when 14 bundles were found dirty; see the 2026-11-21 entry below. The tamper-detection story this row told stays true of the checker, independent of which copy sits here: changing `reproduction.matched` in a copy was caught immediately by `read_bundle`'s own checksum check, exit 1, confirmed again on the original before it was replaced.)* |
| `20261121T184816Z-odfixture.FeatureVictimTest#expectsTurboDisabled/` | F2 | `VERIFIED` (20/20 reproduced, 0/20 alone) | Real `diagnose --bundle`, JDK 8. Verified clean. *(Regenerated 2026-11-21, clean tree, see below)* |
| `20261121T184910Z-odfixture.ToggleVictimTest#expectsNotBothFlagsSet/` | F3 | `VERIFIED` (two polluters, both `NEEDED`) | Real `diagnose --bundle`, JDK 8. Verified clean. *(Regenerated 2026-11-21, clean tree, see below)* |
| `20261121T185039Z-odfixture.AlwaysEarlyVictimTest#expectsLateFlagUnset/` | F4 | `VERIFIED` (found via a shuffled order, seed 6) | Real `diagnose --bundle`, JDK 8. Verified clean. *(Regenerated 2026-11-21, clean tree, see below)* |
| `20261121T185141Z-odfixture.NegativeAloneFailTest#alwaysFails/` | N1 | `UNRESOLVED (VICTIM_FAILS_ALONE)` | Real `diagnose --bundle`, JDK 8. Verified clean. *(Regenerated 2026-11-21, clean tree, see below)* |
| `20261121T185218Z-odfixture.NegativeFlakyTest#sometimesFails/` | N2 | `UNRESOLVED (VICTIM_FAILS_ALONE)` (9/20 this run -- intermittent by design, the rate varies run to run; an earlier, since-replaced copy of this bundle showed 13/20) | Real `diagnose --bundle`, JDK 8. Verified clean. *(Regenerated 2026-11-21, clean tree, see below)* |
| `20261121T185248Z-odfixture.EnvDependentNegativeTest#onlyFailsUnderCI/` | N3 | `UNRESOLVED (NOT_REPRODUCED)` | Real `diagnose --bundle`, JDK 8. Found and fixed a real recount bug on this one (see "A real bug" below). Verified clean after the fix. *(Regenerated 2026-11-21, clean tree, see below)* |
| `20261121T185339Z-odfixture.DualFailureVictimTest#expectsStateTwo/` | N4 | `UNRESOLVED (VICTIM_FAILS_ALONE_DIFFERENTLY)` | Real `diagnose --bundle`, JDK 8 (first attempt hit a transient Windows file-lock on the bundle's final rename, no partial bundle left behind, succeeded identically on retry). Verified clean. *(Regenerated 2026-11-21, clean tree, see below)* |

All 9 bundles (two F1, one each of F2–F4 and N1–N4) are committed and `verify` clean. F2–F4
and N1–N4 done 2026-11-21 ([[evidence-m3]]); `eval/reports/*.json` has not been replaced yet --
not part of W23's own "done when" (ADR-013's tests, and one independent reproduction recorded
in `docs/evidence-m1.md`). M1's independent reproduction (clone, `verify`, `replay`, alone) has
not happened. **Checked 2026-11-27**: M2's PR #184 found this table still named 8 folders from
before the 2026-11-21 clean-tree regeneration (below) renamed them; all 8 timestamps corrected
above against the real committed folders, not re-guessed from memory -- each row's outcome,
polluter(s) and deletion status re-read from the actual current `report.json`, which also
caught N2's real alone-tally changing from 13/20 to 9/20 between the two real runs (expected:
N2 is deliberately intermittent).

**A real bug found and fixed bundling N3**: `eval/bundle.py`'s recount, for a diagnosis where
no reference was ever established, folded "shuffle" lines into the same pool used for
`reproduction`'s fallback tally -- but `runner.diagnose._steps` itself counts only the
"reproduce" phase there (ADR-008's shuffle fallback is a separate phase). N3's real record has
20 "reproduce" lines and 31 "shuffle" lines; the recount said 51, the real report correctly
said 20. Caught by `verify` on the real bundle, not by a unit test (the existing test for this
shape happened to have no shuffle lines, so it never exercised the bug) -- a regression test
with both phases present was added before fixing it.

## History: the format changed mid-build

A first version of `eval/bundle.py` (2026-11-20) was built straight from ADR-013, with its own
writer (`create_bundle`) and manifest shape, before the team agreed **Interface 8**
(`docs/contracts/interfaces.md`, 2026-11-21) — a more detailed, different manifest, and M2's
real writer/replay code built against it. That first version, and the bundle it committed
here, are superseded; this module now reads only `runner.bundle`'s real format. See
`docs/evidence-m3.md`'s 2026-11-21 entry for the full account, including a design mismatch
found and fixed, not just a text merge conflict.

## Recount coverage

`eval/bundle.py`'s module docstring states exactly which report/bundle shapes the recount
covers today (POLLUTER_FOUND/CANDIDATE/VERIFIED, VICTIM_FAILS_ALONE/_DIFFERENTLY,
NOT_REPRODUCED with no reference ever established, and a `kind: "replay"` bundle's own shape)
and which it does not yet (INCONSISTENT, BUDGET_EXHAUSTED) — `verify_bundle` says so explicitly
for those rather than guessing at a number.

## W39: FJ-03 under a stated budget (M2, 2026-11-27)

Added by M2 with M3's agreement (2026-11-27). Pair mode, package scope, `--budget-invocations 400`, `--n 20`, made
from a clean clone of `main` at `bfb2f93` (`tool.dirty: false`), Temurin 8u502, `JAVA_TOOL_OPTIONS=-Duser.timezone=UTC
-Duser.language=en -Duser.country=US`. Each `verify` clean.

| Bundle | Policy, seed | Real result |
| --- | --- | --- |
| `20261127T103734Z-com.alibaba.json.bvt.serializer.MaxBufSizeTest#test_max_buf/` | `original` | `UNRESOLVED (BUDGET_EXHAUSTED)`: 170 of 524 pairs, 360 of 400 invocations, nothing blamed |
| `20261127T104310Z-com.alibaba.json.bvt.serializer.MaxBufSizeTest#test_max_buf/` | `random`, 1 | `CANDIDATE`: `SerializeWriterTest_14#test_writer_1` after 7 pairs, 76 invocations |
| `20261127T104600Z-com.alibaba.json.bvt.serializer.MaxBufSizeTest#test_max_buf/` | `random`, 2 | `CANDIDATE`: `SerializeWriterTest_14#test_writer_2` after 61 pairs, 184 invocations |
| `20261127T104934Z-com.alibaba.json.bvt.serializer.MaxBufSizeTest#test_max_buf/` | `random`, 3 | `CANDIDATE`: `SerializeWriterTest_14#test_writer_3` after 98 pairs, 258 invocations |
