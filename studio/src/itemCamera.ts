import * as T from "three";

export const storageDoor = (joint: string) =>
  joint.startsWith("door") || joint === "freezer";

// The axes are local to the item or the supporting fixture. In particular,
// a pot can sit sideways in a cabinet, and a door rack opens toward the room.
function directions(
  carrier: string,
  shelf: boolean,
  hob: boolean,
  flat: boolean,
) {
  const drawer = carrier.startsWith("drawer") || carrier.endsWith("_rack");
  // A view over the rail must still show the front of a thin packet.
  if (storageDoor(carrier))
    return [
      [0, 0.24, 1],
      [0.25, 0.42, 1],
      [-0.25, 0.42, 1],
      [0, 0.65, 1],
    ];
  const preferred = hob
    ? [
        [-0.38, 1.08, 1],
        [0.38, 0.9, 1],
        [0, 0.78, 1],
      ]
    : drawer
      ? [
          [0, 1, 0.38],
          [0.17, 1, 0.24],
          [0, 1, 0.09],
        ]
      : shelf
        ? [
            [0.06, 0.16, 1],
            [0, 0.045, 1],
            [-0.14, 0.15, 1],
            [0.27, 0.18, 1],
            [-0.27, 0.11, 1],
            [0.47, 0.1, 1],
            [-0.47, 0.12, 1],
            [0, 0.36, 1],
          ]
        : [];
  return [
    ...preferred,
    ...(flat && !shelf && !hob
      ? [
          [0.11, 1, 0.52],
          [0, 1, 0.18],
        ]
      : []),
    [0.24, 0.62, 1],
    [0, 0.1, 1],
    [-0.66, 0.37, 1],
    [0.67, 0.47, 1],
    [0, 1, 0.15],
    [0, 1, 0.54],
    [0.97, 0.2, 1],
    [-0.97, 0.2, 1],
  ];
}

type Obstacle = { mesh: T.Mesh; bounds: T.Box3 };

function obstacles(
  root: T.Group,
  item: T.Object3D,
  target: T.Vector3,
  span: number,
) {
  const nearby = new T.Sphere(target, Math.max(0.09, 4.8 * span));
  const own = new Set<T.Object3D>();
  item.traverse((o) => own.add(o));
  const result: Obstacle[] = [];
  root.traverseVisible((mesh) => {
    if (!(mesh instanceof T.Mesh) || own.has(mesh) || mesh.userData.ground)
      return;
    const g = mesh.geometry;
    if (!g.boundingBox) g.computeBoundingBox();
    const bounds = g.boundingBox!.clone().applyMatrix4(mesh.matrixWorld);
    if (nearby.intersectsBox(bounds)) result.push({ mesh, bounds });
  });
  // Cheap blockers like boxes can rule out an angle before testing a
  // detailed appliance. Its bounding box may enclose the whole shelf.
  return result.sort(
    (a, b) =>
      a.mesh.geometry.attributes.position.count -
      b.mesh.geometry.attributes.position.count,
  );
}

export function frameKitchenItem(
  root: T.Group,
  item: T.Object3D,
  camera: T.PerspectiveCamera,
  target: T.Vector3,
  fixture?: T.Object3D,
) {
  root.updateWorldMatrix(true, true);
  const box = new T.Box3();
  for (const child of item.children) {
    if (!child.userData.ground) box.expandByObject(child, true);
  }
  if (box.isEmpty()) return;
  box.getCenter(target);
  const size = box.getSize(new T.Vector3());
  const span = Math.max(size.x, size.y, size.z);
  // The room is normalized before inspection. A fixed room-scale near
  // plane can slice away several centimetres of a neighboring object.
  camera.near = Math.min(0.02, Math.max(0.0008, span * 0.06));
  const carrier = item.userData.carrier ?? "";
  // A utensil can point in either direction within a drawer. Look over
  // the pull from the aisle, independently of the handle orientation.
  const drawer = item.userData.drawerOwner
    ? root.getObjectByName(item.userData.drawerOwner)
    : undefined;
  const frame = drawer ?? fixture ?? item;
  const hob = fixture?.name === "oven";
  const shelf = !!fixture && !hob;

  // Sample the centre and inset corners, plus interior points on the long
  // axes. A single ray can miss a carton or a row of dish rack tines.
  const corners = [];
  for (const x of [-0.5, 0.5])
    for (const y of [-0.5, 0.5])
      for (const z of [-0.5, 0.5])
        corners.push(new T.Vector3(x, y, z).multiply(size));
  const probes = [
    target,
    ...corners.map((c) => target.clone().addScaledVector(c, 0.9)),
  ];
  const low = size.y < 0.26 * span;
  for (const axis of ["x", "y", "z"] as const) {
    if (size[axis] < 0.3 * span) continue;
    // Thin produce can disappear behind another fruit between the corners.
    const samples =
      low && size[axis] === span
        ? [-0.39, -0.29, -0.19, -0.09, 0.09, 0.19, 0.29, 0.39]
        : [-0.22, 0.22];
    for (const offset of samples) {
      const point = target.clone();
      point[axis] += offset * size[axis];
      probes.push(point);
      if (low && size[axis] === span) {
        const lower = point.clone();
        lower.y -= 0.36 * size.y;
        probes.push(lower);
      }
    }
  }

  if (shelf && !storageDoor(carrier)) {
    // A low neighbor can sit between every pair of inset corners. Check
    // across the bottom of the object as well as up its exposed sides.
    for (const offset of [-0.48, -0.24, 0, 0.24, 0.48]) {
      for (const z of [-0.48, -0.24, 0, 0.24, 0.48]) {
        probes.push(new T.Vector3(offset, -0.48, z).multiply(size).add(target));
      }
      for (const end of [-0.48, 0.48]) {
        probes.push(
          new T.Vector3(end, offset, 0).multiply(size).add(target),
          new T.Vector3(0, offset, end).multiply(size).add(target),
        );
      }
    }
  }

  const blockers = obstacles(root, item, target, span);
  const hit = new T.Vector3();
  const ray = new T.Raycaster();
  // A camera inside an adjacent apple only sees the backs of its faces.
  // Check both sides, including the space before the near plane, without
  // changing the materials a user sees in the room.
  const blocker = new T.Mesh(
    undefined,
    new T.MeshBasicMaterial({ side: T.DoubleSide }),
  );
  const tan = Math.tan(T.MathUtils.degToRad(camera.fov / 2));
  const views = directions(carrier, shelf, hob, low);
  // When large foreground items block the aisle, try a close view into
  // the compartment. Fit all corners including handles at their true scale.
  const close = [
    [0, 1, 0.045],
    [0, 1, 0.24],
    [0, 0.9, 1],
    [0, 0.045, 1],
  ];
  let best = Infinity;
  // On a crowded shelf a closer wide-angle lens can fit between items.
  // Leave door-rack labels facing the viewer from the aisle.
  const wide =
    shelf && !storageDoor(carrier)
      ? [
          [0, 0.37, 1],
          [0, 0.74, 1],
          [0, 1, 0.24],
        ]
      : [];
  for (const [i, dir] of [...views, ...close, ...wide].entries()) {
    const zoom = i < views.length + close.length ? 1 : 0.58;
    const aim = new T.Vector3(...dir);
    if (storageDoor(carrier) && aim.y > aim.z) continue;
    aim.transformDirection(frame.matrixWorld);
    const right = new T.Vector3().crossVectors(camera.up, aim).normalize();
    const up = new T.Vector3().crossVectors(aim, right);
    const tight = i >= views.length;
    const fill = tight ? 0.86 : 0.8;
    const distance = Math.max(
      0.052,
      tight ? 0 : (hob ? 1.95 : shelf ? 2.6 : 2.72) * span,
      ...corners.map((c) => {
        const projected = Math.max(
          Math.abs(c.dot(right)) / Math.max(camera.aspect, 1.52),
          Math.abs(c.dot(up)),
        );
        return (
          c.dot(aim) +
          Math.max(camera.near + 0.003, (zoom * projected) / (fill * tan))
        );
      }),
    );
    const eye = target.clone().addScaledVector(aim, distance);
    // Give the lens room at the edge of the frame, too. An enclosing
    // cabinet can contain both points in its box, so test it by ray.
    let score = blockers.some(
      ({ bounds }) =>
        !bounds.containsPoint(target) &&
        bounds.distanceToPoint(eye) < camera.near * 1.6,
    )
      ? 1.5
      : 0;
    for (const point of probes) {
      if (score >= best) break;
      ray.ray.origin.copy(eye);
      ray.ray.direction.subVectors(point, eye);
      ray.far = ray.ray.direction.length();
      ray.ray.direction.normalize();
      if (
        blockers.some(({ mesh, bounds }) => {
          if (!ray.ray.intersectBox(bounds, hit)) return false;
          if (
            !bounds.containsPoint(eye) &&
            hit.distanceToSquared(eye) >= ray.far ** 2
          )
            return false;
          blocker.geometry = mesh.geometry;
          blocker.matrixWorld.copy(mesh.matrixWorld);
          return ray.intersectObject(blocker, false).length > 0;
        })
      )
        score += point === target ? 4 : 1;
    }
    if (score >= best) continue;
    camera.position.copy(eye);
    // Preserve this line of sight on a narrow display. Backing the camera
    // up can put the lens behind the carton in front of the target.
    const width = Math.max(
      ...corners.map((c) => Math.abs(c.dot(right)) / (distance - c.dot(aim))),
    );
    camera.zoom = Math.min(zoom, (0.8 * tan * camera.aspect) / width);
    best = score;
    if (best === 0) break;
  }
  camera.updateProjectionMatrix();
}
