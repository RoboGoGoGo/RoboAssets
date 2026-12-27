// Local bytes are either a single compressed file or a slice of a shared
// page. Older archives contain only single files.
export function unpack(file, shared, getView, inflate) {
  const local = Array.isArray(file)
    ? getView(file[0]).subarray(file[1], file[2])
    : inflate(file);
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
