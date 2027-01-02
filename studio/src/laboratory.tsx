import { useEffect, useRef, useState } from "react";
import { ArrowLeft, Download } from "lucide-react";
import { CollectionTabs, SearchBox } from "./library";
import {
  disciplines,
  interactiveReplay,
  labById,
  searchLabs,
  unpackReplay,
  type Lab,
} from "./labs";
import { Link, useStudio } from "./ui";

const localSolver = process.env.NODE_ENV === "development";

function Replay({ lab }: { lab: Lab }) {
  const viewer = useRef<HTMLIFrameElement>(null);
  const [reset, setReset] = useState(0);
  const [running, setRunning] = useState(false);
  const [html, setHtml] = useState<string>();
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    async function load() {
      const response = await fetch(`/laboratory/${lab.id}.zip`, { signal });
      if (!response.ok) throw Error("Missing laboratory package");
      const page = await unpackReplay(lab, await response.arrayBuffer());
      if (!signal.aborted)
        setHtml(localSolver ? interactiveReplay(page) : page);
    }
    load().catch(() => {
      if (!signal.aborted) setFailed(true);
    });
    return () => controller.abort();
  }, [lab]);

  useEffect(() => {
    if (!localSolver) return;
    const controller = new AbortController();
    let busy = false;
    async function run(event: MessageEvent) {
      const port = event.ports[0];
      if (
        !port ||
        !viewer.current ||
        event.source !== viewer.current.contentWindow ||
        event.data?.type !== "run-laboratory"
      )
        return;
      if (busy) {
        port.postMessage({
          error: "Wait for the current simulation to finish.",
        });
        port.close();
        return;
      }
      busy = true;
      setRunning(true);
      try {
        const response = await fetch("/api/laboratory/", {
          method: "POST",
          signal: controller.signal,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ id: lab.id, actions: event.data.actions }),
        });
        const result = await response.json();
        if (!response.ok || result.example !== lab.id)
          throw Error(result.error || "Unexpected simulation response.");
        port.postMessage(result);
      } catch (error) {
        if (!controller.signal.aborted)
          port.postMessage({
            error:
              error instanceof Error ? error.message : "Simulation failed.",
          });
      } finally {
        busy = false;
        port.close();
        if (!controller.signal.aborted) setRunning(false);
      }
    }
    window.addEventListener("message", run);
    return () => {
      window.removeEventListener("message", run);
      controller.abort();
    };
  }, [lab, reset]);

  if (failed)
    return (
      <p role="alert">
        Unable to load a verified replay. Refresh Studio to retry.
      </p>
    );
  if (!html) return <p role="status">Loading replay…</p>;
  return (
    <>
      {localSolver && (
        <div className="lab-bar lab-controls">
          <p role="status">
            {running
              ? "Computing motion and sensor readings…"
              : "Edit Controls and select Run simulation. Signals compares your run with the original."}
          </p>
          <button
            className="btn"
            onClick={() => {
              setRunning(false);
              setReset((value) => value + 1);
            }}
          >
            {running ? "Cancel and reset" : "Reset experiment"}
          </button>
        </div>
      )}
      <iframe
        key={reset}
        ref={viewer}
        className="lab-replay"
        title={lab.title + (localSolver ? " simulation" : " replay")}
        sandbox={
          localSolver
            ? "allow-scripts allow-downloads allow-forms"
            : "allow-scripts allow-downloads"
        }
        allowFullScreen
        srcDoc={html}
      />
    </>
  );
}

function Trial({ id }: { id: string }) {
  const { route } = useStudio();
  const lab = labById.get(id);
  const list = { ...route, lab: "all" };
  if (!lab)
    return (
      <div className="empty">
        <h1>Laboratory model unavailable</h1>
        <Link className="btn" to={list}>
          Browse laboratory models
        </Link>
      </div>
    );
  const siblings = [...labById.values()].filter(
    (other) => other.group === lab.group,
  );
  return (
    <>
      <div className="detail-bar lab-bar">
        <Link to={list} mode="return" className="back">
          <ArrowLeft size={16} /> Laboratory models
        </Link>
        <a className="btn primary" href={`/laboratory/${id}.zip`} download>
          <Download size={16} /> Model, task and replay · ZIP
        </a>
      </div>
      <h1>{lab.title}</h1>
      <p className="lab-caption">
        {lab.category} · {lab.steps} steps at {lab.hz} Hz ·{" "}
        <code>lab_models.load("{id}")</code>
      </p>
      {siblings.length > 1 && (
        <nav className="collection-tabs" aria-label="Related trials">
          {siblings.map((other) => (
            <Link
              key={other.id}
              aria-current={other.id === id ? "page" : undefined}
              to={{ ...route, lab: other.id }}
              mode="replace"
            >
              {other.title}
            </Link>
          ))}
        </nav>
      )}
      <p className="lab-note">
        {lab.instruction} Use the timeline to inspect motion. Select Mesh or
        Collisions to see the physics geometry.
      </p>
      <Replay lab={lab} key={id} />
    </>
  );
}

export function Laboratory() {
  const { route, go } = useStudio();
  if (route.lab && route.lab !== "all") return <Trial id={route.lab} />;
  const groups = searchLabs(route.q, route.discipline);
  const count = groups.reduce((sum, group) => sum + group.length, 0);
  return (
    <div className="library laboratory">
      <div className="library-head">
        <h1>Extended Models</h1>
        <SearchBox />
      </div>
      <CollectionTabs />
      <div className="lab-bar">
        <h2>Laboratory models</h2>
        <span role="status">
          {groups.length} {groups.length === 1 ? "group" : "groups"} · {count}{" "}
          {count === 1 ? "trial" : "trials"}
        </span>
        <select
          className="btn"
          aria-label="Laboratory category"
          value={route.discipline ?? ""}
          onChange={(event) => go({ ...route, discipline: event.target.value })}
        >
          <option value="">All categories</option>
          {disciplines.map((name) => (
            <option key={name}>{name}</option>
          ))}
        </select>
      </div>
      <p className="lab-note">
        {localSolver
          ? "Set your own inputs, run each experiment from reset and compare the sensor readings with the original trial."
          : "Compare two recorded runs. Use local Studio with RoboPhysics to test your own inputs."}{" "}
        Display fittings are visual only.
      </p>
      {!groups.length && (
        <div className="empty">
          <p>No laboratory models match these filters.</p>
          <Link className="btn" to={{ reuse: "extended", lab: "all" }}>
            Clear search and filters
          </Link>
        </div>
      )}
      <div className="cards grid">
        {groups.map((group) => {
          const lab = group[0];
          return (
            <Link
              key={lab.group}
              className="lab-card"
              to={{ ...route, lab: lab.id }}
            >
              <img
                src={`/laboratory/${lab.id}.jpg`}
                alt=""
                width="640"
                height="400"
                loading="lazy"
              />
              <div>
                <span>
                  {lab.category}
                  {group.length > 1 && " · " + group.length + " trials"}
                </span>
                <h3>{group.length > 1 ? lab.group : lab.title}</h3>
                <p>
                  {group.length > 1
                    ? group.map((item) => item.title).join(" · ")
                    : lab.instruction}
                </p>
              </div>
            </Link>
          );
        })}
      </div>
      <p className="lab-caption">
        Models and previews by RoboGoGoGo contributors ·{" "}
        <a
          className="link-text"
          href="https://creativecommons.org/licenses/by/4.0/"
        >
          CC BY 4.0
        </a>{" "}
        ·{" "}
        <a
          className="link-text"
          href="https://github.com/RoboGoGoGo/RoboPhysics"
        >
          RoboPhysics
        </a>
      </p>
    </div>
  );
}
