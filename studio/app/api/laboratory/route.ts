// Local Studio only. Static exports continue to use the packaged recordings.
import { execFile } from "node:child_process";
import { existsSync } from "node:fs";
import { resolve } from "node:path";
import records from "../../../data/laboratory.json" with { type: "json" };

const ids = new Set(records.map((lab) => lab.id));
const sibling = resolve(process.cwd(), "../../robophysics/.venv/bin/python");
const python =
  process.env.ROBOASSETS_PYTHON || (existsSync(sibling) ? sibling : "python3");
let running = 0;

function failure(status: number, error: string) {
  return Response.json({ error }, { status });
}

export async function POST(request: Request) {
  const host = request.headers.get("host") || "";
  if (
    !/^(localhost|127\.0\.0\.1)(:\d+)?$/.test(host) ||
    request.headers.get("origin") !== "http://" + host ||
    request.headers.get("content-type") !== "application/json"
  )
    return failure(403, "Use the local Studio page to run a task.");
  const length = Number(request.headers.get("content-length"));
  if (!Number.isInteger(length) || length <= 0 || length > 65536)
    return failure(413, "Invalid simulation request size.");
  const body = await request.json().catch(() => null);
  if (!ids.has(body?.id) || !Array.isArray(body.actions))
    return failure(400, "Choose a laboratory and an input sequence.");
  if (running >= 2)
    return failure(429, "Two experiments are running. Retry shortly.");
  running++;
  try {
    return await new Promise<Response>((done) => {
      const child = execFile(
        python,
        ["scripts/simulate_lab.py"],
        {
          signal: request.signal,
          timeout: 120000,
          maxBuffer: 32 * 1024 * 1024,
          env: {
            ...process.env,
            OPENBLAS_NUM_THREADS: "1",
            NUMBA_NUM_THREADS: "1",
          },
        },
        (err, stdout, stderr) => {
          if (err) {
            if (err.code === 2)
              return done(
                failure(400, "Check the input values and step count."),
              );
            if (!request.signal.aborted)
              console.error("RoboPhysics worker", stderr || err.message);
            return done(
              failure(
                503,
                "Local solver unavailable. Check the RoboPhysics installation or open the recorded run.",
              ),
            );
          }
          done(
            new Response(stdout, {
              headers: {
                "Content-Type": "application/json",
                "Cache-Control": "no-store",
              },
            }),
          );
        },
      );
      child.stdin?.on("error", () => {
        /* execFile reports startup and exit errors. */
      });
      child.stdin?.end(JSON.stringify({ id: body.id, actions: body.actions }));
    });
  } finally {
    running--;
  }
}
