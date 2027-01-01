"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { ArrowLeft, Download, RotateCcw, Shuffle } from "lucide-react";
import {
  arrangePlan,
  decodeKitchen,
  galleryKeys,
  kitchenLabel as label,
  recipeFor,
  readKitchen,
  type Library,
  type Recipe,
} from "./kitchen";
import { pins, produceSlots, slotParams } from "./produce";
import { VariantPanel } from "./VariantPanel";
import {
  editParams,
  readEdit,
  readSettings,
  replaceStock,
  resolvedEdit,
  restock,
  savedRecipe,
  settingsParams,
  variantSlots,
  type KitchenEdit,
} from "./kitchenVariants";
import { stockRoom, swapParams, behindDoors } from "./kitchenItems";
import { ItemPanel } from "./ItemPanel";
import { kitchenDevices, pansOnHob } from "./kitchenDevices";
import { useKitchenDevice } from "./KitchenDevicePanel";
import { kitchenView } from "./kitchenView";
import "../app/kitchens/kitchens.css";
import { CameraPanel } from "./CameraPanel";
import { reachFrames, type Observer } from "./observation";

function Designer({ lib, home }: { lib: Library; home: boolean }) {
  const kind = home ? "residential" : "kitchen";
  const fields: Record<string, string> | null = home
    ? {
        fronts: "Furniture",
        uppers: "Walls",
        floor: "Floor",
        hardware: "Metalwork",
      }
    : null;

  const [gallery] = useState(() => {
    const params = new URLSearchParams(location.search);
    return Object.fromEntries(
      galleryKeys.flatMap((key) =>
        params.has(key) ? [[key, params.get(key)!]] : [],
      ),
    );
  });
  const [focus, setFocus] = useState(() =>
    new URLSearchParams(location.search).get("focus"),
  );
  const pendingFocus = useRef(focus);
  const [settings, setSettings] = useState(() =>
    readSettings(new URLSearchParams(location.search)),
  );
  const [selection, change] = useState<KitchenEdit>(() => {
    const params = new URLSearchParams(location.search);
    const initial = readKitchen(lib, params);
    return home ? initial : readEdit(initial, params);
  });
  const catalog = useMemo(
    () => Object.values(lib.models).find((m) => m.catalog)?.catalog,
    [lib],
  );
  const {
    seed,
    template,
    size,
    finishes,
    stock,
    placement,
    household,
    density,
    robot,
  } = selection;
  const plan = lib.plans.find(
    (p) => p.template === template && p.size === size,
  )!;
  // Independent items and their skins can change without rebuilding moving fixtures.
  const layout = useMemo(
    () =>
      arrangePlan(plan, {
        seed,
        template,
        size,
        finishes,
        stock,
        placement,
        household,
        density,
        robot,
      }),
    [
      plan,
      seed,
      template,
      size,
      finishes,
      stock,
      placement,
      household,
      density,
      robot,
    ],
  );
  const { arranged, recipe, slots, items } = useMemo(() => {
    const stock = home
      ? { plan: layout, items: [], swaps: {} }
      : stockRoom(lib, layout, selection.swaps);
    const slots = home ? [] : produceSlots(lib, stock.plan, selection);
    const produce = pins(slots);
    const arranged = {
      ...stock.plan,
      rows: stock.plan.rows.map((row) =>
        Object.hasOwn(produce, row.name)
          ? { ...row, specimen: produce[row.name] }
          : row,
      ),
    };
    return {
      arranged,
      recipe: home ? selection : resolvedEdit(selection, stock.swaps, produce),
      items: stock.items,
      slots,
    };
  }, [home, lib, layout, selection]);
  const [observer, setObserver] = useState<Observer>();
  const [stage, setStage] = useState("Parked");
  // The saved Panda approach is calibrated to the two sides of the original cup.
  const mug = recipe.swaps?.cortado_mug ?? "cortado_mug";
  const hasRoute =
    !!recipe.robot &&
    (home || (recipe.robot === "mobile_panda" && mug === "cortado_mug"));
  const [roof, setRoof] = useState(false);
  const [path, setPath] = useState(false);
  const [storage, setStorage] = useState(false);
  const canvas = useRef<HTMLCanvasElement>(null);
  const view = useRef<ReturnType<typeof kitchenView> | null>(null);
  const [actions, setActions] = useState<string[]>([]);
  const [cooking, setCooking] = useState<Record<string, number>>({});
  const adjust = (key: string, value: number) =>
    setCooking((prev) => ({ ...prev, [key]: value }));
  const [action, select] = useState("");
  const [amount, setAmount] = useState(0);
  const devices = useMemo(
    () => (home ? {} : kitchenDevices(lib, layout)),
    [lib, home, layout],
  );
  const oven = useKitchenDevice(devices.oven, action, amount);
  const sink = useKitchenDevice(devices.sink, action, amount);
  const [inspectWash, focusWash] = useState(false);
  const washer = useKitchenDevice(
    devices.dishwasher,
    action,
    amount,
    () => {
      focusWash(true);
      view.current?.inspectDishwasher();
      canvas.current?.scrollIntoView({ block: "start" });
    },
    devices.rackStock,
  );
  const pans = useMemo(() => pansOnHob(lib, layout), [lib, layout]);
  const fridge = useKitchenDevice(devices.cold, action, amount);
  const station = useKitchenDevice(devices.counter, action, amount, () => {
    focusWash(false);
    view.current?.inspectMachine();
    canvas.current?.scrollIntoView({ block: "start" });
  });
  // The scene lives across renders. Mesh drags and sliders use the same
  // current dial state, including the other tap when adjusting a mix.
  const dials = useRef<Record<string, (value: number) => void>>({});
  useEffect(() => {
    dials.current = {
      ...washer?.dials,
      ...station?.dials,
      ...sink?.dials,
      ...oven?.dials,
    };
  });
  const [notice, message] = useState("Loading 3D preview…");
  const [failure, setFailure] = useState<{
    detail: string;
    edit: KitchenEdit;
  }>();
  const ready = !notice && !!observer;
  const variants = useMemo(() => variantSlots(items, slots), [items, slots]);
  const selectable = useRef(new Set<string>());
  const [quickItem, setQuickItem] = useState<string | null>(null);
  const [quickHost, setQuickHost] = useState<HTMLDivElement | null>(null);
  useEffect(() => {
    selectable.current = new Set(ready ? variants.map((s) => s.name) : []);
  }, [variants, ready]);
  useEffect(() => setQuickItem(null), [layout]);
  const loaded = useRef<
    { layout: typeof layout; recipe: KitchenEdit } | undefined
  >(undefined);
  useEffect(() => {
    try {
      view.current = kitchenView(
        canvas.current!,
        (key, value) => {
          if (dials.current[key]) return dials.current[key](value);
          if (view.current?.isCooking(key)) {
            adjust(key, value);
            return;
          }
          select(key);
          setAmount(value);
          setStorage(false);
        },
        (name) => {
          if (!selectable.current.has(name)) return;
          return () => {
            if (!selectable.current.has(name)) return;
            setSettings((s) => ({ ...s, slot: name }));
            setQuickItem(name);
            setFocus((old) => (old === name ? name : null));
          };
        },
      );
    } catch {
      message(
        "WebGL 2 is unavailable. You can still save and build this layout in Python.",
      );
    }
    return () => {
      loaded.current = undefined;
      view.current?.dispose();
      view.current = null;
    };
  }, []);
  const roomQuery = useMemo(
    () =>
      new URLSearchParams({
        seed: String(seed),
        template,
        size,
        stock: recipe.stock,
        density: recipe.density,
        household: String(recipe.household),
        placement: String(recipe.placement),
        ...finishes,
        ...slotParams(recipe.produce ?? {}),
        ...(!home && editParams(recipe)),
        ...(!home && settingsParams(settings)),
        ...swapParams(recipe.swaps),
        ...(recipe.robot ? { robot: recipe.robot } : {}),
        ...gallery,
      }).toString(),
    [seed, template, size, finishes, recipe, gallery, home, settings],
  );
  useEffect(() => {
    const query = new URLSearchParams(roomQuery);
    if (focus && [...slots, ...items].some((row) => row.name === focus))
      query.set("focus", focus);
    history.replaceState(history.state, "", "?" + query);
  }, [roomQuery, focus, slots, items]);
  useEffect(() => {
    if (!view.current) return;
    let done = false;
    const previous = loaded.current;
    if (previous?.layout === layout) {
      // A failed download restores the last displayed recipe, including
      // its URL and export. Its geometry is still live, so skip reloading.
      if (selection === previous.recipe) return;
      setFailure(undefined);
      const itemChange =
        JSON.stringify(recipe.swaps) !== JSON.stringify(previous.recipe.swaps);
      message(itemChange ? "Changing item…" : "Updating produce…");
      view.current
        .changeItems(lib, arranged)
        .then((next) => {
          if (done || !next) return;
          loaded.current = { layout, recipe };
          if (!hasRoute) {
            setStage("Parked");
            setPath(false);
          }
          setObserver(next);
          message("");
        })
        .catch(() => {
          if (done) return;
          change(previous.recipe);
          message("");
          setFailure({
            edit: selection,
            detail: itemChange
              ? "Could not load that item. Kept the previous selection."
              : "Could not load the new produce. Kept the previous selection.",
          });
        });
      return () => {
        done = true;
      };
    }
    loaded.current = undefined;
    setActions([]);
    setCooking({});
    setObserver(undefined);
    setStage("Parked");
    setPath(false);
    setAmount(0);
    setFailure(undefined);
    message("Loading 3D preview…");
    view.current
      .show(lib, arranged, finishes)
      .then((room) => {
        if (done || !room) return;
        loaded.current = { layout, recipe };
        const keys = room.actions.filter((k) => !(k in dials.current));
        setCooking(Object.fromEntries(room.cooking.map((key) => [key, 0])));
        setActions(keys);
        setObserver(view.current?.observe());
        select(keys.find((k) => k.startsWith("refrigerator")) ?? keys[0]);
        message("");
        const slot = pendingFocus.current;
        pendingFocus.current = null;
        if (slot && [...slots, ...items].some((s) => s.name === slot))
          inspectItem(slot);
      })
      .catch(() => {
        if (done) return;
        message("");
        setFailure({
          detail: "Could not load the 3D preview.",
          edit: selection,
        });
      });
    return () => {
      done = true;
    };
  }, [
    lib,
    selection,
    recipe,
    layout,
    arranged,
    hasRoute,
    seed,
    template,
    size,
    finishes,
    gallery,
  ]);
  const placed = sink?.water?.placed;
  useEffect(() => {
    if (placed) {
      focusWash(false);
      canvas.current?.scrollIntoView({ block: "start" });
    }
  }, [placed]);
  useEffect(() => view.current?.reach(stage), [stage, observer]);
  useEffect(
    () =>
      view.current?.pose(
        action,
        amount,
        {
          ...cooking,
          ...station?.levels,
          ...oven?.levels,
          ...sink?.levels,
          ...washer?.levels,
        },
        sink?.water,
        washer?.wash,
      ),
    [
      action,
      amount,
      cooking,
      station?.levels,
      oven?.levels,
      sink?.levels,
      sink?.water,
      washer?.levels,
      washer?.wash,
    ],
  );
  useEffect(
    () => view.current?.layers(roof, path, storage),
    [roof, path, storage],
  );
  const [find, setFind] = useState<{ name: string; owner?: string }>();
  // Measure after pose and layer effects. On a deep link a drawer or rack
  // can still be closed at the first animation frame after loading.
  useEffect(() => {
    if (!find) return;
    view.current?.inspectItem(find.name, find.owner);
    canvas.current?.scrollIntoView({ block: "nearest" });
  }, [find]);
  function inspectItem(name: string) {
    setFocus(name);
    setQuickItem(name);
    setSettings((previous) => ({ ...previous, slot: name }));
    const row = arranged.rows.find((r) => r.name === name);
    const item = items.find((s) => s.name === name);
    const carrier = item?.carrier;
    const cutaway = !carrier && !!row && !name.startsWith("wash_");
    if (carrier) {
      const key = carrier.join(" / ");
      if (dials.current[key]) dials.current[key](1);
      else {
        select(key);
        setAmount(1);
      }
    }
    // Find hidden stock through the doors. Keep the carpentry intact when the
    // requested item is already on an exposed countertop or cutting board.
    const inside = item?.support
      ? behindDoors(item)
      : cutaway && !!row && (row.center[2] < 0.88 || row.center[2] > 1.08);
    if (carrier || inside) {
      setStorage(inside);
    }
    const owner = item?.support?.[0];
    setFind({ name, owner: inside || owner === "oven" ? owner : undefined });
  }
  function randomize() {
    const index = lib.plans.indexOf(plan);
    const step =
      index < lib.original ? lib.original : lib.plans.length - lib.original;
    const seed =
      plan.seed +
      step * Math.floor(Math.random() * (lib.count / lib.plans.length));
    change({ ...recipe, seed, finishes: recipeFor(lib, seed).finishes });
  }
  function shuffleLayout() {
    const { template, size } =
      lib.plans[Math.floor(Math.random() * lib.plans.length)];
    change({ ...recipe, template, size });
  }
  function save(value: Recipe) {
    const link = document.createElement("a");
    const saved = home
      ? {
          seed,
          robot: value.robot,
          template,
          size,
          household: value.household,
          density: value.density,
          finishes,
        }
      : value;
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(saved, null, 2)], { type: "application/json" }),
    );
    link.href = url;
    link.download = kind + "_" + value.seed + ".json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  return (
    <main className="kitchen-designer">
      <a
        className="back"
        href={
          "/?" + new URLSearchParams({ section: "environments", ...gallery })
        }
      >
        <ArrowLeft size={16} />
        Environments
      </a>
      <header>
        <h1>{home ? "Residential rooms" : "Kitchen designer"}</h1>
        <a className="btn" href={home ? "/kitchens/" : "/homes/"}>
          {home ? "Kitchen designer" : "Residential rooms"}
        </a>
        <button
          className="btn"
          onClick={() =>
            change(recipeFor(lib, Math.floor(Math.random() * lib.count)))
          }
        >
          <Shuffle size={16} /> Random {home ? "room" : "kitchen"}
        </button>
        <button
          className="btn primary"
          onClick={() => save(savedRecipe(recipe))}
        >
          <Download size={16} />
          Save recipe
        </button>
      </header>
      <div className="kitchen-work">
        <section aria-label="Room preview">
          <div className="kitchen-stage">
            <canvas
              ref={canvas}
              aria-label={
                home
                  ? "3D room. Tap or drag a fixture to move it. Drag elsewhere to orbit and scroll to zoom."
                  : "3D kitchen. Tap an object to see variants. Tap or drag a fixture to move it. Drag elsewhere to orbit and scroll to zoom."
              }
            />
            <button
              className="btn"
              onClick={() => {
                setFocus(null);
                setQuickItem(null);
                view.current?.fit();
              }}
            >
              <RotateCcw size={15} />
              Fit view
            </button>
            {notice && <span role="status">{notice}</span>}
          </div>
          {failure && (
            <div role="alert" className="kitchen-retry">
              {failure.detail}
              <button
                className="btn"
                onClick={() => change({ ...failure.edit })}
              >
                Retry
              </button>
            </div>
          )}
          {!home && <div ref={setQuickHost} />}
          {observer && (
            <p className="scene-help">
              {!home && "Tap a supported item to choose its variant. "}
              Tap a door or drawer to open or close it. Drag a fixture to adjust
              it, or drag elsewhere to orbit.
            </p>
          )}
          {actions.length > 0 && inspectWash && washer?.panel}
          {actions.length > 0 &&
            devices.counter?.id === "espresso_machine" &&
            station?.panel}
          {actions.length > 0 && sink?.panel}
          {actions.length > 0 && !inspectWash && washer?.panel}
          <div className="kitchen-info">
            <strong>
              {label(template)} · {label(size)}
            </strong>{" "}
            {arranged.rows.length} objects · {Math.round(plan.aisle * 1000)} mm{" "}
            {home ? "entry aisle" : "nominal work aisle"}
          </div>
          <div className="kitchen-fields">
            <label>
              Add robot
              <select
                value={recipe.robot ?? ""}
                onChange={(e) =>
                  change({ ...recipe, robot: e.target.value || undefined })
                }
              >
                <option value="">No robot</option>
                {Object.keys(plan.robots).map((id) => (
                  <option key={id} value={id}>
                    {id === "mobile_panda" ? "Mobile Panda" : label(id)}
                  </option>
                ))}
              </select>
            </label>
            {recipe.robot && (
              <button
                className="btn"
                onClick={() => change({ ...recipe, robot: undefined })}
              >
                Remove robot
              </button>
            )}
            {!home && (
              <button
                className="btn"
                aria-pressed={storage}
                onClick={() => {
                  setAmount(0);
                  setStorage(!storage);
                }}
              >
                {storage ? "Restore doors" : "Show cabinet and fridge contents"}
              </button>
            )}
            {hasRoute && (
              <button
                className="btn"
                aria-pressed={path}
                onClick={() => setPath(!path)}
              >
                {path ? "Hide" : "Show"} {home ? "entry route" : "route to mug"}
              </button>
            )}
            <button
              className="btn"
              aria-pressed={roof}
              onClick={() => setRoof(!roof)}
            >
              {roof ? "Hide" : "Show"} ceiling
            </button>
          </div>
          {actions.length > 0 && (
            <div className="kitchen-fields">
              <label>
                Fixture
                <select
                  value={action}
                  onChange={(e) => {
                    setStorage(false);
                    select(e.target.value);
                    setAmount(0);
                  }}
                >
                  {actions.map((k) => (
                    <option key={k} value={k}>
                      {label(k)}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Travel · {Math.round(amount * 100)}%
                <input
                  type="range"
                  min={0}
                  max={1}
                  step={0.01}
                  value={amount}
                  onChange={(e) => {
                    setStorage(false);
                    setAmount(Number(e.target.value));
                  }}
                />
              </label>
              <button className="btn" onClick={() => setAmount(0)}>
                Reset fixture
              </button>
            </div>
          )}
          {actions.length > 0 &&
            devices.counter?.id !== "espresso_machine" &&
            station?.panel}
          {actions.length > 0 && fridge?.panel}
          {actions.length > 0 && oven?.panel}
          {Object.keys(cooking).length > 0 && (
            <div className="kitchen-fields" role="group" aria-label="Stovetop">
              {Object.entries(cooking).map(([key, level]) =>
                key.endsWith(" / lift_lid") ? (
                  <button
                    key={key}
                    className="btn"
                    onClick={() => adjust(key, level > 0 ? 0 : 1)}
                  >
                    {level > 0 ? "Replace lid" : "Lift lid"}
                  </button>
                ) : (
                  <label key={key}>
                    {label(key.split(" / ")[1])} ·{" "}
                    {level ? Math.round(level * 100) + "%" : "Off"}
                    {" · "}
                    {pans[key.split(" / ")[1]] ? "Pan" : "Empty"}
                    <input
                      type="range"
                      min={0}
                      max={1}
                      step={0.01}
                      value={level}
                      onChange={(e) => adjust(key, Number(e.target.value))}
                    />
                  </label>
                ),
              )}
              <button
                className="btn"
                onClick={() =>
                  setCooking(
                    Object.fromEntries(
                      Object.keys(cooking).map((key) => [key, 0]),
                    ),
                  )
                }
              >
                Reset stove
              </button>
            </div>
          )}
          {!home && recipe.robot === "mobile_panda" && !hasRoute && (
            <p className="scene-help">
              The preset Panda poses fit the Cortado mug.
              <button
                className="btn"
                onClick={() => {
                  change(replaceStock(recipe, { cortado_mug: undefined }));
                }}
              >
                Restore Cortado mug
              </button>
            </p>
          )}
          {!home && hasRoute && (
            <div className="kitchen-fields">
              <label>
                Panda pose
                <select
                  value={stage}
                  onChange={(e) => setStage(e.target.value)}
                >
                  {reachFrames.map((k) => (
                    <option key={k}>{k}</option>
                  ))}
                </select>
              </label>
              <button className="btn" onClick={() => setStage("Parked")}>
                Park robot
              </button>
            </div>
          )}
          <CameraPanel
            observer={observer}
            revision={JSON.stringify([
              action,
              amount,
              cooking,
              station?.levels,
              oven?.levels,
              sink?.levels,
              sink?.water,
              washer?.levels,
              washer?.wash,
              stage,
              storage,
              roof,
            ])}
            context={{
              recipe: savedRecipe(recipe),
              stage,
              action,
              amount,
              cooking,
              station: station?.levels,
              oven: oven?.levels,
              sink: sink?.levels,
              water: sink?.water,
              storage,
              roof,
            }}
          />
        </section>
        <aside>
          <form
            key={seed}
            onSubmit={(e) => {
              e.preventDefault();
              change(
                recipeFor(
                  lib,
                  Number(new FormData(e.currentTarget).get("seed")),
                ),
              );
            }}
          >
            <label>
              Seed · 0–{lib.count - 1}
              <input
                name="seed"
                type="number"
                required
                min="0"
                max={lib.count - 1}
                defaultValue={seed}
              />
            </label>
            <button className="btn">Load seed</button>
          </form>
          <header>
            <h2>Floor plan</h2>
            <button className="btn" onClick={shuffleLayout}>
              <Shuffle size={15} /> Shuffle layout
            </button>
          </header>
          <div className="kitchen-fields">
            {(["template", "size"] as const).map((field) => (
              <label key={field}>
                {label(field)}
                <select
                  value={recipe[field]}
                  onChange={(e) =>
                    change({ ...recipe, [field]: e.target.value })
                  }
                >
                  {Array.from(new Set(lib.plans.map((p) => p[field]))).map(
                    (k) => (
                      <option key={k} value={k}>
                        {label(k)}
                      </option>
                    ),
                  )}
                </select>
              </label>
            ))}
          </div>
          <header>
            <h2>Objects</h2>
            <button
              className="btn"
              onClick={() =>
                change({
                  ...restock(recipe),
                  household:
                    (recipe.household +
                      1 +
                      Math.floor(Math.random() * (lib.households - 1))) %
                    lib.households,
                })
              }
            >
              <Shuffle size={15} /> Shuffle inventory
            </button>
          </header>
          <div className="kitchen-fields">
            <label>
              Household
              <select
                value={recipe.household}
                onChange={(e) =>
                  change({
                    ...restock(recipe),
                    household: Number(e.target.value),
                  })
                }
              >
                {Array.from({ length: lib.households }, (_, i) => (
                  <option key={i} value={i}>
                    {i + 1}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Stock level
              <select
                value={recipe.density}
                onChange={(e) => change({ ...recipe, density: e.target.value })}
              >
                {lib.densities.map((k) => (
                  <option key={k} value={k}>
                    {label(k)}
                  </option>
                ))}
              </select>
            </label>
          </div>
          {!home && (
            <>
              {" "}
              <div className="kitchen-fields">
                <label>
                  Counter setup
                  <select
                    value={recipe.stock}
                    onChange={(e) =>
                      change({ ...recipe, stock: e.target.value })
                    }
                  >
                    {Object.keys(plan.stocks).map((k) => (
                      <option key={k} value={k}>
                        {label(k)}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Placement
                  <select
                    value={recipe.placement}
                    onChange={(e) =>
                      change({ ...recipe, placement: Number(e.target.value) })
                    }
                  >
                    {plan.positions.map((_, i) => (
                      <option key={i} value={i}>
                        {i + 1}
                      </option>
                    ))}
                  </select>
                </label>
              </div>
              <div className="kitchen-fields">
                <button
                  className="btn"
                  onClick={() => {
                    const keys = Object.keys(plan.stocks).filter(
                      (k) => k !== recipe.stock,
                    );
                    change({
                      ...recipe,
                      stock: keys[Math.floor(Math.random() * keys.length)],
                    });
                  }}
                >
                  <Shuffle size={15} /> Shuffle setup
                </button>
                <button
                  className="btn"
                  onClick={() =>
                    change({
                      ...recipe,
                      placement:
                        (recipe.placement +
                          1 +
                          Math.floor(
                            Math.random() * (plan.positions.length - 1),
                          )) %
                        plan.positions.length,
                    })
                  }
                >
                  <Shuffle size={15} /> Move objects
                </button>
              </div>
            </>
          )}{" "}
          {!!items.length && (
            <ItemPanel
              initialSlot={focus}
              items={items}
              recipe={recipe}
              inspect={inspectItem}
              busy={!ready}
              change={change}
            />
          )}
          {!home && (
            <VariantPanel
              rows={variants}
              quickHost={quickItem === settings.slot ? quickHost : null}
              dismiss={() => setQuickItem(null)}
              settings={settings}
              update={setSettings}
              catalog={catalog}
              query={roomQuery}
              recipe={recipe}
              ready={ready}
              inspect={inspectItem}
              change={change}
            />
          )}
          <header>
            <h2>Materials</h2>
            <button className="btn" onClick={randomize}>
              <Shuffle size={15} />
              Shuffle finishes
            </button>
          </header>
          {Object.entries(lib.finishes).map(([role, options]) => (
            <label key={role} className="kitchen-choice">
              <span>{fields?.[role] ?? label(role)}</span>
              <span
                style={{
                  backgroundColor:
                    "rgb(" + options[finishes[role]].rgb.join(",") + ")",
                }}
              />
              <select
                value={finishes[role]}
                onChange={(e) =>
                  change({
                    ...recipe,
                    finishes: { ...finishes, [role]: e.target.value },
                  })
                }
              >
                {Object.keys(options).map((k) => (
                  <option key={k} value={k}>
                    {label(k)}
                  </option>
                ))}
              </select>
            </label>
          ))}
          <details>
            <summary>Build in Python</summary>
            <p>
              Save the recipe first. This creates a native layout with the
              fixtures at rest.
            </p>
            <pre>
              {'import json, roboassets as ra\nwith open("' +
                kind +
                "_" +
                seed +
                '.json") as f:\n    room = ra.' +
                kind +
                '(**json.load(f))\nra.save_layout("room.zip", "' +
                kind +
                (home
                  ? '", room.places)'
                  : '", ra.cooking_setup(room.places))')}
            </pre>
          </details>
        </aside>
      </div>
      {home && (
        <>
          <h2>Residential plans</h2>
          <div className="home-plans">
            {lib.plans.map((p, i) => (
              <button
                key={i}
                aria-pressed={p === plan}
                onClick={() => {
                  change(recipeFor(lib, i));
                  canvas.current?.scrollIntoView({ block: "center" });
                }}
              >
                <img
                  src={"/home-previews/" + i + ".webp"}
                  width="432"
                  height="288"
                  loading="lazy"
                  alt=""
                />
                {label(p.template)} · {label(p.size)}
              </button>
            ))}
          </div>
        </>
      )}
    </main>
  );
}
export function RoomDesigner({ home }: { home: boolean }) {
  const [lib, load] = useState<Library>();
  const [failed, fail] = useState(false);
  useEffect(() => {
    const cancel = new AbortController();
    fetch(home ? "/homes.zip" : "/kitchens.zip", {
      signal: cancel.signal,
      cache: "no-cache",
    })
      .then((response) => response.arrayBuffer())
      .then((bytes) => load(decodeKitchen(new Uint8Array(bytes))))
      .catch(() => {
        if (!cancel.signal.aborted) fail(true);
      });
    return () => cancel.abort();
  }, [home]);
  return lib ? (
    <Designer lib={lib} home={home} />
  ) : (
    <main className="kitchen-designer" role="status">
      {failed
        ? "Could not load layouts. Refresh to try again."
        : "Loading layouts…"}
    </main>
  );
}
