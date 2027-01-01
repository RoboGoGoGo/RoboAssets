"use client";
import { useCallback, useEffect, useState } from "react";
import { Bookmark, Github, LoaderCircle, RefreshCw } from "lucide-react";
import {
  createCatalog,
  reuseLabels,
  format,
  href,
  label,
  modelVariety,
  readRoute,
  sectionFor,
  type Catalog,
  type Item,
} from "../src/catalog";
import { loadManifest } from "../src/assets";
import { isExtended } from "../src/modelGroups";
import { prototypeFor } from "../src/prototypes";
import { Equipment } from "../src/equipment";
import { Laboratory } from "../src/laboratory";
import { labById } from "../src/labs";
import { Library } from "../src/library";
import { Detail } from "../src/detail";
import { varietyTitle } from "../src/produce";
import { Compare } from "../src/compare";
import { Downloads } from "../src/downloads";
import {
  Link,
  repository,
  StudioContext,
  useStudio,
  type Navigation,
} from "../src/ui";

const sections = {
  models: "Models",
  environments: "Environments",
  sets: "Sets",
  downloads: "Downloads",
  saved: "Saved",
};
const storageKey = "roboassets.saved";
function Header() {
  const { catalog, route, saved } = useStudio();
  const item = route.id ? catalog.byName.get(route.id) : null;
  const active = isExtended(route)
    ? "extended"
    : route.section === "saved"
      ? "saved"
      : item
        ? sectionFor(item)
        : (route.section ?? "models");
  return (
    <header className="site-header">
      <div className="wrap topbar">
        <Link to={{}} className="brand" aria-label="RoboAssets home">
          <img width="32" height="34" src="/icon.svg" alt="" />
          RoboAssets
        </Link>
        <nav aria-label="Main">
          <Link
            to={{ section: "models" }}
            aria-current={active === "models" ? "page" : undefined}
          >
            {sections.models}
          </Link>
          <Link
            className="extended-link"
            to={{ reuse: "extended" }}
            aria-current={active === "extended" ? "page" : undefined}
          >
            {reuseLabels.extended}
          </Link>
          {(["environments", "sets", "downloads"] as const).map((section) => (
            <Link
              key={section}
              to={{ section }}
              aria-current={active === section ? "page" : undefined}
            >
              {sections[section]}
            </Link>
          ))}
        </nav>
        <div className="utility">
          <Link
            className="saved"
            aria-current={active === "saved" ? "page" : undefined}
            aria-label={saved.size ? "Saved " + format(saved.size) : "Saved"}
            to={{ section: "saved" }}
          >
            <Bookmark size={18} />
            <span>Saved</span> {saved.size > 0 && <b>{format(saved.size)}</b>}
          </Link>
          <span className="divider" />
          <a
            className="icon"
            href={repository}
            title="RoboAssets on GitHub"
            aria-label="RoboAssets on GitHub"
            target="_blank"
            rel="noreferrer"
          >
            <Github size={21} />
          </a>
        </div>
      </div>
    </header>
  );
}
function Footer() {
  const { catalog } = useStudio();
  return (
    <footer className="wrap">
      <span>
        RoboAssets {catalog.version} ·{" "}
        <a href={repository}>RoboGoGoGo contributors</a>
      </span>
      <span>
        <a href="/catalog/LICENSE-CONTENT.txt">Original assets CC BY 4.0</a>
        <a href="/catalog/LICENSE.txt">Code Apache 2.0</a>
        <a href="/catalog/notices.txt">Notices</a>
      </span>
    </footer>
  );
}
function readSaved(catalog: Catalog) {
  try {
    const names = JSON.parse(localStorage.getItem(storageKey) ?? "[]");
    if (Array.isArray(names))
      return new Set<string>(names.filter((name) => catalog.byName.has(name)));
  } catch {
    /* The current tab can still keep a selection in memory. */
  }
  return new Set<string>();
}

function Studio({ catalog }: { catalog: Catalog }) {
  const [route, setRoute] = useState(() => readRoute(window.location.search));
  const [saved, setSaved] = useState(() => readSaved(catalog));
  const [message, notify] = useState("");
  const item = route.id
    ? (catalog.byName.get(route.id) ?? prototypeFor(route.id))
    : undefined;
  useEffect(() => {
    const previous = history.scrollRestoration;
    history.scrollRestoration = "manual";
    function pop(event: PopStateEvent) {
      setRoute(readRoute(window.location.search));
      requestAnimationFrame(() =>
        window.scrollTo(0, event.state?.position ?? 0),
      );
    }
    function sync(event: StorageEvent) {
      if (event.key === storageKey || !event.key) setSaved(readSaved(catalog));
    }
    window.addEventListener("popstate", pop);
    window.addEventListener("storage", sync);
    return () => {
      window.removeEventListener("popstate", pop);
      window.removeEventListener("storage", sync);
      history.scrollRestoration = previous;
    };
  }, [catalog]);
  useEffect(() => {
    const choice = item && modelVariety(item.name, route);
    document.title =
      (route.compare
        ? "Compare sizes"
        : item
          ? choice
            ? varietyTitle(choice)
            : label(item.name)
          : route.equipment
            ? "Kitchen equipment"
            : route.lab
              ? (labById.get(route.lab)?.title ?? "Laboratory models")
              : isExtended(route)
                ? reuseLabels.extended
                : sections[route.section ?? "models"]) + " · RoboAssets";
  }, [item, route]);
  useEffect(() => {
    if (!message) return;
    const timer = setTimeout(() => notify(""), 2800);
    return () => clearTimeout(timer);
  }, [message]);

  const go: Navigation = useCallback((next, mode = "push") => {
    const url = href(next);
    const here = readRoute(window.location.search);
    const scroll = mode === "return" ? (history.state?.origin ?? 0) : 0;
    const origin =
      here.id || here.compare ? (history.state?.origin ?? 0) : window.scrollY;
    if (mode === "replace") {
      history.replaceState({ origin }, "", url);
    } else {
      history.replaceState(
        { origin: history.state?.origin, position: window.scrollY },
        "",
      );
      history.pushState({ origin }, "", url);
      window.requestAnimationFrame(() => {
        window.scrollTo(0, scroll);
        document
          .querySelector<HTMLElement>("main")
          ?.focus({ preventScroll: true });
      });
    }
    setRoute(readRoute(new URL(url, window.location.href).search));
  }, []);
  function toggle(item: Item) {
    const updated = new Set(saved);
    if (!updated.delete(item.name)) updated.add(item.name);
    setSaved(updated);
    try {
      localStorage.setItem(storageKey, JSON.stringify([...updated]));
    } catch {
      notify("Saved in this tab only. Browser storage is unavailable.");
    }
  }
  return (
    <StudioContext.Provider
      value={{ catalog, route, go, saved, toggle, notify }}
    >
      <a href="#content" className="skip">
        Skip to content
      </a>
      <Header />
      <main tabIndex={-1} id="content" className="wrap">
        {route.compare ? (
          <Compare />
        ) : route.id ? (
          item ? (
            <Detail key={item.name} item={item} />
          ) : (
            <div className="empty">
              <h1>Asset not found</h1>
              <p>This ID isn’t in the current catalog.</p>
              <Link to={{}} className="btn primary">
                Browse models
              </Link>
            </div>
          )
        ) : route.equipment ? (
          <Equipment />
        ) : route.lab ? (
          <Laboratory />
        ) : route.section === "downloads" ? (
          <Downloads />
        ) : (
          <Library key={route.section ?? "models"} />
        )}
      </main>
      <Footer />
      <div className="toast" role="status">
        {message}
      </div>
    </StudioContext.Provider>
  );
}
export default function Page() {
  const [catalog, setCatalog] = useState<Catalog>();
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    loadManifest(controller.signal)
      .then((data) => {
        if (!controller.signal.aborted) setCatalog(createCatalog(data));
      })
      .catch(() => {
        if (!controller.signal.aborted) setFailed(true);
      });
    return () => controller.abort();
  }, [attempt]);
  if (catalog) return <Studio catalog={catalog} />;
  return (
    <main className="splash">
      <img src="/icon.svg" width="48" height="50" alt="" />
      <h1>RoboAssets</h1>
      {failed ? (
        <>
          <p>The catalog couldn’t load. Check your connection.</p>
          <button
            className="btn"
            onClick={() => {
              setFailed(false);
              setAttempt(attempt + 1);
            }}
          >
            <RefreshCw size={16} />
            Retry
          </button>
        </>
      ) : (
        <p role="status">
          <LoaderCircle className="spin" size={17} /> Loading asset library…
        </p>
      )}
      <noscript>
        Enable JavaScript to search this library and view models in 3D.
      </noscript>
    </main>
  );
}
