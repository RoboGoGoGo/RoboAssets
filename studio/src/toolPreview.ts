import type { Asset } from "./assets";
import { cleanerTest } from "./cleanerTest.ts";
import { peelTest } from "./peelTest.ts";
import { pressTest } from "./pressTest.ts";
import { slideTest } from "./slideTest.ts";
import { squeezeTest } from "./squeezeTest.ts";
import { tongsTest } from "./tongsTest.ts";
import { wheelTest } from "./wheelTest.ts";
import { toolTest } from "./toolTests.ts";

// Keep the playback button and the downloadable mechanism tied to the same
// compatible model. The cheese plane has a slide demonstration only.
export function toolPreview(name: string, model: Asset["model"]) {
  return (
    toolTest(name, model) ??
    wheelTest(name, model) ??
    slideTest(name, model) ??
    peelTest(name, model) ??
    pressTest(name, model) ??
    cleanerTest(name, model) ??
    squeezeTest(name, model) ??
    tongsTest(name, model)
  );
}

type Trial = NonNullable<ReturnType<typeof toolPreview>>;

export function playback(test: Trial) {
  if ("residue" in test) return { label: "Press test", load: "cleaner" };
  if ("wheel" in test) return { label: "Roll test" };
  if ("paste" in test) return { label: "Press test" };
  if ("trials" in test) return { label: "Tongs test", load: "tomato" };
  if ("specimen" in test)
    return { label: "Peel test", load: test.produce.replaceAll("_", " ") };
  if ("glass" in test) return { label: "Squeeze test", load: "glass" };
  return { label: "joint" in test ? "Lever test" : "Slide test" };
}

export function mechanism(test: Trial) {
  if (!("sha256" in test)) return;
  let title = "Lever";
  if ("residue" in test || "paste" in test) title = "Press";
  else if ("wheel" in test) title = "Wheel";
  else if ("trials" in test) title = "Tongs";
  else if ("glass" in test) title = "Squeeze";
  else if ("specimen" in test) title = "Swivel";
  const fixed = "glass" in test || "trials" in test ? "pivot" : "handle";
  return {
    sha256: test.sha256,
    suffix: "." + title.toLowerCase() + ".ggg",
    label: title + " GGG · Fixed " + fixed,
  };
}
