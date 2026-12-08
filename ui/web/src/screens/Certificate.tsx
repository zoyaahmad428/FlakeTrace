import { ShieldAlert, ShieldCheck } from "lucide-react";
import { useStore } from "../state";
import { WILSON_FLOOR, toView } from "../lib/report";
import { Badge, FlowNav, Missing, Panel, ScreenHeader, Status, TONE, Terminal } from "../components/ui";

function Count({ label, value, bounds, detail }: { label: string; value: string; bounds: string; detail?: string }) {
  return (
    <div className="rounded-lg border border-line bg-sunken p-4">
      <p className="text-sm text-ink-3">{label}</p>
      <p className="mt-1 text-[1.8rem] font-semibold leading-none tabular">{value}</p>
      <p className="mt-1 font-mono text-[0.8rem] text-ink-2">{bounds}</p>
      {detail && <p className="mt-1 text-sm text-ink-2">{detail}</p>}
    </div>
  );
}

export default function CertificateScreen() {
  const { s, go } = useStore();
  if (!s.loaded)
    return (
      <Missing title="No report yet" action="Go to Source" onAction={() => go("source")}>
        Run a diagnosis or open a report first.
      </Missing>
    );
  const v = toView(s.loaded.report);
  return (
    <>
      <ScreenHeader index={4} title="Certificate">
        The outcome, how reliably the failure replays, and what the result does not cover.
      </ScreenHeader>
      <div className="grid gap-5">
        {s.loaded.verify && (
          <Panel title="Evidence bundle check" aside={s.loaded.from}>
            <Status state={s.loaded.verify.ok ? "idle" : "error"} className="">
              {s.loaded.verify.ok
                ? "eval.bundle verify, run just now: OK — the checksums match and the record recounts to this report."
                : `eval.bundle verify, run just now: ${s.loaded.verify.problem}`}
            </Status>
          </Panel>
        )}
        <Panel>
          <h2 className={`text-[2.2rem] font-semibold leading-none ${TONE[v.outcomeTone].text}`}>{v.outcome}</h2>
          {v.reason && <p className="mt-2 text-ink-2">{v.reason}</p>}
          {v.candidateReasons.length > 0 && (
            <ul className="mt-2 list-disc space-y-1 pl-5 text-ink-2">
              {v.candidateReasons.map((why) => (
                <li key={why}>Not VERIFIED because {why}.</li>
              ))}
            </ul>
          )}
          <p className="mt-3 text-sm text-ink-3">
            VERIFIED (sequence) means the failing sequence replays with a Wilson lower bound of at least {WILSON_FLOOR.toFixed(2)}, the
            victim passed alone in every run, every kept test was shown to be needed when removed, and static analysis found a possible
            write/read overlap (ADR-010). It does not mean the shared resource is confirmed as the cause.
          </p>
        </Panel>
        <Panel title="Reliability">
          <div className="grid gap-4 md:grid-cols-2">
            <Count label="Failing sequence fails" value={v.reproduction} bounds={v.reproductionBounds} />
            <Count label="Victim alone fails with the same failure" value={v.alone} bounds={v.aloneBounds} detail={v.aloneDetail} />
          </div>
        </Panel>
        <Panel title="Failure signature">
          <p className="font-mono text-[0.9rem] [overflow-wrap:anywhere]">{v.signature}</p>
          {v.stackTrace && <Terminal className="mt-3" text={v.stackTrace} />}
        </Panel>
        <Panel title="Source integrity">
          <div className={`flex items-center gap-4 rounded-lg border p-4 ${v.integrityPassed ? "border-verified/30 bg-verified-soft" : "border-unresolved/30 bg-unresolved-soft"}`}>
            <span className={`grid size-12 shrink-0 place-items-center rounded-full text-white ${v.integrityPassed ? "bg-verified" : "bg-unresolved"}`}>
              {v.integrityPassed ? <ShieldCheck className="size-6" aria-hidden /> : <ShieldAlert className="size-6" aria-hidden />}
            </span>
            <div className="min-w-0">
              <p className={`text-lg font-semibold ${v.integrityPassed ? "text-verified" : "text-unresolved"}`}>
                {v.integrityPassed ? "Project files unchanged" : "Project files changed"}
              </p>
              <p className="mt-0.5 text-ink-2">{v.integrity}</p>
            </div>
            <Badge tone={v.integrityPassed ? "verified" : "unresolved"} className="ml-auto">
              {v.integrityPassed ? "passed" : "failed"}
            </Badge>
          </div>
        </Panel>
      </div>
      <FlowNav back={() => go("diagnosis")} next={() => go("graph")} nextLabel="See the evidence" />
    </>
  );
}
