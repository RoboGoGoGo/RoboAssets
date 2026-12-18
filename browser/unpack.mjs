// Restore a single GLB. The buffer table contains independently compressed
// glTF views, so selecting an object never decompresses unrelated models.
export function unpack(local, shared, getView) {
  if (!shared.length) return local;
  const header = new DataView(local.buffer, local.byteOffset, local.byteLength);
  const glb = new Uint8Array(header.getUint32(8, true));
  let end = 0,
    skipped = 0;
  for (const [offset, index] of shared) {
    glb.set(local.subarray(end - skipped, offset - skipped), end);
    const view = getView(index);
    glb.set(view, offset);
    end = offset + view.length;
    skipped += view.length;
  }
  if (local.length + skipped !== glb.length) throw Error("Invalid GLB size");
  glb.set(local.subarray(end - skipped), end);
  return glb;
}
