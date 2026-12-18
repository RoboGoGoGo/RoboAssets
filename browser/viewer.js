import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { unzlibSync } from "fflate";
import { unpack } from "./unpack.mjs";
import {
  defaultWidth,
  indexDesigns,
  matchingWidth,
  widthCode,
  widthRequest,
} from "./designs.ts";

const $ = (id) => document.getElementById(id);
const bytes = (src) => Uint8Array.from(atob(src), (ch) => ch.charCodeAt(0));
const label = (s) =>
  s
    .replaceAll("_", " ")
    .replace(/(\d+)mm$/, "$1 mm")
    .replace(/^./, (ch) => ch.toUpperCase())
    .replace(/^Rg mobile duo$/, "RG Mobile Duo")
    .replace(/\b(rov|scara|cnc|pcb|usb|led)\b/gi, (term) => term.toUpperCase())
    .replace(
      /^Tripod [ab]$/,
      (term) => term.slice(0, -1) + term.at(-1).toUpperCase(),
    );
const robots = JSON.parse($("robots").textContent);
$("robots").remove();
const { items, buffers } = JSON.parse($("data").textContent);
$("data").remove();
const inflate = (value) => unzlibSync(bytes(value));
const glb = ({ file, shared }) =>
  unpack(inflate(file), shared, (index) => inflate(buffers[index]));
const byName = new Map(items.map((r) => [r.name, r]));
const models = items.filter((r) => r.kind === "Models");
const { designs, widths } = indexDesigns(items);
for (const r of items) {
  if (robots[r.name]) r.motion = "articulated";
  r.terms = [
    r.name,
    r.family,
    r.environment,
    r.motion,
    r.behavior,
    ...(r.codes || []),
    r.family?.endsWith("_fleet") ? "truck" : "",
    r.family === "robot_arms" ? "roboarms robotarms robotic arms" : "",
    r.name === "robot_dog" ? "robodog quadruped" : "",
    r.name === "rg_mobile_duo" ? "wheeled dual arms" : "",
    [
      "mobile_manipulators",
      "delivery_robots",
      "warehouse_robots",
      "cleaning_robots",
      "service_robots",
    ].includes(r.family)
      ? "wheeled mobile robot on wheels"
      : "",
    r.description,
    ...(r.robots || []).map((id) => byName.get(id).family),
    ...(r.parts || []),
    ...(r.components || []),
    ...(r.interactions || []),
    ...(r.materials || []),
    ...(r.mechanisms || []),
    r.motion === "free" ? "movable" : "",
  ]
    .join(" ")
    .replaceAll("_", " ")
    .toLowerCase();
}
const families = Array.from(new Set(models.map((r) => r.family))).sort();
$("total").textContent =
  designs.filter((r) => r.kind === "Models").length.toLocaleString("en-US") +
  " designs · " +
  families.length +
  " families";
$("family").add(new Option("All families", ""));
for (const family of families)
  $("family").add(new Option(label(family), family));
$("about").onclick = () => document.querySelector("dialog").showModal();
$("close").onclick = () => document.querySelector("dialog").close();

let previous,
  current,
  kind = "All",
  matches = [],
  shown = 0;
const stage = $("stage");
const floor = new T.Mesh(
  new T.PlaneGeometry(20, 20),
  new T.ShadowMaterial({ opacity: 0.16 }),
);
const scene = new T.Scene(),
  camera = new T.PerspectiveCamera(34, 1, 0.001, 100);
const loader = new GLTFLoader();
let renderer,
  controls,
  grid,
  object,
  radius,
  revision = 0;
const draw = () => {
  if (renderer) renderer.render(scene, camera);
};
function fit() {
  if (!object || !stage.clientWidth || !stage.clientHeight) return;
  const elevation = current.parts?.length ? 0.78 : 0.53;
  const margin = stage.clientHeight < 380 ? 1.1 : 1.04;
  const halfAngle = (camera.fov * Math.PI) / 360;
  const angle = Math.min(
    halfAngle,
    Math.atan(Math.tan(halfAngle) * camera.aspect),
  );
  const distance = (margin * radius) / Math.sin(angle);
  camera.position.set(0.48, elevation, 1).normalize().multiplyScalar(distance);
  camera.near = radius / 200;
  camera.far = distance + radius * 80;
  camera.updateProjectionMatrix();
  controls.target.set(0, 0, 0);
  controls.minDistance = radius * 0.1;
  controls.maxDistance = distance * 6;
  controls.update();
  draw();
}
try {
  renderer = new T.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(2, devicePixelRatio));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;
  stage.append(renderer.domElement);
  controls = new OrbitControls(camera, renderer.domElement);
  controls.addEventListener("change", draw);
  const room = new RoomEnvironment();
  const pmrem = new T.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(room, 0.04).texture;
  room.dispose();
  pmrem.dispose();
  scene.environmentIntensity = 0.5;
  const light = new T.DirectionalLight(0xfff5e5, 1.75);
  light.position.set(-3, 6, 3);
  light.castShadow = true;
  light.shadow.mapSize.set(1024, 1024);
  Object.assign(light.shadow.camera, {
    near: 0.01,
    far: 18,
    left: -2,
    right: 2,
    top: 2,
    bottom: -2,
  });
  light.shadow.normalBias = 0.003;
  light.shadow.camera.updateProjectionMatrix();
  scene.add(light, new T.HemisphereLight(0xf5fbff, 0xefe9dc, 0.5));
  grid = new T.GridHelper(5, 30, 0x879993, 0xaabcb6);
  grid.visible = false;
  grid.material.transparent = true;
  grid.material.opacity = 0.55;
  scene.add(grid);

  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);
  new ResizeObserver(() => {
    if (!stage.clientHeight) return;
    camera.aspect = stage.clientWidth / stage.clientHeight;
    renderer.setSize(stage.clientWidth, stage.clientHeight, false);
    fit();
  }).observe(stage);
  $("reset").onclick = fit;
  $("grid").onclick = () => {
    grid.visible = !grid.visible;
    $("grid").setAttribute("aria-pressed", grid.visible);
    draw();
  };
} catch {
  renderer = null;
  $("error").textContent =
    "WebGL 2 is unavailable. You can still search and download models.";
  document.querySelector(".controls").hidden = true;
  document.querySelector(".hint").hidden = true;
}
function dispose(root) {
  root.removeFromParent();
  root.traverse((n) => {
    if (n.isMesh) {
      n.geometry.dispose();
      n.material.map?.dispose();
      n.material.dispose();
    }
  });
}
function vector([x, y, z]) {
  return new T.Vector3(x, z, -y);
}
function positions(r, root) {
  const rig = robots[r.name];
  const views = r.roomViews ?? rig?.views;
  if (!views) return;
  const nodes = new Map();
  root.traverse((node) => nodes.set(node.userData.name ?? node.name, node));
  const rest = new Map();
  const base = object.position.y;
  const ground = new T.Box3().setFromObject(object, true).min.y;
  for (const { title, moves } of [{ title: "Start", moves: [] }, ...views]) {
    const changes = moves.flatMap(({ matrix, nodes: ids }) => {
      const transform = new T.Matrix4().fromArray(matrix);
      return ids.map((id) => {
        const node = nodes.get(id);
        if (!node) throw new Error("Missing preview member " + id);
        if (!rest.has(node)) {
          node.updateMatrix();
          node.matrixAutoUpdate = false;
          rest.set(node, node.matrix.clone());
        }
        return { node, transform };
      });
    });
    const button = document.createElement("button");
    button.textContent = label(title);
    button.setAttribute("aria-pressed", !moves.length);
    button.onclick = () => {
      for (const [node, matrix] of rest) {
        node.matrix.copy(matrix);
        node.matrixWorldNeedsUpdate = true;
      }
      for (const { node, transform } of changes)
        node.matrix.premultiply(transform);
      if (rig?.mobile) {
        object.position.y = base;
        object.updateMatrixWorld(true);
        object.position.y +=
          ground - new T.Box3().setFromObject(object, true).min.y;
      }
      for (const b of $("poses").children)
        b.setAttribute("aria-pressed", b === button);
      draw();
    };
    $("poses").append(button);
  }
}
function joints(r, root) {
  for (const joint of r.joints || []) {
    const nodes = joint.members
      .map((name) => root.getObjectByName(name))
      .filter(Boolean);
    if (!nodes.length) continue;
    const original = nodes.map((n) => {
      n.updateMatrix();
      return n.matrix.clone();
    });
    const wrapper = document.createElement("label");
    const slider = document.createElement("input");
    const value = document.createElement("output");
    slider.type = "range";
    slider.min = 0;
    slider.max = 100;
    slider.value = 0;
    slider.oninput = () => {
      const q = (joint.travel * Number(slider.value)) / 100;
      const axis = vector(joint.axis),
        move = new T.Matrix4();
      if (joint.pivot) {
        const p = vector(joint.pivot);
        move
          .makeTranslation(p)
          .multiply(new T.Matrix4().makeRotationAxis(axis, q))
          .multiply(new T.Matrix4().makeTranslation(p.negate()));
        value.textContent = Math.round((q * 180) / Math.PI) + "°";
      } else {
        move.makeTranslation(axis.multiplyScalar(q));
        value.textContent = (q * 1000).toFixed(1) + " mm";
      }
      nodes.forEach((node, i) => {
        node.matrixAutoUpdate = false;
        node.matrix.multiplyMatrices(move, original[i]);
        node.matrixWorldNeedsUpdate = true;
      });
      draw();
    };
    wrapper.append(label(joint.name), slider, value);
    $("options").append(wrapper);
    value.textContent = joint.pivot ? "0°" : "0 mm";
  }
}
async function view(r) {
  if (!renderer) return;
  const id = ++revision;
  if (object) {
    dispose(object);
    object = null;
    draw();
  }
  $("error").textContent = "";
  try {
    const { scene: root } = await loader.parseAsync(glb(r).slice().buffer, "");
    if (id !== revision) {
      dispose(root);
      return;
    }
    const box = new T.Box3().setFromObject(root);
    const center = box.getCenter(new T.Vector3());
    const scale = 2 / box.getSize(new T.Vector3()).length();
    root.traverse((n) => {
      if (n.isMesh) {
        n.castShadow = true;
        n.receiveShadow = true;
      }
    });
    object = new T.Group();
    object.add(root);
    object.scale.setScalar(scale);
    object.position.copy(center).multiplyScalar(-scale);
    scene.add(object);
    radius = 1;
    floor.position.y = (box.min.y - center.y) * scale - 0.003;
    grid.position.y = floor.position.y + 0.001;
    joints(r, root);
    positions(r, root);
    fit();
  } catch (err) {
    if (id === revision)
      $("error").textContent =
        "Preview failed. The original download remains available.";
    console.error(err);
  }
}

function download(suffix, data) {
  const url = URL.createObjectURL(
    new Blob([data], {
      type: suffix === "glb" ? "model/gltf-binary" : "application/octet-stream",
    }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = current.name + "." + suffix;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
$("glb").onclick = () => download("glb", glb(current));
$("native").onclick = () =>
  download(current.parts ? "json" : "ggg", bytes(current.native));
$("urdf").onclick = () => download("urdf", bytes(robots[current.name].urdf));
function choices(r) {
  const options = $("options");
  options.replaceChildren();
  $("python").hidden = true;
  if (r.parts) {
    const counts = new Map((r.robots ?? []).map((id) => [id, 0]));
    for (const id of r.parts) counts.set(id, (counts.get(id) || 0) + 1);
    for (const [name, n] of counts) {
      const button = document.createElement("button");
      if (r.robots?.includes(name)) button.className = "robot";
      button.textContent = label(name) + (n > 1 ? " × " + n : "");
      button.onclick = () => {
        previous = { selection: r, kind, query: $("search").value };
        $("back").hidden = false;
        jump(byName.get(name));
      };
      options.append(button);
    }
  } else {
    const component = r.components;
    component.forEach((value, i) => {
      const compatible = models.filter(
        (a) =>
          a.components.length === component.length &&
          a.components.every((part, k) => i === k || part === component[k]),
      );
      selector(
        "Component " + (i + 1),
        compatible,
        (a) => label(a.components[i]),
        r,
      );
    });
    const sizes = widths.get(r.name);
    if (sizes) {
      selector("Width", sizes, (a) => a.size[0] + " mm", r);
      const request = widthRequest(sizes, $("search").value);
      const input = $("width");
      input.min = sizes[0].size[0];
      input.max = sizes.at(-1).size[0];
      input.value = request?.mm ?? r.size[0];
      $("python").hidden = false;
      $("python").open = !!request;
      $("range").textContent = `${input.min}–${input.max} mm`;
      input.oninput = () => {
        const valid = input.validity.valid;
        $("width-hint").textContent = valid
          ? `Preview and downloads stay at ${r.size[0]} mm.`
          : `Enter a whole number from ${input.min} to ${input.max}.`;
        $("code").hidden = !valid;
        $("code").textContent = valid ? widthCode(r, input.valueAsNumber) : "";
      };
      input.oninput();
    }
  }
}
function selector(title, values, format, r) {
  if (values.length < 2) return;
  const select = document.createElement("select");
  select.setAttribute("aria-label", title);
  for (const v of values)
    select.add(new Option(format(v), v.name, false, v === r));
  select.onchange = () => jump(byName.get(select.value));
  $("options").append(select);
}
function jump(r) {
  kind = "Models";
  $("motion").value = "";
  $("family").value = r.family;
  $("search").value = "";
  filter(r);
}
function select(r) {
  current = r;
  $("poses").replaceChildren();
  $("urdf").hidden = !robots[r.name];
  document
    .querySelectorAll(".item")
    .forEach((b) => b.setAttribute("aria-current", b.dataset.id === r.name));
  document.querySelector("h1").textContent = label(r.name);
  $("eyebrow").textContent = r.parts
    ? r.kind === "Rooms"
      ? "Environment"
      : "Product set"
    : label(r.family);
  $("size").textContent = r.size.join(" × ") + " mm";
  $("label").textContent = r.parts ? "Objects" : "Motion";
  $("spec").textContent = r.parts
    ? r.parts.length
    : r.motion === "free"
      ? "Movable"
      : label(r.motion);
  $("native").textContent = r.parts ? "Layout JSON" : "GGG";
  $("tags").textContent = r.parts
    ? (r.description ?? "Select an object above to explore it separately.")
    : Array.from(
        new Set([
          r.environment,
          ...r.codes,
          ...r.materials,
          ...r.interactions,
          ...r.mechanisms,
        ]),
      )
        .filter(Boolean)
        .map(label)
        .join(" · ");
  choices(r);
  view(r);
}
function more(limit = shown + 48) {
  $("more")?.remove();
  for (const item of matches.slice(shown, limit)) {
    const button = document.createElement("button");
    button.className = "item";
    button.dataset.id = item.name;
    button.setAttribute("aria-current", current === item);
    const image = new Image();
    image.alt = "";
    image.loading = "lazy";
    const sizes = widths.get(item.name);
    const poster = sizes ? defaultWidth(sizes) : item;
    image.src = "data:image/webp;base64," + poster.image;
    const title = document.createElement("span"),
      desc = document.createElement("small");
    desc.textContent = item.parts
      ? (item.kind === "Rooms" ? "Environment" : "Set") +
        " · " +
        item.parts.length +
        " objects"
      : label(item.family) +
        " · " +
        (item.motion === "free" ? "Movable" : label(item.motion));
    const request = widthRequest(sizes, $("search").value);
    if (sizes) {
      const range = request
        ? `${request.mm} mm in Python`
        : `${sizes[0].size[0]}–${sizes.at(-1).size[0]} mm`;
      desc.textContent = range + " · " + desc.textContent;
    }
    const titleId =
      item.line && (request || !/\d/.test($("search").value))
        ? item.line
        : item.name;
    title.append(label(titleId), desc);
    button.append(image, title);
    button.onclick = () => {
      select(item);
      if (matchMedia("(max-width:720px)").matches) window.scrollTo(0, 0);
    };
    $("list").append(button);
  }
  shown = Math.min(limit, matches.length);
  if (shown < matches.length) {
    const button = document.createElement("button");
    button.id = "more";
    button.textContent = "Show more";
    button.onclick = () => more();
    $("list").append(button);
  }
}
function filter(target) {
  const terms = $("search")
    .value.toLowerCase()
    .trim()
    .replace(/(\d+)\s+mm\b/g, "$1mm")
    .split(/[\s_-]+/);
  const motion = $("motion").value,
    family = $("family").value;
  const inCategory = (r) =>
    (kind === "All" || r.kind === kind) &&
    (!motion || motion === r.motion) &&
    (!family || family === r.family);
  const accepts = (r) =>
    inCategory(r) && terms.every((t) => r.terms.includes(t));
  matches = [];
  for (const design of designs) {
    const sizes = widths.get(design.name);
    if (sizes) {
      const request = widthRequest(sizes, $("search").value);
      if (request) {
        if (inCategory(request.preview)) matches.push(request.preview);
        continue;
      }
      // Keep a selected width highlighted when the user changes it or
      // arrives from an object in a room.
      const match =
        sizes.includes(target) && accepts(target)
          ? target
          : matchingWidth(sizes, accepts);
      if (match) matches.push(match);
    } else if (accepts(design)) matches.push(design);
  }
  if (terms[0]) {
    const direct = (r) => terms.every((t) => r.name.includes(t));
    const exact = terms.join("_");
    const score = (r) =>
      r.name === exact ? 0 : direct(r) ? 1 : r.parts ? 3 : 2;
    matches.sort((a, b) => score(a) - score(b));
  }
  document
    .querySelectorAll("nav button")
    .forEach((b) => b.setAttribute("aria-pressed", kind === b.textContent));
  $("summary").textContent =
    matches.length.toLocaleString("en-US") +
    (matches.length === 1 ? " result" : " results");
  $("list").replaceChildren();
  $("list").scrollTop = 0;
  shown = 0;
  document.querySelector("main").hidden = matches.length === 0;
  if (!matches.length) {
    $("list").textContent = "No matches. Try fewer terms or clear the filters.";
    return;
  }
  more(Math.max(48, matches.indexOf(target) + 1));
  select(target || matches[0]);
  if (target && matchMedia("(max-width:720px)").matches) window.scrollTo(0, 0);
  if (target && !matchMedia("(max-width:720px)").matches)
    $("list")
      .querySelector("[aria-current=true]")
      ?.scrollIntoView({ block: "nearest" });
}
$("back").onclick = () => {
  kind = previous.kind;
  $("search").value = previous.query;
  $("motion").value = "";
  $("family").value = "";
  $("back").hidden = true;
  filter(previous.selection);
  if (matchMedia("(max-width:720px)").matches) window.scrollTo(0, 0);
};
function reset(tab) {
  $("back").hidden = true;
  kind = tab;
  $("family").value = "";
  $("motion").value = "";
  filter();
}
for (const name of ["All", "Models", "Rooms", "Sets"]) {
  const btn = document.createElement("button");
  btn.textContent = name;
  btn.onclick = () => reset(name);
  document.querySelector("nav").append(btn);
}
$("search").oninput = () => filter();
for (const name of ["family", "motion"])
  $(name).onchange = () => {
    kind = "Models";
    filter();
  };
$("clear").onclick = () => {
  $("search").value = "";
  reset("All");
};
filter();
