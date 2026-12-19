import {
  createContext,
  useContext,
  useEffect,
  useRef,
  useState,
  type ComponentPropsWithoutRef,
  type ReactNode,
} from "react";
import {
  Bookmark,
  Check,
  Clipboard,
  Download,
  LoaderCircle,
  Link2,
  X,
} from "lucide-react";
import {
  format,
  href,
  itemTitle,
  type Catalog,
  type Item,
  type Route,
} from "./catalog";
import { download } from "./assets";

export const repository = "https://github.com/RoboGoGoGo/RoboAssets";
export type Navigation = (
  route: Route,
  mode?: "push" | "replace" | "return",
) => void;
export const StudioContext = createContext<{
  catalog: Catalog;
  route: Route;
  go: Navigation;
  saved: ReadonlySet<string>;
  toggle: (item: Item) => void;
  notify: (message: string) => void;
} | null>(null);
export function useStudio() {
  const studio = useContext(StudioContext);
  if (!studio) throw Error("Studio provider missing");
  return studio;
}
type LinkProps = Omit<ComponentPropsWithoutRef<"a">, "href"> & {
  to: Route;
  mode?: Parameters<Navigation>[1];
};
export function Link({ to, mode, onClick, ...props }: LinkProps) {
  const { go } = useStudio();
  return (
    <a
      {...props}
      href={href(to)}
      onClick={(event) => {
        onClick?.(event);
        if (
          event.defaultPrevented ||
          event.button !== 0 ||
          event.ctrlKey ||
          event.metaKey ||
          event.shiftKey ||
          event.altKey
        )
          return;
        event.preventDefault();
        go(to, mode);
      }}
    />
  );
}
export function Save({
  item,
  compact = false,
}: {
  item: Item;
  compact?: boolean;
}) {
  const { toggle, saved } = useStudio();
  const active = saved.has(item.name);
  const title = (active ? "Unsave " : "Save ") + itemTitle(item);
  return (
    <button
      className={compact ? "icon save compact" : "btn save"}
      type="button"
      aria-pressed={active}
      aria-label={
        active && !compact
          ? "Saved " + itemTitle(item) + ". Remove from saved"
          : title
      }
      title={title}
      onClick={() => toggle(item)}
    >
      <Bookmark size={18} fill={active ? "currentColor" : "none"} />
      {!compact && (active ? "Saved" : "Save")}
    </button>
  );
}

export function Copy({
  value,
  children,
  share = false,
  title,
}: {
  value: string;
  children?: ReactNode;
  share?: boolean;
  title: string;
}) {
  const { notify } = useStudio();
  const [copied, setCopied] = useState(false);
  useEffect(() => {
    if (!copied) return;
    const timer = setTimeout(() => setCopied(false), 1600);
    return () => clearTimeout(timer);
  }, [copied]);
  async function copy() {
    const text = share ? new URL(value, window.location.origin).href : value;
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      notify(share ? "Link copied" : "Copied to clipboard");
    } catch {
      window.prompt(title, text);
    }
  }
  const Icon = copied ? Check : share ? Link2 : Clipboard;
  return (
    <button
      type="button"
      className={children ? "btn copy" : "icon copy"}
      title={title}
      aria-label={title}
      onClick={copy}
    >
      <Icon size={children ? 18 : 15} />
      {children}
    </button>
  );
}

export function ExportPack({
  items,
  name,
  children,
}: {
  items: Item[];
  name: string;
  children: ReactNode;
}) {
  const { catalog, notify } = useStudio();
  const [status, setStatus] = useState("");
  const pending = useRef<AbortController | null>(null);
  useEffect(() => () => pending.current?.abort(), [name]);
  async function start() {
    if (pending.current) {
      pending.current.abort();
      return;
    }
    const controller = new AbortController();
    pending.current = controller;
    setStatus("Preparing ZIP…");
    try {
      const { collect } = await import("./pack");
      const zip = await collect(catalog, items, controller.signal, (i, total) =>
        setStatus(`${format(i)} / ${format(total)} · Cancel`),
      );
      download(zip, name + ".zip");
    } catch {
      if (!controller.signal.aborted)
        notify("Couldn’t create the ZIP. Check your connection and retry.");
      controller.abort();
    } finally {
      pending.current = null;
      setStatus("");
    }
  }
  return (
    <button
      className="btn pack"
      type="button"
      onClick={start}
      disabled={!items.length && !status}
    >
      {status ? (
        <>
          <LoaderCircle className="spin" size={17} />
          {status}
        </>
      ) : (
        <>
          <Download size={17} />
          {children}
        </>
      )}
    </button>
  );
}
export function Dialog({
  label,
  children,
  close,
}: {
  label: string;
  children: ReactNode;
  close: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current!;
    dialog.showModal();
    return () => dialog.close();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-label={label}
      onCancel={close}
      onClick={(e) => {
        if (e.target === e.currentTarget) close();
      }}
    >
      <div className="dialog-inner">
        <div className="dialog-head">
          <h2>{label}</h2>
          <button
            type="button"
            className="icon"
            onClick={close}
            aria-label="Close"
          >
            <X size={20} />
          </button>
        </div>
        {children}
      </div>
    </dialog>
  );
}
